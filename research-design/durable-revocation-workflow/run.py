import asyncio,hashlib,importlib.metadata,importlib.util,json,os,platform,secrets,socket,sqlite3,subprocess,sys,tempfile,threading,time,urllib.request
from datetime import timedelta
from pathlib import Path
from http.server import ThreadingHTTPServer,BaseHTTPRequestHandler
from cryptography.fernet import Fernet
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
from cryptography.hazmat.primitives.serialization import Encoding,PrivateFormat,PublicFormat,NoEncryption
from temporalio.client import Client
from temporalio.common import WorkflowIDReusePolicy
from temporalio.exceptions import WorkflowAlreadyStartedError
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1];sys.path.insert(0,str(ROOT/'infrastructure'))
from authority_effect import CLIENT,AUD,OTHER,http,th,canon,digest,post,con,valid
from durable_revocation import store_vault,enqueue
from workflow import Revocation
spec=importlib.util.spec_from_file_location('prior_runner',HERE.parent/'authority-effect-integration/run.py');prior=importlib.util.module_from_spec(spec);spec.loader.exec_module(prior)
PLAN=json.loads((HERE/'PLAN.json').read_text())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def wr(p,v):p.write_text(json.dumps(v,indent=2,sort_keys=True)+'\n')
def port():
    with socket.socket() as s:s.bind(('127.0.0.1',0));return s.getsockname()[1]
def stop(p):
    if p.poll() is None:p.terminate();p.wait(timeout=15)
def readqueue(conf,tx):
    with sqlite3.connect(conf['queue']) as z:
        z.execute('CREATE TABLE IF NOT EXISTS intents(tx TEXT PRIMARY KEY,contract TEXT NOT NULL,phase TEXT NOT NULL,receipt TEXT)')
        r=z.execute('SELECT contract,phase,receipt FROM intents WHERE tx=?',(tx,)).fetchone()
    return None if not r else {'contract':r[0],'phase':r[1],'receipt':json.loads(r[2]) if r[2] else None}
async def run(hydra_binary,temporal_binary,out):
    assert sha(hydra_binary)=='d34aa4c8f89ca0cf70d29a37506041c542c8351e5852e5a2dcc206134ddac127'
    assert sha(temporal_binary)=='0b7d64209a7783f271bddabfb2065bd6022c7137edbd7b0d9acab5f023509c7b'
    rows=[];proxy_rows=[];histories={}
    with tempfile.TemporaryDirectory() as td:
      b=Path(td);secret=secrets.token_urlsafe(32);system=secrets.token_hex(32)
      (b/'secret').write_text(secret);(b/'secret').chmod(0o600);(b/'vault.key').write_bytes(Fernet.generate_key());(b/'vault.key').chmod(0o600)
      keys={r:Ed25519PrivateKey.generate() for r in ('authority','merchant','resource')};pub={r:k.public_key().public_bytes(Encoding.Raw,PublicFormat.Raw).hex() for r,k in keys.items()}
      for r,k in keys.items():
        p=b/(r+'.key');p.write_bytes(k.private_bytes(Encoding.Raw,PrivateFormat.Raw,NoEncryption()));p.chmod(0o600)
      public=f'http://127.0.0.1:{port()}';admin=f'http://127.0.0.1:{port()}';iss=public+'/'
      env={'DSN':'memory','URLS_SELF_ISSUER':iss,'SERVE_PUBLIC_HOST':'127.0.0.1','SERVE_PUBLIC_PORT':public.rsplit(':',1)[1],'SERVE_ADMIN_HOST':'127.0.0.1','SERVE_ADMIN_PORT':admin.rsplit(':',1)[1],'STRATEGIES_ACCESS_TOKEN':'jwt','TTL_ACCESS_TOKEN':'300s','LOG_LEVEL':'error','SECRETS_SYSTEM':system}
      logs=[];children=[]
      def proc(args,name,**kw):
        log=(b/(name+'.log')).open('a');logs.append(log);p=subprocess.Popen(args,stdout=log,stderr=log,**kw);children.append(p);return p
      hydra=proc([str(hydra_binary),'serve','all','--dev','--sqa-opt-out'],'hydra',env={**os.environ,**env})
      authority=merchant=res=None
      try:
        for _ in range(100):
          if http(admin+'/health/ready')[0]==200:break
          if hydra.poll() is not None:raise RuntimeError('Hydra exit')
          await asyncio.sleep(.1)
        else:raise RuntimeError('Hydra not ready')
        req=urllib.request.Request(admin+'/admin/clients',data=json.dumps({'client_id':CLIENT,'client_secret':secret,'grant_types':['client_credentials'],'scope':'reserve read','audience':[AUD,OTHER],'token_endpoint_auth_method':'client_secret_basic','access_token_strategy':'jwt'}).encode(),headers={'Content-Type':'application/json'})
        with urllib.request.build_opener(urllib.request.ProxyHandler({})).open(req,timeout=10) as rp:assert rp.status==201
        def issue():
          st,v=http(public+'/oauth2/token',{'grant_type':'client_credentials','scope':'reserve','audience':AUD},CLIENT+':'+secret);assert st==200;return v['access_token']
        for _ in range(15):
          st,v=http(public+'/oauth2/token',{'grant_type':'client_credentials','scope':'reserve','audience':AUD},CLIENT+':'+secret)
          if st==200 and v.get('access_token'):break
          await asyncio.sleep(.2)
        else:raise RuntimeError('issuer warmup did not succeed')
        for _ in range(30):
          st,jwks=http(public+'/.well-known/jwks.json')
          if st==200 and jwks.get('keys'):break
          await asyncio.sleep(.2)
        else:raise RuntimeError('JWKS not ready')
        wr(b/'jwks.json',jwks)
        pt,pg,plog,pgversion=prior.prior.start_pg(b);children.append(pg);logs.append(plog)
        with con(pt) as z:z.execute('ALTER TABLE permits ADD COLUMN expires_at timestamptz')
        common=['--public',public,'--admin',admin,'--issuer',iss,'--jwks',str(b/'jwks.json'),'--authority',pub['authority'],'--merchant',pub['merchant']]
        res=prior.start(b,'resource',[*common,'--keyfile',str(b/'resource.key'),'--pgport',str(pt)])
        merchant=prior.start(b,'merchant',[*common,'--keyfile',str(b/'merchant.key')])
        authority=prior.start(b,'authority',[*common,'--keyfile',str(b/'authority.key')])
        faults=set()
        class Proxy(BaseHTTPRequestHandler):
          def log_message(self,*x):pass
          def do_POST(self):
            r=json.loads(self.rfile.read(int(self.headers['Content-Length'])));v=post(res[2]+self.path,r);tx=r['tx'];drop='lost-resource-response' in tx and tx not in faults
            if drop:faults.add(tx)
            proxy_rows.append({'tx':tx,'forward':v,'dropped':drop,'ns':time.monotonic_ns()})
            if drop:self.close_connection=True;self.connection.shutdown(socket.SHUT_RDWR);return
            payload=canon(v['body']);self.send_response(v['status']);self.send_header('Content-Length',str(len(payload)));self.end_headers();self.wfile.write(payload)
        proxy=ThreadingHTTPServer(('127.0.0.1',0),Proxy);threading.Thread(target=proxy.serve_forever,daemon=True).start()
        tp=port();addr=f'127.0.0.1:{tp}'
        async def start_temporal():
          server=proc([str(temporal_binary),'server','start-dev','--headless','--ip','127.0.0.1','--port',str(tp),'--db-filename',str(b/'temporal.db'),'--log-level','error'],'temporal')
          for _ in range(50):
            if server.poll() is not None:raise RuntimeError('Temporal startup failed: '+(b/'temporal.log').read_text()[-1000:])
            try:
              client=await asyncio.wait_for(Client.connect(addr,identity='outcome-lab-runner',connect_timeout=timedelta(seconds=1)),timeout=2);return server,client
            except (RuntimeError,TimeoutError):await asyncio.sleep(.2)
          raise RuntimeError('Temporal not ready')
        temporal,client=await start_temporal()
        conf={'vault':str(b/'vault.db'),'vault_key':str(b/'vault.key'),'queue':str(b/'queue.db'),'faults':str(b/'faults.db'),'events':str(b/'events.jsonl'),'secret':str(b/'secret'),'hydra_public':public,'authority_key':str(b/'authority.key'),'authority_pub':pub['authority'],'merchant_pub':pub['merchant'],'resource_pub':pub['resource'],'proxy':f'http://127.0.0.1:{proxy.server_port}','temporal_addr':addr,'task_queue':'oc-revoke'}
        cf=b/'config.json';wr(cf,conf);cf.chmod(0o600)
        def worker(kind,tx):
          return proc([sys.executable,str(ROOT/'infrastructure/durable_revocation.py'),kind,str(cf),'--tx',tx],'worker-'+kind)
        def inspect(t):
          status,v=http(admin+'/admin/oauth2/introspect',{'token':t});assert status==200;return v['active']
        def prepare(tx,mode):
          c={'tx':tx,'service':'equipment-reservation','buyer':CLIENT,'resource':len(rows)+1000,'currency':'CAD','price_minor':2000,'lease_ms':10000,'arm':'live'}
          t=issue();g=post(authority[2]+'/grant',{'contract':c,'token':t})['body'];assert valid(g,pub['authority'])
          m=post(merchant[2]+'/accept',{'contract':c,'token':t,'grant':g})['body'];assert valid(m,pub['merchant'])
          p={'tx':tx,'contract_sha256':digest(c),'contract':c,'grant':g,'merchant':m,'token':t}
          install=post(res[2]+'/install',p);assert install['body']['state']=='installed'
          pre=post(res[2]+'/consume',p) if mode=='already-consumed' else None
          q=store_vault(conf,tx,c,g,m,t,mode)
          return c,t,g,m,p,q,install,pre
        async def handle_case(rep,mode,arm):
          nonlocal temporal,client
          tx=f'{rep}-{mode}-{arm}';c,t,g,m,p,q,install,pre=prepare(tx,mode);start=time.monotonic_ns();executions=[];acks=[];history_before=None;server_restarted=False
          if arm=='sqlite':
            acks.append(enqueue(conf,q));assert readqueue(conf,tx)['phase']=='pending'
            if mode=='duplicate-submit':acks.append(enqueue(conf,q))
            for _ in range(3):
              w=worker('sqlite',tx);ex=await asyncio.to_thread(w.wait,30);executions.append(ex)
              if ex==0:break
              assert ex==77
              if mode=='crash-after-issuer':assert inspect(t) is False and readqueue(conf,tx)['phase']=='pending'
            final=readqueue(conf,tx);assert final['phase']=='complete';receipt=final['receipt']
          else:
            handle=await client.start_workflow(Revocation.run,q,id=tx,task_queue=conf['task_queue'],id_reuse_policy=WorkflowIDReusePolicy.REJECT_DUPLICATE,execution_timeout=timedelta(seconds=90))
            history_before=(await handle.fetch_history()).to_json_dict();assert history_before['events'][0]['eventType']=='EVENT_TYPE_WORKFLOW_EXECUTION_STARTED'
            acks.append('workflow-started')
            if mode=='duplicate-submit':
              try:
                await client.start_workflow(Revocation.run,q,id=tx,task_queue=conf['task_queue'],id_reuse_policy=WorkflowIDReusePolicy.REJECT_DUPLICATE)
                raise AssertionError('duplicate workflow accepted')
              except WorkflowAlreadyStartedError:acks.append('duplicate-rejected')
            w=worker('temporal',tx);task=asyncio.create_task(handle.result());deadline=time.monotonic()+80
            while not task.done():
              if time.monotonic()>deadline:raise RuntimeError('workflow timeout')
              if w.poll() is not None:
                executions.append(w.returncode);assert w.returncode==77,(w.returncode,(b/'worker-temporal.log').read_text()[-2500:])
                if mode=='crash-after-issuer':
                  assert inspect(t) is False
                  task.cancel()
                  try:await task
                  except asyncio.CancelledError:pass
                  stop(temporal);temporal,client=await start_temporal();server_restarted=True
                  handle=client.get_workflow_handle(tx,result_type=dict);task=asyncio.create_task(handle.result())
                w=worker('temporal',tx)
              await asyncio.sleep(.05)
            receipt=await task;stop(w);executions.append(w.returncode)
            history=(await handle.fetch_history()).to_json_dict();assert history['events'][-1]['eventType']=='EVENT_TYPE_WORKFLOW_EXECUTION_COMPLETED';histories[tx]={'before':history_before,'after':history}
            final={'phase':'complete','receipt':receipt}
          end=time.monotonic_ns();assert valid(receipt,pub['resource']);after=inspect(t);consume=post(res[2]+'/consume',p)
          with con(pt) as z:
            states=z.execute('SELECT state FROM permits WHERE tx=%s',(tx,)).fetchone()[0]
            effects=z.execute('SELECT tx,contract FROM effects WHERE tx=%s',(tx,)).fetchall();trans=z.execute('SELECT seq,operation,old_state,new_state FROM events WHERE tx=%s',(tx,)).fetchall()
          rows.append({'tx':tx,'rep':rep,'mode':mode,'arm':arm,'contract':c,'grant':g,'merchant':m,'token_sha256':th(t),'install':install,'pre_consume':pre,'accepted':acks,'process_exits':executions,'server_restarted':server_restarted,'final':final,'issuer_active_after':after,'state':states,'effects':effects,'transitions':trans,'post_consume':consume,'elapsed_us':(end-start)//1000})
        for mode in PLAN['modes']:
          for rep in range(PLAN['repeats']):
            for arm in PLAN['arms']:await handle_case(rep,mode,arm)
        for rep in range(PLAN['repeats']):
          tx=f'{rep}-legacy';c,t,g,m,p,q,install,pre=prepare(tx,'crash-after-issuer');w=worker('legacy',tx);ex=await asyncio.to_thread(w.wait,20);assert ex==77;assert inspect(t) is False
          r=worker('sqlite',tx);restart=await asyncio.to_thread(r.wait,20);assert restart==0 and readqueue(conf,tx) is None
          with con(pt) as z:state=z.execute('SELECT state FROM permits WHERE tx=%s',(tx,)).fetchone()[0];effects=z.execute('SELECT tx,contract FROM effects WHERE tx=%s',(tx,)).fetchall()
          rows.append({'tx':tx,'rep':rep,'mode':'crash-after-issuer','arm':'legacy','contract':c,'grant':g,'merchant':m,'token_sha256':th(t),'install':install,'process_exits':[ex,restart],'final':None,'issuer_active_after':False,'state':state,'effects':effects})
        events=[json.loads(x) for x in (b/'events.jsonl').read_text().splitlines()]
        # Archive only public test claims, hashes and workflow history; no raw credentials.
        for value in (rows,proxy_rows,events,histories):
          raw=json.dumps(value);assert secret not in raw and system not in raw and not any(x in raw for x in (str(b/'vault.key'),str(b/'secret')))
        proxy.shutdown();proxy.server_close()
      finally:
        for service in (authority,merchant,res):
          if service:prior.stop(service)
        for pr in reversed(children):stop(pr)
        for log in logs:log.close()
    out.mkdir();wr(out/'rows.json',rows);wr(out/'proxy.json',proxy_rows);wr(out/'activity-events.json',events);wr(out/'temporal-history.json',histories)
    wr(out/'runtime.json',{'python':sys.version,'platform':platform.platform(),'postgres':pgversion,'hydra_sha256':sha(hydra_binary),'temporal_sha256':sha(temporal_binary),'temporal_version':subprocess.check_output([str(temporal_binary),'--version'],text=True).strip(),'keys':pub,'packages':{k:importlib.metadata.version(k) for k in ('temporalio','cryptography','PyJWT','psycopg','pgserver','rfc8785')}})
    print('actual cases',len(rows))
if __name__=='__main__':asyncio.run(run(Path(sys.argv[1]),Path(sys.argv[2]),Path(sys.argv[3])))
