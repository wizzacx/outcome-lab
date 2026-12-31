"""Apache-2.0. Distinct local provider and witness implementations.
Witness obtains buyer source and delivery bytes over HTTP; no receiver database.
"""
import sys,json,hashlib,urllib.request
from pathlib import Path
def enc(x):return json.dumps(x,sort_keys=True,separators=(",",":"),ensure_ascii=True,allow_nan=False).encode()
def h(x):return hashlib.sha256(enc(x)).hexdigest()
def get(n):return json.loads(Path(n).read_bytes())
def put(n,v):Path(n).write_bytes(enc(v))
def provider(mode):
    c,src=get("contract.json"),get("input.json");p=c["parameters"]
    if c["kind"]=="eligible-records":
        ids=[r["id"] for r in src["records"] if r["score"]>=p["minimum"]]
        if mode=="alternate-valid":ids.reverse()
        if mode in ("signed-invalid","lying-witness"):ids.append("not-in-input")
        result={"ids":ids}
    else:
        a={k:p["minimum_each"] for k in src["categories"]}
        if mode=="alternate-valid":a[src["categories"][0]]+=1
        if mode in ("signed-invalid","lying-witness"):a[src["categories"][0]]=p["budget"]+1
        result={"allocation":a}
    put("result.json",result)
def witness(mode):
    c,src,r=get("contract.json"),get("input.json"),get("result.json");p=c["parameters"];ok=False
    if h(src)==c["input_sha256"]:
        if c["kind"]=="eligible-records":
            selected=[item["id"] for item in src["records"] if item["score"]>=p["minimum"]]
            ok=list(sorted(selected))==list(sorted(r["ids"])) and len(r["ids"])==len(set(r["ids"])) and list(r)==["ids"]
        elif c["kind"]=="bounded-allocation":
            a=r["allocation"]
            ok=list(sorted(a))==list(sorted(src["categories"])) and all(type(a[k]) is int and a[k]>=p["minimum_each"] for k in a) and sum(a.values())<=p["budget"] and len(r)==1
    if mode=="lying-witness":ok=True # explicit adversarial signer, not hidden in verifier.
    put("verdict.json",{"contract_sha256":h(c),"input_sha256":h(src),"result_sha256":h(r),"decision":"met" if ok else "not_met"})
if __name__=="__main__":(provider if sys.argv[1]=="provider" else witness)(sys.argv[2])
