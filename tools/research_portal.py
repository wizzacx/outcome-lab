"""Generate a compact public evidence snapshot from an explicitly triaged inventory."""
from pathlib import Path
import argparse,json,re,html
ROOT=Path(__file__).resolve().parents[1]
STATUS={"bounded-local","not-demonstrated","open"}
def read(root,name):return json.loads((root/name).read_text())
def generate(root=ROOT):
    r=read(root,"research-status.json");assert r["schema"]=="outcome-commons-status-v1"
    s=read(root,"study-scope.json");scope={x["id"]:x for x in s["dimensions"]}
    arch=read(root,"architecture.json")
    catalog=read(root,"catalog.json");by={x["id"]:x for x in catalog}
    form={};paths={}
    for p in (root/"experiments").iterdir():
        if (p/"record.json").is_file():
            q=read(root,p.relative_to(root)/"record.json");v=q["id"];assert p.name==v+"-v"+str(q["revision"])
            if v not in form or q["revision"]>form[v]["revision"]:form[v]=q;paths[v]=p
    # Historical inventory from immutable catalog, formal facts from actual evidence.
    historic={f"EXP-{i:03d}" for i in range(1,31)}
    allids=historic|set(form)
    assert historic<=set(by)
    active=r["active"];archived={}
    for g in r["archive_groups"]:
        assert g["successor"] in active and g["reason"]
        for k in g["ids"]:
            assert k not in archived;archived[k]={"reason":g["reason"],"successor":g["successor"]}
    assert set(active).isdisjoint(archived) and set(active)|set(archived)==allids,("Every study needs an explicit active/archive decision",sorted(allids-set(active)-set(archived)),sorted((set(active)|set(archived))-allids))
    assert all(k in form for k in active),"Historical simulation cannot be promoted without a formal evidence record"
    def case(k):
        if k in form:
            q=form[k]; return {"id":k,"title":q["title"],"href":paths[k].name+".html","status":"Bounded local evidence"}
        q=by[k];return {"id":k,"title":q["title"],"href":k+".html","status":"Historical partial evidence"}
    ci=[]
    seen=set()
    for x in r["claims"]:
        k=x["id"];assert k not in seen and x["status"] in STATUS and x["summary"] and x["next"];seen.add(k)
        if k!="novelty":
            assert k in scope and x["status"]==scope[k]["status"],("Claim status diverged from full acceptance map",k)
        assert x["evidence"] and set(x["evidence"])<=set(active)
        ci.append({**x,"evidence":[{q:case(i)[q] for q in ("id","title","href")} for i in x["evidence"]]})
    assert seen==set(scope)|{"novelty"},"Every study dimension must be represented"
    assert [x["rank"] for x in r["priorities"]]==list(range(1,len(r["priorities"])+1))
    assert [x["status"] for x in r["stages"]]==["bounded-local"]*5+["open"],"Review stage states explicitly when claims change"
    assert len(r["stages"])==len(arch["stages"])
    a=[]
    for k,d in sorted(active.items(),reverse=True):
        assert d["summary"] and d["limits"];a.append({**case(k),**d})
    old=[]
    for k,d in sorted(archived.items(),reverse=True):
        q=by.get(k)
        # Archived versioned cases may be read from current formal source.
        if k in form:
            src=form[k];summary=(q or {}).get("summary") or src["question"];limits=src["limitations"]
        else:summary=q["summary"];limits=q["limitations"]
        old.append({**case(k),"status":"Archived · superseded","summary":summary,"limits":limits,**d,"successorHref":case(d["successor"])["href"]})
    snap={"schema":"outcome-commons-snapshot-v1","updated":r["updated"],"verdict":r["verdict"],"counts":{"active":len(a),"archived":len(old),"open":sum(x["status"]!="bounded-local" for x in ci),"total":len(allids)},"stages":r["stages"],"claims":ci,"priorities":r["priorities"],"active":a,"archive":old,"latest":{k:a[0][k] for k in ("id","title","summary","href")},"update":r["latest_update"]}
    assert (root/"site"/snap["update"]).is_file()
    md=["# Research archive","",f"{len(a)} current evidence studies · {len(old)} archived or superseded · {len(allids)} total evidence reports. Counts are inventory, not mission completion.","","Archived means less relevant as primary evidence today, not deleted or disproved. All original versioned reports, raw artifacts and URLs remain available. Every archived group points to its stronger successor.","","## Active evidence",""]
    for x in a:md+=[f"- [{x['id']} — {x['title']}](../case-studies/{x['href'].removesuffix('.html')}/index.md): {x['summary']}"]
    md+=["","## Archived evidence",""]
    for x in old:md+=[f"- [{x['id']} — {x['title']}](../case-studies/{x['href'].removesuffix('.html')}/index.md): {x['reason']} Current evidence: [{x['successor']}](../case-studies/{x['successorHref'].removesuffix('.html')}/index.md)."]
    md+=["","[Full downloadable research archive](../research-archive.zip) · [Acceptance gates](../STUDY_SCOPE.md).",""]
    return snap,"\n".join(md)
def archive_html(s):
    e=html.escape
    rows="".join('<li><a href="'+e(x["href"],quote=True)+'">'+e(x["id"]+" · "+x["title"])+'</a><p>'+e(x["reason"])+' Later evidence: <a href="'+e(x["successorHref"],quote=True)+'">'+e(x["successor"])+'</a>.</p></li>' for x in s["archive"])
    return '<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Research archive — Outcome Commons</title><link rel="stylesheet" href="style.css"></head><body><header><nav><a class="wordmark" href="index.html">Outcome Commons.</a><a href="study-scope.html">Acceptance gates</a></nav></header><main class="wrap"><article class="paper"><h1>Historical research archive</h1><p>'+str(s["counts"]["archived"])+' earlier studies retained; archived does not mean erased. Current evidence is linked as a successor.</p><ol>'+rows+'</ol><p><a href="lab.html">Historical interactive simulator</a> · <a href="index.html">Return to research</a></p></article></main></body></html>\n'
def text(s):return json.dumps(s,ensure_ascii=False,indent=2,sort_keys=True)+"\n"
def main():
    p=argparse.ArgumentParser();g=p.add_mutually_exclusive_group(required=True);g.add_argument("--publish",action="store_true");g.add_argument("--check",action="store_true");a=p.parse_args()
    s,md=generate();paths=[(ROOT/"site/research-snapshot.json",text(s)),(ROOT/"archive/README.md",md),(ROOT/"site/archive-static.html",archive_html(s))]
    for f,value in paths:
        if a.publish:f.parent.mkdir(parents=True,exist_ok=True);f.write_text(value)
        else:assert f.read_text()==value,("Snapshot stale",f.name)
    print(f"Research inventory: {s['counts']['active']} active, {s['counts']['archived']} archived, {s['counts']['open']} open/not-demonstrated claims; all evidence preserved.")
if __name__=="__main__":main()
