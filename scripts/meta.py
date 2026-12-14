import datetime

# Dates from the official JP, English and Asia English sites. Asia English releases and bans on Japan's dates.
# Each row: id, label, JP date, West date, and the date a change stops applying (West only lists).
BOOSTERS = [
    ("OP01", "2022-07-22", "2022-12-02"), ("OP02", "2022-11-04", "2023-03-10"), ("OP03", "2023-02-11", "2023-06-30"),
    ("OP04", "2023-05-27", "2023-09-22"), ("OP05", "2023-08-26", "2023-12-08"), ("OP06", "2023-11-25", "2024-03-15"),
    ("OP07", "2024-02-24", "2024-06-28"), ("OP08", "2024-05-25", "2024-09-13"), ("OP09", "2024-08-31", "2024-12-13"),
    ("OP10", "2024-11-30", "2025-03-21"), ("OP11", "2025-03-01", "2025-06-06"), ("OP12", "2025-05-31", "2025-08-22"),
    ("OP13", "2025-08-23", "2025-11-07"), ("OP14", "2025-11-22", "2026-01-16"), ("OP15", "2026-02-28", "2026-04-03"),
    ("OP16", "2026-05-30", "2026-06-12"), ("OP17", "2026-08-22", "2026-08-28"), ("OP18", "2026-11-21", "2026-11-20"),
]

# Only the subsets whose leaders or cards moved the meta. The West got EB04 in two halves, inside OP14 and OP15.
SUBSETS = [
    ("ST10", "ST10", "2023-07-29", "2023-11-10"),
    ("ST13", "ST13", "2023-12-23", "2024-04-19"), ("EB01", "EB01", "2024-01-27", "2024-05-03"),
    ("EB02", "EB02", "2025-01-25", "2025-05-09"),
    ("EB03", "EB03", "2025-10-25", "2026-02-20"), ("EB04a", "EB04's first half", "2026-01-31", "2026-01-16"),
    ("EB04b", "EB04's second half", "2026-01-31", "2026-04-03"),
    ("EB05", "EB05", "2026-10-31", "2026-10-30"),
]

# Short, player-facing labels for phases with recorded events. Unlisted keys fall back to the generated name.
PHASE_NAMES = {
    "OP03+EN2307": "EN red restrictions",
    "OP04+EN2307-B2304": "EN red restrictions",
    "OP04+EN2307+ST10+EN2311-B2304": "EN Newgate/Nami ban + ST10",
    "OP06+ST13+EB01+B2404": "Sakazuki ban",
    "OP07+B2404": "Pre-Law ban",
    "OP07+B2404+B2409": "Post-Law ban",
    "OP08": "Pre-Law ban",
    "OP08+B2409": "Post-Law ban",
    "OP10+B2504": "Apr 2025 ban",
    "OP10+EB02+B2504": "Apr 2025 ban + EB02",
    "OP11+B2504": "Post-Apr 2025 ban",
    "OP12": "Pre-Aug 2025 ban",
    "OP12+B2508": "Post-Aug 2025 ban",
    "OP13+B2508": "Post-Aug 2025 ban",
    "OP13+B2508+EB03": "After EB03",
    "OP14+EB04a-EB03": "EB04 pt. 1, pre-EB03",
    "OP14+EB04a": "EB04 pt. 1 + EB03",
    "OP14+EB04a+EB04b": "Full EB04",
    "OP15+B2604+B2605": "Post-Apr/May bans",
    "OP17+B2610+EB05": "Mihawk ban + EB05",
    "OP18+B2611": "Bonney pair ban",
}

# Effective dates. None means the change never applied on that side. The English-only lists of 2023 ended on 8 Dec.
BANS = [
    ("B2304", "the Moby Dick and Cabaji ban", "2023-04-01", "2023-12-08", None),
    ("EN2307", "the English red restrictions", None, "2023-07-28", "2023-12-08"),
    ("EN2311", "the English Nami, Newgate and Dadan ban", None, "2023-11-10", "2023-12-08"),
    ("B2404", "the Sakazuki, Reject and Great Eruption ban", "2024-04-01", "2024-06-21", None),
    ("B2409", "the Law and Enies Lobby ban", "2024-09-01", "2024-09-06", None),
    ("B2504", "the Moria, Jinbe, Ice Age and Kingdom Come ban", "2025-04-01", "2025-04-01", None),
    ("B2508", "the Nami ban and Luffy pair bans", "2025-08-30", "2025-08-30", None),
    ("B2604", "the Pudding ban and six unbans", "2026-04-01", "2026-04-01", None),
    ("B2605", "the Borsalino + Quasar pair ban", "2026-05-01", "2026-04-10", None),
    ("B2610", "the Mihawk ban", "2026-10-12", "2026-10-12", None),
    ("B2611", "the Bonney pair ban", "2026-11-28", "2026-11-27", None),
]


def _next_day(d):
    return (datetime.date.fromisoformat(d) + datetime.timedelta(days=1)).isoformat()


# A CS held on release day shows none of the new cards, so a set counts from the day after. Bans count on the day.
CHANGES = []
for i, d, w in BOOSTERS:
    CHANGES.append(dict(id=i, label=i, kind="booster", JP=_next_day(d), WEST=_next_day(w), end=None))
for i, lab, d, w in SUBSETS:
    CHANGES.append(dict(id=i, label=lab, kind="subset", JP=_next_day(d), WEST=_next_day(w), end=None))
for i, lab, d, w, end in BANS:
    CHANGES.append(dict(id=i, label=lab, kind="ban", JP=d, WEST=w, end=end))
ORDER = {c["id"]: n for n, c in enumerate(sorted(CHANGES, key=lambda c: (c["JP"] or c["WEST"], c["id"])))}
LABEL = {c["id"]: c["label"] for c in CHANGES}


def side(region):
    return "JP" if region in ("JP", "ASIA") else "WEST"


def state(date, s):
    return {c["id"] for c in CHANGES if c[s] and c[s] <= date and not (c["end"] and date >= c["end"])}


def booster(st):
    bs = [b for b in st if b.startswith("OP")]
    return max(bs) if bs else None


def base(fmt):
    # Phases match across sides by their card pool, keyed against Japan's pool when the format's booster counted there.
    return state(next(c["JP"] for c in CHANGES if c["id"] == fmt), "JP")


def starts(fmt, region):
    return next(c[side(region)] for c in CHANGES if c["id"] == fmt)


def key(st):
    fmt = booster(st)
    b = base(fmt)
    extra = sorted((x for x in st - b if not x.startswith("OP")), key=ORDER.get)
    missing = sorted((x for x in b - st if not x.startswith("OP")), key=ORDER.get)
    return fmt + "".join("+" + x for x in extra) + "".join("-" + x for x in missing)


def names(ids):
    labs = [LABEL[x] for x in sorted(ids, key=ORDER.get)]
    if {"EB04a", "EB04b"} <= set(ids):
        labs = [x for x in labs if not x.startswith("EB04")] + ["EB04"]
    return labs[0] if len(labs) == 1 else ", ".join(labs[:-1]) + " and " + labs[-1]


def _day(d):
    d = datetime.date.fromisoformat(d)
    return f"{d.day} {d:%b}"


def _segments(s):
    out = []
    d, stop = datetime.date(2022, 7, 1), datetime.date(2027, 12, 31)
    while d <= stop:
        ds = d.isoformat()
        st = state(ds, s)
        k = key(st) if booster(st) else None
        if k and (not out or out[-1]["key"] != k):
            fmt = booster(st)
            if ds == starts(fmt, "JP" if s == "JP" else "NA"):
                b = base(fmt)
                extra = [x for x in st - b if not x.startswith("OP")]
                miss = [x for x in b - st if not x.startswith("OP")]
                name = "At release" + (", with " + names(extra) if extra else "") \
                    + (", before " + names(miss) if miss else "")
            else:
                new = [c["id"] for c in CHANGES if c[s] == ds and c["kind"] != "booster"]
                gone = [c["id"] for c in CHANGES if c["end"] == ds and c[s]]
                name = "After " + names(new) if new else out[-1]["name"]
                if gone and all(x.startswith("EN") for x in gone):
                    name += ", English-only lists lifted"
                elif gone:
                    name += " and the end of " + names(gone)
            out.append(dict(fmt=fmt, key=k, name=name, start=ds, end=None, pool=st))
        if out and out[-1]["key"] == k:
            out[-1]["end"] = ds
        d += datetime.timedelta(days=1)
    for g in out:
        a, b = g["start"], g["end"]
        if b == stop.isoformat():
            g["dates"] = "from " + _day(a)
        elif a == b:
            g["dates"] = _day(a)
        elif a[:7] == b[:7]:
            g["dates"] = f"{int(a[8:])}–{_day(b)}"
        else:
            g["dates"] = f"{_day(a)} – {_day(b)}"
    return out


SEGMENTS = {s: _segments(s) for s in ("JP", "WEST")}


SUBSET_IDS = {x[0] for x in SUBSETS}


def _subsets(segs, fmt):
    return {x for g in segs if g["fmt"] == fmt for x in g["pool"] & SUBSET_IDS}


# Two phases can share a name and still differ when one side never got a subset in that format.
for s, o in (("JP", "WEST"), ("WEST", "JP")):
    for g in SEGMENTS[s]:
        if g["key"] in PHASE_NAMES:
            g["name"] = PHASE_NAMES[g["key"]]
            continue
        never = _subsets(SEGMENTS[o], g["fmt"]) - _subsets(SEGMENTS[s], g["fmt"])
        if "EB04a" in _subsets(SEGMENTS[s], g["fmt"]):
            never.discard("EB04b")
        if never:
            g["name"] += ", without " + names(never)


def phase(date, region, label=None):
    # Western events in the first week of a set often still play the old one. Their source label says which.
    fmt = booster(state(date, side(region)))
    if fmt and label and label.startswith("OP") and label < fmt:
        start = datetime.date.fromisoformat(starts(fmt, region))
        if (datetime.date.fromisoformat(date) - start).days < 7:
            date = (start - datetime.timedelta(days=1)).isoformat()
    g = next((g for g in SEGMENTS[side(region)] if g["start"] <= date <= g["end"]), None)
    return g and dict(format=g["fmt"], phase=g["key"], phase_name=g["name"], phase_dates=g["dates"])


if __name__ == "__main__":
    for s in ("JP", "WEST"):
        print(s)
        for g in SEGMENTS[s]:
            print(f"  {g['fmt']}  {g['name']:62s} {g['dates']:18s} {g['key']}")
