#!/usr/bin/env python3
import argparse, base64, hashlib, json, os, platform, secrets, socket
import subprocess, sys, tempfile, time, urllib.request, urllib.error, urllib.parse
from pathlib import Path
import jwt

VERSION='v2.3.0'
BINARY_SHA='d34aa4c8f89ca0cf70d29a37506041c542c8351e5852e5a2dcc206134ddac127'
RELEASE_SHA='9a05dca5076427d18f6a57bc58542c75989a0e37a605c85962ffc8a7cc3ba707'
CLIENT='lab-machine-client'
AUD='urn:outcome-lab:resource'
OTHER='urn:outcome-lab:other'
SCOPE='reserve'
EXPECTED={
 'valid':('allow','allow'), 'unknown':('deny','deny'), 'tampered':('deny','deny'),
 'wrong-scope':('deny','deny'), 'wrong-audience':('deny','deny'),
 'revoked':('allow','deny'), 'expired':('deny','deny'), 'outage':('allow','hold'),
}
def sha(data):return hashlib.sha256(data).hexdigest()
def port():
    with socket.socket() as s:
        s.bind(('127.0.0.1',0));return s.getsockname()[1]
def main():
    ap=argparse.ArgumentParser()
    ap.add_argument('--hydra',type=Path,required=True)
    ap.add_argument('--out',type=Path,required=True)
    args=ap.parse_args()
    binary=args.hydra.resolve()
    assert sha(binary.read_bytes())==BINARY_SHA
    out=args.out;out.mkdir(parents=True,exist_ok=True)
    public=f'http://127.0.0.1:{port()}'
    admin=f'http://127.0.0.1:{port()}'
    while admin==public:admin=f'http://127.0.0.1:{port()}'
    issuer=public+'/'
    secret=secrets.token_urlsafe(32)
    system=secrets.token_hex(32)
    config={'DSN':'memory','URLS_SELF_ISSUER':issuer,'SERVE_PUBLIC_HOST':'127.0.0.1','SERVE_PUBLIC_PORT':public.rsplit(':',1)[1],
            'SERVE_ADMIN_HOST':'127.0.0.1','SERVE_ADMIN_PORT':admin.rsplit(':',1)[1],
            'STRATEGIES_ACCESS_TOKEN':'jwt','TTL_ACCESS_TOKEN':'20s','LOG_LEVEL':'error'}
    trace=[]; decisions=[]
    opener=urllib.request.build_opener(urllib.request.ProxyHandler({}))
    def http(name,url,*,data=None,obj=None,auth=False,log=True, redact=False):
        headers={};body=None
        if data is not None:
            body=urllib.parse.urlencode(data).encode();headers['Content-Type']='application/x-www-form-urlencoded'
        if obj is not None:
            body=json.dumps(obj).encode();headers['Content-Type']='application/json'
        if auth: headers['Authorization']='Basic '+base64.b64encode((CLIENT+':'+secret).encode()).decode()
        req=urllib.request.Request(url,data=body,headers=headers)
        try:
            with opener.open(req,timeout=30) as r: status=r.status; raw=r.read().decode(); response_headers=dict(r.headers)
        except urllib.error.HTTPError as e: status=e.code;raw=e.read().decode();response_headers=dict(e.headers)
        except (OSError,TimeoutError) as e:status=None;raw='';response_headers={}; error=type(e).__name__
        if log:
            safe=raw
            if redact and raw:
                # Preserve response bytes except exact credential substrings.
                parsed=json.loads(raw)
                for key in ('access_token','client_secret','registration_access_token','refresh_token'):
                    val=parsed.get(key)
                    if isinstance(val,str) and val:
                        safe=safe.replace(val,'<redacted:sha256:'+sha(val.encode())+'>')
            assert secret not in safe and system not in safe
            row={'name':name,'url':url,'http_status':status,'response_headers':response_headers,'body_sanitized':safe}
            if data is not None and 'token' in data:row['token_sha256']=sha(data['token'].encode())
            if status is None:row['transport_error']=error
            trace.append(row)
        return status,raw
    command=[str(binary),'serve','all','--dev','--sqa-opt-out']
    with tempfile.TemporaryDirectory() as tmp:
        with open(Path(tmp)/'hydra.log','w') as log:
            proc=subprocess.Popen(command,env={**os.environ,**config,'SECRETS_SYSTEM':system},stdout=log,stderr=log)
            try:
                for _ in range(120):
                    status,_=http('readiness',admin+'/health/ready',log=False)
                    if status==200:break
                    if proc.poll() is not None:raise RuntimeError('Hydra terminated')
                    time.sleep(.25)
                else:raise RuntimeError('Hydra readiness timeout')
                obj={'client_id':CLIENT,'client_secret':secret,'grant_types':['client_credentials'],
                     'scope':'reserve read','audience':[AUD,OTHER],'token_endpoint_auth_method':'client_secret_basic','access_token_strategy':'jwt'}
                status,_=http('register-client',admin+'/admin/clients',obj=obj,redact=True)
                assert status==201
                def issue(name,scope=SCOPE,aud=AUD):
                    status,raw=http(name,public+'/oauth2/token',data={'grant_type':'client_credentials','scope':scope,'audience':aud},auth=True,redact=True)
                    assert status==200
                    return json.loads(raw)['access_token']
                good=issue('issue-valid')
                status,raw=http('issuer-public-jwks',public+'/.well-known/jwks.json')
                assert status==200
                keys={k['kid']:jwt.PyJWK.from_dict(k).key for k in json.loads(raw)['keys']}
                def static(token):
                    try:
                        header=jwt.get_unverified_header(token)
                        value=jwt.decode(token,keys[header['kid']],algorithms=['RS256'],issuer=issuer,audience=AUD,
                                         options={'require':['exp','iat','iss','aud','sub','nbf']})
                        return 'allow' if value.get('client_id')==CLIENT and value.get('sub')==CLIENT and SCOPE in value.get('scp',[]) else 'deny'
                    except (jwt.PyJWTError,KeyError,ValueError):return 'deny'
                def compare(name,token):
                    offline=static(token)
                    status,raw=http('inspect-'+name,admin+'/admin/oauth2/introspect',data={'token':token})
                    if status!=200:live='hold'
                    else:
                        v=json.loads(raw)
                        live='allow' if (v.get('active') is True and v.get('client_id')==CLIENT and v.get('sub')==CLIENT and v.get('iss')==issuer and AUD in v.get('aud',[]) and SCOPE in v.get('scope','').split() and v.get('token_use')=='access_token') else 'deny'
                    decisions.append({'case':name,'token_sha256':sha(token.encode()),'static':offline,'live':live,'expected':list(EXPECTED[name]),'match':(offline,live)==EXPECTED[name]})
                compare('valid',good)
                compare('unknown','unknown-'+secrets.token_urlsafe(20))
                h,p,s=good.split('.')
                compare('tampered',h+'.'+p+'.'+('A' if s[0]!='A' else 'B')+s[1:])
                compare('wrong-scope',issue('issue-wrong-scope','read'))
                compare('wrong-audience',issue('issue-wrong-audience',aud=OTHER))
                status,_=http('revoke-valid',public+'/oauth2/revoke',data={'token':good,'token_type_hint':'access_token'},auth=True)
                assert status==200
                compare('revoked',good)
                expires=issue('issue-expiry')
                exp=jwt.decode(expires,options={'verify_signature':False})['exp']
                time.sleep(max(0,exp-time.time()+1.2))
                compare('expired',expires)
                fresh=issue('issue-outage-fresh')
                proc.terminate();proc.wait(timeout=15)
                compare('outage',fresh)
            finally:
                if proc.poll() is None:proc.terminate();proc.wait(timeout=15)
    (out/'raw-http.jsonl').write_text(''.join(json.dumps(r,sort_keys=True)+'\n' for r in trace))
    (out/'decisions.jsonl').write_text(''.join(json.dumps(r,sort_keys=True)+'\n' for r in decisions))
    metadata={'hydra':subprocess.check_output([str(binary),'version'],text=True),'binary_sha256':BINARY_SHA,'release_sha256':RELEASE_SHA,
              'python':sys.version,'pyjwt':jwt.__version__,'platform':platform.platform(),'config':config,
              'command':['hydra','serve','all','--dev','--sqa-opt-out'],'secret_storage':'ephemeral random process values; response credentials replaced with SHA-256 markers'}
    (out/'runtime.json').write_text(json.dumps(metadata,indent=2)+'\n')
    metrics={'cases':len(decisions),'expected_pairs':sum(r['match'] for r in decisions),
             'static_allows':sum(r['static']=='allow' for r in decisions),'live_allows':sum(r['live']=='allow' for r in decisions),
             'live_holds':sum(r['live']=='hold' for r in decisions),'live_denies':sum(r['live']=='deny' for r in decisions),
             'raw_responses':len(trace)}
    (out/'metrics.json').write_text(json.dumps(metrics,indent=2)+'\n')
    print(json.dumps(metrics))
    if metrics['expected_pairs']!=len(EXPECTED):raise SystemExit(1)
if __name__=='__main__':main()
