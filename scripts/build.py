import json, re, sys, os, html, glob, collections, datetime, unicodedata
sys.path.insert(0, os.path.dirname(__file__))
from jpdata import jp_leader, JP_MANUAL, GB_PLACE
import meta
import ssparse

SRC = sys.argv[1]
OUT = sys.argv[2]

LEADERS = json.load(open(f"{SRC}/leaders.json"))

ID_FIX = {"T10-002": "ST10-002", "P03-040": "OP03-040", "P01-001": "OP01-001", "T13-003": "ST13-003",
          "ST10-02": "ST10-002", "P-117 Nami": "P-117", "Vinsmoke Reiju": "OP06-042", "Roronoa Zoro": "OP01-001",
          "Edward Newgate": "OP02-001", 'Eustass "Captain" Kid': "ST02-001"}


def norm_id(x):
    if not x:
        return None
    x = str(x).strip()
    x = ID_FIX.get(x, x)
    m = re.match(r"^([A-Z]+)(\d*)-(\d+)(?:\s|$)", x)
    if not m:
        return None
    a, b, c = m.groups()
    return f"{a}{b.zfill(2) if b else ''}-{c.zfill(3)}"


def parse_field(lb, player_count, cut_n):
    if not lb:
        return None
    named = {}
    other = 0
    for item in lb:
        if not isinstance(item, dict):
            continue
        cnt = item.get("count") or 0
        if cnt <= 0:
            continue
        lid = norm_id(item.get("deck_type"))
        if lid:
            named[lid] = named.get(lid, 0) + cnt
        else:
            other += cnt
    tot = sum(named.values()) + other
    if len(named) < 5 or tot == 0:
        return None
    pc = player_count or 0
    # Some Egman breakdowns record rounded percentages summing to 100 instead of player counts.
    if tot in (99, 100, 101) and (pc == 0 or pc >= 200):
        return dict(pct=True, total=tot, other=other, counts=named)
    if tot < 120 or tot == cut_n or (pc and tot < 0.7 * pc):
        return None
    room = max(tot, pc) if other == 0 and pc > tot else tot
    return dict(pct=False, total=room, other=other, counts=named)


REGION_KW = [
    ("JP", ["hokkaido", "miyagi", "osaka", "fukuoka", "hiroshima", "kyoto", "aichi", "marine day", "kumamoto",
            "tokyo", "japan", "チャンピオンシップ", "mera mera fruit", "coliseum jpn", "colisuem jpn", "jpn"]),
    ("ASIA", ["hong kong", "malaysia", "kuala lumpur", "singapore", "[sg]", "[ph]", "[id]", "[tw]", "[th]", "philippines",
              "phillipines", "manila", "indonesia", "thailand", "asia finals", "taiwan", "korea", "china"]),
    ("LATAM", ["mexico", "cancun", "chile", "latam", "latin america", "monterrey", "são paulo", "sao paulo",
               "sangsang", "sang sang", "the nest", "merida", "puebla", "santiago", "brazil", "coqui", "peru",
               "argentina", "colombia"]),
    ("OCE", ["australia", "melbourne", "brisbane", "sydney", "perth", "adelaide", "oceania", "tak games", "tak’s",
             "tak's", "let’s play", "let's play", "lpg", "auckland", "new zealand", "[oce]"]),
    ("EU", ["birmingham", "karlsruhe", "toulouse", "germany", "uk ", "barcelona", "alicante", "utrecht",
            "liverpool", "bologna", "cardcon", "hannover", "mühlheim", "mülheim", "london", "glasgow", "athens",
            "paris", "dublin", "oviedo", "amsterdam", "portugal", "manchester", "madrid", "seville", "milan", "lyon",
            "bonn", "edinburgh", "düsseldorf", "lille", "warsaw", "venice", "lucca", "bielefeld", "wolverhampton",
            "zagreb", "prague", "porto", "bordeaux", "bristol", "europe", "raid", "noheroes", "organized play event",
            "ope ", "ope’s", "pec occitania", "peco", "ukge", "tcg expo uk", "dreamhack", "gametrade", "victory road",
            "olli", "alli baba", "cs-international", "eutc", "uktc", "magic omen", "lr event", "eu finals",
            "sofia", "gamers’ world", "goupiya", "gameria", "mana vortex", "[eu]", "jomok", "france", "spain",
            "munich", "malmö", "malmo"]),
    ("NA", ["long beach", "niagara", "miami", "dallas", "peoria", "montreal", "arlington", "columbus", "gen con",
            "tulsa", "orlando", "pasadena", "pasedena", "fort worth", "los angeles", "mesquite", "texas", "madison",
            "toronto", "virginia", "las vegas", "kissimmee", "new orleans", "san diego", "maryland", "pomona",
            "oklahoma", "calgary", "gatineau", "shreveport", "play!tcg", "playtcg", "core tcg", "coretcg", "top cut",
            "carta magica", "pro-play", "ppg", "401 games", "booster box", "unsung", "north america", "lvl up",
            "houston", "zulu", "january 2025 card fest", "versus games", "nationals", "coliseum na", "usa",
            "knoxville", "monroeville", "[na]"]),
]
CC_REGION = {"US": "NA", "CA": "NA", "MX": "LATAM", "CL": "LATAM", "BR": "LATAM", "PE": "LATAM", "AR": "LATAM",
             "CO": "LATAM", "PR": "LATAM", "AU": "OCE", "NZ": "OCE", "JP": "JP", "HK": "ASIA", "SG": "ASIA",
             "MY": "ASIA", "PH": "ASIA", "TH": "ASIA", "TW": "ASIA", "ID": "ASIA", "CN": "ASIA", "KR": "ASIA"}
COUNTRY_CC = {"Japan": "JP", "USA": "US", "Mexico": "MX", "Australia": "AU", "United Kingdom": "GB", "France": "FR",
              "Canada": "CA", "Netherlands": "NL", "Germany": "DE", "Singapore": "SG", "Chile": "CL", "Spain": "ES",
              "Hong Kong": "HK", "Thailand": "TH", "Brazil": "BR", "Philippines": "PH", "Malaysia": "MY",
              "Portugal": "PT", "Greece": "GR", "Bulgaria": "BG", "Poland": "PL", "Taiwan": "TW", "Czechia": "CZ",
              "Indonesia": "ID", "New Zealand": "NZ", "Italy": "IT"}


def region_of(name, cc=None):
    n = " " + name.lower() + " "
    # gumgum tags Asian 3on3 and finals with Japan, so a country prefix in the name wins
    m = re.match(r"^\s*(ID|SG|TW|TH|PH|HK|MY) ", name)
    if m:
        return "ASIA"
    if re.search(r"world (championship|finals)|^\s*worlds\s*$", n):
        return "WORLD"
    if cc:
        return CC_REGION.get(cc, "EU")
    for reg, kws in REGION_KW:
        if any(k in n for k in kws):
            return reg
    return None


EXCLUDE = re.compile(r"win-a-box|locals|3on3|3 on 3|double box|starters legal|chinoize|case tournament|\b5k\b|"
                     r"extravaganza|half case|finale|pre-card fest|store regionals|chopper events|flagship|"
                     r"extra cs|extra championship|last chance|\blcq\b|preliminar|qualifier$|"
                     r"pre-regionals|bcgfest qualifier|extra grand battle", re.I)


def tier_of(name, hint=None):
    n = name.lower()
    if re.search(r"world (championship|finals)|^worlds$", n):
        return "worlds"
    if hint == "cs":
        if re.search(r"finals|final\b|coliseum|mera mera|fest", n):
            return "finals"
        return "cs"
    if re.search(r"treasure cup|\btc\b", n):
        return "tc"
    if re.search(r"one piece day", n):
        return "tc"
    if re.search(r"championship finals|season finals|card ?fest finals|continental|\bfinals\b|coliseum|"
                 r"mera mera|bandai card games fest|bandai card fest|championship ?2026|nationals|區域決賽", n):
        return "finals"
    if re.search(r"regional|area tournament|エリア大会|\bcs\b", n):
        return "regional"
    return None


def fmt_norm(f):
    if f:
        m = re.search(r"(OP|EB|PRB|ST)\s*-?\s*(\d+)", f.upper())
        if m:
            return f"{m.group(1)}{int(m.group(2)):02d}"
    return None


events = []


def add(**e):
    e.setdefault("players", None)
    e.setdefault("names", set())
    e["entries"] = [dict(place=p, leader=l) for p, l in e.pop("places")]
    events.append(e)


def norm_players(rows, key="player"):
    out = set()
    for r in rows:
        raw = unicodedata.normalize("NFKD", r.get(key) or "").encode("ascii", "ignore").decode()
        p = re.sub(r"[^a-z0-9]+", "", raw.lower())
        if len(p) >= 3:
            out.add(p)
    return out


def players_overlap(na, nb):
    if na & nb:
        return True
    return any(len(x) >= 6 and len(y) >= 6 and (x in y or y in x) for x in na for y in nb)


for t in json.load(open(f"{SRC}/egman/tournaments.json")):
    name = t["tournament_name"].strip()
    if t["event_type"] in ("Unofficial Event", "Small Official Event", "Total Leader Data"):
        continue
    if EXCLUDE.search(name):
        continue
    tier = tier_of(name)
    if not tier:
        continue
    reg = region_of(name)
    pl = [(r.get("placement"), norm_id(r.get("deck_type"))) for r in t["tournament_results"]]
    fld = parse_field(t.get("leader_breakdown"), t.get("player_count"), len(pl))
    add(source="egman", url="https://deckbuilder.egmanevents.com/optcg/tournaments", name=name, date=t["start_date"],
        region=reg, tier=tier, players=t.get("player_count"), format=fmt_norm(t["format"]), online="online" in name.lower(),
        places=pl, field=fld, names=norm_players(t["tournament_results"], "player_name"))

for t in json.load(open(f"{SRC}/lt_events.json")):
    name = t["name"]
    if EXCLUDE.search(name):
        continue
    tier = tier_of(name)
    reg = region_of(name, t["cc"])
    add(source="limitless", url=t["url"], name=name, date=t["date"], region=reg, tier=tier, players=t["players"],
        format=fmt_norm(t["format"]), online="online" in name.lower(),
        places=[(p["place"], norm_id(p["leader"])) for p in t["places"]], names=norm_players(t["places"]))

GG_TYPE = {"Regional": "regional", "Online Regional": "regional", "Treasure Cup": "tc", "Online Treasure Cup": "tc",
           "CS": "cs", "Major": "finals", "Worlds": "worlds"}
for t in json.load(open(f"{SRC}/gg_events.json")):
    name = t["name"]
    et = t["event_type"]
    if et not in GG_TYPE or EXCLUDE.search(name) or name == "Worlds":
        continue
    cc = COUNTRY_CC.get(t["country"]) if t["country"] else None
    reg = region_of(name, cc)
    tier = GG_TYPE[et]
    if tier == "cs":
        tier = tier_of(name, "cs")
        if reg not in ("JP", "ASIA") and tier == "cs":
            tier = "finals"
    elif tier == "finals":
        tier = tier_of(name) or "finals"
    elif tier_of(name) in ("finals", "worlds"):
        tier = tier_of(name)
    add(source="gumgum", url=t["url"], name=name, date=t["date"], region=reg, tier=tier, players=t["players"],
        format=fmt_norm(t["format"]), online="online" in (et + name).lower(),
        places=[(p["place"], norm_id(p["leader"])) for p in t["places"]], names=norm_players(t["places"]))

if os.path.exists(f"{SRC}/bd_events.json"):
    for t in json.load(open(f"{SRC}/bd_events.json")):
        # Regulation type 2 is Bandai's Extra format.
        if t.get("regulation") == 2:
            continue
        name = t["name"]
        if EXCLUDE.search(name):
            continue
        reg = region_of(name)
        tier = tier_of(name, "cs" if reg == "JP" else None)
        if not tier:
            continue
        vm = re.search(r"エリア大会\s*([^\s会場]+)", name)
        venue = vm.group(1) if vm else None
        fld = t.get("field")
        if fld:
            counts = {}
            for lid, rate in fld["counts"].items():
                nid = norm_id(lid)
                if nid:
                    counts[nid] = counts.get(nid, 0.0) + rate
            fld = dict(fld, counts=counts) if len(counts) >= 5 else None
        add(source="bandai", url=t["url"], name=name, date=t["date"], region=reg, tier=tier, players=t.get("players"),
            format=None, online="online" in name.lower(),
            places=[(p["place"], norm_id(p["leader"])) for p in t["places"]], field=fld, venue=venue,
            names=norm_players(t["places"]))

if os.path.exists(f"{SRC}/ppg_events.json"):
    for t in json.load(open(f"{SRC}/ppg_events.json")):
        name = t["name"]
        if EXCLUDE.search(name):
            continue
        tier = tier_of(name)
        if not tier:
            continue
        reg = region_of(name) or "NA"
        add(source="ppg", url=t["url"], name=name, date=t["date"], region=reg, tier=tier, players=None,
            format=None, online="online" in name.lower(),
            places=[(p["place"], norm_id(p["leader"])) for p in t["places"]], names=norm_players(t["places"]))

unmapped = collections.Counter()
for t in json.load(open(f"{SRC}/t1/events.json")):
    br = dict(t["breakdown"])
    pl = []
    rest = []
    for deck, n in br.items():
        lid = jp_leader(deck, t["date"])
        if not lid:
            unmapped[deck] += n
        rest += [lid] * n
    for p in t["places"]:
        lid = norm_id(p["leader"]) or jp_leader(p["deck"], t["date"])
        if not lid:
            unmapped[p["deck"]] += 1
        pl.append((p["place"], lid))
        if lid in rest:
            rest.remove(lid)
    pl += [(None, lid) for lid in rest]
    venue = t["venue"].replace("会場", "").replace("大会", "")
    add(source="tier-one", url="https://" + t["source"] + "/", name=f"{t['title']} {venue}", date=t["date"],
        region="JP", tier="cs", cut=t["cut"], format=None, online=False, places=pl, venue=venue)

for m in JP_MANUAL:
    pl = m.get("places")
    src = m.get("source")
    if m.get("ss"):
        r = ssparse.parse(f"{SRC}/wb/ss{m['ss']}.html")
        assert r["date"] == m["date"], (m["name"], r["date"])
        pl = []
        for place, deck in r["places"]:
            if place > m.get("maxplace", 99):
                continue
            lid = jp_leader(deck, m["date"])
            if not lid:
                unmapped[deck] += 1
            pl.append((place, lid))
        m = dict(m, players=m.get("players") or r["players"])
        src = f"https://second-storage.com/media/op/{m['ss']}/ (archived)"
    if m.get("gb"):
        s = open(f"{SRC}/gb/{m['gb']}.html", errors="replace").read()
        tx = re.sub(r"<script.*?</script>|<style.*?</style>", "", s, flags=re.S)
        tx = html.unescape(re.sub(r"<[^>]+>", "", tx))
        tx = re.sub(r"【\s*\n*\s*優勝\s*\n*\s*】", "【優勝】", tx)
        hdr = re.findall(r"^\s*【(優勝|準優勝|ベスト\d+|TOP\d+)[^】]*】\s*(.+?)\s*デッキ", tx, flags=re.M)
        n = len(hdr)
        if n % 2 == 0 and hdr[:n // 2] == hdr[n // 2:]:
            hdr = hdr[:n // 2]
        pl = []
        for a, b in hdr:
            lid = jp_leader(b, m["date"])
            if not lid:
                unmapped[b] += 1
            pl.append((GB_PLACE[a], lid))
    add(source="jp-archive", url=src, name=m["name"], date=m["date"], region="JP",
        tier=m.get("tier", "cs"), cut=m.get("cut"), players=m.get("players"), format=None,
        online=False, places=pl, partial=not (m.get("cut") and sum(1 for _, l in pl if l) >= m["cut"]))

print("unmapped JP names:", dict(unmapped))

STOP = set("""regional regionals treasure cup online the games game events event s tcg championship finals final
of in a and cs s1 s2 season area tournament day 1 2 saturday sunday friday offline webcam card fest bandai
2023 2024 2025 2026 one piece play # - – venue large official wave w2 eu""".split())


def tokens(e):
    n = e["name"].lower().replace("’s", "").replace("'s", "")
    n = re.sub(r"[^a-z0-9ぁ-んァ-ン一-龥ー!]+", " ", n)
    ts = {w for w in n.split() if w not in STOP and len(w) > 1}
    if e.get("venue"):
        ts |= {e["venue"]}
    if "marine day" in e["name"].lower():
        ts |= {"tokyo"}
    return ts


JP_CITY = {"北海道": "hokkaido", "宮城": "miyagi", "愛知": "aichi", "大阪": "osaka", "福岡": "fukuoka",
           "広島": "hiroshima", "京都": "kyoto", "兵庫": "hyogo", "熊本": "kumamoto", "東京第一": "tokyo",
           "東京第二": "tokyo", "東京": "tokyo"}


def city_tokens(e):
    ts = tokens(e)
    if e.get("venue"):
        ts |= {JP_CITY.get(e["venue"], e["venue"])}
    return ts


def dayn(d):
    return datetime.date.fromisoformat(d).toordinal()


def weekday_tag(e):
    n = e["name"].lower()
    for w in ("saturday", "sunday", "friday"):
        if w in n:
            return w
    return None


def tokyo_day(e):
    n = e["name"]
    if "東京第一" in n or "Tokyo CS 1" in n or "Day1" in n:
        return 1
    if "東京第二" in n or "Tokyo CS 2" in n or "Day2" in n:
        return 2
    return None


def online_tag(e):
    n = e["name"].lower()
    if "online" in n or "webcam" in n:
        return True
    if "offline" in n or e["source"] in ("limitless", "gumgum", "tier-one", "bandai", "ppg"):
        return False
    return None


def winner(e):
    for x in e["entries"]:
        if x["place"] == 1 and x["leader"]:
            return x["leader"]
    return None


def firsts(e):
    return {x["leader"] for x in e["entries"] if x["place"] == 1 and x["leader"]}


def swiss_top8(e):
    return e["source"] in ("bandai", "gumgum") and [x["place"] for x in e["entries"]] == list(range(1, 9))


def bracket_top8(e):
    return e["source"] in ("bandai", "gumgum") and sorted(x["place"] for x in e["entries"] if x["place"]) == [1, 2, 3, 3, 5, 5, 5, 5]


def ppg_swiss(e):
    return e["source"] == "ppg" and len(e["entries"]) > 8 and [x["place"] for x in e["entries"]] == list(range(1, len(e["entries"]) + 1))


def compatible(a, b):
    if a["region"] and b["region"] and a["region"] != b["region"]:
        return False
    ta = "regional" if a["tier"] == "cs" else a["tier"]
    tb = "regional" if b["tier"] == "cs" else b["tier"]
    if ta != tb and not ({ta, tb} <= {"finals", "worlds"}):
        return False
    oa, ob = online_tag(a), online_tag(b)
    if oa is not None and ob is not None and oa != ob:
        return False
    fa, fb = firsts(a), firsts(b)
    if fa and fb and not fa & fb and {a["source"], b["source"]} != {"tier-one", "gumgum"}:
        # Bandai TCG+ D records Swiss Top 8 on some events where Egman has the post-cut bracket.
        swiss_ok = (swiss_top8(a) or swiss_top8(b)) and cut_overlap(a, b) >= 0.75
        # PPG sheets can hold pre-cut Swiss standings while Bandai or gumgum holds the bracket Top 8.
        ppg_ok = ((ppg_swiss(a) and bracket_top8(b)) or (ppg_swiss(b) and bracket_top8(a))) \
            and cut_overlap(a, b) >= 0.75 and len(a["names"] & b["names"]) >= 6
        if not (swiss_ok or ppg_ok):
            return False
    da, db = tokyo_day(a), tokyo_day(b)
    if da and db and da != db:
        return False
    wa, wb = weekday_tag(a), weekday_tag(b)
    if wa and wb and wa != wb:
        return False
    if re.search(r"block|pod", a["name"].lower()) or re.search(r"block|pod", b["name"].lower()):
        ba = re.search(r"(block|pod) ([a-d])\b", a["name"].lower())
        bb = re.search(r"(block|pod) ([a-d])\b", b["name"].lower())
        if (ba and bb and ba.group(2) != bb.group(2)) or bool(ba) != bool(bb):
            return False
    return True




events = [e for e in events if e["tier"]]

# gumgum lists some JP and Asian events twice (a winners-only record and a full one) a day apart
gg = [e for e in events if e["source"] == "gumgum"]
drop = set()
for a in gg:
    for b in gg:
        if a is b or id(a) in drop or id(b) in drop or a["name"] == b["name"]:
            continue
        if abs(dayn(a["date"]) - dayn(b["date"])) <= 1 and a["region"] == b["region"] and tokens(a) & tokens(b) \
                and len(a["entries"]) <= len(b["entries"]) and len(a["entries"]) <= 2:
            drop.add(id(a))
events = [e for e in events if id(e) not in drop]
events.sort(key=lambda e: e["date"])
for i, e in enumerate(events):
    e["_i"] = i
parent = list(range(len(events)))


def find(x):
    while parent[x] != x:
        parent[x] = parent[parent[x]]
        x = parent[x]
    return x


def cut_overlap(a, b):
    la = collections.Counter(x["leader"] for x in a["entries"] if x["leader"])
    lb = collections.Counter(x["leader"] for x in b["entries"] if x["leader"])
    n = min(sum(la.values()), sum(lb.values()))
    if n < 4:
        return 0
    return sum((la & lb).values()) / n


pairs = []
for i, a in enumerate(events):
    for j in range(i + 1, len(events)):
        b = events[j]
        gap = dayn(b["date"]) - dayn(a["date"])
        if gap > 9:
            break
        if a["source"] == b["source"] and not (a["source"] == "gumgum" and gap <= 1 and a["name"] != b["name"]):
            continue
        if not compatible(a, b):
            continue
        ca, cb = city_tokens(a), city_tokens(b)
        common = ca & cb
        big = a["tier"] == b["tier"] and a["tier"] in ("finals", "worlds") and a["region"] == b["region"] \
            and a["region"] not in ("JP", "ASIA", None) and gap <= 6
        same_cut = gap <= 3 and a["tier"] == b["tier"] and a["region"] == b["region"] and cut_overlap(a, b) >= 0.75
        if same_cut and len(a["names"]) >= 4 and len(b["names"]) >= 4 and not players_overlap(a["names"], b["names"]):
            same_cut = False
        if not common and not big and not same_cut:
            continue
        limit = 9 if a["source"] == "egman" or b["source"] == "egman" else 3
        if gap > limit:
            continue
        fa, fb = firsts(a), firsts(b)
        pairs.append((bool(fa and fb and not fa & fb), not common, gap, -len(common), i, j))


def a_src_ok(gi, gj, i, j):
    # two gumgum records may share a group only as the pair that matched each other directly
    return len(gi) == 1 and len(gj) == 1 and events[i]["source"] == events[j]["source"] == "gumgum"


pairs.sort()
for _, _, gap, _, i, j in pairs:
    ri, rj = find(i), find(j)
    if ri == rj:
        continue
    gi = [k for k in range(len(events)) if find(k) == ri]
    gj = [k for k in range(len(events)) if find(k) == rj]
    srcs_i = {events[k]["source"] for k in gi}
    srcs_j = {events[k]["source"] for k in gj}
    if srcs_i & srcs_j and not (a_src_ok(gi, gj, i, j)):
        continue
    parent[rj] = ri

groups = collections.defaultdict(list)
for k in range(len(events)):
    groups[find(k)].append(events[k])

PRI = {"limitless": 5, "tier-one": 4, "egman": 3, "ppg": 2, "bandai": 1, "gumgum": 1, "jp-archive": 0}
GENERIC_GG = {"eu regional s2", "oce regional s2", "usa regional s2"}
merged = []
for g in groups.values():
    def score(e):
        known = sum(1 for x in e["entries"] if x["leader"])
        return (known, PRI[e["source"]])
    g.sort(key=score, reverse=True)
    base = g[0]
    entries = [dict(x) for x in base["entries"] if x["leader"]]
    bracket = next((e for e in g[1:] if bracket_top8(e)), None) if ppg_swiss(base) else None
    if bracket:
        top = [dict(x) for x in bracket["entries"] if x["leader"]]
        rest = list(entries)
        for x in top:
            idx = next((i for i, y in enumerate(rest) if y["leader"] == x["leader"]), None)
            if idx is not None:
                rest.pop(idx)
        entries = top + [dict(place=None, leader=y["leader"]) for y in rest]
    else:
        # fill unknown places from other sources by matching leaders
        for other in g[1:]:
            ranked = sorted([x for x in other["entries"] if x["leader"] and x["place"]], key=lambda x: x["place"])
            taken = {y["place"] for y in entries if y["place"] in (1, 2)}
            for x in ranked:
                if x["place"] in taken:
                    continue
                for y in entries:
                    if y["leader"] == x["leader"] and y["place"] is None:
                        y["place"] = x["place"]
                        break
    cut = base.get("cut") or len(base["entries"])
    # Prefer Bandai's exact room count when Egman reports a placeholder smaller than 3x cut (e.g. NA Coliseum pods).
    bd_pl = next((e["players"] for e in g if e["source"] == "bandai" and e.get("players")), None)
    players = next((e["players"] for e in g if e.get("players")), None)
    if bd_pl and (not players or players <= cut * 2 < bd_pl):
        players = bd_pl
    label = next((e["format"] for e in sorted(g, key=lambda e: PRI[e["source"]], reverse=True) if e.get("format")), None)
    tier = base["tier"]
    if any(e["tier"] == "worlds" for e in g):
        tier = "worlds"
    elif any(e["tier"] == "finals" for e in g):
        tier = "finals"
    region = next((e["region"] for e in g if e["region"]), None)
    nm = next((e["name"] for e in g if e["source"] == "limitless" or (e["source"] == "gumgum" and e["name"].lower() not in GENERIC_GG)), base["name"])
    wins = [firsts(e) for e in g if firsts(e) and not (swiss_top8(e) and base is not e) and not (bracket and e is base)]
    date = min(e["date"] for e in g)
    ph = meta.phase(date, region, label) or dict(format=None, phase=None, phase_name=None, phase_dates=None)
    flds = [e["field"] for e in g if e.get("field")]
    fld = max(flds, key=lambda f: (not f["pct"], len(f["counts"]))) if flds else None
    if not players and fld and not fld["pct"]:
        players = fld["total"]
    merged.append(dict(conflict=bool(wins) and not set.intersection(*wins), name=nm, date=date, region=region, tier=tier, players=players,
                       **ph, label=label, online=base["online"],
                       cut=cut, entries=entries, field=fld, partial=base.get("partial", False),
                       sources=sorted({(e["source"], e["url"], e["name"]) for e in g})))

merged.sort(key=lambda e: e["date"])
json.dump(merged, open(OUT, "w"), ensure_ascii=False)
c = collections.Counter((e["region"], e["tier"]) for e in merged)
print(len(events), "raw ->", len(merged), "merged")
for k, v in sorted(c.items(), key=lambda x: str(x)):
    print(k, v)
print("multi-source groups:", sum(1 for e in merged if len(e["sources"]) > 1))
print("no region:", [e["name"] for e in merged if not e["region"]])

# Formats come from release dates. Source labels only serve as a check.
print("format labels that disagree with the release dates:")
for e in merged:
    lab = e["label"]
    if lab and lab.startswith("OP") and lab != e["format"]:
        print(" ", e["date"], e["region"], lab, "->", e["phase"], "|", e["name"])
