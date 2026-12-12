import re,html,glob,json,sys
src=sys.argv[1]
out=[]
for f in sorted(glob.glob(src+"/t1/cs*.html")):
    s=open(f).read()
    t=re.sub(r"<script.*?</script>|<style.*?</style>","",s,flags=re.S);t=re.sub(r"<[^>]+>","\n",t)
    R=[x.strip() for x in html.unescape(t).split("\n") if x.strip()]
    L=[]
    i=0
    while i<len(R):
        x=R[i]
        if x=="決勝トーナメント進出者" and i+2<len(R) and R[i+1].isdigit() and R[i+2]=="名使用デッキ":
            L.append("決勝トーナメント進出者 %s名使用デッキ"%R[i+1]); i+=3; continue
        if re.fullmatch(r"\d{4}\.\d{1,2}\.\d{1,2}",x) and i+1<len(R) and "決勝" not in R[i+1]:
            L.append(x+" "+R[i+1]); i+=2; continue
        L.append(x); i+=1
    title=[x for x in L if "チャンピオンシップ" in x][0]
    isstart=lambda k: bool(re.match(r"\d{4}\.\d{1,2}\.\d{1,2}",L[k])) and k+1<len(L) and "決勝トーナメント進出者" in L[k+1]
    i=0
    while i<len(L):
        if isstart(i):
            m=re.match(r"(\d{4})\.(\d{1,2})\.(\d{1,2})\s*(.*)",L[i])
            cut=int(re.search(r"(\d+)名",L[i+1]).group(1))
            j=i+2; br={}
            while j+1<len(L) and re.fullmatch(r"(\d+)人",L[j+1]):
                br[L[j]]=br.get(L[j],0)+int(L[j+1][:-1]); j+=2
            ev=dict(source="tier-one-onepiece.jp/blog/"+f.split("/")[-1][:-5],title=title,date="%s-%02d-%02d"%(m.group(1),int(m.group(2)),int(m.group(3))),venue=m.group(4).strip(),cut=cut,breakdown=br,places=[])
            k=j
            while k<len(L) and not isstart(k):
                pm=re.search(r"(優勝|準優勝)デッキ$",L[k])
                if pm:
                    lid=None
                    for q in range(k+1,min(k+12,len(L))):
                        mm=re.match(r"《([A-Z]{1,3}\d{0,2}-\d{3})》",L[q])
                        if mm: lid=mm.group(1);break
                    ev["places"].append(dict(place=1 if pm.group(1)=="優勝" else 2,deck=L[k+1],leader=lid))
                k+=1
            out.append(ev); i=k
        else: i+=1
json.dump(out,open(src+"/t1/events.json","w"),ensure_ascii=False,indent=0)
for e in out: print(e["date"],e["venue"],e["cut"],sum(e["breakdown"].values()),len(e["places"]))
