"""投稿文生成サービス。API/ダミーを自動切替する。"""
from __future__ import annotations

import json
import os
from typing import Optional

from .dummy_data import generate_dummy
from .prompt_builder import build_messages, build_delivery_text

NG_DEFAULT = {"絶対", "必ず", "100%", "100％", "完全", "保証します", "治ります", "治る"}


def _resolve_mode() -> str:
    mode = (os.getenv("APP_MODE") or "auto").lower()
    if mode == "auto":
        key = os.getenv("OPENAI_API_KEY")
        return "api" if key and key.strip() else "dummy"
    return mode


def _call_openai(params: dict) -> Optional[dict]:
    """OpenAI API でJSON応答を取得。失敗時は None。"""
    try:
        from openai import OpenAI
    except ImportError:
        return None

    key = os.getenv("OPENAI_API_KEY")
    if not key or not key.strip():
        return None

    model = os.getenv("OPENAI_MODEL", "gpt-4o-mini")
    client = OpenAI(api_key=key)
    messages = build_messages(params)

    try:
        resp = client.chat.completions.create(
            model=model,
            messages=messages,
            temperature=0.8,
            response_format={"type": "json_object"},
        )
        content = resp.choices[0].message.content or ""
        return json.loads(content)
    except Exception as e:
        print(f"[OpenAI error] {e}")
        return None


def _sanitize(data: dict, extra_ng: str = "") -> dict:
    """NGワード置換。強い表現を和らげる。"""
    ng_set = set(NG_DEFAULT)
    if extra_ng:
        for w in extra_ng.split(","):
            w = w.strip()
            if w:
                ng_set.add(w)

    def clean(text: str) -> str:
        if not isinstance(text, str):
            return text
        out = text
        for w in ng_set:
            out = out.replace(w, "")
        return out

    def walk(value):
        if isinstance(value, str):
            return clean(value)
        if isinstance(value, list):
            return [walk(v) for v in value]
        if isinstance(value, dict):
            return {k: walk(v) for k, v in value.items()}
        return value

    return walk(data)


def _ensure_schema(data: dict) -> dict:
    """出力が欠けている場合にキーを補う。"""
    defaults = {
        "posts": [],
        "hashtags": [],
        "titles": [],
        "ideas": [],
        "cta": [],
        "reels": [],
        "stories": [],
    }
    for k, default in defaults.items():
        if k not in data or not isinstance(data[k], list):
            data[k] = default
    return data


def generate(params: dict) -> dict:
    """入力からコンテンツ一式を生成して返す。"""
    mode = _resolve_mode()
    used_mode = mode

    raw = None
    if mode == "api":
        raw = _call_openai(params)
        if raw is None:
            used_mode = "dummy"

    if raw is None:
        raw = generate_dummy(params)

    data = _ensure_schema(raw)
    data = _sanitize(data, params.get("ng_words", ""))

    delivery = build_delivery_text(data, params)
    return {
        "data": data,
        "delivery": delivery,
        "mode": used_mode,
    }
