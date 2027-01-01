import jwt
import base64,concurrent.futures,hashlib,json,os,platform,secrets,socket,sqlite3,subprocess,sys,tempfile,threading,time,urllib.request
from pathlib import Path
from http.server import ThreadingHTTPServer,BaseHTTPRequestHandler
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
from cryptography.hazmat.primitives.serialization import Encoding,PrivateFormat,PublicFormat,NoEncryption
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1];sys.path.insert(0,str(ROOT/'infrastructure'))
from authority_effect import CLIENT,AUD,OTHER,http,th,canon,digest,post,con,valid
# Existing PostgreSQL process starter, distinct resource server and outbox code.
import importlib.util
spec=importlib.util.spec_from_file_location('prior_runner',HERE.parent/'revocation-barrier/run.py');prior=importlib.util.module_from_spec(spec);spec.loader.exec_module(prior)
PLAN=json.loads((HERE/'PLAN.json').read_text())
def port():
    with socket.socket() as s:s.bind(('127.0.0.1',0));return s.getsockname()[1]
def start(base,role,args):
    log=(base/(role+'.log')).open('a');p=subprocess.Popen([sys.executable,str(ROOT/'infrastructure/authority_effect.py'),'--role',role,*args],stdout=subprocess.PIPE,stderr=log,text=True)
    v=p.stdout.readline().strip();assert v.isdigit(),(role,(base/(role+'.log')).read_text());return p,log,'http://127.0.0.1:'+v
def stop(x):
    p,log,_=x
    if p.poll() is None:p.terminate();p.wait(timeout=10)
    log.close();p.stdout.close()
def wr(p,v):p.write_text(json.dumps(v,indent=2,sort_keys=True)+'\n')
def run(binary,out):
    assert hashlib.sha256(binary.read_bytes()).hexdigest()=='d34aa4c8f89ca0cf70d29a37506041c542c8351e5852e5a2dcc206134ddac127'
    keys={r:Ed25519PrivateKey.generate() for r in ('merchant','authority','resource')};pub={r:k.public_key().public_bytes(Encoding.Raw,PublicFormat.Raw).hex() for r,k in keys.items()}
    rows=[];proxyrows=[]
    with tempfile.TemporaryDirectory() as td:
      base=Path(td);secret=secrets.token_urlsafe(32);system=secrets.token_hex(32);(base/'secret').write_text(secret);(base/'secret').chmod(0o600)
      for r,k in keys.items():
        p=base/(r+'.key');p.write_bytes(k.private_bytes(Encoding.Raw,PrivateFormat.Raw,NoEncryption()));p.chmod(0o600)
      public=f'http://127.0.0.1:{port()}';admin=public
      while admin==public:admin=f'http://127.0.0.1:{port()}'
      iss=public+'/'
      env={'DSN':'memory','URLS_SELF_ISSUER':iss,'SERVE_PUBLIC_HOST':'127.0.0.1','SERVE_PUBLIC_PORT':public.rsplit(':',1)[1],'SERVE_ADMIN_HOST':'127.0.0.1','SERVE_ADMIN_PORT':admin.rsplit(':',1)[1],'STRATEGIES_ACCESS_TOKEN':'jwt','TTL_ACCESS_TOKEN':'8s','LOG_LEVEL':'error','SECRETS_SYSTEM':system}
      hlog=(base/'hydra.log').open('w');hydra=subprocess.Popen([str(binary),'serve','all','--dev','--sqa-opt-out'],env={**os.environ,**env},stdout=hlog,stderr=hlog)
      try:
        # Unscored startup only: both listeners, registration, token and JWKS.
        startup=[]
        def observe(stage,status):
            startup.append({'stage':stage,'http_status':status,'hydra_exit_code':hydra.poll()})
        def wait_ready(endpoint,stage):
            deadline=time.monotonic()+30
            while time.monotonic()<deadline:
                st,_=http(endpoint+'/health/ready');observe(stage,st)
                if st==200:return
                if hydra.poll() is not None:break
                time.sleep(.2)
            raise RuntimeError(stage+' failed')
        try:
            wait_ready(admin,'admin-ready')
            wait_ready(public,'public-ready')
            req=urllib.request.Request(admin+'/admin/clients',data=json.dumps({'client_id':CLIENT,'client_secret':secret,'grant_types':['client_credentials'],'scope':'reserve read','audience':[AUD,OTHER],'token_endpoint_auth_method':'client_secret_basic','access_token_strategy':'jwt'}).encode(),headers={'Content-Type':'application/json'})
            with urllib.request.build_opener(urllib.request.ProxyHandler({})).open(req,timeout=10) as resp:
                observe('client-registration',resp.status);assert resp.status==201
            # A transient network error or upstream 5xx may be retried only
            # before scoring. A 4xx is an immediate configuration failure.
            deadline=time.monotonic()+30
            while time.monotonic()<deadline:
                st,v=http(public+'/oauth2/token',{'grant_type':'client_credentials','scope':'reserve','audience':AUD},CLIENT+':'+secret);observe('warm-token',st)
                if st==200 and v.get('access_token'):break
                if (st is not None and st<500) or hydra.poll() is not None:raise RuntimeError('warm-token rejected')
                time.sleep(.2)
            else:raise RuntimeError('warm-token readiness')
            for _ in range(30):
                st,jwks=http(public+'/.well-known/jwks.json');observe('jwks',st)
                if st==200 and jwks.get('keys'):break
                time.sleep(.2)
            else:raise RuntimeError('JWKS readiness')
        finally:
            # Never echo responses, tokens, credentials, raw logs or addresses.
            # Capture only status/exit metadata and the log count for diagnosis.
            hlog.flush()
            print('UNSCORED STARTUP',json.dumps({'observations':startup,'hydra_log_bytes':(base/'hydra.log').stat().st_size}),flush=True)
        def issue(scope='reserve',aud=AUD):
            st,v=http(public+'/oauth2/token',{'grant_type':'client_credentials','scope':scope,'audience':aud},CLIENT+':'+secret);assert st==200,(st,{});return v['access_token']
        wr(base/'jwks.json',jwks)
        pt,pg,plog,pgversion=prior.start_pg(base)
        with con(pt) as z:z.execute('ALTER TABLE permits ADD COLUMN expires_at timestamptz')
        common=['--public',public,'--admin',admin,'--issuer',iss,'--jwks',str(base/'jwks.json'),'--authority',pub['authority'],'--merchant',pub['merchant']]
        resource=start(base,'resource',[*common,'--keyfile',str(base/'resource.key'),'--pgport',str(pt)])
        merchant=start(base,'merchant',[*common,'--keyfile',str(base/'merchant.key')])
        fault={'mode':'pass'}
        class Proxy(BaseHTTPRequestHandler):
          def log_message(self,*x):pass
          def do_POST(self):
            b=json.loads(self.rfile.read(int(self.headers['Content-Length'])));m=fault['mode'];r={'tx':b['tx'],'fault':m,'forward':None,'start_ns':time.monotonic_ns()}
            if m!='drop-before':r['forward']=post(resource[2]+self.path,b)
            r['end_ns']=time.monotonic_ns();proxyrows.append(r)
            if m in ('drop-before','lost-after'):self.close_connection=True;self.connection.shutdown(socket.SHUT_RDWR);return
            v=r['forward'];raw=canon(v['body']);self.send_response(v['status']);self.send_header('Content-Length',str(len(raw)));self.end_headers();self.wfile.write(raw)
        proxy=ThreadingHTTPServer(('127.0.0.1',0),Proxy);threading.Thread(target=proxy.serve_forever,daemon=True).start()
        authargs=[*common,'--keyfile',str(base/'authority.key'),'--resource',pub['resource'],'--journal',str(base/'outbox.sqlite'),'--secret',str(base/'secret'),'--proxy',f'http://127.0.0.1:{proxy.server_port}']
        authority=start(base,'authority',authargs)
        pending=[]
        try:
          def setup(rep,case,arm):
            tx=f'{rep}-{case}-{arm}';c={'tx':tx,'service':'equipment-reservation','buyer':CLIENT,'resource':100+len(rows)+len(pending),'currency':'CAD','price_minor':2000,'lease_ms':PLAN['short_lease_ms'] if case=='expired-while-locked' else PLAN['normal_lease_ms'],'arm':arm};t=issue('read' if case=='wrong-scope' else 'reserve',OTHER if case=='wrong-audience' else AUD);calls=[]
            def record(n,x):calls.append({'name':n,**x});return x['body']
            g=record('grant',post(authority[2]+'/grant',{'contract':c,'token':t}));m=None;p=None
            if 'body' in g:
              m=record('merchant',post(merchant[2]+'/accept',{'contract':c,'token':t,'grant':g}));assert valid(m,pub['merchant'])
              p={'tx':tx,'contract_sha256':digest(c),'contract':c,'grant':g,'merchant':m,'token':t}
              if case=='missing-commitment':
                record('install',post(resource[2]+'/install',{**p,'merchant':None}));record('consume',post(resource[2]+'/consume',{**p,'merchant':None}))
              else:
                v=record('install',post(resource[2]+'/install',p));assert v['state']=='installed',v
            return rep,case,arm,c,t,g,m,p,calls
          def perform(item):
            nonlocal authority
            rep,case,arm,c,t,g,m,p,calls=item;tx=c['tx'];h=digest(c);fault['mode']='pass'
            def record(n,x):calls.append({'name':n,**x});return x['body']
            def consume(extra=None):return post(resource[2]+'/consume',extra or p,timeout=13)
            def req():return post(authority[2]+'/request',{**p,'arm':'confirmed','deliver':True},timeout=5)
            if case in ('wrong-scope','wrong-audience','missing-commitment'):pass
            elif case=='direct-revocation':
                st,_=http(public+'/oauth2/revoke',{'token':t,'token_type_hint':'access_token'},CLIENT+':'+secret);assert st==200
                status,v=http(admin+'/admin/oauth2/introspect',{'token':t});assert status==200 and not v['active']
                calls.append({'name':'direct-oauth-revoke','status':st,'body':{'introspection_active':v['active']},'at_ns':time.monotonic_ns()});record('consume',consume())
            elif case in ('effective-revocation','drop-before','lost-after'):
                fault['mode']=case if case!='effective-revocation' else 'pass';record('request',req())
                record('consume',consume())
                if case!='effective-revocation':
                    stop(authority);authority=start(base,'authority',authargs);fault['mode']='pass';record('reconcile',req());record('retry-consume',consume())
            elif case=='substituted-token':
                alt=issue();record('consume',consume({**p,'token':alt}));calls.append({'name':'replacement-token-hash','body':th(alt)})
            elif case in ('expired-while-locked','token-expired-while-locked'):
                with con(pt) as z:
                    z.execute('SELECT state FROM permits WHERE tx=%s FOR UPDATE',(tx,)).fetchone()
                    with concurrent.futures.ThreadPoolExecutor(max_workers=1) as ex:
                        f=ex.submit(consume)
                        deadline=time.monotonic()+3
                        while time.monotonic()<deadline:
                            with con(pt) as check:
                                if check.execute("SELECT count(*) FROM pg_stat_activity WHERE wait_event_type='Lock' AND query LIKE 'SELECT contract,grant_digest,state,expires_at FROM permits%'").fetchone()[0]:break
                            time.sleep(.01)
                        else:raise RuntimeError('actual row lock wait not observed')
                        calls.append({'name':'lock-wait-observed','at_ns':time.monotonic_ns()})
                        while not z.execute('SELECT clock_timestamp()>=expires_at FROM permits WHERE tx=%s',(tx,)).fetchone()[0]:time.sleep(.02)
                        z.commit();calls.append({'name':'lease-expired-before-lock-release','at_ns':time.monotonic_ns(),'token_exp':jwt.decode(t,options={'verify_signature':False})['exp'],'wall_clock':time.time()});record('consume',f.result(timeout=5))
            else:
                record('consume',consume())
                if case=='duplicate':
                    record('retry-consume',consume());record('request',req())
            with con(pt) as z:
                state=z.execute('SELECT state,expires_at FROM permits WHERE tx=%s',(tx,)).fetchone()
                effects=z.execute('SELECT tx,contract FROM effects WHERE tx=%s',(tx,)).fetchall();events=z.execute('SELECT seq,operation,old_state,new_state FROM events WHERE tx=%s',(tx,)).fetchall()
            journal=None
            if (base/'outbox.sqlite').exists():
                with sqlite3.connect(base/'outbox.sqlite') as z:
                    a=z.execute('SELECT contract,arm,request,result FROM outbox WHERE tx=?',(tx,)).fetchone()
                if a:journal={'contract':a[0],'arm':a[1],'request':json.loads(a[2]),'result':json.loads(a[3]) if a[3] else None}
            rows.append({'repeat':rep,'case':case,'arm':arm,'contract':c,'token_sha256':th(t),'token_exp':jwt.decode(t,options={'verify_signature':False})['exp'],'grant':g,'merchant':m,'calls':calls,'state':state[0] if state else None,'expires_at':state[1].isoformat() if state else None,'effects':effects,'events':events,'journal':journal})
          for case in PLAN['modes']:
            for rep in range(PLAN['repeats']):
              for arm in PLAN['arms']:
                item=setup(rep,case,arm)
                if case=='issuer-outage':pending.append(item)
                else:perform(item)
          hydra.terminate();hydra.wait(timeout=10)
          for item in pending:
            item[-1].append({'name':'issuer-process-stopped','at_ns':time.monotonic_ns(),'exit_code':hydra.returncode});perform(item)
        finally:
          stop(authority);proxy.shutdown();proxy.server_close();stop(merchant);stop(resource);pg.terminate();pg.wait(timeout=10);plog.close()
      finally:
        if hydra.poll() is None:hydra.terminate();hydra.wait(timeout=10)
        hlog.close()
    out.mkdir()
    wr(out/'rows.json',rows);wr(out/'proxy.json',proxyrows);wr(out/'runtime.json',{'python':sys.version,'platform':platform.platform(),'postgres':pgversion,'keys':pub,'hydra_sha256':hashlib.sha256(binary.read_bytes()).hexdigest(),'packages':{k:__import__('importlib.metadata',fromlist=['version']).version(k) for k in ('cryptography','rfc8785','pgserver','psycopg','PyJWT')}})
    print('actual cases',len(rows))
if __name__=='__main__':run(Path(sys.argv[1]),Path(sys.argv[2]))
