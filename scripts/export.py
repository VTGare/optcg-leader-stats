import json, csv, sys, re, collections
E = json.load(open(sys.argv[1]))
L = json.load(open(sys.argv[2]))
out = sys.argv[3]
SHORT = {"Red": "R", "Green": "G", "Blue": "U", "Purple": "P", "Black": "B", "Yellow": "Y", "All": "All"}
NAME = {"WT100-001": "Monkey D. Luffy"}

def scene(r):
    return "JP" if r == "JP" else ("ASIA" if r == "ASIA" else ("WORLD" if r == "WORLD" else "WEST"))

sys.path.insert(0, __import__("os").path.dirname(__file__))
from jpdata import JP_RELEASES

# Source labels for Japanese events follow the English set names, so Japan's own release dates decide.
# CS events held on a release day show none of the new leaders, so a set counts from the day after.
def jp_booster(date):
    f = None
    for d, s in JP_RELEASES:
        if s.startswith("OP") and date > d:
            f = s
    return f

for e in E:
    if e["region"] == "JP":
        e["format"] = jp_booster(e["date"])

# EB and PRB sets are played next to a main booster, so they take the booster label of their scene at that date
last = {}
for e in sorted(E, key=lambda e: e["date"]):
    f = e["format"] or ""
    sc = scene(e["region"])
    if f.startswith("OP"):
        last[sc] = f
    elif f:
        e["format"] = last.get(sc, last.get("WEST", f))
    elif sc in last:
        e["format"] = last[sc]
    if e["region"] in ("ASIA", "WORLD") and f.startswith("OP"):
        pass

def urlpick(srcs):
    for pref in ("limitless", "gumgum", "tier-one", "egman", "jp-archive"):
        for s in srcs:
            if s[0] == pref and s[1].startswith("https://"):
                return s[1]
    return ""

ev_rows, en_rows = [], []
for i, e in enumerate(sorted(E, key=lambda e: e["date"])):
    known = [x for x in e["entries"] if x["leader"]]
    if not known:
        continue
    win = next((x["leader"] for x in known if x["place"] == 1), "")
    eid = f"e{i:04d}"
    ev_rows.append(dict(event=eid, date=e["date"], region=e["region"], scene=scene(e["region"]), tier=e["tier"],
                        format=e["format"] or "", name=e["name"].replace("​", "").strip(),
                        players=e["players"] or "", cut=e["cut"], decks_known=len(known), winner=win,
                        winner_name=(L.get(win, {}).get("name") or NAME.get(win, "")) if win else "",
                        online="yes" if e["online"] else "no",
                        sources="; ".join(sorted({s[0] for s in e["sources"]})), link=urlpick(e["sources"]),
                        partial="yes" if e.get("partial") else "no", conflict="yes" if e.get("conflict") else "no"))
    for x in known:
        lid = x["leader"]
        info = L.get(lid, {"name": NAME.get(lid, lid), "color": ""})
        cols = info["color"].split("/") if info["color"] else []
        en_rows.append(dict(event=eid, date=e["date"], scene=scene(e["region"]), region=e["region"], tier=e["tier"],
                            format=e["format"] or "", leader=lid, leader_name=info["name"],
                            colors="/".join(SHORT.get(c, c) for c in cols), place=x["place"] or "",
                            decks_known=len(known)))
for name, rows in (("events.csv", ev_rows), ("entries.csv", en_rows)):
    with open(f"{out}/{name}", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader(); w.writerows(rows)
print(len(ev_rows), len(en_rows))
print(collections.Counter(r["format"] for r in ev_rows))
print(collections.Counter((r["scene"], r["tier"]) for r in ev_rows))
print("blank names", {r["leader"] for r in en_rows if r["leader_name"] == r["leader"]})
