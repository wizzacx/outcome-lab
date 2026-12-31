"""Apache-2.0. Local allowlisted read-only contract predicate; not a result key."""
import hashlib,json,sys
from pathlib import Path
def read(name):return json.loads(Path(name).read_bytes())
def encode(x):return json.dumps(x,sort_keys=True,separators=(",",":"),ensure_ascii=True,allow_nan=False).encode()
def h(x):return hashlib.sha256(encode(x)).hexdigest()
def evaluate(c,source,result):
    if h(source)!=c["input_sha256"]:return False
    if c["kind"]=="eligible-records":
        expected={r["id"] for r in source["records"] if r["score"]>=c["parameters"]["minimum"]}
        ids=result["ids"]
        return set(result)=={"ids"} and isinstance(ids,list) and len(ids)==len(set(ids)) and set(ids)==expected
    if c["kind"]=="bounded-allocation":
        a=result["allocation"];keys=source["categories"];p=c["parameters"]
        return set(result)=={"allocation"} and isinstance(a,dict) and set(a)==set(keys) and all(type(v) is int and v>=p["minimum_each"] for v in a.values()) and sum(a.values())<=p["budget"]
    return False
def main():
    c,src,res,w=(read(n) for n in ("contract.json","input.json","result.json","verdict.json"))
    valid=h(c)==sys.argv[1] and w=={"contract_sha256":h(c),"input_sha256":h(src),"result_sha256":h(res),"decision":"met"} and evaluate(c,src,res)
    print("contract inspection:", "met" if valid else "not met")
    return 0 if valid else 1
if __name__=="__main__":
    try:sys.exit(main())
    except (KeyError,TypeError,ValueError,OSError):sys.exit(1)
