// Independent ordinary Node.js implementation; no Python client imports.
const crypto = require('node:crypto');
const CAP='example.outcome.service', EXT='example.outcome.observation', VERSION='2026-08-25';
function canonical(value) {
  if (Array.isArray(value)) return '['+value.map(canonical).join(',')+']';
  if (value && typeof value==='object') return '{'+Object.keys(value).sort().map(k=>JSON.stringify(k)+':'+canonical(value[k])).join(',')+'}';
  return JSON.stringify(value);
}
const sha = x => crypto.createHash('sha256').update(canonical(x)).digest('hex');
function evidence(wire, role, tx, fingerprint, domain) {
  try {
    const b=wire.body,p=b.predicate,m=crypto.createHmac('sha256','public-demo-only-'+role).update(canonical(b)).digest('hex');
    if (typeof wire.mac!=='string'||wire.mac.length!==64||!crypto.timingSafeEqual(Buffer.from(m),Buffer.from(wire.mac)))return null;
    if (b._type!=='https://in-toto.io/Statement/v1'||b.predicateType!=='https://example.invalid/outcome/fulfillment/v1')return null;
    if(canonical(b.subject)!==canonical([{name:'commitment',digest:{sha256:fingerprint}}]))return null;
    return p.tx===tx&&p.domain===domain&&['met','not_met'].includes(p.status)?p.status:null;
  } catch {return null}
}
async function run(a) {
  const records=[],merchant=a.merchant,receiver=a.receiver,tx=a.tx,grant=a.grant;
  if (![merchant,receiver].every(u=>u.startsWith('http://127.0.0.1:')))throw Error('loopback only');
  async function request(origin,path,obj) {
    const raw=obj===undefined?undefined:canonical(obj),start=process.hrtime.bigint();
    const resp=await fetch(origin+path,{method:raw===undefined?'GET':'POST',headers:raw===undefined?{}:{'Content-Type':'application/json'},body:raw,signal:AbortSignal.timeout(5000)});
    const text=await resp.text(),body=path==='/'?text:JSON.parse(text);
    records.push({path,status:resp.status,request_bytes:Buffer.byteLength(raw??''),response_bytes:Buffer.byteLength(text),elapsed_us:Number((process.hrtime.bigint()-start)/1000n),body});
    return [resp.status,body];
  }
  const result=decision=>({decision,events:records});
  let [code,body]=await request(merchant,'/');
  if(code!==200||!body.includes('href="/profile"'))return result('defer');
  [code,body]=await request(merchant,'/profile');
  if(code!==200||body.service!==a.domain)return result('defer');
  const capabilities={[CAP]:[{version:VERSION}],[EXT]:[{version:VERSION,extends:[CAP]}]};
  if(a.mode==='orphan-extension')delete capabilities[CAP];
  const profile={ucp:{version:a.mode==='unsupported-version'?'2025-01-01':VERSION,capabilities}};
  [code,body]=await request(merchant,'/negotiate',{profile});
  if(code!==200||!(CAP in (body.capabilities??{})))return result('reject');
  const terms=a.mode==='altered-terms'?{...a.terms,units:2}:a.terms,fingerprint=sha(terms);
  [code,body]=await request(merchant,'/commit',{tx,terms,grant,client:a.client,profile});
  if(code!==200)return result('reject');
  if(body.terms!==fingerprint||body.tx!==tx)return result('defer');
  const execution={tx,terms:fingerprint,grant,lose_response:a.mode==='lost-response'};
  [code,body]=await request(merchant,'/execute',execution);
  if(code===503){execution.lose_response=false;[code,body]=await request(merchant,'/execute',execution);}
  if(code!==200)return result('defer');
  const claim=evidence(body,'merchant',tx,fingerprint,a.domain);
  const faults={'missing-observation':'missing','wrong-subject':'wrong-subject','bad-signature':'bad-signature','conflicting-observation':'conflict'};
  [code,body]=await request(receiver,'/observe',{tx,fault:faults[a.mode]??'none'});
  if(claim===null)return result('defer');
  if(a.policy==='merchant-signed')return result(claim==='met'?'approve':'reject');
  const observed=code===200?evidence(body,'observer',tx,fingerprint,a.domain):null;
  if(observed===null||observed!==claim)return result('defer');
  return result(observed==='met'?'approve':'reject');
}
(async()=>{let text='';for await(const x of process.stdin)text+=x;process.stdout.write(JSON.stringify(await run(JSON.parse(text)))+'\n')})().catch(e=>{console.error(e.message);process.exit(1)});
