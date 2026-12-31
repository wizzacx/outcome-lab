import argparse,json
from pathlib import Path
p=argparse.ArgumentParser();p.add_argument('--odrl-broad',type=Path);p.add_argument('--odrl-narrow',type=Path);p.add_argument('--scitt',type=Path);p.add_argument('--ubl',type=Path);a=p.parse_args()
if a.odrl_broad and a.odrl_narrow:
    for path,broad in ((a.odrl_broad,True),(a.odrl_narrow,False)):
        r=json.loads((path/'odrl-results.json').read_text());assert len(r)==10
        expected={'match':True,'wrong_party':False,'wrong_asset':False,'wrong_action':broad,'unproven_payment_duty':True}
        assert all(x.get('active')==expected[x['case']] for x in r),[(x['case'],x.get('active'),x.get('error')) for x in r]
    print('ODRL pinned implementation behavior reproduced (including unsupported duty).')
if a.scitt:
    r=json.loads((a.scitt/'scitt-results.json').read_text());assert r['duplicate_payload_other_signer_status']==400 and len(r['rows'])==3 and all(x['receipt_signature_valid'] and not x['tampered_payload_receipt_valid'] for x in r['rows'])
    print('All three SCITT receipts verified; tampering rejected; conflicting claim inclusion retained.')
if a.ubl:
    r=json.loads((a.ubl/'ubl-results.json').read_text());assert len(r)==12 and sum(len(x['documents']) for x in r)==30 and all(d['schema_valid'] for x in r for d in x['documents'])
    print('All 30 UBL documents structurally valid, including unbound claims.')
