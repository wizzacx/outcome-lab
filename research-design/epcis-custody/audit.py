"""Fresh public-only reappraisal reconstructed from exact archived artifacts."""
import argparse,json,tempfile
from pathlib import Path
from securesystemslib.signer import SSlibKey
from in_toto.models.metadata import Envelope
from run import Schemas,appraise,PLAN,metrics,write
def key(d):
    return SSlibKey.from_dict(d['keyid'],{k:v for k,v in d.items() if k!='keyid'})
def run(folder,s):
    trace=json.loads((folder/'trace.json').read_text());rows=json.loads((folder/'rows.json').read_text());record=[]
    assert {(r['case'],r['arm']) for r in rows}=={(c,a) for c in PLAN['cases'] for a in PLAN['arms']}
    assert len(trace)==len(rows)
    for t,r in zip(trace,rows):
        with tempfile.TemporaryDirectory() as td:
            b=Path(td);f=b/'files';links=b/'links';f.mkdir();links.mkdir()
            for n,v in t['artifacts'].items():(f/n).write_text(v)
            for n,v in t['links'].items():Envelope.from_dict(v).dump(str(links/n))
            k={k:key(v) for k,v in t['keys'].items()}
            d,ubl,epcis=appraise(t['contract'],t['arm'],f,Envelope.from_dict(t['layout']),k['owner'],k['merchant'],k['witness'],links,s)
        assert d==r['decision'] and ubl==r['ubl'] and {k:v for k,v in epcis.items() if k!='shacl_report'}==r['epcis'],(t['case'],t['arm'],d)
        record.append({'case':t['case'],'arm':t['arm'],'decision':d})
    assert metrics(rows)==json.loads((folder/'metrics.json').read_text())
    return {'decisions_replayed':len(record),'rows':record,'scope':'Public-only reappraisal while synthetic layout unexpired; not live authorization or independent implementation.'}
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('folder',type=Path);p.add_argument('--epcis',type=Path,required=True);p.add_argument('--ubl',type=Path,required=True);a=p.parse_args();r=run(a.folder,Schemas(a.epcis,a.ubl));write(a.folder/'public-replay.json',r);print(r['decisions_replayed'])
