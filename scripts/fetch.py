"""Refresh the live sources in src/. Event pages already on disk are kept, since results don't change.

python3 scripts/fetch.py [limitless] [gumgum] [egman] [tierone] [bandai] [ppg] [all]
"""
import csv, html, json, os, re, subprocess, sys, time, urllib.request

SRC = 'src'
UA = {'User-Agent': 'Mozilla/5.0'}
TIERONE = ['cs2024-wave1-area-result', 'cs2024-wave2-area-result', 'cs2025-season1-area-result',
           'cs2025-season2-area-result', 'cs26-27-season1-area-result', 'cs26-27-season2-area-result']


def get(url, path=None, wait=0.7):
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=60) as r:
        body = r.read()
    if path:
        os.makedirs(os.path.dirname(path), exist_ok=True)
        open(path, 'wb').write(body)
    time.sleep(wait)
    return body.decode('utf-8', 'replace')


def next_payload(s):
    """The JSON that Next.js streams into the page's script tags."""
    chunks = re.findall(r'self\.__next_f\.push\(\[1,"(.*?)"\]\)</script>', s, flags=re.S)
    return ''.join(json.loads('"' + c + '"') for c in chunks)


def limitless():
    s = get('https://onepiece.limitlesstcg.com/tournaments?show=500', f'{SRC}/lt_all.html')
    out = []
    for r in re.findall(r'<tr[^>]*>(.*?)</tr>', s, flags=re.S)[1:]:
        td = re.findall(r'<td[^>]*>(.*?)</td>', r, flags=re.S)
        cc = re.search(r'alt="([A-Z]+)"', td[1])
        a = re.search(r'href="/tournaments/(\d+)">(.*?)</a>', td[2])
        out.append(dict(date=td[0].strip(), cc=cc.group(1) if cc else None, id=int(a.group(1)),
                        name=html.unescape(a.group(2)), fmt=td[3].strip(), players=td[4].strip()))
    # Keep events listed before but gone from the 500 most recent.
    old = {e['id']: e for e in json.load(open(f'{SRC}/lt_list.json'))} if os.path.exists(f'{SRC}/lt_list.json') else {}
    old.update({e['id']: e for e in out})
    json.dump(list(old.values()), open(f'{SRC}/lt_list.json', 'w'))
    new = 0
    for e in old.values():
        f = f'{SRC}/ltev/{e["id"]}.html'
        if 'Chinoize' in e['name'] or os.path.exists(f):
            continue
        get(f'https://onepiece.limitlesstcg.com/tournaments/{e["id"]}', f)
        new += 1
    print('limitless:', len(old), 'events,', new, 'new pages')


def gumgum():
    s = get('https://gumgum.gg/one-piece/events', f'{SRC}/gg_events.html')
    p = next_payload(s)
    open(f'{SRC}/gg_payload.txt', 'w').write(p)
    dec = json.JSONDecoder()
    evs = {e['id']: e for e in json.load(open(f'{SRC}/gg_list.json'))} if os.path.exists(f'{SRC}/gg_list.json') else {}
    for m in re.finditer(r'\{"id":"[0-9a-f-]{36}","created_at"', p):
        try:
            o, _ = dec.raw_decode(p, m.start())
        except ValueError:
            continue
        if 'date_start' in o:
            evs[o['id']] = o
    json.dump(list(evs.values()), open(f'{SRC}/gg_list.json', 'w'))
    new = 0
    for eid in evs:
        f = f'{SRC}/ggev/{eid}.html'
        if not os.path.exists(f):
            get(f'https://gumgum.gg/one-piece/events/{eid}', f)
            new += 1
    print('gumgum:', len(evs), 'events,', new, 'new pages')


def egman():
    get('https://deckbuilder.egmanevents.com/api/tournaments/optcg', f'{SRC}/egman/tournaments.json')
    get('https://deckbuilder.egmanevents.com/api/cards/optcg', f'{SRC}/egman_cards.json')
    cards = json.load(open(f'{SRC}/egman_cards.json'))
    leaders = sorted({(c['card_code'], c['name'], '/'.join(c['color'])) for c in cards if c['category'] == 'Leader'})
    json.dump({a: {'name': b, 'color': c} for a, b, c in leaders}, open(f'{SRC}/leaders.json', 'w'), indent=0)
    print('egman:', len(json.load(open(f'{SRC}/egman/tournaments.json'))), 'tournaments,', len(leaders), 'leaders')


def tierone():
    for s in TIERONE:
        get(f'https://tier-one-onepiece.jp/blog/{s}/', f'{SRC}/t1/{s}.html')
    print('tier-one:', len(TIERONE), 'pages. Add the next season\'s area-result slug to TIERONE when it appears.')


def bandai():
    dec = json.JSONDecoder()
    evs = {e['tournamentId']: e for e in json.load(open(f'{SRC}/bd_list.json'))} if os.path.exists(f'{SRC}/bd_list.json') else {}
    for game in ('open', 'opja'):
        s = get(f'https://d.bandai-tcg-plus.com/{game}/tournament', f'{SRC}/bd_{game}.html')
        p = next_payload(s)
        for m in re.finditer(r'\{"tournamentId":"', p):
            try:
                o, _ = dec.raw_decode(p, m.start())
            except ValueError:
                continue
            if 'tournamentTitle' in o:
                o['game'] = game
                evs[o['tournamentId']] = o
    json.dump(list(evs.values()), open(f'{SRC}/bd_list.json', 'w'), ensure_ascii=False)
    new = 0
    for tid, e in evs.items():
        if e.get('tournamentType') != 'single':
            continue
        f = f'{SRC}/bdev/{tid}.html'
        if not os.path.exists(f):
            get(f'https://d.bandai-tcg-plus.com/{e["game"]}/tournament/single/{tid}', f)
            new += 1
    print('bandai:', len(evs), 'events,', new, 'new pages')


def ppg():
    sm = get('https://www.ppgeventmanagement.com/sitemap.xml', f'{SRC}/ppg/sitemap.xml')
    sub = re.search(r'<loc>(https://www\.ppgeventmanagement\.com/dynamic-tournament-results[^<]+)</loc>', sm)
    if not sub:
        print('ppg: results sitemap not found')
        return
    rsm = get(sub.group(1), f'{SRC}/ppg/results-sitemap.xml')
    urls = sorted({u for u in re.findall(r'<loc>(https://www\.ppgeventmanagement\.com/tournament-results/one-piece/[^<]+)</loc>', rsm)})
    new_p, new_s = 0, 0
    sheets = []
    for u in urls:
        slug = u.rstrip('/').split('/')[-1]
        pf = f'{SRC}/ppg/pages/{slug}.html'
        body = open(pf).read() if os.path.exists(pf) else None
        if body is None:
            body = get(u, pf)
            new_p += 1
        tm = re.search(r'<title[^>]*>(.*?)</title>', body, re.S | re.I)
        title = html.unescape(re.sub(r'\s+', ' ', tm.group(1)).strip()) if tm else ''
        if not re.search(r'regional|treasure cup|finals|championship', title, re.I) or re.search(r'case tournament|10,000|summit', title, re.I):
            continue
        sid = re.search(r'https://docs\.google\.com/spreadsheets/d/([A-Za-z0-9_-]+)', body)
        if not sid:
            continue
        sf = f'{SRC}/ppg/sheets/{slug}.csv'
        if not os.path.exists(sf):
            get(f'https://docs.google.com/spreadsheets/d/{sid.group(1)}/export?format=csv', sf)
            new_s += 1
        sheets.append(sf)
    # Resolve Bandai deck_code_recipe links for sheets that don't name leaders directly.
    cf = f'{SRC}/ppg/deck_cache.json'
    cache = json.load(open(cf)) if os.path.exists(cf) else {'decks': {}, 'tokens': {}}
    resolved = 0
    for sf in sheets:
        rows = list(csv.reader(open(sf, encoding='utf-8-sig')))
        hdr = next((i for i, r in enumerate(rows) if any(c.strip().lower() == 'ranking' for c in r)), None)
        if hdr is None:
            continue
        cols = [c.strip().lower() for c in rows[hdr]]
        if any('leader' in c for c in cols):
            continue
        url_col = next((i for i, c in enumerate(cols) if 'deck' in c or 'url' in c), None)
        if url_col is None:
            continue
        for r in rows[hdr + 1:]:
            if url_col >= len(r):
                continue
            m = re.search(r'deck_code_recipe/([A-Za-z0-9_-]+)', r[url_col])
            if not m or m.group(1) in cache['decks']:
                continue
            code = m.group(1)
            raw = get(f'https://api.bandai-tcg-plus.com/api/user/deck/url_code?deck_code={code}', wait=0.3)
            uc = json.loads(raw).get('success', {}).get('url_code', '')
            tm = re.search(r'!!([^!]+)!', uc)
            if not tm:
                cache['decks'][code] = None
                continue
            tok = tm.group(1)
            if tok not in cache['tokens']:
                rraw = get(f'https://api.bandai-tcg-plus.com/api/user/deck/recipe?url_code=!!{tok}!&game_title_id=4', wait=0.3)
                ex = json.loads(rraw).get('success', {}).get('extra_deck') or []
                cache['tokens'][tok] = ex[0].get('card_number') if ex else None
            cache['decks'][code] = cache['tokens'][tok]
            resolved += 1
            json.dump(cache, open(cf, 'w'), ensure_ascii=False)
    if resolved or not os.path.exists(cf):
        os.makedirs(os.path.dirname(cf), exist_ok=True)
        json.dump(cache, open(cf, 'w'), ensure_ascii=False)
    print('ppg:', len(urls), 'pages,', len(sheets), 'official sheets,', new_p, 'new pages,', new_s, 'new sheets,', resolved, 'decks decoded')


def parse():
    for script in ('ltparse.py', 'ggparse.py', 't1parse.py', 'bdparse.py', 'ppgparse.py'):
        subprocess.run([sys.executable, f'scripts/{script}', SRC], check=True)


if __name__ == '__main__':
    want = set(sys.argv[1:]) or {'all'}
    for name, f in (('limitless', limitless), ('gumgum', gumgum), ('egman', egman), ('tierone', tierone), ('bandai', bandai), ('ppg', ppg)):
        if 'all' in want or name in want:
            f()
    parse()
