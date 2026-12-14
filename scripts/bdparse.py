import collections, datetime, json, os, re, sys

src = sys.argv[1]
list_path = f"{src}/bd_list.json"
if not os.path.exists(list_path):
    json.dump([], open(f"{src}/bd_events.json", "w"))
    sys.exit(0)

# Bandai stores tournament dates as midnight JST.
JST = datetime.timezone(datetime.timedelta(hours=9))
lst = {e["tournamentId"]: e for e in json.load(open(list_path))}
dec = json.JSONDecoder()
out = []

for tid, meta in lst.items():
    f = f"{src}/bdev/{tid}.html"
    if not os.path.exists(f):
        continue
    s = open(f).read()
    chunks = re.findall(r'self\.__next_f\.push\(\[1,"(.*?)"\]\)</script>', s, flags=re.S)
    p = "".join(json.loads('"' + c + '"') for c in chunks)
    m = re.search(r'"tournamentList":\{', p)
    if not m:
        continue
    obj, _ = dec.raw_decode(p, m.start() + len('"tournamentList":'))
    dt = datetime.datetime.fromtimestamp(obj["date"] / 1000, JST).strftime("%Y-%m-%d")
    places = []
    for d in obj.get("decks") or []:
        cm = re.search(r"([A-Z]+\d*-\d+)", d.get("thumbnailUrl") or "")
        places.append(dict(place=d.get("rank"), leader=cm.group(1) if cm else None, player=d.get("author")))
    places.sort(key=lambda x: x["place"] or 999)

    named = {}
    other = 0.0
    for w in obj.get("wellUsedLeaderCard") or []:
        rate = w.get("usageRate") or 0.0
        if rate <= 0:
            continue
        cn = (w.get("cardNumber") or "").strip()
        if cn:
            named[cn] = named.get(cn, 0.0) + rate
        else:
            other += rate
    tot = sum(named.values()) + other
    # Bandai stores 100 * count / N as float64; find the exact room size N when it matches cleanly.
    players = None
    fld = None
    if len(named) >= 5 and tot > 90:
        rates = [v / 100.0 for v in named.values()]
        room = next((n for n in range(16, 4000) if all(abs(n * r - round(n * r)) < 1e-6 for r in rates)), None)
        if room:
            players = room
            if room >= 120:
                counts = {k: round(room * v / 100.0) for k, v in named.items()}
                fld = dict(pct=False, total=room, other=room - sum(counts.values()), counts=counts)
        else:
            fld = dict(pct=True, total=tot, other=other, counts=named)

    game = meta.get("game", "open")
    out.append(dict(
        source="bandai",
        game=game,
        url=f"https://d.bandai-tcg-plus.com/{game}/tournament/single/{tid}",
        name=(obj.get("tournamentTitle") or meta.get("tournamentTitle") or "").strip(),
        date=dt,
        players=players,
        regulation=obj.get("regulationType"),
        places=places,
        field=fld,
    ))

out.sort(key=lambda x: (x["date"], x["name"]))
json.dump(out, open(f"{src}/bd_events.json", "w"), ensure_ascii=False)
print("bandai parsed:", len(out), "events,", sum(1 for o in out if o["field"]), "with field,",
      collections.Counter(len(o["places"]) for o in out).most_common())
