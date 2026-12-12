import csv, collections, sys
EV = {r["event"]: r for r in csv.DictReader(open("export/events.csv"))}
EN = list(csv.DictReader(open("export/entries.csv")))
def board(scene=None, tiers=("regional","cs","finals","worlds"), fmt=None):
    evs = {k:v for k,v in EV.items() if v["tier"] in tiers and (scene is None or v["scene"] in scene) and (fmt is None or v["format"]==fmt)}
    share_evs = [k for k,v in evs.items() if int(v["decks_known"])>=4]
    st = collections.defaultdict(lambda: collections.Counter())
    name = {}
    for r in EN:
        if r["event"] not in evs: continue
        l = r["leader"]; name[l] = f'{r["leader_name"]} ({r["colors"]})'
        s = st[l]; s["cuts"] += 1
        p = int(r["place"]) if r["place"] else None
        if p == 1: s["wins"] += 1
        if p and p <= 2: s["top2"] += 1
        if p and p <= 4: s["top4"] += 1
        if p and p <= 8: s["top8"] += 1
        if int(r["decks_known"])>=4: s["share"] += 1/int(r["decks_known"])
    for l in st: st[l]["share"] = st[l]["share"]/max(1,len(share_evs))
    return evs, st, name
for lab, sc in (("ALL",None),("JP",{"JP"}),("WEST",{"WEST"}),("ASIA",{"ASIA"})):
    evs, st, name = board(sc)
    print(f"== {lab}: {len(evs)} events, {len(st)} leaders")
    for l,s in sorted(st.items(), key=lambda x:(-x[1]["wins"],-x[1]["share"]))[:15]:
        print(f'  {l:10} {name[l][:32]:32} wins {s["wins"]:3} top8 {s["top8"]:4} cuts {s["cuts"]:4} share {s["share"]*100:5.1f}%')
if len(sys.argv)>1:
    fm = sorted({v["format"] for v in EV.values()}, key=lambda f:int(f[2:]))
    for f in fm:
        row=[f]
        for sc in ({"JP"},{"WEST"}):
            evs, st, name = board(sc, fmt=f)
            top = sorted(st.items(), key=lambda x:-x[1]["share"])[:3]
            row.append(f'{len(evs):3}ev ' + ", ".join(f'{name[l][:22]} {s["share"]*100:.0f}%/{s["wins"]}w' for l,s in top))
        print(" | ".join(row))
