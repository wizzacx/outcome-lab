"""Read published observations, recompute stable metrics, validate raw signatures and schemas.
Archived signatures are checked for authenticity, not current unexpired authorization.
Fresh run is required for complete live in-toto verification.
"""
import argparse,collections,hashlib,json,statistics
from pathlib import Path
from lxml import etree
from in_toto.models.metadata import Envelope
HERE=Path(__file__).resolve().parent
def run(folder,schema_dir,plan):
    rows=json.loads((folder/'rows.json').read_text());trace=json.loads((folder/'trace.json').read_text());metrics=json.loads((folder/'metrics.json').read_text());cfg=json.loads(plan.read_text())
    schemas={k:etree.XMLSchema(etree.parse(str(schema_dir/f'UBL-{k}-2.5.xsd'))) for k in ('Order','OrderResponse','ReceiptAdvice')}
    keys={(x['domain'],x['repeat'],x['case']) for x in trace}
    assert keys=={(d,r,c) for d in cfg['domains'] for r in range(cfg['repetitions_per_case_domain']) for c in cfg['cases']}
    out={'cases':len(trace),'schema_valid':0,'schema_total':0,'arms':{}}
    records=[]
    for t in trace:
        c=t['case'];files=t['artifacts'];k=t['keys'];assert len({v['keyid'] for v in k.values()})==3
        docs={n:schemas[typ].validate(etree.fromstring(files[n].encode())) for n,typ in (('order.xml','Order'),('response.xml','OrderResponse'),('receipt.xml','ReceiptAdvice')) if n in files}
        assert docs==t['schemas'];out['schema_valid']+=sum(docs.values());out['schema_total']+=len(docs)
        assert t['layouts']['manual']==t['layouts']['compiled']
        for value in t['layouts'].values():Envelope.from_dict(value).verify_signature(k['owner'])
        for name,value in t['links'].items():
            signer=k['merchant'] if name.startswith('merchant.') or c=='wrong-witness' else k['witness']
            env=Envelope.from_dict(value);env.verify_signature(signer)
            payload=env.get_payload();bad=[]
            for n,h in (payload.materials|payload.products).items():
                if hashlib.sha256(files[n].encode()).hexdigest()!=h['sha256']:bad.append(n)
            assert set(bad)==({'received.json'} if c=='tampered' and name.startswith('witness.') else set())
        if c in ('not-due','canceled','provider-only'):
            assert not t['http'] and len(t['links'])==1 and 'receipt.xml' not in files
        else:
            assert len(t['links'])==2 and len(t['http'])==1
            assert (' 404 ' if c=='no-show' else ' 200 ') in t['http'][0]
            obs=json.loads(files['observation.json']);assert obs['status']==(404 if c=='no-show' else 200)
            assert (obs['sha256']!=hashlib.sha256(files['received.json'].encode()).hexdigest())==(c=='tampered')
        for arm,v in t['decisions'].items():
            records.append({'domain':t['domain'],'repeat':t['repeat'],'case':c,'expected':cfg['cases'][c],'arm':arm,'decision':v['decision']})
    assert sorted(records,key=lambda x:(x['domain'],x['repeat'],x['case'],x['arm']))==sorted(rows,key=lambda x:(x['domain'],x['repeat'],x['case'],x['arm']))
    for arm in cfg['arms']:
        r=[x for x in rows if x['arm']==arm];out['arms'][arm]={'decisions':len(r),'correct':sum(x['decision']==x['expected'] for x in r),'false_confirmations':sum(x['decision']=='confirmed' and x['expected']!='confirmed' for x in r),'counts':{k:sum(x['decision']==k for x in r) for k in sorted(set(x['expected'] for x in r))}}
    assert out==metrics
    assert all(x['correct']==x['decisions'] and x['false_confirmations']==0 for x in out['arms'].values())
    print(folder.name,out)
    for arm in cfg['arms']:
        d=[x['decisions'][arm] for x in trace];print(arm,'median policy bytes',statistics.median(x['policy_bytes'] for x in d),'median verification us',statistics.median(x['elapsed_us'] for x in d),'median total wire bytes',statistics.median(x['policy_bytes']+x['artifact_bytes']+x['link_bytes'] for x in d))
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('folder',type=Path);p.add_argument('--schemas',type=Path,required=True);p.add_argument('--plan',type=Path,default=HERE/'PLAN.json');a=p.parse_args();run(a.folder,a.schemas,a.plan)
