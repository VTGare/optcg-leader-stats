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
    ("ST10", "ST10", "2023-07-29", "2023-11-10"), ("ST11", "ST11", "2023-10-07", "2024-02-02"),
    ("ST13", "ST13", "2023-12-23", "2024-04-19"), ("EB01", "EB01", "2024-01-27", "2024-05-03"),
    ("ST14", "ST14", "2024-04-27", "2024-08-16"), ("EB02", "EB02", "2025-01-25", "2025-05-09"),
    ("EB03", "EB03", "2025-10-25", "2026-02-20"), ("EB04a", "EB04 part 1", "2026-01-31", "2026-01-16"),
    ("EB04b", "EB04 part 2", "2026-01-31", "2026-04-03"), ("ST30", "ST30", "2026-04-11", "2026-06-12"),
    ("EB05", "EB05", "2026-10-31", "2026-10-30"),
]

# Effective dates. None means the change never applied on that side.
BANS = [
    ("B2304", "Apr 23 bans", "2023-04-01", "2023-12-08", None),
    ("EN2307", "EN Jul 23 list", None, "2023-07-28", "2023-12-08"),
    ("EN2311", "EN Nov 23 list", None, "2023-11-10", "2023-12-08"),
    ("B2404", "Apr 24 bans", "2024-04-01", "2024-06-21", None),
    ("B2409", "Sep 24 bans", "2024-09-01", "2024-09-06", None),
    ("B2504", "Apr 25 bans", "2025-04-01", "2025-04-01", None),
    ("B2508", "Aug 25 bans", "2025-08-30", "2025-08-30", None),
    ("B2604", "Apr 26 bans", "2026-04-01", "2026-04-01", None),
    ("B2605", "Quasar pair", "2026-05-01", "2026-04-10", None),
    ("B2610", "Mihawk ban", "2026-10-12", "2026-10-12", None),
    ("B2611", "Bonney pairs", "2026-11-28", "2026-11-27", None),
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
    # A phase is named against Japan's card pool on the day the format's booster counted there.
    return state(next(c["JP"] for c in CHANGES if c["id"] == fmt), "JP")


def starts(fmt, region):
    return next(c[side(region)] for c in CHANGES if c["id"] == fmt)


def phase(date, region, label=None):
    # Western events in the first week of a set often still play the old one. Their source label says which.
    fmt = booster(state(date, side(region)))
    if fmt and label and label.startswith("OP") and label < fmt:
        start = datetime.date.fromisoformat(starts(fmt, region))
        if (datetime.date.fromisoformat(date) - start).days < 7:
            date = (start - datetime.timedelta(days=1)).isoformat()
    st = state(date, side(region))
    fmt = booster(st)
    if not fmt:
        return None, None
    b = base(fmt)
    extra = [x for x in st - b if not x.startswith("OP")]
    missing = [x for x in b - st if not x.startswith("OP")]
    toks = sorted([(ORDER[x], LABEL[x]) for x in extra] + [(ORDER[x], "no " + LABEL[x]) for x in missing])
    return fmt, " · ".join([fmt] + [t for _, t in toks])


if __name__ == "__main__":
    import sys
    for s in ("JP", "WEST"):
        print(s)
        last = None
        d = datetime.date(2022, 7, 1)
        while d <= datetime.date.fromisoformat(sys.argv[1] if len(sys.argv) > 1 else "2026-12-31"):
            p = phase(d.isoformat(), "JP" if s == "JP" else "NA")[1]
            if p != last:
                print(" ", d, p)
                last = p
            d += datetime.timedelta(days=1)
