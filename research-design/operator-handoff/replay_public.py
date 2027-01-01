"""Re-appraise archived public-only artifacts while their agreed layouts remain current.
No role directories, private keys, delivery server, certificates' private keys or network.
"""
import argparse,json,subprocess,sys,tempfile,time
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1];CLI=ROOT/'infrastructure/operator_handoff.py'
def run(folder,schemas,output):
    rows=[]
    for t in json.loads((folder/'trace.json').read_text()):
        if t['outcome']=='trust-refused':continue
        with tempfile.TemporaryDirectory() as td:
            p=Path(td)
            for n,v in t['artifacts'].items():
                directory,name=n.split('/')
                assert directory in ('buyerpub','merchantpub','roguepub','request','response','observed') and '/' not in name and 'key.pem' not in name and 'PRIVATE KEY' not in v
                (p/directory).mkdir(exist_ok=True);(p/n).write_text(v)
            args=[sys.executable,str(CLI),'verify','--buyer',str(p/'buyerpub'),'--merchant',str(p/'merchantpub'),'--buyer-pin',t['buyer_pin'],'--merchant-pin',t['merchant_pin'],'--schemas',str(schemas),'--request',str(p/'request'),'--response',str(p/'response')]
            if (p/'observed').exists():args+=['--observed',str(p/'observed')]
            z=subprocess.run(args,capture_output=True,text=True,cwd=p,timeout=30);assert z.returncode==0,(z.stdout,z.stderr)
            actual=json.loads(z.stdout)['outcome'];expected='unknown' if t['outcome']=='transport-refused' else t['outcome']
            assert actual==expected,(t['case'],actual,expected)
            rows.append({'case':t['case'],'domain':t['domain'],'repeat':t['repeat'],'expected':expected,'actual':actual})
    output.write_text(json.dumps({'cases':len(rows),'correct':sum(r['actual']==r['expected'] for r in rows),'rows':rows},indent=2,sort_keys=True)+'\n')
    print('Public-only fresh appraisal:',len(rows),'/',len(rows))
if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('folder',type=Path);ap.add_argument('--schemas',type=Path,required=True);ap.add_argument('--output',type=Path,required=True);a=ap.parse_args();run(a.folder,a.schemas.resolve(),a.output)
