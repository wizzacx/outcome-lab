"""Fixed synthetic role input variants; labels live separately in PLAN.json."""
import datetime as dt
from copy import deepcopy
UTC=dt.timezone.utc
CROSSWALK={'version':1,'entries':[
    {'variant':v,'role':r,'alias':a,'asset':f'urn:oc:asset:{"compressor-7" if v=="A" else "lift-2"}'}
    for v,r,a in [('A','buyer','ac-17'),('A','merchant','stk-447'),('B','buyer','R-20'),('B','merchant','LV-002')]
]}
def sources(v,revision):
    # Two equivalent absolute intervals represented differently. Schema version 2
    # renames/restructures fields; revision 3 changes the agreed interval.
    base=dt.datetime(2030,6,1 if v=='A' else 2,14,0,tzinfo=UTC)
    if revision==3:base+=dt.timedelta(hours=2)
    end=base+dt.timedelta(hours=1)
    offset=dt.timezone(dt.timedelta(hours=-4 if v=='A' else 5,minutes=0 if v=='A' else 30))
    st,en=base.astimezone(offset).isoformat(),end.astimezone(offset).isoformat()
    se,ee=int(base.timestamp()),int(end.timestamp())
    ver=1 if revision==1 else 2
    b={'variant':v,'role':'buyer','schema_version':ver}
    m={'variant':v,'role':'merchant','schema_version':ver}
    if v=='A':
        b['request']={('equipment' if ver==1 else 'assetRef'):'ac-17','window':{'from':st,'until':en}}
        m['inventory']={'sku':'stk-447'}
        if ver==1:m.update(start_s=se,end_s=ee)
        else:m['window']={'startEpoch':se,'endEpoch':ee}
    else:
        b.update({('asset_id' if ver==1 else 'equipment_id'):'R-20','booking':{'times':[se,ee]}})
        m['reservation']={'resource':{'code':'LV-002'},('period' if ver==1 else 'slot'):{('begin' if ver==1 else 'opens'):st,('end' if ver==1 else 'closes'):en}}
    return b,m
def challenge(v,case):
    r=2 if case=='stale-mapping' else 1
    b,m=sources(v,r);cross=deepcopy(CROSSWALK)
    if case=='ambiguous-buyer':
        e=next(x for x in cross['entries'] if x['variant']==v and x['role']=='buyer');cross['entries'].append({**e,'asset':'urn:oc:asset:other'})
    elif case=='missing-merchant':
        cross['entries']=[x for x in cross['entries'] if not(x['variant']==v and x['role']=='merchant')]
    elif case=='invalid-time':
        if v=='A':b['request']['window']['from']='2030-06-01T10:00:00'
        else:b['booking']['times'][0]='2030-06-02T14:00:00'
    elif case=='window-mismatch':
        if v=='A':m['start_s']+=60
        else:m['reservation']['period']['begin']=(dt.datetime.fromisoformat(m['reservation']['period']['begin'])+dt.timedelta(minutes=1)).isoformat()
    return b,m,cross
