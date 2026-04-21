"""APIキーがない / デモ時のダミー出力。業種・テーマに応じて変化する。"""
from __future__ import annotations

EMOJI_MAP = {
    "少なめ": ("", ""),
    "ふつう": ("✨", "💛"),
    "多め": ("✨💛🌸", "🎀💫🌿"),
}

TONE_OPENER = {
    "やさしい": "いつもありがとうございます。",
    "親しみ": "こんにちは！",
    "高級感": "ようこそ。",
    "元気": "みなさん、こんにちは！",
    "落ち着き": "こんにちは。",
}

PURPOSE_CTA = {
    "集客": ["気になる方はぜひチェックしてみてください", "お気軽にご来店ください", "詳細はプロフィールのリンクから"],
    "予約促進": ["ご予約はプロフィールのリンクから", "DMでもご予約受付中です", "お電話・LINEでもご予約OKです"],
    "新メニュー告知": ["まずはお試しで一度ご体験ください", "詳細はDMでお気軽にどうぞ", "ご予約時に「投稿見ました」とお伝えください"],
    "ブランディング": ["また次の投稿もお楽しみに", "共感いただけたら保存・シェア嬉しいです", "コメント・DMお待ちしています"],
    "キャンペーン告知": ["期間限定なのでお早めに", "この機会をお見逃しなく", "予約時にキャンペーンコードをお伝えください"],
}

INDUSTRY_TAGS = {
    "美容室": ["ヘアサロン", "カット", "カラー", "トリートメント", "ヘアケア", "ヘアスタイル", "美容師さんと繋がりたい"],
    "ネイル": ["ネイルサロン", "ネイルデザイン", "ジェルネイル", "ネイリスト", "ネイルアート", "大人ネイル"],
    "エステ": ["エステサロン", "フェイシャル", "ボディケア", "美肌", "リラクゼーション", "癒しの時間"],
    "整体": ["整体", "骨盤矯正", "姿勢改善", "肩こり", "腰痛", "カラダメンテナンス"],
    "カフェ": ["カフェ巡り", "カフェスタグラム", "おしゃれカフェ", "コーヒー", "スイーツ", "カフェ好きな人と繋がりたい"],
    "飲食店": ["グルメ", "ランチ", "ディナー", "美味しいもの好きな人と繋がりたい", "食べスタグラム"],
    "パーソナルジム": ["パーソナルトレーニング", "ダイエット", "ボディメイク", "宅トレ", "フィットネス"],
    "学習塾": ["個別指導", "受験対策", "成績アップ", "勉強垢", "塾講師"],
}


def _opener(tone: str, emoji_lead: str) -> str:
    base = TONE_OPENER.get(tone, "こんにちは！")
    return f"{emoji_lead} {base}" if emoji_lead else base


def _hashtags(industry: str, area: str, theme: str) -> list[str]:
    base = INDUSTRY_TAGS.get(industry, ["お店", "日々の投稿", "大切な一日"])
    tags = [f"#{t}" for t in base]
    if area:
        tags.append(f"#{area}")
        tags.append(f"#{area}グルメ" if industry in ("カフェ", "飲食店") else f"#{area}サロン")
    if theme:
        short = theme.strip().split()[0][:8]
        if short:
            tags.append(f"#{short}")
    generic = ["#日々の投稿", "#地元", "#おすすめ", "#ご予約受付中", "#インスタ映え", "#保存版"]
    for g in generic:
        if g not in tags:
            tags.append(g)
    return tags[:15]


def _posts(params: dict) -> list[str]:
    industry = params.get("industry", "お店")
    shop = params.get("shop_name") or f"当{industry}"
    area = params.get("area") or ""
    target = params.get("target") or "お客様"
    theme = params.get("theme") or "新しい取り組み"
    tone = params.get("tone", "親しみ")
    emoji_lead, emoji_mid = EMOJI_MAP.get(params.get("emoji_level", "ふつう"), ("", ""))
    cta_candidates = PURPOSE_CTA.get(params.get("purpose", "集客"), PURPOSE_CTA["集客"])

    opener = _opener(tone, emoji_lead)
    area_text = f"{area}の" if area else ""

    short = f"{opener}\n\n{area_text}{shop}です。\n今回は「{theme}」のご紹介です。{emoji_mid}\n{target}の方にぴったりの内容です。\n{cta_candidates[0]}。"

    mid = f"{opener}\n\n{area_text}{shop}の投稿をご覧いただきありがとうございます。\n\n本日は「{theme}」をご紹介します。{emoji_mid}\n{target}の方からも嬉しいお声をいただいている内容です。\n\nちょっとしたことですが、毎日の過ごし方が少し変わるかもしれません。\n\n{cta_candidates[1]}。"

    long = f"{opener}\n\n{area_text}{shop}です。いつも投稿をご覧いただきありがとうございます。{emoji_mid}\n\n今回ご紹介するのは「{theme}」です。\n{target}の方に「ここに来てよかった」と感じていただけるよう、こだわってご用意しました。\n\nはじめての方も、久しぶりの方も、ぜひ気軽に覗いてみてください。スタッフ一同、お会いできる日を楽しみにお待ちしています。\n\n{cta_candidates[2]}。\n皆さまのご来店を心よりお待ちしています。"

    return [short, mid, long]


def _titles(params: dict) -> list[str]:
    theme = params.get("theme") or "今月のお知らせ"
    target = params.get("target") or "みなさま"
    return [
        f"【お知らせ】{theme}について",
        f"{target}におすすめ｜{theme}のご紹介",
        f"今週のピックアップ：{theme}",
    ]


def _ideas(params: dict) -> list[str]:
    industry = params.get("industry", "お店")
    return [
        f"{industry}で人気の季節メニュー紹介",
        "スタッフの一日密着リール",
        "お客様からよくいただく質問Q&A",
        "ビフォーアフター比較投稿",
        "店内のこだわりポイント紹介",
    ]


def _cta(params: dict) -> list[str]:
    return PURPOSE_CTA.get(params.get("purpose", "集客"), PURPOSE_CTA["集客"])


def _reels(params: dict) -> list[dict]:
    theme = params.get("theme") or "投稿テーマ"
    return [
        {"title": f"{theme}の魅力を15秒で紹介", "structure": "冒頭：引きのある一言 → 中盤：3つのポイント → ラスト：CTA"},
        {"title": "スタッフのBefore/After", "structure": "冒頭：お悩み提示 → 中盤：施術中の様子 → ラスト：仕上がり"},
        {"title": "お客様インタビュー風", "structure": "冒頭：質問 → 中盤：感想 → ラスト：お店の紹介"},
    ]


def _stories(params: dict) -> list[str]:
    return [
        "投票スタンプで「どちらが好き？」質問",
        "本日の営業状況・空き情報のシェア",
        "質問箱で「気になることある？」回収",
    ]


def generate_dummy(params: dict) -> dict:
    return {
        "posts": _posts(params),
        "hashtags": _hashtags(params.get("industry", ""), params.get("area", ""), params.get("theme", "")),
        "titles": _titles(params),
        "ideas": _ideas(params),
        "cta": _cta(params),
        "reels": _reels(params),
        "stories": _stories(params),
    }
