"""Existing jq transform + strict JSON/UTC boundary, independent from peers."""
import json, re, subprocess, datetime
from pathlib import Path
BASE=Path(__file__).parent
HOLD={"status":"hold"}
def strict_pairs(items):
    d={}
    for k,v in items:
        if k in d: raise ValueError("duplicate key")
        d[k]=v
    return d
def reject_constant(s):raise ValueError(s)
def parse(raw):return json.loads(raw,object_pairs_hook=strict_pairs,parse_constant=reject_constant)
def normalize(s):
    if not isinstance(s,str) or not re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}(?:Z|[+-](?:0[0-9]|1[0-3]):[0-5][0-9]|[+-]14:00)",s):raise ValueError("time")
    t=datetime.datetime.fromisoformat(s.replace("Z","+00:00")).astimezone(datetime.timezone.utc)
    return t.isoformat(timespec="seconds").replace("+00:00","Z")
def map_record(peer,raw):
    try:
        req=parse(raw);v=req["version"];r=req["record"]
        if v not in ("v1","v2") or peer not in ("python","node"):return HOLD
        p=subprocess.run(["jq","-c","-f",str(BASE/f"{peer}-{v}.jq")],input=json.dumps(r),text=True,capture_output=True,check=True,timeout=5)
        x=parse(p.stdout)
        if not x or not isinstance(x.get("resource"),str) or not re.fullmatch("[A-Za-z0-9-]+",x["resource"]) or x["currency"]!="CAD":return HOLD
        n=x["minor"]
        if type(n) not in (int,float) or not 0<=n<=9007199254740991 or int(n)!=n:return HOLD
        x["minor"]=int(n);x["start"]=normalize(x["start"]);x["end"]=normalize(x["end"])
        if x["start"]>=x["end"]:return HOLD
        return {"status":"mapped","terms":x}
    except (ValueError,KeyError,TypeError,OverflowError,subprocess.SubprocessError):return HOLD
