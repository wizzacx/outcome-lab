/* Public-only replay of actual captured responses; no live issuer or private keys. */
import fs from 'node:fs';import {createPublicKey,createHash,verify} from 'node:crypto';import {jwtVerify,decodeJwt} from 'jose';import {verifyStatusListJwt} from '@owf/token-status-list';
const o=process.argv[2],d=JSON.parse(fs.readFileSync(o+'/raw.json'));const plan=JSON.parse(fs.readFileSync(new URL('PLAN.json',import.meta.url)));const BASE=1893456000;
const ck=createPublicKey({key:d.issuer_public,format:'jwk'}),sk=createPublicKey({key:d.status_public,format:'jwk'});
const A=(x,m='assertion')=>{if(!x)throw Error(m)};const hash=x=>createHash('sha256').update(x).digest('hex');
const vc=(k)=>(_s,{signingInputBytes,signature})=>verify('sha256',signingInputBytes,{key:k,dsaEncoding:'ieee-p1363'},Buffer.from(signature,'base64url'))?{verified:true,signerJwk:k.export({format:'jwk'})}:{verified:false};
const check=(token,key,typ,issuer,now)=>jwtVerify(token,key,{algorithms:['ES256'],typ,issuer,currentDate:new Date(now*1000),clockTolerance:0,requiredClaims:['iss','iat','exp']});
const classify=s=>s===0?'allow':s===1||s===2?'deny':'hold';
async function replay(arm,credential,now,result,requests,warmRequests=0){
 let p;try{p=(await check(credential,ck,'oc-referenced+jwt','urn:oc:issuer',now)).payload}catch{A(requests.length===0,'invalid credential queried');return'reject'}
 let s=p.status.status_list;A(Number.isSafeInteger(s.idx)&&s.idx>=0&&new URL(s.uri).hostname==='127.0.0.1');
 let finalRequests=requests.slice(warmRequests),last=finalRequests.at(-1);
 if(arm==='direct'){
  if(!last||last.status!==200)return'hold';
  try{let z=(await check(last.response,sk,'oc-status+jwt','urn:oc:status',now)).payload;A(z.id===p.jti&&z.credential_sha256===hash(credential)&&z.iat===now);return classify(z.status)}catch{return'hold'}
 }
 const token=result.response??last?.response;
 if(!token)return'hold';
 if(result.cached){A(last===undefined||requests.length>1,'unexpected cache path');A(now<result.deadline);A(requests.some(r=>r.response===token&&r.media==='application/statuslist+jwt'))}
 else if(last?.media!=='application/statuslist+jwt'||last?.status!==200)return'hold';
 try{
  const z=await verifyStatusListJwt({jwt:token,uri:s.uri,now:new Date(now*1000),skewSeconds:0,maxAgeSeconds:10,expectedIssuer:'urn:oc:status',requiredClaims:['iss','iat','exp','ttl'],verifyJwsCallback:vc(sk),maxDecompressedBytes:4096});
  if(arm.endsWith('ttl')&&result.cached){let deadline=Math.min(z.payload.exp,z.payload.iat+10,(arm==='iat-ttl'?z.payload.iat:result.received)+z.payload.ttl);A(now<deadline&&deadline===result.deadline)}
  return classify(z.statusList.getStatus(s.idx))
 }catch{return'hold'}
}
A(d.rows.length===64&&new Set(d.rows.map(r=>r.name+':'+r.arm)).size===64);
let rows=[],batches=[];
for(const r of d.rows){
 for(const q of r.requests)A(q.bytes===Buffer.byteLength(q.response),'response bytes');
 A(r.expected===plan.cases[r.name][plan.arms.indexOf(r.arm)]);
 let decision=await replay(r.arm,r.credential,r.now,r.final,r.requests,r.warmRequests);
 A(decision===r.decision&&decision===r.expected,r.name+' '+r.arm+' '+decision);
 rows.push({name:r.name,arm:r.arm,decision});
}
for(const b of d.batch){let i=0;
 for(let e of b.evidence){
  // Each direct or live list check fetched once; cached arms retrieve first of cohort.
  let requests=b.arm==='direct'||b.arm==='live-list'?[b.requests[i]]:e.result.cached?b.requests.filter(q=>q.response===e.result.response):[b.requests[Math.floor(i/64)]];
  let result={...e.result};
  if(result.cached){ // No final request: pass the originally observed response as warm evidence.
    let dec=await replay(b.arm,e.credential,BASE+4,result,requests,requests.length);A(dec==='allow');batches.push({arm:b.arm,decision:dec});
  }else{let dec=await replay(b.arm,e.credential,BASE+4,result,requests);A(dec==='allow');batches.push({arm:b.arm,decision:dec})}
  i++;
 }
}
let m={matrix:rows.length,batch:batches.length,rows,batches};fs.writeFileSync(o+'/public-replay.json',JSON.stringify(m,null,2)+'\n');console.log('Public-only replay',rows.length,batches.length);
