"""Unscored, reviewer-only end-to-end packet smoke using synthetic reference answers.
This is NOT an operator-effort experiment and does not expose answers to participants.
"""
import argparse,contextlib,json,shutil,subprocess,sys,tempfile
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[2]
def load(p):return json.loads(p.read_text())
def main(a):
    check=[];review=a.packet/'reviewer-only'
    for variant,arm in [('C','manual'),('D','compiled')]:
      with contextlib.ExitStack() as stack:
        base=Path(stack.enter_context(tempfile.TemporaryDirectory()))
        scripts={}
        ref=load(review/f'{variant}-reference-mappings.json')
        for role in ('buyer','merchant','reviewer'):
          # The actual extension derives the repo root from its location.
          p=Path(stack.enter_context(tempfile.TemporaryDirectory(dir=ROOT/'research-design')))
          shutil.copyfile(HERE.parent/'handoff.py',p/'handoff.py')
          shutil.copyfile(HERE/'starter_mapping.py',p/'mapping.py')
          own={k:v for k,v in ref.items() if k.split('-')[1]==role} if role!='reviewer' else {}
          (p/'mapping.json').write_text(json.dumps(own if arm=='compiled' else {}))
          if arm=='manual' and role!='reviewer':
            text=(p/'mapping.py').read_text();start=text.index('def manual(');end=text.index('def compiled(',start);body='def manual(src, variant, role, version):\n'
            for key,q in own.items():
                vals=[]
                for k in ('alias','start','end'):
                    vals.append('src'+''.join('['+repr(x)+']' for x in q[k].split('/')[1:]))
                body+=f'    if (variant,role,version)==({variant!r},{role!r},{int(key[-1])}):return '+','.join(vals)+','+repr(q['codec'])+'\n'
            body+="    raise Hold('unmapped source')\n"
            (p/'mapping.py').write_text(text[:start]+body+text[end:])
          scripts[role]=p/'handoff.py'
        def call(role,verb,*opts):
            q=subprocess.run([sys.executable,str(scripts[role]),verb,*map(str,opts)],capture_output=True,text=True,timeout=30)
            try:r=json.loads(q.stdout.strip().splitlines()[-1])
            except (IndexError,ValueError):raise AssertionError((role,verb,q.returncode)) from None
            assert q.returncode==0,(role,verb,q.returncode,r);return r
        pins={r:call(r,'init','--role',r,'--host','localhost','--private',base/r,'--public',base/(r+'pub'))['fingerprint'] for r in ('buyer','merchant')}
        bopt=['--private',base/'buyer','--peer',base/'merchantpub','--pin',pins['merchant'],'--schemas',a.schemas]
        mopt=['--private',base/'merchant','--peer',base/'buyerpub','--pin',pins['buyer'],'--schemas',a.schemas]
        vopt=['--buyer',base/'buyerpub','--merchant',base/'merchantpub','--buyer-pin',pins['buyer'],'--merchant-pin',pins['merchant'],'--schemas',a.schemas]
        prior=None
        for stage in (1,2,3):
            folder=base/f'stage{stage}';folder.mkdir()
            opts={}
            for role in ('buyer','merchant'):
                pack=a.packet/variant/role/f'round-{stage}'
                opts[role]=['--source',pack/'source.json','--crosswalk',pack/'crosswalk.json','--arm',arm]
                call(role,'map',*opts[role],'--role',role,'--out',folder/(role+'proposal.json'))
            parents=['--prior-request',prior/'request','--prior-response',prior/'response'] if prior else []
            call('buyer','request',*bopt,*opts['buyer'],'--merchant-proposal',folder/'merchantproposal.json','--family','packet-'+variant,'--revision',stage,'--out',folder/'request',*parents)
            call('merchant','accept',*mopt,*opts['merchant'],'--request',folder/'request','--out',folder/'response','--delivery',folder/'delivery',*parents)
            p=subprocess.Popen([sys.executable,str(scripts['merchant']),'serve',*map(str,['--private',base/'merchant','--peer',base/'buyerpub','--pin',pins['buyer'],'--delivery',folder/'delivery','--order',f'packet-{variant}-r{stage}'])],stdout=subprocess.PIPE,stderr=subprocess.DEVNULL,text=True)
            try:
                info=json.loads(p.stdout.readline());obs=call('buyer','observe',*bopt,'--request',folder/'request','--response',folder/'response','--out',folder/'observed','--url',f"https://localhost:{info['port']}")
                assert obs['http_status']==200 and obs['tls_version']=='TLSv1.3';p.stdout.readline()
            finally:p.terminate();p.wait(timeout=5);p.stdout.close()
            verdict=call('reviewer','verify',*vopt,'--request',folder/'request','--response',folder/'response','--observed',folder/'observed',*parents)
            assert verdict['outcome']=='confirmed';check.append({'variant':variant,'arm':arm,'round':stage,'http':obs['http_status'],'tls':obs['tls_version'],'outcome':verdict['outcome']});prior=folder
            print(check[-1],flush=True)
    a.output.write_text(json.dumps({'unscored':True,'human_participants':0,'cases':check},indent=2,sort_keys=True)+'\n')
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('packet',type=Path);p.add_argument('--schemas',type=Path,required=True);p.add_argument('--output',type=Path,required=True);main(p.parse_args())
