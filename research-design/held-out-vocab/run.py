"""Run the frozen local extension bench; no participant or human-time measurement."""
import argparse,copy,datetime as dt,hashlib,importlib.metadata,json,platform,shutil,subprocess,sys,tempfile,time
from pathlib import Path
from in_toto.models.metadata import Envelope
from lxml import etree
import handoff as x
from fixtures import sources,challenge,CROSSWALK
h=x.h;HERE=Path(__file__).resolve().parent;CLI=HERE/'handoff.py';PLAN=json.loads((HERE/'PLAN.json').read_text())
def wr(p,v):p.write_text(json.dumps(v,sort_keys=True,indent=2)+'\n')
def snap(root,folders):
    files={}
    for n,p in folders.items():
        if p.exists():
            for f in p.iterdir():
                assert f.is_file() and '.key.' not in f.name
                s=f.read_text();assert 'PRIVATE KEY' not in s
                files[n+'/'+f.name]=s
    return files
def run(a):
    rows=[];trace=[];groups=[]
    for v in PLAN['variants']:
      for arm in PLAN['arms']:
       with tempfile.TemporaryDirectory() as td:
        base=Path(td);calls=[]
        def invoke(verb,*args):
            t=time.monotonic_ns();p=subprocess.run([sys.executable,str(CLI),verb,*map(str,args)],capture_output=True,text=True,timeout=30)
            try:result=json.loads(p.stdout.strip().splitlines()[-1])
            except (ValueError,IndexError):raise RuntimeError(f'{verb} failed without JSON (exit {p.returncode})') from None
            calls.append({'command':verb,'exit':p.returncode,'result':result,'elapsed_us':(time.monotonic_ns()-t)//1000})
            return p.returncode,result
        def init(role,name):
            ec,z=invoke('init','--role',role,'--host','localhost','--private',base/name,'--public',base/(name+'pub'));assert ec==0
            return z['fingerprint']
        bp=init('buyer','buyer');mp=init('merchant','merchant')
        groups.append({'variant':v,'arm':arm,'initialization':calls[:]})
        bopt=['--private',base/'buyer','--peer',base/'merchantpub','--pin',mp,'--schemas',a.schemas]
        mopt=['--private',base/'merchant','--peer',base/'buyerpub','--pin',bp,'--schemas',a.schemas]
        verifyopt=['--buyer',base/'buyerpub','--merchant',base/'merchantpub','--buyer-pin',bp,'--merchant-pin',mp,'--schemas',a.schemas]
        prior=None;initial=None
        for case,want in PLAN['cases'].items():
          # PLAN JSON preserves declared case ordering; initial -> schema -> term.
          calls=[];serverlog=[];p=base/case;p.mkdir();past=None
          if case in ('initial','schema-revision','term-revision'):
            rev={'initial':1,'schema-revision':2,'term-revision':3}[case];b,m=sources(v,rev);cross=copy.deepcopy(CROSSWALK);family=f'{v}-{arm}-chain';past=prior
          elif case=='wrong-parent':
            rev=2;b,m=sources(v,rev);cross=copy.deepcopy(CROSSWALK);family=f'{v}-{arm}-chain';past=initial
          else:
            rev=1;b,m,cross=challenge(v,case);family=f'{v}-{arm}-{case}'
          for name,val in [('buyer-source.json',b),('merchant-source.json',m),('crosswalk.json',cross)]:h.put(p/name,val)
          adapter=['--adapter-version',1] if case=='stale-mapping' else []
          eb,br=invoke('map','--role','buyer','--source',p/'buyer-source.json','--crosswalk',p/'crosswalk.json','--out',p/'buyer-proposal.json','--arm',arm,*adapter)
          em,mr=invoke('map','--role','merchant','--source',p/'merchant-source.json','--crosswalk',p/'crosswalk.json','--out',p/'merchant-proposal.json','--arm',arm)
          parents=['--prior-request',past/'request','--prior-response',past/'response'] if past else []
          req=['--request',p/'request'];res=['--response',p/'response']
          if (eb,em)!=(0,0):
            assert eb in (0,4) and em in (0,4);outcome='held'
          else:
            e,q=invoke('request',*bopt,'--source',p/'buyer-source.json','--crosswalk',p/'crosswalk.json','--merchant-proposal',p/'merchant-proposal.json','--family',family,'--revision',rev,'--out',p/'request','--arm',arm,*parents)
            if e==4:outcome='held'
            else:
              assert e==0,(case,e,q)
              c=h.j(p/'request/contract.json')
              if case=='wrong-parent':
                # Owner deliberately signs a wrong chain link, not just a corrupt signature.
                c={**c,'previous':'0'*64};h.put(p/'request/contract.json',c)
                buyer=h.identity(base/'buyer','buyer');merchant=h.identity(base/'merchantpub','merchant',mp)
                old=Envelope.from_dict(h.j(p/'request/layout.json'))
                l=Envelope.from_signable(x.profile(c,h.key(merchant,'merchant'),h.key(buyer,'witness'),old.get_payload().expires))
                l.create_signature(h.signer(base/'buyer','owner'));l.dump(str(p/'request/layout.json'))
              e,q=invoke('accept',*mopt,'--source',p/'merchant-source.json','--crosswalk',p/'crosswalk.json',*req,'--out',p/'response','--delivery',p/'delivery','--arm',arm,*parents)
              if case=='wrong-parent':
                assert e==2;outcome=q['state']
              else:
                assert e==0,(case,e,q)
                if case=='signed-wrong-window':
                  # Provider controls its own signing key. Construct a different served
                  # reservation and *valid* provider link; witness sees real HTTP bytes.
                  wrong=h.j(p/'delivery/artifact.json')
                  wrong['reservation']['start']=(dt.datetime.fromisoformat(wrong['reservation']['start'].replace('Z','+00:00'))+dt.timedelta(minutes=1)).strftime('%Y-%m-%dT%H:%M:%SZ')
                  h.put(p/'delivery/artifact.json',wrong)
                  with tempfile.TemporaryDirectory() as temp:
                    f=Path(temp);h.copy(p/'request',f,x.M+['layout.json']);h.copy(p/'response',f,x.P)
                    h.put(f/'claim.json',{'order':c['order'],'artifact_sha256':h.sha(h.read(p/'delivery/artifact.json'))})
                    k=h.signer(base/'merchant','merchant');h.attest(f,'merchant',x.M,x.P,k,f)
                    h.copy(f,p/'response',x.P+[h.linkname('merchant',k.public_key)])
                observed=[]
                if case!='provider-only':
                  if case=='missing-delivery':(p/'delivery/artifact.json').unlink()
                  with (p/'server.log').open('w') as log:
                    process=subprocess.Popen([sys.executable,str(CLI),'serve',*map(str,['--private',base/'merchant','--peer',base/'buyerpub','--pin',bp,'--delivery',p/'delivery','--order',c['order']])],stdout=subprocess.PIPE,stderr=log,text=True)
                    try:
                      info=json.loads(process.stdout.readline());serverlog.append({'tls':info['tls']})
                      e,q=invoke('observe',*bopt,*req,*res,'--out',p/'observed','--url',f"https://localhost:{info['port']}")
                      assert e==0,(case,e,q)
                      serverlog.append(json.loads(process.stdout.readline()));observed=['--observed',p/'observed']
                    finally:
                      process.terminate();process.wait(timeout=5);process.stdout.close()
                e,q=invoke('verify',*verifyopt,*req,*res,*observed,*parents);assert e==0,(case,e,q);outcome=q['outcome']
                if case in ('initial','schema-revision','term-revision'):
                    assert outcome=='confirmed';prior=p
                    if case=='initial':initial=p
          folders={'buyerpub':base/'buyerpub','merchantpub':base/'merchantpub','request':p/'request','response':p/'response','observed':p/'observed'}
          if past:folders.update(prior_request=past/'request',prior_response=past/'response')
          evidence=snap(base,folders)
          row={'variant':v,'arm':arm,'case':case,'expected':want,'outcome':outcome,'signed_request':'request/layout.json' in evidence,'signed_acceptance':'response/claim.json' in evidence,'http_status':serverlog[-1].get('http_status') if len(serverlog)>1 else None}
          rows.append(row);trace.append({**row,'sources':{'buyer':b,'merchant':m,'crosswalk':cross},'buyer_pin':bp,'merchant_pin':mp,'calls':calls,'server_log':serverlog,'evidence':evidence})
          print(v,arm,case,outcome,flush=True)
    return rows,trace,groups
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--schemas',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args();start=time.monotonic_ns()
    rows,tr,groups=run(a);a.output.mkdir()
    wr(a.output/'rows.json',rows);wr(a.output/'trace.json',tr);wr(a.output/'groups.json',groups)
    wr(a.output/'runtime.json',{'python':platform.python_version(),'platform':platform.system()+' '+platform.release(),'arch':platform.machine(),'packages':{k:importlib.metadata.version(k) for k in ('jsonpointer','in-toto','securesystemslib','cryptography','lxml','rfc8785')},'elapsed_ms':(time.monotonic_ns()-start)//1000000,'base_commit':'512ab2f125ede44c9efc7f861486d0a37ec6fb9f','model':None,'human_participants':0})
