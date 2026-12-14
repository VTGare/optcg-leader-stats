import csv, glob, html, json, os, re, sys

src = sys.argv[1]
pages = sorted(glob.glob(f"{src}/ppg/pages/*.html"))
if not pages:
    json.dump([], open(f"{src}/ppg_events.json", "w"))
    sys.exit(0)

cache_path = f"{src}/ppg/deck_cache.json"
deck_map = json.load(open(cache_path)).get("decks", {}) if os.path.exists(cache_path) else {}


def slug_date(slug):
    d = re.sub(r"\D", "", slug)
    if len(d) == 8:
        mm, dd, yyyy = int(d[:2]), int(d[2:4]), int(d[4:])
    elif len(d) == 6:
        mm, dd, yyyy = int(d[:2]), int(d[2:4]), 2000 + int(d[4:])
    elif len(d) == 7:
        mm, dd, yyyy = int(d[:1]), int(d[1:3]), int(d[3:])
    elif len(d) == 5:
        mm, dd, yyyy = int(d[:1]), int(d[1:3]), 2000 + int(d[3:])
    else:
        return None
    if 1 <= mm <= 12 and 1 <= dd <= 31:
        return f"{yyyy:04d}-{mm:02d}-{dd:02d}"
    return None


out = []
for pf in pages:
    slug = os.path.splitext(os.path.basename(pf))[0]
    sf = f"{src}/ppg/sheets/{slug}.csv"
    if not os.path.exists(sf):
        continue
    body = open(pf).read()
    tm = re.search(r"<title[^>]*>(.*?)</title>", body, re.S | re.I)
    title = html.unescape(re.sub(r"\s+", " ", tm.group(1)).strip()) if tm else slug
    title = re.sub(r"\s*\|\s*PPG Event Management\s*$", "", title, flags=re.I)
    title = re.sub(r"\s*\(Top Cut Results\)\s*$", "", title, flags=re.I)
    if not re.search(r"regional|treasure cup|finals|championship", title, re.I):
        continue
    date = slug_date(slug)
    if not date:
        continue

    rows = list(csv.reader(open(sf, encoding="utf-8-sig")))
    hdr = next((i for i, r in enumerate(rows) if any(c.strip().lower() == "ranking" for c in r)), None)
    if hdr is None:
        continue
    cols = [c.strip().lower() for c in rows[hdr]]
    rank_col = cols.index("ranking")
    name_col = next((i for i, c in enumerate(cols) if "user" in c or "player" in c or c == "name"), None)
    lead_col = next((i for i, c in enumerate(cols) if "leader" in c), None)
    url_col = next((i for i, c in enumerate(cols) if "deck" in c or "url" in c), None)

    places = []
    for r in rows[hdr + 1:]:
        if rank_col >= len(r):
            continue
        rm = re.match(r"^\s*(\d+)", r[rank_col])
        if not rm:
            continue
        place = int(rm.group(1))
        lid = None
        if lead_col is not None and lead_col < len(r):
            lm = re.search(r"([A-Z]+\d*-\d+)", r[lead_col])
            if lm:
                lid = lm.group(1)
        if not lid and url_col is not None and url_col < len(r):
            dm = re.search(r"deck_code_recipe/([A-Za-z0-9_-]+)", r[url_col])
            if dm:
                lid = deck_map.get(dm.group(1))
        player = r[name_col].strip() if name_col is not None and name_col < len(r) else None
        places.append(dict(place=place, leader=lid, player=player))

    if places:
        places.sort(key=lambda x: x["place"])
        out.append(dict(
            source="ppg",
            url=f"https://www.ppgeventmanagement.com/tournament-results/one-piece/{slug}",
            name=f"PPG {title}" if "ppg" not in title.lower() else title,
            date=date,
            places=places,
        ))

out.sort(key=lambda x: x["date"])
json.dump(out, open(f"{src}/ppg_events.json", "w"), ensure_ascii=False)
print("ppg parsed:", len(out), "events:", [(o["date"], o["name"], len(o["places"]), sum(1 for p in o["places"] if p["leader"])) for o in out])
