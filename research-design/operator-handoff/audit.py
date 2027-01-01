"""Validate public captured artifacts and recompute outcomes; no private keys needed."""
import argparse,collections,hashlib,json,sys,tempfile
from pathlib import Path
from cryptography import x509
from cryptography.hazmat.primitives.serialization import Encoding
from securesystemslib.exceptions import VerificationError
from in_toto.exceptions import SignatureVerificationError
from in_toto.models.metadata import Envelope
from lxml import etree
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1];sys.path.insert(0,str(ROOT/'infrastructure'))
from operator_handoff import key,pub,sha,fingerprint,schemas,NS,linkname
from contract_verifier import digest
def audit(out,schema_dir):
    plan=json.loads((HERE/'PLAN.json').read_text());rows=json.loads((out/'rows.json').read_text());trace=json.loads((out/'trace.json').read_text());xs=schemas(schema_dir)
    expected_keys={(d,r,c) for d in plan['domains'] for r in range(plan['repetitions']) for c in plan['modes']}
    assert {(r['domain'],r['repeat'],r['case']) for r in rows}==expected_keys and len(rows)==len(trace)==len(expected_keys)
    counts=collections.Counter();stats=collections.Counter()
    def verify_link(t,role,k,materials,products):
        name=linkname(role,k);files=t['artifacts'];prefix='response/' if role=='merchant' else 'observed/'
        env=Envelope.from_dict(json.loads(files[prefix+name]));env.verify_signature(pub(k));payload=env.get_payload()
        assert set(payload.materials)==set(materials) and set(payload.products)==set(products)
        bad=[]
        for n,h in {**payload.materials,**payload.products}.items():
            npath=next(p for p in files if p.split('/')[-1]==n)
            if sha(files[npath].encode())!=h['sha256']:bad.append(n)
        return bad
    for row,t in zip(rows,trace):
        assert (row['domain'],row['repeat'],row['case'],row['outcome'])==(t['domain'],t['repeat'],t['case'],t['outcome'])
        files=t['artifacts'];case=t['case'];c=json.loads(files['request/contract.json']);calls=t['calls'];outcome=t['outcome']
        assert all('PRIVATE KEY' not in v and not n.endswith('.key.pem') for n,v in files.items())
        b=json.loads(files['buyerpub/identity.json']);m=json.loads(files['merchantpub/identity.json'])
        assert fingerprint(b)==t['buyer_pin'] and fingerprint(m)==t['merchant_pin']
        for n,i in [('buyer',b),('merchant',m)]:
            cert=x509.load_pem_x509_certificate(files[n+'pub/tls.cert.pem'].encode())
            assert sha(cert.public_bytes(Encoding.DER))==i['tls_sha256']
        keys=[key(b,'owner'),key(b,'witness'),key(m,'merchant')]
        assert len({k.keyid for k in keys})==3 and b['tls_sha256']!=m['tls_sha256']
        layout=Envelope.from_dict(json.loads(files['request/layout.json']));layout.verify_signature(pub(keys[0]))
        assert (layout.get_payload().readme=='agreed-contract:'+digest(c))==(case!='wrong-agreement')
        for n,kind in [('request/order.xml','Order'),('response/response.xml','OrderResponse'),('observed/receipt.xml','ReceiptAdvice')]:
            if n in files:assert xs[kind].validate(etree.fromstring(files[n].encode()));stats['schema_valid']+=1
        if case=='wrong-agreement':
            assert calls[-1]['exit']==2 and 'response/response.xml' not in files and not t['server_log'];stats['agreement_refusals']+=1
        else:
            assert verify_link(t,'merchant',keys[2],['contract.json','order.xml'],['response.xml','claim.json'])==[]
            claim=json.loads(files['response/claim.json']);assert claim['order']==c['order']
        if case=='wrong-public-pin':
            assert calls[-1]['exit']==2 and not t['server_log'];stats['pin_refusals']+=1
        elif case in ('wrong-tls-peer','no-client-credential'):
            assert len(t['server_log'])==1 and 'observed/observation.json' not in files
            if case=='wrong-tls-peer':assert calls[-1]['exit']==3
            else:assert calls[-1]['action']=='unauthenticated-https' and 'error' in calls[-1]
            stats['transport_refusals']+=1
        elif case not in ('provider-only','wrong-agreement'):
            obs=json.loads(files['observed/observation.json']);raw=files['observed/received.json'].encode()
            assert obs['peer_cert_sha256']==m['tls_sha256'] and obs['tls_version']=='TLSv1.3' and obs['transport']=='mtls'
            assert len(t['server_log'])==2
            server=t['server_log'][1];assert server['client_cert_sha256']==b['tls_sha256'] and server['order']==c['order'] and server['http_status']==obs['status']
            stats['authenticated_http_requests']+=1;stats['http_404' if obs['status']==404 else 'http_200']+=1
            if case=='foreign-witness':
                try:verify_link(t,'witness',keys[1],['contract.json','order.xml','response.xml','claim.json'],['observation.json','received.json','receipt.xml'])
                except (VerificationError,SignatureVerificationError):pass
                else:raise AssertionError('foreign signature verified')
            else:
                bad=verify_link(t,'witness',keys[1],['contract.json','order.xml','response.xml','claim.json'],['observation.json','received.json','receipt.xml'])
                assert bad==(['received.json'] if case=='tampered-evidence' else [])
                assert (obs['sha256']==sha(raw))==(case!='tampered-evidence')
            if obs['status']==200:
                assert server['artifact_sha256']==obs['sha256']
                assert (claim['artifact_sha256']==sha(raw))==(case not in ('tampered-evidence','wrong-delivery-bytes'))
            else:assert case=='unavailable-artifact' and raw==b'null'
        assert row['expected']==plan['expected'][case] and outcome==row['expected'],(case,outcome,row['expected'])
        counts[outcome]+=1;stats['false_confirmations']+=outcome=='confirmed' and case!='valid';stats['correct']+=1
    metrics={'cases':len(rows),'outcomes':dict(counts),'observed':dict(stats)}
    v=json.dumps(metrics,indent=2,sort_keys=True)+'\n';p=out/'metrics.json'
    if p.exists():assert p.read_text()==v
    else:p.write_text(v)
    print(metrics)
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('out',type=Path);p.add_argument('--schemas',type=Path,required=True);a=p.parse_args();audit(a.out,a.schemas)
