// Independent implementation in JavaScript of the scoped decision contract.
// Public test keys only. Not a production cryptographic or identity protocol.
const crypto=require('node:crypto');
const readline=require('node:readline');
const sorted=v=>Array.isArray(v)?v.map(sorted):(v!==null&&typeof v==='object'?Object.fromEntries(Object.keys(v).sort().map(k=>[k,sorted(v[k])])):v);
const bytes=v=>JSON.stringify(sorted(v));
const hash=v=>crypto.createHash('sha256').update(bytes(v)).digest('hex');
const roles=new Set(['buyer','merchant','observer-a','observer-b']);
function verified(envelope,principal){
 if(!envelope||Object.keys(envelope).sort().join(',')!=='body,issuer,tag'||!roles.has(principal)||envelope.issuer!==principal||!envelope.body||typeof envelope.body!=='object'||typeof envelope.tag!=='string')return false;
 const mac=crypto.createHmac('sha256','public-fixture-'+principal).update(bytes(envelope.body)).digest('hex');
 return mac===envelope.tag;
}
function decide(packet){
 try{
 const {profile,authorization,commitment,receipt,evidence,clock}=packet;
 if(!profile.opt_in||profile.origin!==packet.expected_origin||profile.service!==packet.expected_service)return 'reject';
 if(!verified(authorization,'buyer')||!verified(commitment,'merchant')||!verified(receipt,'merchant'))return 'reject';
 const buyer=authorization.body,order=commitment.body,done=receipt.body;
 if(order.terms.origin!==profile.origin||order.terms.service!==profile.service||order.terms.artifact!==profile.artifact)return 'reject';
 if(buyer.scope!=='perform-synthetic-service'||buyer.terms_hash!==hash(order.terms)||order.authorization_hash!==hash(authorization))return 'reject';
 if(!(buyer.not_before<=order.accepted_tick&&order.accepted_tick<buyer.not_after&&order.accepted_tick<=done.event_tick&&done.event_tick<=clock))return 'reject';
 if(done.transaction!==order.transaction||done.commitment_hash!==hash(commitment))return 'reject';
 const status=['complete','failed','partial'];if(!status.includes(done.status))return 'reject';
 const seen=new Set(), observations=new Set();
 for(const observation of evidence){
  if(!['observer-a','observer-b'].includes(observation?.issuer)||!verified(observation,observation.issuer))return 'reject';
  const d=hash(observation);if(seen.has(d))continue;seen.add(d);
  const e=observation.body;
  if(e.transaction!==order.transaction||e.commitment_hash!==hash(commitment)||e.artifact!==order.terms.artifact||!(done.event_tick<=e.event_tick&&e.event_tick<=clock)||!status.includes(e.status))return 'reject';
  if(e.source!==done.source)observations.add(e.status);
 }
 if(observations.size!==1||!observations.has(done.status))return 'defer';
 return done.status==='complete'?'approve':done.status==='failed'?'reject':'defer';
 } catch(e){return 'reject'}
}
const rl=readline.createInterface({input:process.stdin});
rl.on('line',line=>{try{console.log(JSON.stringify({decision:decide(JSON.parse(line))}))}catch(e){console.log(JSON.stringify({decision:'reject'}))}});
