import os
import csv, json, collections, html, re, sys

SP = json.load(open('export/sprite.json'))
AT = {id: i for i, id in enumerate(SP['ids'])}
EV = {e['event']: e for e in csv.DictReader(open('export/events.csv'))}
EN = list(csv.DictReader(open('export/entries.csv')))
NAMES = {'R': 'Red', 'G': 'Green', 'U': 'Blue', 'P': 'Purple', 'B': 'Black', 'Y': 'Yellow'}
PANEL = {
    'R': ('#b3262f', '#e0474f', '#fff'), 'B': ('#24252b', '#4a4b55', '#fff'), 'U': ('#1f5fae', '#3f86d6', '#fff'),
    'G': ('#1d7a4c', '#36a46a', '#fff'), 'P': ('#6a2f97', '#9353c4', '#fff'), 'Y': ('#d4a11b', '#f0c94a', '#1b1607'),
}
VIEWS = {
    'main': (['regional', 'cs', 'finals', 'worlds'], 'Regionals, CS and finals'),
    'tc': (['regional', 'cs', 'finals', 'worlds', 'tc'], 'Regionals, CS, finals and Treasure Cups'),
    'finals': (['finals', 'worlds'], 'Finals and Worlds'),
    'tconly': (['tc'], 'Treasure Cups'),
}
fnum = lambda f: int(re.sub(r'\D', '', f) or 0)


def short(n):
    n = n.replace('"Captain"', ' ').strip()
    if n.startswith('Saint '):
        return n[6:]
    return [p for p in re.split(r'[ .]', n) if p][-1]


def build(key):
    tiers, label = VIEWS[key]
    evs = {k: e for k, e in EV.items() if e['tier'] in tiers}
    share, byf, lead = collections.Counter(), collections.defaultdict(collections.Counter), {}
    nf = collections.Counter()
    total = 0
    for r in EN:
        if r['event'] not in evs:
            continue
        cs = [c for c in r['colors'].split('/') if c in NAMES]
        if not cs:
            continue
        total += 1
        nf[r['format']] += 1
        for c in cs:
            share[c] += 1 / len(cs)
            byf[r['format']][c] += 1 / len(cs)
            s = lead.setdefault((c, r['leader']), dict(id=r['leader'], name=r['leader_name'], decks=0, wins=0))
            s['decks'] += 1
            s['wins'] += r['place'] == '1'
    led = collections.defaultdict(list)
    for f, c in byf.items():
        if f and nf[f] >= 20:
            led[max(c, key=c.get)].append(f)
    dates = sorted(e['date'] for e in evs.values())
    rows = []
    for rank, c in enumerate(sorted(NAMES, key=lambda c: -share[c]), 1):
        top = sorted((s for (cc, _), s in lead.items() if cc == c), key=lambda s: (-s['decks'], -s['wins']))[:6]
        fm = sorted(led[c], key=fnum)
        bg, bg2, ink = PANEL[c]
        cards = ''.join(
            f'<div class="card"><div class="img" style="background-position:{100 * (AT[s["id"]] % SP["cols"]) / (SP["cols"] - 1):.4f}% '
            f'{100 * (AT[s["id"]] // SP["cols"]) / (SP["rows"] - 1):.4f}%"></div>'
            f'<div class="cut">{s["decks"]:,} tops</div>'
            f'<div class="who"><b>{html.escape(short(s["name"]))}</b> <span>{s["id"]}</span></div>'
            f'<div class="who">{s["wins"]} {"win" if s["wins"] == 1 else "wins"}</div></div>'
            for s in top)
        rows.append(
            f'<div class="row" style="--c:{bg};--c2:{bg2};--t:{ink}"><div class="head"><span class="rank">{rank}</span>'
            f'<span class="name">{NAMES[c]}</span><span class="pct">{100 * share[c] / total:.1f}%</span>'
            f'<span class="led">Led {len(fm)} {"format" if len(fm) == 1 else "formats"}</span>'
            f'<span class="fm">{", ".join(fm)}</span></div><div class="cards">{cards}</div></div>')
    span = f'{dates[0][:4]}–{dates[-1][:4]}'
    sc = {e['scene'] for e in evs.values()}
    where = 'Japan, Asia and the West' if {'JP', 'ASIA'} <= sc else ('Western events only' if sc <= {'WEST'} else 'Japan and the West')
    sub = f'{label}, {span} · {len(evs):,} events · {total:,} top-cut decks · {where}'
    return f'''<!doctype html><html><head><meta charset="utf-8"><style>
*{{box-sizing:border-box;margin:0}}
body{{background:#0b0c0f;color:#f3f3f5;font-family:"Segoe UI",system-ui,sans-serif;width:1200px}}
.wrap{{padding:34px 34px 26px}}
h1{{font:400 44px/1.05 Georgia,serif;letter-spacing:-.01em}}
.sub{{color:#b9bac4;font-size:17px;margin:10px 0 24px}}
.grid{{display:grid;gap:12px}}
.row{{display:grid;grid-template-columns:210px 1fr;gap:12px;background:#17181e;border-radius:12px;padding:10px}}
.head{{position:relative;overflow:hidden;border-radius:9px;background:linear-gradient(160deg,var(--c2),var(--c));color:var(--t);display:flex;flex-direction:column;justify-content:center;align-items:center;gap:5px;text-align:center;padding:12px}}
.rank{{position:absolute;right:-4px;bottom:-38px;font:800 180px/1 Georgia,serif;opacity:.14}}
.name{{font-weight:700;font-size:19px;position:relative}}
.pct{{font-weight:800;font-size:50px;line-height:1;position:relative;font-variant-numeric:tabular-nums}}
.led{{font-size:14px;background:rgba(0,0,0,.28);border-radius:999px;padding:3px 12px;position:relative}}
.fm{{font-size:13px;opacity:.88;position:relative;max-width:20ch;line-height:1.35}}
.cards{{display:grid;grid-template-columns:repeat(6,1fr);gap:10px}}
.card{{display:flex;flex-direction:column;gap:5px;min-width:0}}
.img{{aspect-ratio:180/251;border-radius:7px;background-image:url(../export/leaders.webp);background-size:{SP['cols'] * 100}% {SP['rows'] * 100}%;box-shadow:0 0 0 2px rgba(255,255,255,.16),0 4px 12px rgba(0,0,0,.5)}}
.cut{{background:var(--c);color:var(--t);border-radius:6px;text-align:center;font-weight:700;font-size:15px;padding:3px 0}}
.card:first-child .cut{{box-shadow:0 0 0 2px #fff inset}}
.who{{font-size:13px;color:#b9bac4;text-align:center;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;line-height:1.3}}
.who b{{color:#f3f3f5;font-weight:600}}.who span{{color:#8d8e99}}
.foot{{color:#8d8e99;font-size:13px;line-height:1.5;margin-top:18px}}
</style></head><body><div class="wrap">
<h1>Top cuts by color</h1><p class="sub">{html.escape(sub)}</p>
<div class="grid">{''.join(rows)}</div>
<p class="foot">Two-color leaders count half for each color. A color leads a format when it has the biggest share of that format's top cuts (formats with 20+ known decks).<br>
Data: Egman Events, Limitless TCG, gumgum.gg, BANDAI TCG+ D, PPG Event Management, Tier One and archived Japanese write-ups, collected 14 Dec 2026. Card images: Limitless TCG.</p>
</div></body></html>'''


os.makedirs('build', exist_ok=True)
for k in VIEWS:
    open(f'build/colors-{k}.html', 'w').write(build(k))
    print(k)
