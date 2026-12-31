"""Retrospective assessment replay from signed EXP-039 bundles."""
import argparse,base64,json,sys,tempfile
from pathlib import Path
ROOT=Path(__file__).resolve().parents[3];sys.path.insert(0,str(ROOT/'infrastructure'))
from assess_bundle import assess
from contract_verifier import canonical
def main():
 p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);p.add_argument('--trace',type=Path,default=ROOT/'experiments/EXP-039-v1/contract-trace.json');a=p.parse_args()
 r=json.loads(a.trace.read_text());rows=[]
 for c in r['cases']:
    with tempfile.TemporaryDirectory() as td:
      d=Path(td);lay=c['layouts']['contract-compiled-in-toto'];accepted={'contract':c['contract'],'keys':c['keys'],'expiry':json.loads(base64.b64decode(lay['payload']))['expires']}
      (d/'layout.json').write_text(json.dumps(lay))
      for name,x in c['links'].items():(d/name).write_text(json.dumps(x))
      for name,x in c['observed_files'].items():(d/name).write_bytes(canonical(x))
      got=assess(accepted,d);rows.append({'condition':c['condition'],'repeat':c['repeat'],'case':c['case'],'assessment':got})
 a.output.mkdir();(a.output/'assessment-results.json').write_text(json.dumps(rows,indent=2)+'\n')
 import collections
 print(collections.Counter(tuple(x['assessment'][k] for k in ('enforcement','evidence_binding','fulfillment','witness_claim')) for x in rows))
if __name__=='__main__':main()
