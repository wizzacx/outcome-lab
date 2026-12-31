// SPDX-License-Identifier: Apache-2.0
// Ordinary v0.2 client; cryptography delegated to pinned jose package.
// Use npm ci in infrastructure/merchant-web, then pass synthetic JSON on stdin.
// Effect recorded is not a claim of independent fulfillment.
const fs=require("node:fs");
const crypto=require("node:crypto");
const path=require("node:path");
const canon=x=>JSON.stringify(x,(_,v)=>v&&typeof v==="object"&&!Array.isArray(v)?Object.fromEntries(Object.keys(v).sort().map(k=>[k,v[k]])):v);
const digest=x=>crypto.createHash("sha256").update(canon(x)).digest("hex");
const toksha=x=>crypto.createHash("sha256").update(x,"ascii").digest("hex");
const key=x=>crypto.createPublicKey({key:Buffer.concat([Buffer.from("302a300506032b6570032100","hex"),Buffer.from(x,"hex")]),format:"der",type:"spki"});
async function run(a){
 const {jwtVerify}=await import(require.resolve("jose",{paths:[path.join(__dirname,"merchant-web")]}));
 if(!/^http:\/\/127\.0\.0\.1:[0-9]+$/.test(a.merchant))throw Error("loopback only");
 if(!["digital-build","equipment-reservation"].includes(a.domain))throw Error("unsupported domain");
 const t={domain:a.domain,service:a.domain,units:1,limit:12,cost:2};
 const get=async(p,b)=>{const r=await fetch(a.merchant+p,b===undefined?{redirect:"error"}:{method:"POST",headers:{"content-type":"application/json"},body:canon(b),redirect:"error"});return {status:r.status,body:p==="/"?await r.text():await r.json()}};
 let page=await get("/");if(page.status!==200||!page.body.includes('href="/profile"'))return {status:"not-discovered"};
 let profile=await get("/profile");if(profile.status!==200||profile.body.service!==a.domain||profile.body.profile!=="oc-commitment-v0.2")return {status:"unsupported-profile"};
 const check=async(token,pub,typ,iss,aud,fields)=>{
   const v=await jwtVerify(token,key(pub),{algorithms:["EdDSA"],issuer:iss,audience:aud,typ,requiredClaims:["iat","nbf","exp","iss","aud","sub","jti"]});
   if(canon(v.protectedHeader)!==canon({alg:"EdDSA",typ})||Object.keys(v.payload).sort().join(",")!==fields.slice().sort().join(",")||!["iat","nbf","exp"].every(k=>Number.isInteger(v.payload[k]))||v.payload.exp-v.payload.iat>600||v.payload.iat>v.payload.nbf||v.payload.nbf>=v.payload.exp)throw Error("bad token scope");
   return v.payload;
 };
 const g=await check(a.grant,a.authority_public,"oc-delegation+jwt","oc-authority","oc-service:"+a.domain,["iss","aud","sub","jti","iat","nbf","exp","tx","terms_sha256","budget"]);
 if(g.aud!=="oc-service:"+a.domain||g.tx!==a.tx||g.jti!==a.tx||g.sub!==a.client||g.terms_sha256!==digest(t)||!Number.isInteger(g.budget)||g.budget<t.cost)throw Error("unauthorized");
 const commit=await get("/commit",{tx:a.tx,terms:t,client:a.client,grant:a.grant,profile:{ucp:profile.body.ucp}});
 if(commit.status!==200)return {status:"commit-refused",http:commit.status};
 const receipt=commit.body.receipt;
 const c=await check(receipt,a.merchant_public,"oc-commitment+jwt","oc-merchant:"+a.domain,"oc-receiver:"+a.domain,["iss","aud","sub","jti","iat","nbf","exp","tx","terms_sha256","delegation_sha256"]);
 if(c.aud!=="oc-receiver:"+a.domain||c.tx!==a.tx||c.jti!==a.tx||c.sub!==a.client||c.terms_sha256!==digest(t)||c.delegation_sha256!==toksha(a.grant)||c.exp>g.exp||commit.body.tx!==a.tx||commit.body.terms!==digest(t))throw Error("commitment mismatch");
 const effect=await get("/execute",{tx:a.tx,terms:t,grant:a.grant,receipt});
 return {status:effect.status===200?"effect-recorded-not-verified":"execute-refused",http:effect.status,receipt,effect:effect.body};
}
run(JSON.parse(fs.readFileSync(0,"utf8"))).then(x=>console.log(JSON.stringify(x))).catch(e=>{console.error(e.message);process.exitCode=1});
