"""Experimental local integration: existing OAuth + signed exact scope + resource transaction.
No remote atomicity or production authority claim.
"""
import argparse,base64,hashlib,json,sqlite3,time,urllib.parse,urllib.request,urllib.error,sys
from pathlib import Path
from http.server import ThreadingHTTPServer,BaseHTTPRequestHandler
import jwt
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
# Reuse existing, frozen resource revocation and durable journaling implementation.
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'research-design/revocation-barrier'))
from server import canon,digest,signed,valid,post,con,resource as revoke_resource,authority as outbox
CLIENT='lab-machine-client';AUD='urn:outcome-lab:resource';OTHER='urn:outcome-lab:other'
def th(t):return hashlib.sha256(t.encode()).hexdigest()
def http(url,form=None,auth=None):
    h={};data=None
    if form is not None:data=urllib.parse.urlencode(form).encode();h['Content-Type']='application/x-www-form-urlencoded'
    if auth:h['Authorization']='Basic '+base64.b64encode(auth.encode()).decode()
    try:
        with urllib.request.build_opener(urllib.request.ProxyHandler({})).open(urllib.request.Request(url,data=data,headers=h),timeout=2) as r:
            raw=r.read();return r.status,json.loads(raw) if raw else {}
    except urllib.error.HTTPError as e:return e.code,{}
    except OSError:return None,{}
def offline(a,t):
    try:
        keys=json.loads(Path(a.jwks).read_text());k=next(x for x in keys['keys'] if x['kid']==jwt.get_unverified_header(t)['kid'])
        b=jwt.decode(t,jwt.PyJWK.from_dict(k).key,algorithms=['RS256'],issuer=a.issuer,audience=AUD,options={'require':['exp','iat','iss','aud','sub','nbf']})
        return b.get('client_id')==CLIENT and b.get('sub')==CLIENT and 'reserve' in b.get('scp',[])
    except (jwt.PyJWTError,KeyError,ValueError,StopIteration,TypeError):return False
def live(a,t):
    status,v=http(a.admin+'/admin/oauth2/introspect',{'token':t})
    if status!=200:return 'unresolved'
    return 'allow' if v.get('active') is True and v.get('client_id')==CLIENT and v.get('sub')==CLIENT and v.get('iss')==a.issuer and AUD in v.get('aud',[]) and 'reserve' in v.get('scope','').split() and v.get('token_use')=='access_token' else 'blocked'
def contract_ok(c):
    return type(c)==dict and set(c)=={'tx','service','buyer','resource','currency','price_minor','lease_ms','arm'} and c['service']=='equipment-reservation' and c['buyer']==CLIENT and type(c['resource'])==int and c['currency']=='CAD' and type(c['price_minor'])==int and 0<=c['price_minor']<=2000 and c['lease_ms'] in (800,10000) and c['arm'] in ('live','lease')
def grant_ok(a,g,t,c):
    return valid(g,a.authority) and contract_ok(c) and g['body']=={'kind':'grant','contract':c,'tx':c['tx'],'token_sha256':th(t),'subject':CLIENT,'action':'reserve','audience':AUD} and offline(a,t)
def exact(a,p):
    g,m,t,c=p.get('grant'),p.get('merchant'),p.get('token'),p.get('contract')
    return isinstance(t,str) and grant_ok(a,g,t,c) and valid(m,a.merchant) and m['body']=={'kind':'merchant-acceptance','tx':c['tx'],'grant_sha256':digest(g),'contract_sha256':digest(c)}
def grant(a,key,p):
    t,c=p['token'],p['contract']
    if not contract_ok(c) or not offline(a,t):return {'state':'blocked'}
    st=live(a,t)
    if st!='allow':return {'state':st}
    return signed({'kind':'grant','contract':c,'tx':c['tx'],'token_sha256':th(t),'subject':CLIENT,'action':'reserve','audience':AUD},key)
def merchant(a,key,p):
    g,t,c=p['grant'],p['token'],p['contract']
    if not grant_ok(a,g,t,c):return {'state':'blocked'}
    st=live(a,t)
    if st!='allow':return {'state':st}
    return signed({'kind':'merchant-acceptance','tx':c['tx'],'grant_sha256':digest(g),'contract_sha256':digest(c)},key)
def serve_resource(a,key,path,p):
    if path=='/revoke':return revoke_resource(a,key,path,p)
    if path not in ('/install','/consume') or not exact(a,p):return {'state':'blocked','reason':'invalid-acceptance'}
    c,g,t=p['contract'],p['grant'],p['token'];tx=c['tx'];h=digest(c)
    with con(a.pgport) as z:
        z.execute("SET LOCAL lock_timeout='15s'")
        if path=='/install':
            st=live(a,t)
            if st!='allow':return {'state':st,'reason':'authority'}
            z.execute("INSERT INTO permits(tx,contract,grant_digest,state,expires_at) VALUES(%s,%s,%s,'open',LEAST(clock_timestamp()+(%s*interval '1 millisecond'),to_timestamp(%s))) ON CONFLICT DO NOTHING",(tx,h,digest(g),c['lease_ms'],jwt.decode(t,options={'verify_signature':False})['exp']))
            row=z.execute('SELECT contract,grant_digest,state,expires_at FROM permits WHERE tx=%s',(tx,)).fetchone()
            if row[:2]!=(h,digest(g)):return {'state':'blocked','reason':'conflict'}
            return {'state':'installed','expires_at':row[3].isoformat(),'existing_state':row[2]}
        row=z.execute('SELECT contract,grant_digest,state,expires_at FROM permits WHERE tx=%s FOR UPDATE',(tx,)).fetchone()
        if not row or row[:2]!=(h,digest(g)):return {'state':'blocked','reason':'binding'}
        old=row[2];transition=None
        if old=='open':
            # Resource clock checked after obtaining lock, including after slow live introspection.
            if z.execute('SELECT clock_timestamp()>=%s',(row[3],)).fetchone()[0]:return {'state':'blocked','reason':'lease-expired'}
            if not offline(a,t):return {'state':'blocked','reason':'token-expired-or-invalid'}
            if c['arm']=='live':
                st=live(a,t)
                if st!='allow':return {'state':st,'reason':'authority'}
            if z.execute('SELECT clock_timestamp()>=%s',(row[3],)).fetchone()[0]:return {'state':'blocked','reason':'lease-expired'}
            if not offline(a,t):return {'state':'blocked','reason':'token-expired-or-invalid'}
            changed=z.execute("UPDATE permits SET state='consumed' WHERE tx=%s AND expires_at>clock_timestamp() RETURNING tx",(tx,)).fetchone()
            if not changed:return {'state':'blocked','reason':'lease-expired'}
            z.execute('INSERT INTO effects VALUES(%s,%s)',(tx,h))
            transition=z.execute("INSERT INTO events(tx,operation,old_state,new_state) VALUES(%s,'/consume','open','consumed') RETURNING seq",(tx,)).fetchone()[0]
            old='consumed'
        z.commit()
        return signed({'kind':'resource-state','tx':tx,'contract_sha256':h,'state':old,'operation':path,'transition_seq':transition,'result':'consumed' if old=='consumed' else 'blocked'},key)
def authority(a,key,path,p):
    if path=='/grant':return grant(a,key,p)
    if path!='/request':return {'state':'blocked'}
    # Confirm issuer revocation before enqueuing the resource-side request; not atomic across stores.
    # Durable outbox retry avoids repeating the issuer call after local intent persisted.
    g,t,c=p['grant'],p['token'],p['contract']
    if not grant_ok(a,g,t,c) or p['tx']!=c['tx'] or p['contract_sha256']!=digest(c):return {'state':'blocked','reason':'invalid-grant'}
    with sqlite3.connect(a.journal,timeout=5) as z:
        z.execute('CREATE TABLE IF NOT EXISTS outbox(tx TEXT PRIMARY KEY,contract TEXT,arm TEXT,request TEXT,result TEXT)')
        prev=z.execute('SELECT contract FROM outbox WHERE tx=?',(p['tx'],)).fetchone()
    status=200 if prev else http(a.public+'/oauth2/revoke',{'token':t,'token_type_hint':'access_token'},CLIENT+':'+Path(a.secret).read_text())[0]
    if status!=200:return {'state':'unresolved','reason':'issuer-revoke-unavailable','oauth_status':status}
    result=outbox(a,key,path,p);return {**result,'oauth_status':status,'issuer_called':not bool(prev)}
def main():
    p=argparse.ArgumentParser()
    for k in ('role','keyfile','authority','merchant','resource','proxy','journal','public','admin','issuer','jwks','secret'):p.add_argument('--'+k)
    p.add_argument('--pgport',type=int);a=p.parse_args();key=Ed25519PrivateKey.from_private_bytes(Path(a.keyfile).read_bytes())
    class H(BaseHTTPRequestHandler):
        def log_message(self,*x):pass
        def do_POST(self):
            try:
                b=json.loads(self.rfile.read(int(self.headers['Content-Length'])))
                if a.role=='resource':r=serve_resource(a,key,self.path,b)
                elif a.role=='merchant':r=merchant(a,key,b) if self.path=='/accept' else {'state':'blocked'}
                else:r=authority(a,key,self.path,b)
                raw=canon(r);self.send_response(200);self.send_header('Content-Length',str(len(raw)));self.end_headers();self.wfile.write(raw)
            except (ValueError,KeyError,TypeError):self.send_error(400)
    s=ThreadingHTTPServer(('127.0.0.1',0),H);print(s.server_port,flush=True);s.serve_forever()
if __name__=='__main__':main()
