import argparse,datetime,hashlib,importlib.metadata,importlib.util,json,platform,shutil,subprocess,sys,tempfile,time
from pathlib import Path
from lxml import etree
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
from securesystemslib.signer import CryptoSigner
from in_toto.models.layout import Layout,Step
from in_toto.models.metadata import Envelope
from in_toto.runlib import in_toto_run
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1];sys.path.insert(0,str(ROOT/'infrastructure'))
from contract_verifier import digest
from service_evidence import profile,appraise
spec=importlib.util.spec_from_file_location('ubl',HERE.parent/'EXP-041-v1/ubl/run.py');ubl=importlib.util.module_from_spec(spec);spec.loader.exec_module(ubl)
def manual(c,p,w,expiry):
    return Layout(steps=[
      Step(name='merchant',pubkeys=[p.keyid],threshold=1,expected_materials=[['REQUIRE','contract.json'],['REQUIRE','order.xml'],['ALLOW','contract.json'],['ALLOW','order.xml'],['DISALLOW','*']],expected_products=[['REQUIRE','response.xml'],['REQUIRE','claim.json'],['ALLOW','response.xml'],['ALLOW','claim.json'],['DISALLOW','*']]),
      Step(name='witness',pubkeys=[w.keyid],threshold=1,expected_materials=[['REQUIRE','contract.json'],['REQUIRE','order.xml'],['REQUIRE','response.xml'],['REQUIRE','claim.json'],['MATCH','contract.json','WITH','MATERIALS','FROM','merchant'],['MATCH','order.xml','WITH','MATERIALS','FROM','merchant'],['MATCH','response.xml','WITH','PRODUCTS','FROM','merchant'],['MATCH','claim.json','WITH','PRODUCTS','FROM','merchant'],['DISALLOW','*']],expected_products=[['REQUIRE','observation.json'],['REQUIRE','received.json'],['REQUIRE','receipt.xml'],['ALLOW','observation.json'],['ALLOW','received.json'],['ALLOW','receipt.xml'],['DISALLOW','*']])],keys={p.keyid:{'keyid':p.keyid,**p.to_dict()},w.keyid:{'keyid':w.keyid,**w.to_dict()}},expires=expiry,readme='agreed-contract:'+digest(c))
def sign(layout,owner):
    env=Envelope.from_signable(layout);env.create_signature(owner);return env
def write(p,x):p.write_text(json.dumps(x,sort_keys=True,separators=(',',':'))+'\n')
def run(a):
    cfg=json.loads((HERE/'PLAN.json').read_text());schemas={k:etree.XMLSchema(etree.parse(str(a.schemas/f'UBL-{k}-2.5.xsd'))) for k in ('Order','OrderResponse','ReceiptAdvice')};rows=[];traces=[]
    expiry=(datetime.datetime.now(datetime.timezone.utc)+datetime.timedelta(days=1)).strftime('%Y-%m-%dT%H:%M:%SZ')
    for d in cfg['domains']:
      for rep in range(cfg['repetitions_per_case_domain']):
       for mode,expected in cfg['cases'].items():
        with tempfile.TemporaryDirectory() as td:
          base=Path(td);merchant=base/'merchant';witness=base/'witness';linkdir=base/'links';verifier=base/'verifier';delivery=base/'delivery'
          for p in (merchant,witness,linkdir,verifier,delivery):p.mkdir()
          keys={r:CryptoSigner(Ed25519PrivateKey.generate()) for r in ('owner','merchant','witness')};o,p,w=[keys[x] for x in ('owner','merchant','witness')]
          oid=f'{d}-{rep}-{mode}';c={'domain':d,'order':oid,'state':mode if mode in ('not-due','canceled') else 'due',**({'input':[' Pear ','APPLE','Banana']} if d=='digital-normalization' else {'token':'local-token-'+oid})}
          write(merchant/'contract.json',c);(merchant/'order.xml').write_bytes(etree.tostring(ubl.order(oid,d)))
          case_expiry='2000-01-01T00:00:00Z' if mode=='expired-layout' else expiry
          layouts={'manual':sign(manual(c,p.public_key,w.public_key,case_expiry),o),'compiled':sign(profile(c,p.public_key,w.public_key,case_expiry),o)}
          if mode=='wrong-agreement':write(merchant/'contract.json',{**c,'state':'canceled'})
          # Actual separately executed merchant command, signed with upstream in-toto.
          import os
          original=Path.cwd()
          try:
            os.chdir(merchant)
            in_toto_run('merchant',['contract.json','order.xml'],['response.xml','claim.json'],[sys.executable,str(HERE/'role.py'),'merchant',mode,''],signer=p,metadata_directory=str(linkdir),use_dsse=True,record_streams=True,timeout=10)
          finally:os.chdir(original)
          if (merchant/'artifact.json').exists():shutil.copyfile(merchant/'artifact.json',delivery/'artifact.json')
          for n in ('contract.json','order.xml','response.xml','claim.json'):
            shutil.copyfile(merchant/n,witness/n);shutil.copyfile(merchant/n,verifier/n)
          code="from http.server import ThreadingHTTPServer,SimpleHTTPRequestHandler; s=ThreadingHTTPServer(('127.0.0.1',0),SimpleHTTPRequestHandler); print(s.server_port,flush=True); s.serve_forever()"
          with (base/'http.log').open('w') as log:
            proc=subprocess.Popen([sys.executable,'-u','-c',code],cwd=delivery,stdout=subprocess.PIPE,stderr=log,text=True);port=int(proc.stdout.readline());url=f'http://127.0.0.1:{port}'
            try:
              if mode not in ('provider-only','not-due','canceled'):
                os.chdir(witness)
                in_toto_run('witness',['contract.json','order.xml','response.xml','claim.json'],['observation.json','received.json','receipt.xml'],[sys.executable,str(HERE/'role.py'),'witness',mode,url],signer=p if mode=='wrong-witness' else w,metadata_directory=str(linkdir),use_dsse=True,record_streams=True,timeout=10)
                for n in ('observation.json','received.json','receipt.xml'):shutil.copyfile(witness/n,verifier/n)
            finally:
              os.chdir(original);proc.terminate();proc.wait(timeout=5);proc.stdout.close()
          if mode=='tampered':(verifier/'received.json').write_text('{"tampered":true}')
          docs={n:schemas[k].validate(etree.parse(str(verifier/n))) for n,k in [('order.xml','Order'),('response.xml','OrderResponse'),('receipt.xml','ReceiptAdvice')] if (verifier/n).exists()}
          artifacts={f.name:f.read_text() for f in verifier.iterdir()}
          signed_links={f.name:json.loads(f.read_text()) for f in linkdir.iterdir()}
          tr={'case':mode,'domain':d,'repeat':rep,'contract':c,'artifacts':artifacts,'schemas':docs,'keys':{k:{'keyid':v.public_key.keyid,**v.public_key.to_dict()} for k,v in keys.items()},'layouts':{k:v.to_dict() for k,v in layouts.items()},'links':signed_links,'http':[line.split('"')[1]+' '+line.split('"')[2].strip() for line in (base/'http.log').read_text().splitlines() if '"' in line],'decisions':{}}
          for arm,l in layouts.items():
            start=time.monotonic_ns();decision=appraise(c,verifier,l,o.public_key,p.public_key,w.public_key,linkdir,schemas);us=(time.monotonic_ns()-start)//1000
            rows.append({'domain':d,'repeat':rep,'case':mode,'arm':arm,'expected':expected,'decision':decision});tr['decisions'][arm]={'decision':decision,'elapsed_us':us,'policy_bytes':len(json.dumps(l.to_dict(),sort_keys=True,separators=(',',':')).encode()),'artifact_bytes':sum(len(x.encode()) for x in artifacts.values()),'link_bytes':sum(len(json.dumps(x,sort_keys=True,separators=(',',':')).encode()) for x in signed_links.values())}
          traces.append(tr)
    return rows,traces
if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('--schemas',type=Path,required=True);ap.add_argument('--output',type=Path,required=True);a=ap.parse_args();start=time.monotonic_ns();rows,trace=run(a);a.output.mkdir()
    metrics={'cases':len(trace),'schema_valid':sum(sum(r['schemas'].values()) for r in trace),'schema_total':sum(len(r['schemas']) for r in trace),'arms':{}}
    for arm in ('manual','compiled'):
        r=[x for x in rows if x['arm']==arm];metrics['arms'][arm]={'decisions':len(r),'correct':sum(x['decision']==x['expected'] for x in r),'false_confirmations':sum(x['decision']=='confirmed' and x['expected']!='confirmed' for x in r),'counts':{k:sum(x['decision']==k for x in r) for k in sorted(set(x['expected'] for x in r))}}
    write(a.output/'metrics.json',metrics);write(a.output/'rows.json',rows);write(a.output/'trace.json',trace);write(a.output/'runtime.json',{'platform':platform.system()+' '+platform.release(),'arch':platform.machine(),'python':platform.python_version(),'packages':{k:importlib.metadata.version(k) for k in ('in-toto','securesystemslib','cryptography','lxml')},'elapsed_ms':(time.monotonic_ns()-start)//1000000})
    print(metrics)
