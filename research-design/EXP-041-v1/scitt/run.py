"""Exercise actual Scittles REST handlers via in-process ASGI transport.
The transparency database is separate from the merchant/effect ledger.
These fixture claims are not authority or evidence that a service occurred.
"""
import argparse,asyncio,hashlib,json,tempfile
from pathlib import Path
from httpx import AsyncClient,ASGITransport
from pycose.messages import Sign1Message
from pycose.headers import Algorithm
from pycose.keys.ec2 import EC2Key
from pycose.keys.curves import P256
from src.core.receipts import ReceiptGenerator
from src.storage.sqlite_store import SQLiteStore
from src.api.endpoints import TransparencyServiceAPI
def h(b):return hashlib.sha256(b).digest()
def pub(k):return EC2Key(crv=P256,x=k.x,y=k.y)
def sign(p,k):
    m=Sign1Message(phdr={Algorithm:-7},payload=p);m.key=k;return m.encode()
def signature(raw,k,root=None):
    try:
        m=Sign1Message.decode(raw);m.key=k;return m.verify_signature(detached_payload=root)
    except Exception:return False
def root_from(p,proof):
    x=h(b'\x00'+h(p));i=proof['leaf_index'];n=proof['tree_size'];path=iter(proof['proof'])
    while n>1:
        if not (i==n-1 and n%2==1):
            sibling=next(path);x=h(b'\x01'+(sibling+x if i%2 else x+sibling))
        i//=2;n=(n+1)//2
    assert next(path,None) is None;return x
async def run(output):
    with tempfile.TemporaryDirectory() as td:
        s=SQLiteStore(str(Path(td)/'log.db'));await s.initialize()
        try:
            ts=ReceiptGenerator.generate_signing_key();issuer=ReceiptGenerator.generate_signing_key();other=ReceiptGenerator.generate_signing_key()
            service=TransparencyServiceAPI(storage=s,receipt_generator=ReceiptGenerator(ts,'https://transparency.example.invalid'),service_url='https://transparency.example.invalid')
            claims=[{'transaction':'tx-1','kind':'commitment','grant':'A'},
                    {'transaction':'tx-1','kind':'commitment','grant':'B'},
                    {'transaction':'tx-1','kind':'fulfillment-claim','status':'met','evidence':'absent'}]
            rows=[]
            async with AsyncClient(transport=ASGITransport(app=service.app),base_url='http://local') as c:
                config=await c.get('/.well-known/transparency-configuration');assert config.status_code==200
                for claim in claims:
                    payload=json.dumps(claim,sort_keys=True,separators=(',',':')).encode()
                    raw=sign(payload,issuer)
                    r=await c.post('/entries',content=raw,headers={'Content-Type':'application/cose'})
                    assert r.status_code==201,r.text
                    rows.append({'claim':claim,'payload_hex':payload.hex(),'statement_hex':raw.hex(),'entry_id':r.headers['Location'].split('/')[-1],'registration_status':r.status_code})
                duplicate=await c.post('/entries',content=sign(bytes.fromhex(rows[0]['payload_hex']),other))
                for row in rows:
                    entry=row['entry_id'];p=bytes.fromhex(row['payload_hex']);raw=bytes.fromhex(row['statement_hex'])
                    receipt=await c.get('/entries/'+entry);observed=await c.get('/signed-statements/'+entry)
                    assert receipt.status_code==observed.status_code==200
                    parsed=ReceiptGenerator.parse_receipt(receipt.content)
                    proof=parsed['inclusion_proofs'][0];root=root_from(p,proof)
                    row.update({'receipt_hex':receipt.content.hex(),'returned_original':observed.content==raw,
                      'issuer_signature_valid':signature(raw,pub(issuer)),'receipt_signature_valid':signature(receipt.content,pub(ts),root),
                      'tampered_payload_receipt_valid':signature(receipt.content,pub(ts),root_from(p+b'!',proof)),
                      'leaf_index':proof['leaf_index'],'tree_size':proof['tree_size'],'root_hex':root.hex(),'proof_hex':[x.hex() for x in proof['proof']]})
                assert all(x['issuer_signature_valid'] and x['receipt_signature_valid'] and x['returned_original'] and not x['tampered_payload_receipt_valid'] for x in rows)
                assert len({x['root_hex'] for x in rows})==1
        finally:
            await s.close()
        result={'rows':rows,'duplicate_payload_other_signer_status':duplicate.status_code,'issuer_public':{'x':issuer.x.hex(),'y':issuer.y.hex()},'transparency_public':{'x':ts.x.hex(),'y':ts.y.hex()},'scope':'Local ASGI API, separate transparency storage, synthetic signed claims; no organizational independence, actual truth or full conformance.'}
        output.mkdir();(output/'scitt-results.json').write_text(json.dumps(result,indent=2)+'\n')
        print('signed claims included and verified',len(rows),'conflicting commitments accepted',sum(x['claim']['kind']=='commitment' for x in rows),'duplicate payload other signer',duplicate.status_code,'tampered proof accepted',sum(x['tampered_payload_receipt_valid'] for x in rows))
if __name__=='__main__':
    a=argparse.ArgumentParser();a.add_argument('--output',type=Path,required=True);asyncio.run(run(a.parse_args().output))
