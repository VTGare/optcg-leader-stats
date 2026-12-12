import html, re

PLACE = {"優勝": 1, "準優勝": 2, "ベスト4": 3, "ベスト8": 5, "ベスト16": 9, "ベスト32": 17}


def text(path):
    s = open(path, encoding="utf-8", errors="replace").read()
    t = re.sub(r"<script[\s\S]*?</script>|<style[\s\S]*?</style>", "", s)
    t = html.unescape(re.sub(r"<[^>]+>", " | ", t))
    return re.sub(r"(\s*\|\s*)+", " | ", re.sub(r"\s+", " ", t))


def parse(path):
    """Placings from a second-storage results post: [(place, deck name)], players, title."""
    t = text(path)
    title = re.search(r"【([^】]*(?:チャンピオンシップ|日本一)[^】]*)】結果", t)
    i = t.find("順位 | デッキ")
    j = t.find("開催日", i)
    out, place = [], None
    for tok in t[i:j].split(" | "):
        tok = tok.strip()
        # The round 1 final post follows its top 32 with usage across the whole field.
        if "使用率" in tok:
            break
        if tok in PLACE:
            place = PLACE[tok]
        for name in re.findall(r"【([^】]+)】", tok):
            if place:
                out.append((place, name))
    m = re.search(r"(?:約|総勢|プレイヤー)([\d,]+)名|([\d,]+)名が参加|決勝大会 ([\d,]+)名（使用率）", t[i:j + 600])
    players = int(next(g for g in m.groups() if g).replace(",", "")) if m else None
    d = re.search(r"開催日 \| (\d{4})年(\d{1,2})月(\d{1,2})日", t)
    date = f"{d.group(1)}-{int(d.group(2)):02d}-{int(d.group(3)):02d}" if d else None
    return dict(title=title.group(1) if title else "", date=date, players=players, places=out)


if __name__ == "__main__":
    import sys
    sys.path.insert(0, __import__("os").path.dirname(__file__))
    from jpdata import jp_leader
    import collections
    miss = collections.Counter()
    for id in sys.argv[1:]:
        r = parse(f"src/wb/ss{id}.html")
        ids = [(p, n, jp_leader(n, r["date"] or "2023-01-01")) for p, n in r["places"]]
        for p, n, l in ids:
            if not l:
                miss[n] += 1
        print(id, r["date"], r["players"], len(ids), r["title"][:50])
        print("   ", [(p, n) for p, n, _ in ids])
    print("unmapped:", dict(miss))
