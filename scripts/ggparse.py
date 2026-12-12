import re,json,glob,sys,os
src=sys.argv[1]
lst={e["id"]:e for e in json.load(open(src+"/gg_list.json"))}
dec=json.JSONDecoder()
out=[]
for eid,e in lst.items():
    f=f"{src}/ggev/{eid}.html"
    if not os.path.exists(f): continue
    s=open(f).read()
    chunks=re.findall(r'self\.__next_f\.push\(\[1,"(.*?)"\]\)</script>',s,flags=re.S)
    p="".join(json.loads('"'+c+'"') for c in chunks)
    rows={}
    for m in re.finditer(r'\{"id":',p):
        try: o,_=dec.raw_decode(p,m.start())
        except Exception: continue
        if isinstance(o,dict) and o.get("event_id")==eid and "placement" in o:
            rows[o["id"]]=o
    places=[dict(place=o["placement"],leader=o.get("leader_id"),player=o.get("author")) for o in rows.values()]
    places.sort(key=lambda x:(x["place"] or 999))
    out.append(dict(source="gumgum",url="https://gumgum.gg/one-piece/events/"+eid,name=e["name"],country=e["country"],format=e["format"],date=e["date_start"],event_type=e["event_type"],players=e["player_count"],data=e.get("data"),places=places))
json.dump(out,open(src+"/gg_events.json","w"),ensure_ascii=False)
import collections
print(len(out), collections.Counter(len(o["places"]) for o in out).most_common())
