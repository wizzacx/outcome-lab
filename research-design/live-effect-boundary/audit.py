"""Independent recomputation of recorded local effect/binding histories, not offline proof of Hydra JWT validity."""
import base64,collections,hashlib,json,sys
from pathlib import Path
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey
from canonical_contract import canonical,digest
import jwt
def sha(x):return hashlib.sha256(x.encode()).hexdigest()
def audit(path):
    rows=json.loads((path/'rows.json').read_text());wire=json.loads((path/'http.json').read_text());rt=json.loads((path/'runtime.json').read_text())
    pub={r:Ed25519PublicKey.from_public_bytes(bytes.fromhex(rt[r+'_public_key'])) for r in ('authority','merchant','resource')}
    by={w['name']:w for w in wire};assert len(by)==len(wire) or all(x['name']=='ready' for x in wire if sum(w['name']==x['name'] for w in wire)>1)
    counts=collections.Counter();seen=set()
    for x in rows:
        c=x['contract'];tx=c['transaction'];mode=x['mode'];arm=x['arm'];events=x['events']
        assert tx not in seen;seen.add(tx)
        assert events['lock_request_ns']<=events['lock_acquired_ns']
        g=x.get('synthetic_signed_grant');r=x.get('synthetic_signed_receipt')
        if g is not None:
            assert sha(g)==x['grant_sha256'] and sha(r)==x['receipt_sha256']
            gval=jwt.decode(g,pub['authority'],algorithms=['EdDSA'],issuer='https://authority.example.invalid',audience='https://merchant.example.invalid',options={'verify_exp':False,'verify_iat':False,'verify_nbf':False})
            assert gval['authorization_details'][0]['terms_sha256']==digest(c) and gval['authorization_details'][0]['identifier']==tx
            assert c['price_minor']<=gval['authorization_details'][0]['max_minor'] and c['currency']==gval['authorization_details'][0]['currency'] and 'execute' in gval['authorization_details'][0]['actions']
            assert (gval['live_token_sha256']!=x['token_sha256'])==(mode=='substituted-token')
            if r:
                rvalue=jwt.decode(r,pub['merchant'],algorithms=['EdDSA'],issuer='https://merchant.example.invalid/commitment',audience='https://merchant.example.invalid',options={'verify_exp':False,'verify_iat':False,'verify_nbf':False})
                assert rvalue['contract_sha256']==digest(c) and rvalue['grant_sha256']==sha(g) and rvalue['transaction']==tx
            else:assert mode=='missing-commitment'
        if x['persisted']:
            b=x['resource_readback']['body'];s=x['resource_readback']['signature'];pub['resource'].verify(bytes.fromhex(s),canonical(b))
            assert b=={'tx':tx,'resource':c['resource'],'contract':digest(c),'grant_hash':x['grant_sha256'],'receipt_hash':x['receipt_sha256'],'live_token_hash':x['token_sha256']}
            assert events['authority_checked_ns']<=events['insert_ns']<=events['committed_ns'] and x['decision']=='reserved'
        else:assert x['resource_readback'] is None and x['decision'] in ('blocked','unresolved')
        if mode=='revoked-while-waiting':
            rev=by[tx+'-revoke'];assert rev['status']==200 and rev['token_sha256']==x['token_sha256']
            assert events['lock_request_ns']<=events['observed_waiting_ns']<=rev['start_ns']<=rev['end_ns']<=events['revocation_return_ns']<=events['lock_acquired_ns']
        if mode=='revoked-before-entry':
            rev=by[tx+'-revoke'];assert rev['status']==200 and rev['token_sha256']==x['token_sha256']
            assert rev['end_ns']<=events['revocation_return_ns']<=events['lock_request_ns']
        if mode=='revoked-after-check-before-write':
            rev=by[tx+'-after-check-revoke'];assert rev['status']==200 and rev['token_sha256']==x['token_sha256']
            assert events['authority_checked_ns']<=rev['start_ns']<=rev['end_ns']<=events['revoked_before_insert_ns']<=events['insert_ns']
        if arm=='live' and mode not in ('missing-commitment','wrong-scope','wrong-audience','substituted-token'):
            v=by[tx+'-introspect'];assert v['token_sha256']==x['token_sha256'] and events['lock_acquired_ns']<=v['start_ns']<=v['end_ns']<=events['authority_checked_ns']
            if v['status']==200:
                b=json.loads(v['response_sanitized'])
                if b['active']:
                    assert b['client_id']==b['sub']=='lab-machine-client' and 'reserve' in b['scope'].split() and 'urn:outcome-lab:resource' in b['aud'];assert x['persisted']
                else:assert not x['persisted'] and x['decision']=='blocked'
            else:assert not x['persisted'] and x['decision']=='unresolved'
        counts[mode,arm,x['decision']]+=1
    assert len(rows)==36 and len(seen)==36
    out={'cases':len(seen),'effects':sum(x['persisted'] for x in rows),'groups': [{'mode':mode,'arm':arm,'decision':decision,'count':n} for (mode,arm,decision),n in sorted(counts.items())], 'signed_readbacks':sum(x['resource_readback'] is not None for x in rows),'exact_local_grant_receipt_signatures_recomputed':all(x.get('synthetic_signed_grant') for x in rows),'bearer_token_signature_recomputed':False}
    return out
if __name__=='__main__':print(json.dumps(audit(Path(sys.argv[1])),indent=2))
