import base64,concurrent.futures,hashlib,json,os,platform,secrets,socket,subprocess,sys,tempfile,time,urllib.request,urllib.error,urllib.parse
from pathlib import Path
import jwt,psycopg,pgserver
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
from cryptography.hazmat.primitives.serialization import Encoding,PublicFormat
from portable_authority import DETAIL_TYPE,check
from canonical_contract import canonical,digest
P=Path(__file__).resolve().parent
PLAN=json.loads((P/'PLAN.json').read_text())
CLIENT='lab-machine-client';AUD='urn:outcome-lab:resource';OTHER='urn:outcome-lab:other'
AUTH_ISS='https://authority.example.invalid';MERCHANT_ISS='https://merchant.example.invalid/commitment';RES='https://merchant.example.invalid'
sha=lambda x:hashlib.sha256(x).hexdigest()
th=lambda t:sha(t.encode())
pub=lambda k:k.public_key().public_bytes(Encoding.Raw,PublicFormat.Raw).hex()
def port():
    with socket.socket() as s:s.bind(('127.0.0.1',0));return s.getsockname()[1]
def connect(pt,auto=False):return psycopg.connect(host='127.0.0.1',port=pt,user='postgres',dbname='postgres',autocommit=auto)
def pg(base):
    bins=Path(pgserver.__file__).parent/'pginstall'/'bin';db=base/'pgdata'
    subprocess.run([str(bins/'initdb'),'-D',str(db),'-U','postgres','-A','trust','--no-locale','--encoding=UTF8'],capture_output=True,check=True)
    pt=port();log=(base/'pg.log').open('w')
    proc=subprocess.Popen([str(bins/'postgres'),'-D',str(db),'-h','127.0.0.1','-p',str(pt),'-k',''],stdout=log,stderr=log)
    for _ in range(200):
        if proc.poll()!=None:raise RuntimeError('PG stopped')
        try:
            with connect(pt,True) as z:
                v=z.execute('SELECT version()').fetchone()[0]
                z.execute('CREATE TABLE effects(tx text PRIMARY KEY, resource bigint NOT NULL, slot tstzrange NOT NULL, contract text NOT NULL, grant_hash text NOT NULL, receipt_hash text NOT NULL, live_token_hash text NOT NULL, EXCLUDE USING GIST((int8range(resource,resource+1,\'[)\')) WITH &&,slot WITH &&))')
            return pt,proc,log,v
        except psycopg.OperationalError:time.sleep(.05)
    raise RuntimeError('PG startup')
def run(binary,out):
    assert sha(binary.read_bytes())=='d34aa4c8f89ca0cf70d29a37506041c542c8351e5852e5a2dcc206134ddac127'
    authority,merchant,scheduler=[Ed25519PrivateKey.generate() for _ in range(3)]
    public=f'http://127.0.0.1:{port()}';admin=f'http://127.0.0.1:{port()}';iss=public+'/'
    secret=secrets.token_urlsafe(32);system=secrets.token_hex(32)
    env={'DSN':'memory','URLS_SELF_ISSUER':iss,'SERVE_PUBLIC_HOST':'127.0.0.1','SERVE_PUBLIC_PORT':public.rsplit(':',1)[1],
         'SERVE_ADMIN_HOST':'127.0.0.1','SERVE_ADMIN_PORT':admin.rsplit(':',1)[1],'STRATEGIES_ACCESS_TOKEN':'jwt','TTL_ACCESS_TOKEN':'300s','LOG_LEVEL':'error','SECRETS_SYSTEM':system}
    opener=urllib.request.build_opener(urllib.request.ProxyHandler({}))
    http_rows=[];rows=[]
    def http(name,url,*,form=None,obj=None,auth=False):
        h={};body=None
        if form is not None:body=urllib.parse.urlencode(form).encode();h['Content-Type']='application/x-www-form-urlencoded'
        if obj is not None:body=json.dumps(obj).encode();h['Content-Type']='application/json'
        if auth:h['Authorization']='Basic '+base64.b64encode((CLIENT+':'+secret).encode()).decode()
        start=time.monotonic_ns();err=None
        try:
            with opener.open(urllib.request.Request(url,data=body,headers=h),timeout=30) as r:status=r.status;raw=r.read().decode()
        except urllib.error.HTTPError as e:status=e.code;raw=e.read().decode()
        except (OSError,TimeoutError) as e:status=None;raw='';err=type(e).__name__
        safe=raw
        if raw:
            try:
                p=json.loads(raw)
                if isinstance(p,dict):
                    for k in ('access_token','client_secret','registration_access_token','refresh_token'):
                        v=p.get(k)
                        if isinstance(v,str):safe=safe.replace(v,'<redacted:sha256:'+th(v)+'>')
            except ValueError:pass
        assert secret not in safe and system not in safe
        http_rows.append({'name':name,'status':status,'start_ns':start,'end_ns':time.monotonic_ns(),'response_sanitized':safe,'error':err,'token_sha256':th(form['token']) if form and 'token' in form else None})
        return status,raw
    with tempfile.TemporaryDirectory() as d:
      base=Path(d);pt,pgproc,plog,pgversion=pg(base)
      hlog=(base/'hydra.log').open('w');proc=subprocess.Popen([str(binary),'serve','all','--dev','--sqa-opt-out'],env={**os.environ,**env},stdout=hlog,stderr=hlog)
      try:
        for _ in range(120):
            status,_=http('ready',admin+'/health/ready')
            if status==200:break
            if proc.poll()!=None:raise RuntimeError('Hydra stopped')
            time.sleep(.25)
        else:raise RuntimeError('Hydra startup')
        code,_=http('register',admin+'/admin/clients',obj={'client_id':CLIENT,'client_secret':secret,'grant_types':['client_credentials'],'scope':'reserve read','audience':[AUD,OTHER],'token_endpoint_auth_method':'client_secret_basic','access_token_strategy':'jwt'})
        assert code==201
        code,_=http('warmup-token',public+'/oauth2/token',form={'grant_type':'client_credentials','scope':'reserve','audience':AUD},auth=True);assert code==200
        code,raw=http('jwks',public+'/.well-known/jwks.json');assert code==200
        keys={k['kid']:jwt.PyJWK.from_dict(k).key for k in json.loads(raw)['keys']}
        def issue(label,scope='reserve',aud=AUD):
            code,raw=http(label,public+'/oauth2/token',form={'grant_type':'client_credentials','scope':scope,'audience':aud},auth=True);assert code==200
            return json.loads(raw)['access_token']
        def revoke(label,t):
            code,_=http(label,public+'/oauth2/revoke',form={'token':t,'token_type_hint':'access_token'},auth=True);assert code==200
        def offline(t):
            try:
                b=jwt.decode(t,keys[jwt.get_unverified_header(t)['kid']],algorithms=['RS256'],issuer=iss,audience=AUD,options={'require':['exp','iat','iss','aud','sub','nbf']})
                return b.get('client_id')==CLIENT and b.get('sub')==CLIENT and 'reserve' in b.get('scp',[])
            except (jwt.PyJWTError,KeyError,ValueError):return False
        def live(label,t):
            code,raw=http(label,admin+'/admin/oauth2/introspect',form={'token':t})
            if code!=200:return 'unresolved'
            v=json.loads(raw)
            return 'allow' if v.get('active') is True and v.get('client_id')==CLIENT and v.get('sub')==CLIENT and v.get('iss')==iss and AUD in v.get('aud',[]) and 'reserve' in v.get('scope','').split() and v.get('token_use')=='access_token' else 'blocked'
        def prepare(label,res,t):
            c={'version':'oc-portable-v1','transaction':label,'service':'equipment-reservation','buyer':CLIENT,'resource':res,'start':'2030-01-01T10:00:00Z','end':'2030-01-01T11:00:00Z','currency':'CAD','price_minor':2000}
            now=int(time.time());g=jwt.encode({'iss':AUTH_ISS,'aud':RES,'sub':CLIENT,'iat':now,'nbf':now,'exp':now+300,'live_token_sha256':th(t),'authorization_details':[{'type':DETAIL_TYPE,'locations':[RES],'actions':['commit','execute'],'identifier':label,'terms_sha256':digest(c),'currency':'CAD','max_minor':2000}]},authority,algorithm='EdDSA',headers={'typ':'at+jwt'})
            assert check(c,g,authority_public=pub(authority),issuer=AUTH_ISS,resource=RES,subject=CLIENT,action='commit')
            receipt=jwt.encode({'iss':MERCHANT_ISS,'aud':RES,'sub':CLIENT,'transaction':label,'contract_sha256':digest(c),'grant_sha256':th(g),'iat':now,'nbf':now,'exp':now+300},merchant,algorithm='EdDSA',headers={'typ':'oc-portable-commitment+jwt'})
            return c,g,receipt
        def exact(c,g,r,t):
            if not check(c,g,authority_public=pub(authority),issuer=AUTH_ISS,resource=RES,subject=CLIENT,action='execute'):return False
            if jwt.decode(g,authority.public_key(),algorithms=['EdDSA'],audience=RES,issuer=AUTH_ISS).get('live_token_sha256')!=th(t):return False
            try:v=jwt.decode(r,merchant.public_key(),algorithms=['EdDSA'],audience=RES,issuer=MERCHANT_ISS,options={'require':['exp','iat','nbf','transaction','contract_sha256','grant_sha256','sub']})
            except jwt.PyJWTError:return False
            return v['sub']==CLIENT and v['transaction']==c['transaction'] and v['contract_sha256']==digest(c) and v['grant_sha256']==th(g)
        def attempt(c,g,r,t,arm,mode):
            start=time.monotonic_ns();marker={}
            with connect(pt) as z:
                z.execute("SET LOCAL lock_timeout='10s'")
                z.execute("SET LOCAL statement_timeout='15s'")
                marker['lock_request_ns']=time.monotonic_ns()
                z.execute('SELECT pg_advisory_xact_lock(%s)',(c['resource'],))
                marker['lock_acquired_ns']=time.monotonic_ns()
                result='blocked'
                if exact(c,g,r,t) and offline(t):
                    result=live(c['transaction']+'-introspect',t) if arm=='live' else 'allow'
                    marker['authority_checked_ns']=time.monotonic_ns()
                    if result=='allow':
                        if mode=='revoked-after-check-before-write':
                            revoke(c['transaction']+'-after-check-revoke',t);marker['revoked_before_insert_ns']=time.monotonic_ns()
                        marker['insert_ns']=time.monotonic_ns()
                        z.execute("INSERT INTO effects VALUES (%s,%s,tstzrange(%s,%s,'[)'),%s,%s,%s,%s)",(c['transaction'],c['resource'],c['start'],c['end'],digest(c),th(g),th(r),th(t)))
                        z.commit();marker['committed_ns']=time.monotonic_ns();result='reserved'
            return result,marker,(time.monotonic_ns()-start)//1000
        cases=[(rep,mode,arm) for mode in PLAN['faults'] for rep in (1,2) for arm in ('offline','live')]
        # Issue dedicated fresh outage tokens and commitments before issuer stop.
        pending={}
        for i,(rep,mode,arm) in enumerate(cases):
            label=f'{rep}-{mode}-{arm}'
            t=issue(label+'-issue','read' if mode=='wrong-scope' else 'reserve',OTHER if mode=='wrong-audience' else AUD)
            c,g,r=prepare(label,1000+i,t)
            pending[label]=(c,g,r,t)
        outage_stopped=False
        for rep,mode,arm in cases:
            label=f'{rep}-{mode}-{arm}';c,g,r,t=pending[label];events={}
            if mode=='missing-commitment':r=''
            if mode=='substituted-token':t=issue(label+'-replacement')
            if mode=='revoked-before-entry':revoke(label+'-revoke',t);events['revocation_return_ns']=time.monotonic_ns()
            if mode=='issuer-outage' and not outage_stopped:proc.terminate();proc.wait(timeout=10);outage_stopped=True
            if mode=='revoked-while-waiting':
                with connect(pt) as holder:
                    holder.execute('SELECT pg_advisory_xact_lock(%s)',(c['resource'],))
                    with concurrent.futures.ThreadPoolExecutor(max_workers=1) as ex:
                        f=ex.submit(attempt,c,g,r,t,arm,mode)
                        for _ in range(300):
                            with connect(pt,True) as z:
                                waiting=z.execute("SELECT count(*) FROM pg_stat_activity WHERE wait_event_type='Lock' AND wait_event='advisory'").fetchone()[0]
                            if waiting:break
                            time.sleep(.01)
                        else:raise RuntimeError('worker did not wait')
                        events['observed_waiting_ns']=time.monotonic_ns()
                        revoke(label+'-revoke',t);events['revocation_return_ns']=time.monotonic_ns()
                        holder.commit();result,markers,elapsed=f.result(timeout=12)
            else:result,markers,elapsed=attempt(c,g,r,t,arm,mode)
            with connect(pt,True) as z:db=z.execute('SELECT tx,resource,contract,grant_hash,receipt_hash,live_token_hash FROM effects WHERE tx=%s',(label,)).fetchone()
            evidence=None
            if db:
                b=dict(zip(('tx','resource','contract','grant_hash','receipt_hash','live_token_hash'),db));signature=scheduler.sign(canonical(b));scheduler.public_key().verify(signature,canonical(b));evidence={'body':b,'signature':signature.hex()}
            rows.append({'repeat':rep,'mode':mode,'arm':arm,'decision':result,'persisted':db is not None,'elapsed_us':elapsed,'events':{**events,**markers},'contract':c,'grant_sha256':th(g),'receipt_sha256':th(r),'token_sha256':th(t),'synthetic_signed_grant':g,'synthetic_signed_receipt':r,'resource_readback':evidence})
      finally:
        for pr in (proc,pgproc):
            if pr.poll() is None:pr.terminate();pr.wait(timeout=15)
        hlog.close();plog.close()
    aggregates={}
    for mode in PLAN['faults']:
        z=[x for x in rows if x['mode']==mode];aggregates[mode]={arm:{'decisions':[x['decision'] for x in z if x['arm']==arm],'effects':sum(x['persisted'] for x in z if x['arm']==arm)} for arm in ('offline','live')}
    mismatch=[x for x in rows if x['decision']!=PLAN['expected'][x['mode']][0 if x['arm']=='offline' else 1] or (x['decision']=='reserved')!=x['persisted']]
    out.mkdir(exist_ok=False)
    for name,value in [('rows.json',rows),('http.json',http_rows),('metrics.json',{'rows':len(rows),'mismatches':len(mismatch),'groups':aggregates,'total_effects':sum(x['persisted'] for x in rows)}),('runtime.json',{'hydra_binary_sha256':sha(binary.read_bytes()),'postgres':pgversion,'platform':platform.platform(),'python':sys.version,'jwt':jwt.__version__,'resource_public_key':pub(scheduler),'authority_public_key':pub(authority),'merchant_public_key':pub(merchant)})]:
        (out/name).write_text(json.dumps(value,indent=2,sort_keys=True)+'\n')
    print(json.dumps(aggregates,indent=2));assert not mismatch
if __name__=='__main__':run(Path(sys.argv[1]).resolve(),Path(sys.argv[2]))
