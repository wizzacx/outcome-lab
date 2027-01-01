"""Recompute signed grant, commitment, resource and outbox observations.
Token bytes intentionally absent; full live replay required for JWT signature verification.
"""
import argparse,collections,datetime,json
from pathlib import Path
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey
import rfc8785,hashlib
HERE=Path(__file__).resolve().parent
def digest(x):return hashlib.sha256(rfc8785.dumps(x)).hexdigest()
def verify(x,p):
    Ed25519PublicKey.from_public_bytes(bytes.fromhex(p)).verify(bytes.fromhex(x['signature']),rfc8785.dumps(x['body']))
    return x['body']
def result(v):
    if not v:return None
    return v.get('state') if 'state' in v else v.get('body',{}).get('result')
def audit(folder,plan):
    rows=json.loads((folder/'rows.json').read_text());proxies=json.loads((folder/'proxy.json').read_text());keys=json.loads((folder/'runtime.json').read_text())['keys'];cfg=json.loads(plan.read_text())
    assert len(rows)==len({(r['repeat'],r['case'],r['arm']) for r in rows})==cfg['repeats']*len(cfg['modes'])*len(cfg['arms'])
    counts={a:collections.Counter() for a in cfg['arms']};groups=collections.Counter();after=duplicate=0
    for r in rows:
        c=r['contract'];tx=c['tx'];h=digest(c);m=r['merchant'];g=r['grant'];case=r['case'];arm=r['arm'];calls={x['name']:x for x in r['calls']};a=counts[arm];a['cases']+=1
        if 'body' in g:
            b=verify(g,keys['authority']);assert b['tx']==tx and b['contract']==c and b['token_sha256']==r['token_sha256']
            v=verify(m,keys['merchant']);assert v=={'kind':'merchant-acceptance','tx':tx,'grant_sha256':digest(g),'contract_sha256':h}
        else:assert case in ('wrong-scope','wrong-audience') and g['state']=='blocked' and m is None
        effect=len(r['effects']);a['effects']+=effect;duplicate+=max(0,effect-1);assert effect<=1
        if effect:assert r['effects']==[[tx,h]] and r['state']=='consumed'
        if r['state']=='revoked':assert not effect
        assert len(r['events'])<=1 and (len(r['events'])==1)==(r['state'] in ('consumed','revoked'))
        if r['events']:assert r['events'][0][2:]==['open',r['state']]
        if r.get('expires_at') and 'token_exp' in r:assert datetime.datetime.fromisoformat(r['expires_at']).timestamp() <= r['token_exp']
        for q in r['calls']:
            body=q.get('body')
            if isinstance(body,dict) and 'signature' in body:
                key=keys['authority'] if q['name']=='grant' else keys['merchant'] if q['name']=='merchant' else keys['resource']
                b=verify(body,key)
                if key==keys['resource']:assert b['tx']==tx and b['contract_sha256']==h
            if isinstance(body,dict) and 'remote' in body and body['remote'] and body['remote'].get('body'):
                b=verify(body['remote']['body'],keys['resource']);assert b['tx']==tx and b['contract_sha256']==h
            if isinstance(body,dict) and body.get('state')=='effective-revoked':assert not effect;after+=effect
        if r['journal']:
            j=r['journal'];v=verify(j['request'],keys['authority']);assert v=={'kind':'revoke','tx':tx,'contract_sha256':h}
            assert j['result'];verify(j['result']['remote']['body'],keys['resource'])
        if case in ('drop-before','lost-after'):
            assert calls['request']['body']['state']=='unresolved' and calls['request']['body']['oauth_status']==200
            x=[p for p in proxies if p['tx']==tx];assert len(x)==2 and x[0]['fault']==case and x[1]['fault']=='pass'
            if case=='drop-before':assert x[0]['forward'] is None
            else:
                b=verify(x[0]['forward']['body'],keys['resource']);assert b['result']=='revoked'
            assert calls['reconcile']['body']['state'] in ('effective-revoked','already-consumed') and calls['reconcile']['body']['issuer_called'] is False
            a['fault_reconciled']+=1;a['initial_unresolved']+=1
            a['post_oauth_revoke_effects']+=effect
        if case=='direct-revocation':
            assert calls['direct-oauth-revoke']['status']==200 and calls['direct-oauth-revoke']['body']['introspection_active'] is False
            a['post_oauth_revoke_effects']+=effect
        if case=='effective-revocation':assert calls['request']['body']['state']=='effective-revoked';a['confirmed_before_consume']+=1
        if case=='duplicate':assert effect==1 and result(calls['consume']['body'])==result(calls['retry-consume']['body'])=='consumed';a['duplicate_reconciled']+=1
        if case in ('expired-while-locked','token-expired-while-locked'):
            assert 'lock-wait-observed' in calls and calls['consume']['body']['reason']=='lease-expired'
            if case=='token-expired-while-locked':assert calls['lease-expired-before-lock-release']['wall_clock']>=r['token_exp'];a['actual_token_expiry_denied']+=1
            else:a['short_lease_expiry_denied']+=1
        if case=='issuer-outage':assert 'issuer-process-stopped' in calls;a['outage_effects']+=effect;a['outage_unresolved']+=result(calls['consume']['body'])=='unresolved'
        expected=(case in ('valid','duplicate') or (arm=='lease' and case in ('direct-revocation','drop-before','issuer-outage')))
        assert bool(effect)==expected,(tx,case,effect)
        groups[(case,arm,'effect' if effect else 'no-effect')]+=1
    assert not after and not duplicate
    metrics={'cases':len(rows),'duplicate_effects':duplicate,'after_effective_revoke_effects':after,'arms':{a:dict(v) for a,v in counts.items()},'groups':[{'case':k[0],'arm':k[1],'outcome':k[2],'count':v} for k,v in sorted(groups.items())]}
    p=folder/'metrics.json';v=json.dumps(metrics,indent=2,sort_keys=True)+'\n'
    if p.exists():assert p.read_text()==v
    else:p.write_text(v)
    print(json.dumps(metrics['arms'],indent=2))
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('folder',type=Path);p.add_argument('--plan',type=Path,default=HERE/'PLAN.json');a=p.parse_args();audit(a.folder,a.plan)
