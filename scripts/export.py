import json, csv, sys, re, collections
E = json.load(open(sys.argv[1]))
L = json.load(open(sys.argv[2]))
out = sys.argv[3]
SHORT = {"Red": "R", "Green": "G", "Blue": "U", "Purple": "P", "Black": "B", "Yellow": "Y", "All": "All"}
NAME = {"WT100-001": "Monkey D. Luffy"}

def scene(r):
    return "JP" if r == "JP" else ("ASIA" if r == "ASIA" else ("WORLD" if r == "WORLD" else "WEST"))

def urlpick(srcs):
    for pref in ("limitless", "gumgum", "tier-one", "bandai", "ppg", "egman", "jp-archive"):
        for s in srcs:
            if s[0] == pref and s[1].startswith("https://"):
                return s[1]
    return ""

ev_rows, en_rows, fld_rows = [], [], []
for i, e in enumerate(sorted(E, key=lambda e: e["date"])):
    known = [x for x in e["entries"] if x["leader"]]
    if not known:
        continue
    win = next((x["leader"] for x in known if x["place"] == 1), "")
    eid = f"e{i:04d}"
    ev_rows.append(dict(event=eid, date=e["date"], region=e["region"], scene=scene(e["region"]), tier=e["tier"],
                        format=e["format"] or "", phase=e["phase"] or "", phase_name=e["phase_name"] or "",
                        phase_dates=e["phase_dates"] or "", name=e["name"].replace("​", "").strip(),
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
                            format=e["format"] or "", phase=e["phase"] or "", leader=lid, leader_name=info["name"],
                            colors="/".join(SHORT.get(c, c) for c in cols), place=x["place"] or "",
                            decks_known=len(known)))
    fld = e.get("field")
    if fld and len(known) >= 8:
        room = e["players"] if fld["pct"] and e.get("players") else ("" if fld["pct"] else fld["total"])
        for lid, cnt in sorted(fld["counts"].items()):
            info = L.get(lid, {"name": NAME.get(lid, lid), "color": ""})
            cols = info["color"].split("/") if info["color"] else []
            sh = cnt / fld["total"]
            entrants = round(sh * e["players"]) if fld["pct"] and e.get("players") else ("" if fld["pct"] else cnt)
            fld_rows.append(dict(event=eid, leader=lid, leader_name=info["name"],
                                 colors="/".join(SHORT.get(c, c) for c in cols),
                                 entrants=entrants, room=room, share=f"{sh:.6f}"))
for name, rows in (("events.csv", ev_rows), ("entries.csv", en_rows), ("field.csv", fld_rows)):
    with open(f"{out}/{name}", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader(); w.writerows(rows)
print(len(ev_rows), len(en_rows), "field:", len(fld_rows), "in", len({r["event"] for r in fld_rows}), "events")
print(collections.Counter(r["format"] for r in ev_rows))
print(collections.Counter((r["scene"], r["tier"]) for r in ev_rows))
print("blank names", {r["leader"] for r in en_rows if r["leader_name"] == r["leader"]})
