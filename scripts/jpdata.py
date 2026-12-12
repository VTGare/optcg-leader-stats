import re

# JP deck names as written by tier-one and game-baka, to leader card IDs.
JP_NAMES = {
    "紫エネル": "OP15-058", "紫カイドウ": "OP17-058", "紫ドフラミンゴ": "OP14-060",
    "紫フォクシー": "OP07-059", "紫ルフィ": "OP05-060", "紫黄プリン": "OP08-058",
    "黄紫プリン": "OP08-058", "紫黄ロシナンテ": "OP12-061", "紫黒ルフィ": "OP09-061",
    "紫黒軍子宮": "OP18-060", "緑ゾロ": "OP12-020", "緑ボニー": "OP07-019",
    "緑ミホーク": "OP14-020", "緑紫フランキー": "OP18-021", "緑紫ルフィ": "EB02-010",
    "緑青ゾロサンジ": "ST12-001", "青緑ゾロ＆サンジ": "ST12-001", "緑青ルフィ": "OP16-022",
    "緑黄ロビン": "EB05-010", "緑黄ロー": "OP10-022", "緑黒ペローナ": "OP06-021",
    "赤シャンクス": "OP09-001", "赤ゾロ": "OP01-001", "赤単ゾロ": "OP01-001",
    "赤レイリー": "OP12-001", "赤ロー": "OP14-001", "赤紫ルフィ": "ST10-002",
    "赤紫ロジャー": "OP13-003", "赤紫ロー": "ST10-001", "赤緑スモーカー": "OP10-001",
    "赤緑ルフィ": "OP13-001", "赤青エース": "OP13-002", "赤黄ベティ": "OP05-002",
    "赤黄ボニー": "EB04-001", "赤黒コビー": "OP11-001", "赤黒サボ": "OP13-004",
    "赤黒サボ(OP-13)": "OP13-004", "青ジンベエ": "OP14-040", "青ドフラミンゴ": "OP01-060",
    "青単ドフラミンゴ": "OP01-060", "青ナミ": "OP03-040", "青ハンコック": "OP07-038",
    "青バギー": "OP09-042", "青バギー(OP-09)": "OP09-042", "青バギー(OP09)": "OP09-042",
    "青ロックス": "OP17-039", "青紫サンジ": "OP12-041", "青紫ルフィ": "OP11-040",
    "青黄ナミ": "OP11-041", "青黄ハンコック": "OP14-041", "青黒ウソップ": "OP10-042",
    "黄エネル": "OP05-098", "黄カタクリ": "OP03-099", "黄カルガラ": "OP08-098",
    "黄キッド": "OP10-099", "黄ベガパンク": "OP07-097", "黄ボニー": "OP13-100",
    "黄ルフィ(OP15)": "OP15-098", "黄ルフィ（OP15）": "OP15-098", "黒イム": "OP13-079",
    "黒クロコダイル": "OP14-079", "黒スモーカー": "OP02-093", "黒単スモーカー": "OP02-093",
    "黒ティーチ": "OP09-081", "黒ヤマト": "OP16-079", "黒ルッチ": "OP07-079",
    "黒ロブ・ルッチ": "OP07-079", "黒黄スパンダム": "OP18-079", "黒黄ティーチ": "OP16-080",
    "黒黄ルフィ": "ST13-003",
    "紫単カイドウ": "ST04-001", "緑キッド": "ST02-001", "緑単キッド": "ST02-001",
    "青イワンコフ": "OP02-049", "青単エンポリオ・イワンコフ": "OP02-049",
    "緑錦えもん": "OP02-025", "緑単錦えもん": "OP02-025", "赤白ひげ": "OP02-001",
    "赤ニューゲート": "OP02-001", "白ひげバギー型": "OP02-001", "赤緑ロー": "OP01-002",
    "紫黒ゼット": "OP02-072", "赤緑ルフィ2022": "OP01-003", "赤単ルフィ": "ST01-001",
    "赤ルフィ": "ST01-001", "緑おでん": "OP01-031", "黒黄リンリン": "OP03-077",
    "緑紫ドフラミンゴ": "OP04-019", "青黒レベッカ": "OP04-039", "緑ウタ": "ST11-001",
    "青黒サカズキ": "OP05-041", "緑黄ヤマト": "OP06-022", "青黄クイーン": "OP04-040",
    "青クロコダイル": "ST03-001", "青紫クロコダイル": "OP04-058", "麦わら型赤ニューゲート": "OP02-001",
    "赤エース": "OP03-001", "赤青ビビ": "OP04-001", "黄リンリン": "ST07-001", "黒モリア": "OP06-080",
    "青紫レイジュ": "OP06-042",
}


def jp_leader(name, date):
    n = re.sub(r"[（(](白ひげ|エドワード・ニューゲート|ニューゲート|ビッグ・マム)[)）]", "", name)
    n = re.sub(r"\s+", "", n)
    if n == "赤白ひげ" or n.startswith("赤白ひげ") or n.startswith("赤ニューゲート") or n.startswith("白ひげ"):
        n = "赤白ひげ"
    if n == "赤緑ルフィ" and date < "2024-01-01":
        n = "赤緑ルフィ2022"
    if n == "紫カイドウ" and date < "2024-01-01":
        n = "紫単カイドウ"
    if n in ("黒ルッチ", "黒ロブ・ルッチ") and date < "2024-02-24":
        return "OP03-076"
    if n == "赤ルフィ" and date >= "2024-01-01":
        return None
    return JP_NAMES.get(n)


# Japanese official events before tier-one's coverage. place None means "in the top cut".
# Only decks the sources name are listed, so most cuts are partial.
JP_MANUAL = [
    dict(name="Championship 2022 September Qualifier (Shinjuku)", date="2022-09-04", cut=8, players=1000,
         source="https://second-storage.com/media/op/37447/ (archived)",
         places=[(1, "ST04-001"), (2, "ST01-001"), (3, "ST02-001"), (5, "OP01-002")]),
    dict(name="Championship 2022 Final (Makuhari)", date="2023-02-19", cut=8, players=52, tier="finals", ss=64046),
    dict(name="Championship 2022 November Qualifier (Osaka)", date="2022-11-23", cut=32,
         source="https://game-baka.com/onepiece-cardgame/cs202211osaka-matome/ (archived)", gb="cs202211osaka-matome"),
    dict(name="Championship 2022 December Qualifier (Fukuoka)", date="2022-12-11", cut=32,
         source="https://game-baka.com/onepiece-cardgame/cs202212fukuoka-matome/ (archived)", gb="cs202212fukuoka-matome"),
    dict(name="Championship 2022 December Qualifier (Aichi)", date="2022-12-24", cut=32,
         source="https://game-baka.com/onepiece-cardgame/cs202212aichi-matome/ (archived)", gb="cs202212aichi-matome"),
    dict(name="Championship 2022 January Qualifier (Miyagi)", date="2023-01-08", cut=32,
         source="https://game-baka.com/onepiece-cardgame/cs202301miyagi-matome/ (archived)", gb="cs202301miyagi-matome"),
    dict(name="Championship 2022 January Qualifier (Tokyo)", date="2023-01-14", cut=32,
         source="https://game-baka.com/onepiece-cardgame/cs202301tokyo-matome/ (archived)", gb="cs202301tokyo-matome"),
    dict(name="Championship 2023 Round 1 Area (Hiroshima)", date="2023-06-10", cut=16, ss=83078),
    dict(name="Championship 2023 Round 1 Area (Miyagi)", date="2023-06-18", cut=16, ss=85292),
    dict(name="Championship 2023 Round 1 Area (Fukuoka)", date="2023-07-02", cut=16, ss=88621),
    dict(name="Championship 2023 Round 1 Area (Aichi)", date="2023-07-08", cut=16, ss=90000),
    dict(name="Championship 2023 Round 1 Area (Kanagawa)", date="2023-07-15", cut=16, ss=91800),
    dict(name="Championship 2023 Round 1 Area (Osaka)", date="2023-07-30", cut=16, ss=95708),
    dict(name="Championship 2023 Round 1 Final", date="2023-08-20", cut=32, tier="finals", ss=103917),
    dict(name="Championship 2023 Round 2 Area (Osaka)", date="2023-11-11", cut=16, ss=129285),
    dict(name="Championship 2023 Round 2 Area (Aichi)", date="2023-11-18", cut=16, ss=130714),
    dict(name="Championship 2023 Round 2 Area (Hiroshima)", date="2023-11-23", cut=16, ss=131837),
    dict(name="Championship 2023 Round 2 Area (Miyagi)", date="2023-12-02", cut=16, ss=133696),
    dict(name="Championship 2023 Round 2 Area (Tokyo)", date="2023-12-09", cut=16, ss=135001),
    dict(name="Championship 2023 Round 2 Final", date="2024-01-21", cut=32, tier="finals", ss=144889),
    # The Japan final cut to 8. Its best 16 and best 32 lines are Swiss standings.
    dict(name="Championship 2023 Japan Final", date="2024-02-10", cut=8, tier="finals", ss=150308, maxplace=8),
]

GB_PLACE = {"優勝": 1, "準優勝": 2, "ベスト4": 3, "TOP4": 3, "ベスト8": 5, "TOP8": 5, "ベスト16": 9, "TOP16": 9,
            "ベスト32": 17, "TOP32": 17}

JP_RELEASES = [
    ("2022-07-22", "OP01"), ("2022-11-04", "OP02"), ("2023-02-11", "OP03"), ("2023-05-27", "OP04"),
    ("2023-08-26", "OP05"), ("2023-11-25", "OP06"), ("2024-01-27", "EB01"), ("2024-02-24", "OP07"),
    ("2024-05-25", "OP08"), ("2024-08-31", "OP09"), ("2024-11-30", "OP10"), ("2025-02-22", "OP11"),
    ("2025-05-31", "OP12"), ("2025-08-23", "OP13"), ("2025-10-25", "EB03"), ("2025-11-22", "OP14"),
    ("2026-01-24", "EB04"), ("2026-02-28", "OP15"), ("2026-05-30", "OP16"), ("2026-08-29", "OP17"),
    ("2026-10-24", "EB05"), ("2026-11-21", "OP18"),
]


def jp_format(date):
    f = None
    for d, s in JP_RELEASES:
        if date >= d:
            f = s
    return f
