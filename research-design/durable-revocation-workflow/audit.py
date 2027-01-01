"""Audit actual histories, signed resource states, and event counts.
Bearer tokens are deliberately absent; rerun validates actual issuer operations.
"""
import argparse,collections,hashlib,json,statistics,base64,re
from pathlib import Path
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey
import rfc8785
HERE=Path(__file__).resolve().parent
def digest(x):return hashlib.sha256(rfc8785.dumps(x)).hexdigest()
def verify(x,p):
    Ed25519PublicKey.from_public_bytes(bytes.fromhex(p)).verify(bytes.fromhex(x['signature']),rfc8785.dumps(x['body']))
    return x['body']
def audit(out):
    plan=json.loads((HERE/'PLAN.json').read_text())
    rows=json.loads((out/'rows.json').read_text());events=json.loads((out/'activity-events.json').read_text());proxy=json.loads((out/'proxy.json').read_text());hist=json.loads((out/'temporal-history.json').read_text());keys=json.loads((out/'runtime.json').read_text())['keys']
    assert len(rows)==plan['repeats']*(len(plan['modes'])*len(plan['arms'])+1)
    assert len({r['tx'] for r in rows})==len(rows)
    counts={k:collections.Counter() for k in [*plan['arms'],'legacy']};groups=collections.Counter()
    for r in rows:
        tx=r['tx'];c=r['contract'];h=digest(c);a=r['arm'];m=r['mode'];k=counts[a];k['cases']+=1
        g=verify(r['grant'],keys['authority']);assert g['contract']==c and g['token_sha256']==r['token_sha256']
        mr=verify(r['merchant'],keys['merchant']);assert mr=={'kind':'merchant-acceptance','tx':tx,'contract_sha256':h,'grant_sha256':digest(r['grant'])}
        e=[v for v in events if v['tx']==tx];p=[v for v in proxy if v['tx']==tx]
        ir=[v for v in e if v['name']=='issuer-response'];rr=[v for v in e if v['name']=='resource-response'];x=[v for v in e if v['name']=='worker-exit']
        k['issuer_calls']+=len(ir);k['resource_calls']+=len(rr);k['worker_crashes']+=len(x)
        assert all(v['status']==200 and v['token_sha256']==r['token_sha256'] for v in ir)
        assert r['issuer_active_after'] is False
        for v in rr:
            b=verify(v['revocation'],keys['authority']);assert b=={'kind':'revoke','tx':tx,'contract_sha256':h}
            if v['response']['status']==200:
                b=verify(v['response']['body'],keys['resource']);assert b['tx']==tx and b['contract_sha256']==h
        for v in p:
            b=verify(v['forward']['body'],keys['resource']);assert b['tx']==tx and b['contract_sha256']==h
        if a=='legacy':
            assert r['final'] is None and r['state']=='open' and not r['effects'] and len(ir)==1 and not rr and r['process_exits']==[77,0]
            k['unrecovered']+=1;groups[(a,m,'unrecovered')]+=1;continue
        assert r['final']['phase']=='complete'
        b=verify(r['final']['receipt'],keys['resource']);assert b['tx']==tx and b['contract_sha256']==h and b['operation']=='/revoke'
        assert b['result']==('already-consumed' if m=='already-consumed' else 'revoked')
        assert r['state']==('consumed' if m=='already-consumed' else 'revoked')
        assert len(r['effects'])==('already-consumed'==m) and len(r['transitions'])==1
        assert r['transitions'][0][2:]==['open',r['state']]
        b=verify(r['post_consume']['body'],keys['resource']);assert b['result']==('consumed' if m=='already-consumed' else 'blocked') and b['transition_seq'] is None
        k['effect_rows']+=len(r['effects']);k['recovered']+=1;groups[(a,m,'recovered')]+=1
        assert len(ir)==(2 if m=='crash-after-issuer' else 1)
        assert len(rr)==(2 if m in ('crash-after-resource','lost-resource-response') else 1)
        assert len(x)==(1 if m.startswith('crash-') else 0)
        if x:assert x[0]['point']==m and 77 in r['process_exits']
        if m=='lost-resource-response':assert len(p)==2 and p[0]['dropped'] and not p[1]['dropped'];k['lost_response_recovered']+=1
        if m=='duplicate-submit':assert len(r['accepted'])==2;k['duplicate_intent_controls']+=1
        if a=='temporal':
            hst=hist[tx];before=hst['before']['events'];after=hst['after']['events']
            assert before[0]['eventType']=='EVENT_TYPE_WORKFLOW_EXECUTION_STARTED' and after[-1]['eventType']=='EVENT_TYPE_WORKFLOW_EXECUTION_COMPLETED'
            names=[v['activityTaskScheduledEventAttributes']['activityType']['name'] for v in after if v['eventType']=='EVENT_TYPE_ACTIVITY_TASK_SCHEDULED']
            assert names==['issuer_revoke','resource_revoke']
            assert sum(v['eventType']=='EVENT_TYPE_ACTIVITY_TASK_COMPLETED' for v in after)==2
            attempts=[v['activityTaskStartedEventAttributes']['attempt'] for v in after if v['eventType']=='EVENT_TYPE_ACTIVITY_TASK_STARTED']
            assert len(attempts)==2
            if m in ('crash-before-issuer','crash-after-issuer'):assert attempts[0]>=2
            if m in ('crash-after-resource','lost-resource-response'):assert attempts[1]>=2
            assert not any(v['eventType']=='EVENT_TYPE_WORKFLOW_EXECUTION_FAILED' for v in after)
            if r['server_restarted']:assert m=='crash-after-issuer';k['engine_restarts_recovered']+=1
            # Inspect decodable workflow payloads, not just top-level JSON.
            def scan(x):
                if isinstance(x,dict):
                    for key,value in x.items():
                        if key=='data' and isinstance(value,str):
                            try:raw=base64.b64decode(value).decode()
                            except (UnicodeError,ValueError):continue
                            assert not re.search(r'eyJ[A-Za-z0-9_-]+\.[A-Za-z0-9_-]+\.[A-Za-z0-9_-]+',raw),'bearer in workflow history'
                        else:scan(value)
                elif isinstance(x,list):
                    for v in x:scan(v)
            scan(hst)
        else:assert tx not in hist
    metrics={'cases':len(rows),'arms':{a:dict(v) for a,v in counts.items()},'groups':[{'arm':a,'mode':m,'result':r,'count':v} for (a,m,r),v in sorted(groups.items())],'duplicate_effects':0,'post_effective_resource_revoke_effects':0}
    result=json.dumps(metrics,indent=2,sort_keys=True)+'\n';p=out/'metrics.json'
    if p.exists():assert p.read_text()==result
    else:p.write_text(result)
    print(json.dumps(metrics['arms'],indent=2))
    for arm in plan['arms']:print(arm,'median recovery elapsed µs',statistics.median(r['elapsed_us'] for r in rows if r['arm']==arm))
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('out',type=Path);audit(p.parse_args().out)
