"""Local synthetic selective evidence bench. No real user data or access tokens."""
import argparse,base64,collections,hashlib,json,math,os,platform,secrets,statistics,subprocess,sys,tempfile,time,urllib.request
from pathlib import Path
from jwcrypto.jwk import JWK
from jwcrypto.jws import JWS
from sd_jwt.issuer import SDJWTIssuer
from sd_jwt.holder import SDJWTHolder
from sd_jwt.verifier import SDJWTVerifier
from sd_jwt.common import SDObj
HERE=Path(__file__).resolve().parent
PLAN=json.loads((HERE/'PLAN.json').read_text())
ISS='urn:outcome:synthetic-witness';TYP='outcome-evidence+jwt';STYP='outcome-evidence+sd-jwt'
EXTRAS=('contact','cost_minor','internal_note','bin_code','customer_code')
META={'iss','iat','nbf','exp','cnf','kind','contract_sha256'}
DOMAINS={'reservation':{'asset':'urn:oc:asset:compressor-7','start':'2030-06-01T14:00:00Z','end':'2030-06-01T15:00:00Z','state':'reserved'},'invoice':{'currency':'CAD','amount_minor':12340,'line_count':2,'state':'validated'}}
class Rejected(ValueError):pass
def canonical(x):return json.dumps(x,sort_keys=True,separators=(',',':')).encode()
def sha(b):return hashlib.sha256(b).hexdigest()
def b64(b):return base64.urlsafe_b64encode(b).decode().rstrip('=')
def digest(b):return b64(hashlib.sha256(b).digest())
def dec(s):
    if not s or any(c not in 'ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789-_' for c in s):raise Rejected('base64url')
    b=base64.urlsafe_b64decode(s+'='*(-len(s)%4))
    if b64(b)!=s:raise Rejected('noncanonical base64url')
    return b
def loads(b):
    def pairs(v):
        d={}
        for k,x in v:
            if k in d:raise Rejected('duplicate member')
            d[k]=x
        return d
    return json.loads(b,object_pairs_hook=pairs)
def jwt_parts(s):
    h,p,_=s.split('.');return loads(dec(h)),loads(dec(p))
def key():return JWK.generate(kty='EC',crv='P-256')
def pub(k):return k.export_public(as_dict=True)
def signed(payload,k,typ):
    j=JWS(payload=canonical(payload));j.add_signature(k,alg='ES256',protected=json.dumps({'typ':typ,'alg':'ES256'}));return j.serialize(compact=True)
def verified(s,k,typ):
    h,p=jwt_parts(s)
    if h!={'typ':typ,'alg':'ES256'}:raise Rejected('header')
    j=JWS();j.deserialize(s);j.verify(k,alg='ES256')
    if loads(j.payload)!=p:raise Rejected('payload')
    return p
def source(contract,mode):
    z=dict(contract['terms'])
    if mode=='wrong-value':z['state']='not-fulfilled'
    z.update(contact='synthetic-contact-17',cost_minor=999,internal_note='synthetic restricted memo',bin_code='0427',customer_code='synthetic-customer-3')
    return z
def kb(token,hk,aud,nonce,iat):return signed({'aud':aud,'nonce':nonce,'iat':iat,'sd_hash':digest(token.encode())},hk,'kb+jwt')
def make(arm,contract,observed,mode,ik,hk,other,now,aud,nonce):
    facts=dict(observed);kind=contract['kind'];critical=set(contract['terms'])
    meta={'iss':ISS,'iat':now,'nbf':now-1,'exp':now+300,'kind':kind,'contract_sha256':sha(canonical(contract))}
    if mode=='wrong-contract':meta['contract_sha256']='0'*64
    if mode=='wrong-issuer':meta['iss']='urn:outcome:untrusted-witness'
    if mode=='expired-issuer':meta.update(iat=now-500,nbf=now-500,exp=now-1)
    if mode=='future-issuer':meta['nbf']=now+30
    signing_key=other if mode=='wrong-issuer' else ik
    omitted=sorted(critical)[0]
    a2=aud+'-other' if mode=='wrong-audience' else aud
    n2=nonce+'-other' if mode=='wrong-nonce' else nonce
    h2=other if mode=='wrong-holder' else hk
    if arm=='sd':
        issuer=SDJWTIssuer({**meta,**{SDObj(k):v for k,v in facts.items()}},signing_key,hk,extra_header_parameters={'typ':STYP})
        holder=SDJWTHolder(issuer.sd_jwt_issuance)
        selected=critical-({omitted} if mode=='missing-critical' else set())
        holder.create_presentation({k:True for k in selected},n2,a2,h2)
        token=holder.sd_jwt_presentation
        prefix=token.rsplit('~',1)[0]+'~'
        if mode=='stale-key-binding':token=prefix+kb(prefix,h2,a2,n2,now-120)
        if mode=='missing-key-binding':token=prefix
    else:
        if arm=='projected':facts={k:v for k,v in facts.items() if k in critical}
        if mode=='missing-critical':facts.pop(omitted)
        issuer=signed({**meta,'cnf':{'jwk':pub(hk)},**facts},signing_key,TYP)
        prefix=issuer+'~';token=prefix+kb(prefix,h2,a2,n2,now-120 if mode=='stale-key-binding' else now)
        if mode=='missing-key-binding':token=prefix
    if mode=='tampered-issuer-signature':
        parts=token.split('~');a,b,c=parts[0].split('.');c=('A' if c[0]!='A' else 'B')+c[1:];parts[0]='.'.join((a,b,c));prefix='~'.join(parts[:-1])+'~';token=prefix+kb(prefix,h2,a2,n2,now)
    return token
def strict(arm,token,ik,hk,contract,ctx,used):
    """Known flat claim profile. Cryptographic validity + exact required predicate."""
    try:
        parts=token.split('~');prefix='~'.join(parts[:-1])+'~'
        if len(parts)<2 or not parts[-1]:raise Rejected('missing key binding')
        jhead,untrusted=jwt_parts(parts[0])
        if jhead!={'alg':'ES256','typ':STYP if arm=='sd' else TYP}:raise Rejected('issuer header')
        if arm=='sd':
            # Restrict to an explicit flat object profile. Reject unmatched or
            # duplicate disclosures before invoking the upstream verifier.
            ds=untrusted.get('_sd',[]);seen=set();names=set()
            if not isinstance(ds,list) or len(ds)!=len(set(ds)) or untrusted.get('_sd_alg')!='sha-256':raise Rejected('digest set')
            for d in parts[1:-1]:
                arr=loads(dec(d));h=digest(d.encode())
                if not isinstance(arr,list) or len(arr)!=3 or not isinstance(arr[0],str) or len(dec(arr[0]))<16 or not isinstance(arr[1],str) or h not in ds or h in seen or arr[1] in names or arr[1] in META or arr[1] in untrusted:raise Rejected('unmatched or invalid disclosure')
                seen.add(h);names.add(arr[1])
            def issuer_lookup(iss,headers):
                if iss!=ISS or headers!=jhead:raise Rejected('issuer trust')
                return ik
            v=SDJWTVerifier(token,issuer_lookup,ctx['aud'],ctx['nonce'])
            claims=v.get_verified_payload()
        else:
            if len(parts)!=2:raise Rejected('unexpected disclosure')
            claims=verified(parts[0],ik,TYP)
        if claims.get('iss')!=ISS or claims.get('cnf')!={'jwk':pub(hk)} or claims.get('kind')!=contract['kind']:raise Rejected('issuer or holder or kind')
        now=ctx['now']
        if any(type(claims.get(i)) is not int for i in ('iat','nbf','exp')) or not claims['nbf']<=now<claims['exp'] or abs(now-claims['iat'])>300:raise Rejected('issuer freshness')
        k=verified(parts[-1],hk,'kb+jwt')
        if k.get('aud')!=ctx['aud'] or k.get('nonce')!=ctx['nonce'] or type(k.get('iat')) is not int or abs(now-k['iat'])>30 or k.get('sd_hash')!=digest(prefix.encode()):raise Rejected('key binding context')
        if ctx['nonce'] in used:raise Rejected('challenge consumed')
        used.add(ctx['nonce'])
        facts={i:v for i,v in claims.items() if i not in META}
        extraneous=len(set(facts)&set(EXTRAS))
        if claims.get('contract_sha256')!=sha(canonical(contract)):return 'invalid','wrong agreement',facts,extraneous
        if not set(contract['terms'])<=facts.keys():return 'held','predicate-critical fact absent',facts,extraneous
        if any(facts[k]!=v for k,v in contract['terms'].items()):return 'invalid','predicate mismatch',facts,extraneous
        return 'confirmed','predicate matched',facts,extraneous
    except Exception as e:
        # Catch only expected malformed/crypto input failures, not program faults.
        from jwcrypto.common import JWException
        from jwcrypto.jws import InvalidJWSSignature,InvalidJWSObject
        if not isinstance(e,(Rejected,ValueError,KeyError,TypeError,JWException,InvalidJWSSignature,InvalidJWSObject)):raise
        return 'rejected',type(e).__name__,{},0
def run(out):
    assert not SDJWTIssuer.unsafe_randomness
    rows=[];traces=[];observations=[]
    with tempfile.TemporaryDirectory() as td:
        folder=Path(td);files=folder/'served';files.mkdir()
        for domain,terms in DOMAINS.items():
            for mode in PLAN['cases']:
                c={'kind':domain,'terms':terms};(files/f'{domain}-{mode}.json').write_bytes(canonical(source(c,mode)))
        code="from http.server import ThreadingHTTPServer,SimpleHTTPRequestHandler; s=ThreadingHTTPServer(('127.0.0.1',0),SimpleHTTPRequestHandler); print(s.server_port,flush=True); s.serve_forever()"
        p=subprocess.Popen([sys.executable,'-u','-c',code],cwd=files,stdout=subprocess.PIPE,stderr=subprocess.DEVNULL,text=True)
        try:
            port=int(p.stdout.readline());opener=urllib.request.build_opener(urllib.request.ProxyHandler({}))
            for domain,terms in DOMAINS.items():
              for mode,expected in PLAN['cases'].items():
                contract={'kind':domain,'terms':terms}
                with opener.open(f'http://127.0.0.1:{port}/{domain}-{mode}.json',timeout=5) as r:raw=r.read();status=r.status
                assert status==200
                observed=loads(raw);observations.append({'domain':domain,'case':mode,'status':status,'sha256':sha(raw),'observed':observed})
                ik,hk,other=key(),key(),key()
                for arm in PLAN['arms']:
                    now=int(time.time());ctx={'now':now,'nonce':secrets.token_hex(16),'aud':'urn:outcome:synthetic-reviewer'}
                    t=make(arm,contract,observed,mode,ik,hk,other,now,ctx['aud'],ctx['nonce']);used=set()
                    first=None
                    if mode=='replay':
                        z=strict(arm,t,ik,hk,contract,ctx,used);first=z[0];assert first=='confirmed'
                    start=time.monotonic_ns();decision,reason,facts,extra=strict(arm,t,ik,hk,contract,ctx,used)
                    row={'domain':domain,'case':mode,'arm':arm,'expected':expected,'decision':decision,'first_use':first,'wire_bytes':len(t.encode()),'business_claims':len(facts),'extraneous_claims':extra,'elapsed_us':(time.monotonic_ns()-start)//1000}
                    rows.append(row);traces.append({**row,'reason':reason,'agreement':contract,'context':ctx,'issuer_public':pub(ik),'holder_public':pub(hk),'presentation':t,'disclosed':facts})
        finally:p.terminate();p.wait(timeout=5);p.stdout.close()
    out.mkdir()
    wr(out/'rows.json',rows);wr(out/'trace.json',traces);wr(out/'observations.json',observations)
def wr(p,v):p.write_text(json.dumps(v,indent=2,sort_keys=True)+'\n')
def audit(out):
    rows=loads((out/'rows.json').read_bytes());tr=loads((out/'trace.json').read_bytes());ob=loads((out/'observations.json').read_bytes())
    assert len(rows)==len(tr)==84 and len(ob)==28 and len({(r['domain'],r['case'],r['arm']) for r in rows})==84
    for o in ob:assert o['status']==200 and sha(canonical(o['observed']))==o['sha256']
    counts={};replay=[]
    for row,t in zip(rows,tr):
        assert row=={k:t[k] for k in row} and row['expected']==PLAN['cases'][row['case']]
        ik=JWK.from_json(json.dumps(t['issuer_public']));hk=JWK.from_json(json.dumps(t['holder_public']));used=set()
        if row['case']=='replay':assert strict(row['arm'],t['presentation'],ik,hk,t['agreement'],t['context'],used)[0]=='confirmed'
        decision,reason,facts,extra=strict(row['arm'],t['presentation'],ik,hk,t['agreement'],t['context'],used)
        assert decision==row['decision'] and facts==t['disclosed'] and extra==row['extraneous_claims'] and len(facts)==row['business_claims']
        if row['case']=='valid':
            assert set(t['agreement']['terms'])<=facts.keys()
            assert all(facts[k]==v for k,v in t['agreement']['terms'].items())
        replay.append({'domain':row['domain'],'arm':row['arm'],'case':row['case'],'decision':decision})
    for arm in PLAN['arms']:
        r=[x for x in rows if x['arm']==arm];v=[x for x in r if x['case']=='valid']
        counts[arm]={'cases':len(r),'correct':sum(x['decision']==x['expected'] for x in r),'false_confirmations':sum(x['decision']=='confirmed' and x['expected']!='confirmed' for x in r),'dispositions':dict(collections.Counter(x['decision'] for x in r)),'valid_business_claims':[x['business_claims'] for x in v],'valid_extraneous_claims':[x['extraneous_claims'] for x in v],'valid_wire_bytes':[x['wire_bytes'] for x in v]}
    wr(out/'metrics.json',{'cases':len(rows),'http_observations':len(ob),'public_replays':len(replay),'arms':counts})
    wr(out/'public-replay.json',replay)
    assert all(r['decision']==r['expected'] for r in rows)
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('action',choices=('run','audit'));p.add_argument('out',type=Path);a=p.parse_args();(run if a.action=='run' else audit)(a.out)
