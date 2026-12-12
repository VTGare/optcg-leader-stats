import re,json,sys,os,html,datetime
src=sys.argv[1]
out=[]
for e in json.load(open(src+"/lt_list.json")):
    f=f"{src}/ltev/{e['id']}.html"
    if not os.path.exists(f): continue
    s=open(f).read()
    places=[]
    for r in re.findall(r'<tr[^>]*>(.*?)</tr>',s,flags=re.S):
        td=re.findall(r'<td[^>]*>(.*?)</td>',r,flags=re.S)
        if len(td)<3: continue
        pl=re.sub(r'<[^>]+>','',td[0]).strip()
        lid=re.search(r'/([A-Z]{1,5}\d{0,3}-\d{3})_',r)
        name=re.search(r'<span>([^<]+)</span>\s*</a>',r)
        player=re.sub(r'<[^>]+>','',td[1]).strip()
        if not pl.isdigit(): continue
        places.append(dict(place=int(pl),leader=lid.group(1) if lid else None,leader_name=html.unescape(name.group(1)) if name else None,player=html.unescape(player)))
    info=re.sub(r'<[^>]+>',' ',s); info=re.sub(r'\s+',' ',html.unescape(info))
    m=re.search(r'(\d+) Players',info)
    d=datetime.datetime.strptime(e["date"],"%d %b %y").date().isoformat()
    out.append(dict(source="limitless",url=f"https://onepiece.limitlesstcg.com/tournaments/{e['id']}",name=e["name"],cc=e["cc"],format=e["fmt"],date=d,players=int(e["players"]) if e["players"].isdigit() else None,places=places))
json.dump(out,open(src+"/lt_events.json","w"),ensure_ascii=False)
import collections
print(len(out), collections.Counter(len(o["places"]) for o in out).most_common(), sum(1 for o in out for p in o["places"] if not p["leader"]))
