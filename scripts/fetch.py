"""Refresh the live sources in src/. Event pages already on disk are kept, since results don't change.

python3 scripts/fetch.py [limitless] [gumgum] [egman] [tierone] [all]
"""
import html, json, os, re, subprocess, sys, time, urllib.request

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


def parse():
    for script in ('ltparse.py', 'ggparse.py', 't1parse.py'):
        subprocess.run([sys.executable, f'scripts/{script}', SRC], check=True)


if __name__ == '__main__':
    want = set(sys.argv[1:]) or {'all'}
    for name, f in (('limitless', limitless), ('gumgum', gumgum), ('egman', egman), ('tierone', tierone)):
        if 'all' in want or name in want:
            f()
    parse()
