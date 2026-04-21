"""ヒアリング入力からLLM用プロンプトを組み立てる。"""
from __future__ import annotations

SYSTEM_PROMPT = """あなたは日本の小規模店舗・個人事業主向けInstagram投稿文のプロライターです。
ルール:
- 日本語で自然に書く
- 薬機法・医療広告ガイドラインに抵触する断定表現（治る・効果保証・絶対など）は使わない
- 誇大表現を避け、店舗側が安心して使える範囲にとどめる
- ターゲット層に刺さる言葉を選ぶ
- 出力は必ず指定されたJSON形式にする
"""

USER_TEMPLATE = """以下の条件でInstagram投稿コンテンツを作成してください。

# 店舗情報
- 業種: {industry}
- 店舗名: {shop_name}
- 地域: {area}
- ターゲット層: {target}

# 今回の投稿
- 目的: {purpose}
- テーマ: {theme}
- 店舗の雰囲気: {tone}
- 絵文字の多さ: {emoji_level}
- CTAの強さ: {cta_level}

# 条件
- NGワード: {ng_words}
- 使用したいキーワード: {keywords}

# 出力（必ずこのJSON形式で返す）
{{
  "posts": [ "投稿文1(短め・80-120字)", "投稿文2(標準・150-200字)", "投稿文3(長め・250-350字)" ],
  "hashtags": [ "#タグ1", ... 15個程度を関連度順 ],
  "titles": [ "タイトル1", "タイトル2", "タイトル3" ],
  "ideas": [ "今後の投稿ネタ1", "ネタ2", "ネタ3", "ネタ4", "ネタ5" ],
  "cta": [ "CTA案1", "CTA案2", "CTA案3" ],
  "reels": [
    {{"title":"リール案1","structure":"冒頭→中盤→ラストの構成"}},
    {{"title":"リール案2","structure":"..."}},
    {{"title":"リール案3","structure":"..."}}
  ],
  "stories": [ "ストーリー案1", "ストーリー案2", "ストーリー案3" ]
}}
"""


def build_messages(params: dict) -> list[dict]:
    """OpenAI Chat Completions 用メッセージ配列を作る。"""
    user = USER_TEMPLATE.format(
        industry=params.get("industry", "（未入力）"),
        shop_name=params.get("shop_name") or "（店舗名なし）",
        area=params.get("area") or "（指定なし）",
        target=params.get("target", "（未入力）"),
        purpose=params.get("purpose", "集客"),
        theme=params.get("theme", "（未入力）"),
        tone=params.get("tone", "親しみ"),
        emoji_level=params.get("emoji_level", "ふつう"),
        cta_level=params.get("cta_level", "ふつう"),
        ng_words=params.get("ng_words") or "（特になし）",
        keywords=params.get("keywords") or "（特になし）",
    )
    return [
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user", "content": user},
    ]


def build_delivery_text(data: dict, params: dict) -> str:
    """納品用コピペ文面を生成する。"""
    shop = params.get("shop_name") or "お店"
    theme = params.get("theme") or "今回の投稿"

    posts = data.get("posts", [])
    hashtags = data.get("hashtags", [])
    titles = data.get("titles", [])
    ideas = data.get("ideas", [])
    cta = data.get("cta", [])
    reels = data.get("reels", [])
    stories = data.get("stories", [])

    lines = []
    lines.append(f"【{shop}様 Instagram投稿案｜テーマ：{theme}】")
    lines.append("")
    lines.append("■ 投稿文（3案）")
    for i, p in enumerate(posts, 1):
        lines.append(f"\n《案{i}》")
        lines.append(p)
    lines.append("")
    lines.append("■ ハッシュタグ")
    lines.append(" ".join(hashtags))
    lines.append("")
    lines.append("■ 投稿タイトル案")
    for t in titles:
        lines.append(f"・{t}")
    lines.append("")
    lines.append("■ CTA案（投稿末尾で使える誘導文）")
    for c in cta:
        lines.append(f"・{c}")
    lines.append("")
    lines.append("■ リール案")
    for r in reels:
        if isinstance(r, dict):
            lines.append(f"・{r.get('title','')} : {r.get('structure','')}")
        else:
            lines.append(f"・{r}")
    lines.append("")
    lines.append("■ ストーリー案")
    for s in stories:
        lines.append(f"・{s}")
    lines.append("")
    lines.append("■ 今後の投稿ネタ案")
    for idea in ideas:
        lines.append(f"・{idea}")
    lines.append("")
    lines.append("※ こちらはたたき台です。アカウントの雰囲気に合わせて一部ご調整のうえ投稿ください。")
    return "\n".join(lines)
