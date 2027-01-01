"""Rehearse actual independent-role CLI handoff on one administrator with real mutual TLS."""
import argparse,base64,hashlib,http.client,importlib.metadata,json,platform,shutil,ssl,subprocess,sys,tempfile,time
from pathlib import Path
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
from securesystemslib.signer import CryptoSigner
from in_toto.models.metadata import Envelope
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1];CLI=ROOT/'infrastructure/operator_handoff.py'
PLAN=json.loads((HERE/'PLAN.json').read_text())
def wr(p,v):p.write_text(json.dumps(v,indent=2,sort_keys=True)+'\n')
def run(a):
    rows=[];traces=[]
    for d in PLAN['domains']:
      for rep in range(PLAN['repetitions']):
       for mode in PLAN['modes']:
        with tempfile.TemporaryDirectory() as td:
          f=Path(td);calls=[];server=None;serverlog=f/'server.log';policy='manual' if rep==0 else 'compiled'
          def invoke(action,*args):
            start=time.monotonic_ns();p=subprocess.run([sys.executable,str(CLI),action,*map(str,args)],text=True,capture_output=True,timeout=35)
            try:v=json.loads(p.stdout.strip().splitlines()[-1])
            except (IndexError,ValueError):raise RuntimeError((action,p.returncode,p.stdout,p.stderr))
            calls.append({'action':action,'exit':p.returncode,'result':v,'elapsed_us':(time.monotonic_ns()-start)//1000})
            return p.returncode,v
          def init(role,n):
            code,v=invoke('init','--private',f/n,'--public',f/(n+'pub'),'--role',role,'--host','localhost');assert code==0;return v['fingerprint']
          b=init('buyer','buyer');m=init('merchant','merchant');oid=f'{d}-{rep}-{mode}'
          c={'order':oid,'domain':d,'state':'due',**({'input':[' Pear ','APPLE','Banana']} if d=='digital-normalization' else {'token':'synthetic-'+oid})};wr(f/'input.json',c)
          bopt=['--private',f/'buyer','--peer',f/'merchantpub','--pin',m,'--schemas',a.schemas]
          mopt=['--private',f/'merchant','--peer',f/'buyerpub','--pin',b,'--schemas',a.schemas]
          code,v=invoke('request',*bopt,'--contract',f/'input.json','--out',f/'request','--policy',policy);assert code==0
          if mode=='wrong-agreement':
            wr(f/'request/contract.json',{**c,'order':'different-'+oid})
          code,v=invoke('accept',*mopt,'--request',f/'request','--out',f/'response','--delivery',f/'delivery')
          if mode=='wrong-agreement':
            assert code==2;outcome=v['state']
          else:
            assert code==0
            opts=['--buyer',f/'buyerpub','--merchant',f/'merchantpub','--buyer-pin',b,'--merchant-pin',m,'--schemas',a.schemas,'--request',f/'request','--response',f/'response']
            if mode=='wrong-public-pin':
                opts[opts.index('--merchant-pin')+1]='0'*64;code,v=invoke('verify',*opts);assert code==2;outcome=v['state']
            elif mode=='provider-only':
                code,v=invoke('verify',*opts);assert code==0;outcome=v['outcome']
            else:
                if mode=='wrong-delivery-bytes':wr(f/'delivery/artifact.json',{'wrong':'payload'})
                if mode=='unavailable-artifact':(f/'delivery/artifact.json').unlink()
                private=f/'merchant'
                if mode=='wrong-tls-peer':init('merchant','rogue');private=f/'rogue'
                slog=serverlog.open('w');server=subprocess.Popen([sys.executable,str(CLI),'serve','--private',str(private),'--peer',str(f/'buyerpub'),'--pin',b,'--delivery',str(f/'delivery'),'--order',oid],stdout=slog,stderr=slog)
                try:
                  for _ in range(100):
                    lines=serverlog.read_text().splitlines()
                    if lines:break
                    if server.poll() is not None:raise RuntimeError('server stopped')
                    time.sleep(.05)
                  else:raise RuntimeError('server readiness')
                  port=json.loads(lines[0])['port'];url=f'https://localhost:{port}'
                  if mode=='no-client-credential':
                    # Actual TLS client without client certificate; server must refuse it.
                    ctx=ssl.create_default_context(cafile=str(f/'merchantpub/tls.cert.pem'));ctx.minimum_version=ssl.TLSVersion.TLSv1_3
                    conn=http.client.HTTPSConnection('localhost',port,context=ctx,timeout=5)
                    try:
                      conn.request('GET','/artifact/'+oid);r=conn.getresponse();r.read();outcome='unexpected-http';calls.append({'action':'unauthenticated-https','http_status':r.status})
                    except (ssl.SSLError,OSError,http.client.HTTPException) as exc:outcome='transport-refused';calls.append({'action':'unauthenticated-https','error':type(exc).__name__})
                    finally:conn.close()
                  else:
                    code,v=invoke('observe',*bopt,'--request',f/'request','--response',f/'response','--out',f/'observed','--url',url)
                    if mode=='wrong-tls-peer':assert code==3;outcome=v['state']
                    else:
                      assert code==0
                      if mode=='tampered-evidence':wr(f/'observed/received.json',{'tampered':True})
                      if mode=='foreign-witness':
                        name=next((f/'observed').glob('witness.*.link'));l=Envelope.load(str(name)).get_payload();e=Envelope.from_signable(l);e.create_signature(CryptoSigner(Ed25519PrivateKey.generate()));e.dump(str(name))
                      code,v=invoke('verify',*opts,'--observed',f/'observed');assert code==0;outcome=v['outcome']
                finally:server.terminate();server.wait(timeout=10);slog.close()
          # Only the separately exchanged public package and actual CLI outputs are archived.
          artifacts={}
          for n in ('buyerpub','merchantpub','roguepub','request','response','observed'):
            if (f/n).exists():
              for p in sorted((f/n).iterdir()):
                assert p.is_file() and not p.is_symlink() and ('key.pem' not in p.name)
                text=p.read_text();assert 'PRIVATE KEY' not in text
                artifacts[n+'/'+p.name]=text
          logs=[json.loads(x) for x in serverlog.read_text().splitlines() if x.startswith('{')] if serverlog.exists() else []
          traces.append({'domain':d,'repeat':rep,'case':mode,'order':oid,'policy':policy,'buyer_pin':b,'merchant_pin':m,'artifacts':artifacts,'server_log':logs,'calls':calls,'outcome':outcome,'bundle_bytes':sum(len(v.encode()) for v in artifacts.values())})
          rows.append({'domain':d,'repeat':rep,'case':mode,'outcome':outcome,'expected':PLAN['expected'][mode]})
          print(d,rep,mode,outcome,flush=True)
    a.output.mkdir();wr(a.output/'rows.json',rows);wr(a.output/'trace.json',traces)
    wr(a.output/'runtime.json',{'python':sys.version,'platform':platform.platform(),'tls':ssl.OPENSSL_VERSION,'packages':{k:importlib.metadata.version(k) for k in ('in-toto','securesystemslib','cryptography','lxml')}})
if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('--schemas',type=Path,required=True);ap.add_argument('--output',type=Path,required=True);run(ap.parse_args())
