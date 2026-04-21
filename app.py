"""Flask エントリポイント。"""
from __future__ import annotations

import os
import secrets
from flask import Flask, render_template, request, session, redirect, url_for, jsonify
from dotenv import load_dotenv

from services.generator import generate

load_dotenv()

app = Flask(__name__)
app.config["SECRET_KEY"] = os.getenv("FLASK_SECRET_KEY") or secrets.token_hex(32)

INDUSTRIES = [
    "美容室", "ネイル", "エステ", "整体", "カフェ",
    "飲食店", "パーソナルジム", "ヨガ教室", "学習塾",
    "地域店舗", "個人サロン", "その他"
]
PURPOSES = ["集客", "予約促進", "新メニュー告知", "ブランディング", "キャンペーン告知"]
TONES = ["やさしい", "親しみ", "高級感", "元気", "落ち着き"]
EMOJI_LEVELS = ["少なめ", "ふつう", "多め"]
CTA_LEVELS = ["さりげなく", "ふつう", "しっかり誘導"]


def _collect_params(form) -> dict:
    return {
        "industry": form.get("industry", "").strip(),
        "shop_name": form.get("shop_name", "").strip(),
        "area": form.get("area", "").strip(),
        "target": form.get("target", "").strip(),
        "purpose": form.get("purpose", "集客"),
        "theme": form.get("theme", "").strip(),
        "tone": form.get("tone", "親しみ"),
        "emoji_level": form.get("emoji_level", "ふつう"),
        "cta_level": form.get("cta_level", "ふつう"),
        "ng_words": form.get("ng_words", "").strip(),
        "keywords": form.get("keywords", "").strip(),
    }


@app.route("/")
def index():
    saved = session.get("last_params", {})
    return render_template(
        "index.html",
        industries=INDUSTRIES,
        purposes=PURPOSES,
        tones=TONES,
        emoji_levels=EMOJI_LEVELS,
        cta_levels=CTA_LEVELS,
        saved=saved,
    )


@app.route("/generate", methods=["POST"])
def generate_route():
    params = _collect_params(request.form)
    if not params["industry"] or not params["target"] or not params["theme"]:
        return render_template(
            "index.html",
            industries=INDUSTRIES,
            purposes=PURPOSES,
            tones=TONES,
            emoji_levels=EMOJI_LEVELS,
            cta_levels=CTA_LEVELS,
            saved=params,
            error="業種・ターゲット層・投稿テーマは必須項目です",
        ), 400

    result = generate(params)
    session["last_params"] = params
    session["last_result"] = result
    return redirect(url_for("result"))


@app.route("/result")
def result():
    data = session.get("last_result")
    params = session.get("last_params", {})
    if not data:
        return redirect(url_for("index"))
    return render_template("result.html", result=data, params=params)


@app.route("/api/generate", methods=["POST"])
def api_generate():
    """将来のSPA化用JSON API。"""
    params = _collect_params(request.form if request.form else request.json or {})
    result = generate(params)
    return jsonify(result)


if __name__ == "__main__":
    port = int(os.getenv("PORT", "5000"))
    app.run(host="0.0.0.0", port=port, debug=True)
