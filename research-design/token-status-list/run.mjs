import fs from 'node:fs';import {fork} from 'node:child_process';import http from 'node:http';import {generateKeyPairSync,createPublicKey,sign,verify,createHash} from 'node:crypto';
import {SignJWT,jwtVerify,decodeJwt} from 'jose';
import {StatusList,signStatusListJwt,verifyStatusListJwt,fetchStatusList} from '@owf/token-status-list';
const root=new URL('.',import.meta.url);const plan=JSON.parse(fs.readFileSync(new URL('PLAN.json',root)));
const BASE=1893456000, ISS='urn:oc:issuer', STATUS='urn:oc:status', N=8192;
const b64=x=>Buffer.from(x).toString('base64url'),hash=x=>createHash('sha256').update(x).digest('hex'),pair=()=>generateKeyPairSync('ec',{namedCurve:'P-256'}),pub=k=>k.export({format:'jwk'}),assert=(x,m='assertion')=>{if(!x)throw Error(m)};
const proof=(p,k,typ)=>new SignJWT(p).setProtectedHeader({alg:'ES256',typ}).sign(k);
const check=(token,key,typ,issuer,now)=>jwtVerify(token,key,{algorithms:['ES256'],typ,issuer,currentDate:new Date(now*1000),clockTolerance:0,requiredClaims:['iss','iat','exp']});
const signcb=k=>(_s,{signingInputBytes})=>({signature:b64(sign('sha256',signingInputBytes,{key:k.privateKey,dsaEncoding:'ieee-p1363'})),signerJwk:pub(k.publicKey)});
const verifycb=k=>(_s,{signingInputBytes,signature})=>verify('sha256',signingInputBytes,{key:k,dsaEncoding:'ieee-p1363'},Buffer.from(signature,'base64url'))?{verified:true,signerJwk:pub(k)}:{verified:false};
function list(cohort,truth,idx){let vals=Array.from({length:N},(_,i)=>i>=128&&i%8===0?1:0);if(idx<N)vals[idx]=truth;return new StatusList(vals,2)}
if(process.argv[2]==='server'){
 const k=pair(),other=pair();let conf;let base;
 const server=http.createServer(async(req,res)=>{
  let body='',reply='',code=200,type='application/json',observedId=null;
  try{
   if(req.method==='POST'){for await(const c of req)body+=c;const q=JSON.parse(body);observedId=q.id;
    if(conf.outage){code=503;reply='unavailable'}
    else{const current=q.id===conf.id?conf.truth:(conf.batch&&/^batch-[01]-\d+$/.test(q.id)?0:3);
      reply=await proof({iss:STATUS,iat:conf.now,exp:conf.now+2,id:q.id,credential_sha256:q.credential_sha256,status:current},k.privateKey,'oc-status+jwt');type='application/jwt'} }
   else if(req.method==='GET'&&/^\/list\/[01]$/.test(req.url)){
    if(conf.outage){code=503;reply='unavailable'}
    else {let uri=base+req.url,iat=conf.iat,exp=conf.exp,v=conf.published;
      const s=await signStatusListJwt({statusList:list(0,v,conf.idx),payload:{iss:STATUS,sub:conf.badUri?base+'/list/wrong':uri,iat,exp,ttl:5},signer:{method:'custom',alg:'ES256'},signJwsCallback:signcb(conf.badKey?other:k)});
      reply=s.jwt;type=conf.badMedia?'text/plain':'application/statuslist+jwt'} }
   else{code=404;reply='missing'}
  }catch(e){code=500;reply='server-error';process.send({kind:'error',name:e.name,message:e.message})}
  res.writeHead(code,{'content-type':type,'cache-control':'max-age=3600'});res.end(reply);
  process.send({kind:'request',method:req.method,path:req.url,id:observedId,status:code,bytes:Buffer.byteLength(reply),response:reply,media:type});
 });
 server.listen(0,'127.0.0.1',()=>{base='http://127.0.0.1:'+server.address().port;process.send({kind:'ready',base,public:pub(k.publicKey)})});
 process.on('message',x=>{conf=x;process.send({kind:'configured'})});
}else{
 const out=process.argv[3];const k=pair();const wrong=pair();
 const child=fork(new URL(import.meta.url),['server'],{stdio:['ignore','ignore','inherit','ipc']});let logs=[],waiters=[];
 child.on('message',m=>{if(m.kind==='request')logs.push(m);else if(m.kind==='error')console.error('issuer',m.name,m.message);else{const w=waiters.shift();if(w)w(m)}});
 const event=()=>new Promise(r=>waiters.push(r));const ready=await event(),base=ready.base,sk=createPublicKey({key:ready.public,format:'jwk'});
 async function cfg(c){const w=event();child.send(c);assert((await w).kind==='configured')}
 const context=(c,now)=>({id:'test',idx:7,truth:0,published:0,iat:BASE,exp:BASE+20,now:BASE+now,...c});
 function scenario(name){let t=8,c={};switch(name){case'valid':t=4;break;case'revoked-unpublished':t=4;c={truth:1};break;case'revoked-published-before-fetch-ttl':t=6;c={truth:1,published:1,iat:BASE+5};break;case'revoked-after-ttl':c={truth:1,published:1,iat:BASE+5};break;case'suspended':c={truth:2,published:2,iat:BASE+5};break;case'unknown-code':c={truth:3,published:3,iat:BASE+5};break;case'outage-within-cache':t=4;c={outage:true};break;case'outage-after-ttl':c={outage:true};break;case'expired-list':c={exp:BASE+1};break;case'wrong-list-key':c={badKey:true};break;case'wrong-list-uri':c={badUri:true};break;case'wrong-list-media':c={badMedia:true};break;case'out-of-range':c={idx:N+1,truth:3};break;case'stale-snapshot-replayed':t=12;c={truth:1};break;}return context(c,t)}
 const classify=s=>s===0?'allow':s===1||s===2?'deny':'hold';
 async function issue(id,idx,cohort,mode){return proof({iss:ISS,sub:id,jti:id,iat:BASE,exp:mode==='expired-credential'?BASE+1:BASE+100,status:{status_list:{idx,uri:base+'/list/'+cohort}}},mode==='wrong-credential-signature'?wrong.privateKey:k.privateKey,'oc-referenced+jwt')}
 async function verifyCredential(cred,now){try{const {payload}=await check(cred,k.publicKey,'oc-referenced+jwt',ISS,now);let s=payload.status?.status_list;assert(Number.isSafeInteger(s.idx)&&s.idx>=0&&[base+'/list/0',base+'/list/1'].includes(s.uri));return payload}catch{return null}}
 async function listCheck(jwt,uri,idx,now){const r=await verifyStatusListJwt({jwt,uri,now:new Date(now*1000),skewSeconds:0,maxAgeSeconds:10,expectedIssuer:STATUS,requiredClaims:['iss','iat','exp','ttl'],verifyJwsCallback:verifycb(sk),maxDecompressedBytes:4096});return {state:r.statusList.getStatus(idx),payload:r.payload}}
 const caches=new Map();
 async function decide(arm,cred,now){
  const p=await verifyCredential(cred,now);if(!p)return {decision:'reject'};
  const {idx,uri}=p.status.status_list;
  try {
   if(arm==='direct'){
    const res=await fetch(base+'/status',{method:'POST',headers:{'content-type':'application/json'},body:JSON.stringify({id:p.jti,credential_sha256:hash(cred)})});let tok=await res.text();if(!res.ok)return{decision:'hold'};
    const {payload:z}=await check(tok,sk,'oc-status+jwt',STATUS,now);assert(z.id===p.jti&&z.credential_sha256===hash(cred)&&z.iat===now);return{decision:classify(z.status),response:tok};
   }
   let entry=caches.get(uri),cached=false;
   if(arm==='live-list'||!entry||now>=entry.deadline){const token=await fetchStatusList({uri,acceptedFormats:['jwt']});assert(typeof token==='string');
     const z=await listCheck(token,uri,idx,now),deadline=Math.min(z.payload.exp,z.payload.iat+10,(arm==='iat-ttl'?z.payload.iat:now)+z.payload.ttl);
     if(arm!=='live-list')caches.set(uri,{token,deadline,received:now});
     return {decision:classify(z.state),response:token,received:now,cached:false,deadline};
   }
   const z=await listCheck(entry.token,uri,idx,now);return{decision:classify(z.state),response:entry.token,received:entry.received,cached:true,deadline:entry.deadline};
  }catch(e){return{decision:'hold',error:e.name}}
 }
 // Wait for child IPC after actual response arrival.
 const flush=()=>new Promise(r=>setTimeout(r,20));
 let rows=[],batch=[];
 try{
  for(const [name,expected] of Object.entries(plan.cases)){
   const c=scenario(name),cred=await issue(c.id,c.idx,0,name);
   for(const [i,arm] of plan.arms.entries()){
    caches.clear();logs=[];let warm=null;
    if(arm.endsWith('ttl')&&!['expired-credential','wrong-credential-signature','out-of-range'].includes(name)){
     await cfg(context({},2));warm=await decide(arm,cred,BASE+2);assert(warm.decision==='allow','warm');
    }
    await cfg(c);await flush();const warmRequests=logs.length;const z=await decide(arm,cred,c.now);await flush();
    rows.push({name,arm,expected:expected[i],decision:z.decision,truth:c.truth,published:c.published,now:c.now,credential:cred,context:c,warm,warmRequests,final:z,requests:logs.slice()});
   }
  }
  for(const arm of plan.arms){caches.clear();logs=[];await cfg(context({batch:true},4));let decisions=[],evidence=[];
   for(let cohort=0;cohort<2;cohort++)for(let i=0;i<64;i++){const cred=await issue('batch-'+cohort+'-'+i,i,cohort,'valid');const z=await decide(arm,cred,BASE+4);decisions.push(z.decision);evidence.push({credential:cred,result:z})}
   await flush();batch.push({arm,decisions,evidence,requests:logs.slice()});
  }
 }finally{child.kill();await new Promise(r=>child.once('exit',r))}
 fs.mkdirSync(out);fs.writeFileSync(out+'/raw.json',JSON.stringify({issuer_public:pub(k.publicKey),status_public:ready.public,rows,batch},null,2)+'\n');
 const metrics={cases:rows.length,arms:{},batch:{}};
 for(const arm of plan.arms){const rs=rows.filter(r=>r.arm===arm);metrics.arms[arm]={correct:rs.filter(r=>r.decision===r.expected).length,decisions:rs.length,allowed_when_revoked:rs.filter(r=>r.decision==='allow'&&r.truth===1).length,holds:rs.filter(r=>r.decision==='hold').length,precheck_rejects:rs.filter(r=>r.decision==='reject'&&r.requests.length===0).length,final_requests:rs.reduce((n,r)=>n+r.requests.length-r.warmRequests,0)};
 const b=batch.find(x=>x.arm===arm);metrics.batch[arm]={decisions:b.decisions.length,allows:b.decisions.filter(x=>x==='allow').length,requests:b.requests.length,body_bytes:b.requests.reduce((n,r)=>n+r.bytes,0),unique_credential_ids_visible:new Set(b.requests.map(r=>r.id).filter(Boolean)).size,unique_list_paths:new Set(b.requests.filter(r=>r.method==='GET').map(r=>r.path)).size}}
 fs.writeFileSync(out+'/metrics.json',JSON.stringify(metrics,null,2)+'\n');console.log(metrics);assert(rows.every(r=>r.decision===r.expected),'matrix mismatch');assert(batch.every(b=>b.decisions.every(x=>x==='allow')),'batch mismatch');
}
