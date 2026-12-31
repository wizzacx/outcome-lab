import sys,json
from pathlib import Path
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/"EXP-044-v1"))
from fixture import make,FIELDS
PEERS=("python","node");VERSIONS=("v1","v2")
CASES=("equal","integer-decimal","exponent","precision-trap","fractional","unsafe-int","boolean","duplicate-member","escaped-duplicate","unknown-action","currency","price-mismatch","resource-mismatch","invalid-calendar","invalid-offset","naive-time","missing-field","extra-field")
VALID={"equal","integer-decimal","exponent"}
def requests(a,b,side,case,idx):
    out=[]
    for peer,v in zip(PEERS,(a,b)):
        req=make(peer,v,str(10000+idx),peer=="python");r=req["record"];f=FIELDS[peer][v]
        if peer==side:
            if case=="fractional":r[f[3]]=2000.25
            elif case=="unsafe-int":r[f[3]]=9007199254740992
            elif case=="boolean":r[f[3]]=True
            elif case=="unknown-action":r[f[5]]="pickup"
            elif case=="currency":r[f[4]]="USD"
            elif case=="price-mismatch":r[f[3]]=2001
            elif case=="resource-mismatch":r[f[0]]="different"
            elif case=="invalid-calendar":r[f[1]]="2030-02-30T10:00:00Z"
            elif case=="invalid-offset":r[f[1]]="2030-01-01T10:00:00+14:01"
            elif case=="naive-time":r[f[1]]="2030-01-01T10:00:00"
            elif case=="missing-field":del r[f[3]]
            elif case=="extra-field":r["unexpected"]=True
        raw=json.dumps({**req,"mode":"direct"},separators=(",",":"))
        if peer==side:
            orig=f'"{f[3]}":2000'
            if case=="integer-decimal":raw=raw.replace(orig,f'"{f[3]}":2000.0')
            elif case=="exponent":raw=raw.replace(orig,f'"{f[3]}":2e3')
            elif case=="precision-trap":raw=raw.replace(orig,f'"{f[3]}":2000.00000000000000000000001')
            elif case=="duplicate-member":raw=raw.replace(orig,f'"{f[3]}":999999,{orig}')
            elif case=="escaped-duplicate":
                esc="\\u%04x"%ord(f[3][0])+f[3][1:]
                raw=raw.replace(orig,f'"{esc}":999999,{orig}')
        out.append(raw)
    return out
def mode(raw,m):
    # Mode is a fixed known string, not financial data.
    return raw.replace('"mode":"direct"',f'"mode":"{m}"')
