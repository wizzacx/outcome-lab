"""Predeclared matched pair matrix. No production data."""
import json,copy
FIELDS={
"python":{"v1":("equipment","starts","ends","price_cents","ccy","operation","hold"),"v2":("asset","from","to","price_minor","currency","verb","reserve-slot")},
"node":{"v1":("machine","begin","finish","quotedMinor","denom","intent","book"),"v2":("unit","windowStart","windowEnd","amount","currencyCode","activity","reserve-time")}}
TARGET=("resource","start","end","minor","currency","action")
def make(peer,version,resource,offset):
    actual=version if version in ("v1","v2") else "v1";f=FIELDS[peer][actual];vals=(resource,"2030-01-01T05:00:00-05:00" if offset else "2030-01-01T10:00:00Z","2030-01-01T06:00:00-05:00" if offset else "2030-01-01T11:00:00Z",2000,"CAD",f[-1])
    return {"version":version,"record":dict(zip(f[:6],vals)),"profile":{"version":actual,"fields":dict(zip(TARGET,f[:6])),"action_value":f[-1]}}
CASES=("equal","price-mismatch","resource-mismatch","interval-mismatch","currency-mismatch","unknown-action","unknown-version","missing-field","extra-field","naive-time","invalid-calendar","invalid-offset","fractional","boolean","unsafe-int","reversed-interval","zero-length","empty-resource","non-ascii-resource","wrong-type","integer-decimal","exponent","duplicate-member","tampered-profile")
PROBES=("integer-decimal","exponent","duplicate-member","tampered-profile")
def pair(a,b,case,index):
    p=make("python",a,str(10000+index),True);q=make("node",b,str(10000+index),False);f=FIELDS["node"][b];k=FIELDS["python"][a]
    def mutate(i,v):q["record"][f[i]]=v
    if case=="price-mismatch":mutate(3,2001)
    if case=="resource-mismatch":mutate(0,"999999")
    if case=="interval-mismatch":mutate(2,"2030-01-01T12:00:00Z")
    if case=="currency-mismatch":mutate(4,"USD")
    if case=="unknown-action":mutate(5,"pickup")
    if case=="unknown-version":q["version"]="v3"
    if case=="missing-field":del q["record"][f[3]]
    if case=="extra-field":q["record"]["unexpected"]=True
    if case=="naive-time":mutate(1,"2030-01-01T10:00:00")
    if case=="invalid-calendar":mutate(1,"2030-02-30T10:00:00Z")
    if case=="invalid-offset":mutate(1,"2030-01-01T10:00:00+14:01")
    if case=="fractional":mutate(3,2000.5)
    if case=="boolean":mutate(3,True)
    if case=="unsafe-int":mutate(3,9007199254740992)
    if case=="reversed-interval":mutate(2,"2030-01-01T09:00:00Z")
    if case=="zero-length":mutate(2,"2030-01-01T10:00:00Z")
    if case=="empty-resource":mutate(0,"")
    if case=="non-ascii-resource":mutate(0,"é")
    if case=="wrong-type":mutate(0,42)
    if case=="integer-decimal":p["record"][k[3]]=2000.0;q["record"][f[3]]=2000.0
    if case=="tampered-profile":q["profile"]["fields"]["minor"]=f[0]
    return p,q
def raw(req,mode,case,peer):
    s=json.dumps({**req,"mode":mode},separators=(",",":"),ensure_ascii=True)
    f=FIELDS[peer][req["profile"]["version"]]
    if case=="exponent":s=s.replace(f'"{f[3]}":2000',f'"{f[3]}":2e3',1)
    if case=="duplicate-member":s=s.replace(f'"{f[3]}":2000',f'"{f[3]}":999999,"{f[3]}":2000',1)
    return s
