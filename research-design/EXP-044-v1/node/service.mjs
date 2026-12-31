import http from "node:http";
import fs from "node:fs";
import path from "node:path";
import {createHash, createPrivateKey, createPublicKey, generateKeyPairSync, sign, verify} from "node:crypto";
import {isDeepStrictEqual} from "node:util";
import {mapV1} from "./direct-v1.mjs";
import {mapV2} from "./direct-v2.mjs";

const direct = new Map([["v1",mapV1],["v2",mapV2]]);
const profiles = new Map([...direct.keys()].map(v =>
  [v, JSON.parse(fs.readFileSync(new URL("profile-"+v+".json", import.meta.url), "utf8"))]));
const closed = (o, keys) => o !== null && typeof o === "object" && !Array.isArray(o) &&
  Object.keys(o).length === keys.length && keys.every(k=>Object.hasOwn(o,k));

// JSON numbers are IEEE-754 values in JS. Preserve integer-vs-float lexical
// distinctions via Node's JSON.parse source context rather than silently rounding.
const parse = s => {
  const result=JSON.parse(s, (k,v,ctx) => {
    if (typeof v === "number" && !/^-?(?:0|[1-9][0-9]*)$/.test(ctx.source)) return {invalidNumericLexeme:ctx.source};
    return v;
  });
  // JSON.parse accepts duplicate keys. After validating JSON grammar above,
  // scan tokens to rule out ambiguous member names (including escaped aliases).
  const tokens=s.match(/"(?:[^"\\]|\\[\s\S])*"|[{}\[\],:]|[^\s{}\[\],:"]+/g)||[];
  let pos=0;
  function inspect(depth=0) {
    if (depth>64 || pos>=tokens.length) throw Error("invalid structure");
    const t=tokens[pos++];
    if (t==="{") {
      const seen=new Set();
      if (tokens[pos]==="}") {pos++;return;}
      do {
        const member=JSON.parse(tokens[pos++]);
        if (seen.has(member)) throw Error("duplicate member");
        seen.add(member);
        if (tokens[pos++]!==":") throw Error("invalid member");
        inspect(depth+1);
      } while(tokens[pos++]===",");
    } else if (t==="[") {
      if (tokens[pos]==="]") {pos++;return;}
      do {inspect(depth+1);} while(tokens[pos++]===",");
    }
  }
  inspect();
  return result;
};

const localToUTC = (value) => {
  if (typeof value !== "string") return null;
  const m = /^(\d{4})-(\d{2})-(\d{2})T(\d{2}):(\d{2}):(\d{2})(Z|([+-])(\d{2}):(\d{2}))$/.exec(value);
  if (!m || m[0] !== value) return null;
  const [,ys,mos,ds,hs,mis,ss,zone,polarity,oh,om] = m;
  const [y,mo,d,h,mi,s] = [ys,mos,ds,hs,mis,ss].map(Number);
  if (y<1 || mo<1 || mo>12 || d<1 || d>31 || h>23 || mi>59 || s>59) return null;
  const dt = new Date(0);
  dt.setUTCFullYear(y,mo-1,d);
  dt.setUTCHours(h,mi,s,0);
  if (dt.getUTCFullYear()!==y || dt.getUTCMonth()!==mo-1 || dt.getUTCDate()!==d) return null;
  const offsetH = zone==="Z"?0:Number(oh), offsetM=zone==="Z"?0:Number(om);
  if (offsetH>14 || offsetM>59 || (offsetH===14 && offsetM!==0)) return null;
  const utc = new Date(dt.getTime()-(polarity==="-"?-1:1)*(offsetH*60+offsetM)*60000);
  if (utc.getUTCFullYear()<1 || utc.getUTCFullYear()>9999) return null;
  return utc.toISOString().replace(".000Z","Z");
};

function fromApprovedProfile(record, supplied, approved) {
  // The local operator controls the allowed mappings. A caller cannot introduce
  // a new profile/update merely by presenting a syntactically valid mapping.
  if (!isDeepStrictEqual(supplied, approved)) return null;
  const f = approved.fields;
  if (!closed(record,Object.values(f)) || record[f.action] !== approved.action_value) return null;
  return {action:"reserve",resource:record[f.resource],start:record[f.start],end:record[f.end],
    currency:record[f.currency],minor:record[f.minor]};
}

const hold = Object.freeze({status:"hold"});
export function mapBusiness(body) {
  if (!body || typeof body !== "object" || Array.isArray(body)) return hold;
  const {version,mode,record,profile}=body;
  if (!direct.has(version)) return hold;
  const normalized = mode==="direct" ? direct.get(version)(record,closed) :
    mode==="profile" ? fromApprovedProfile(record,profile,profiles.get(version)):null;
  if (!normalized) return hold;
  const {resource,currency,minor}=normalized;
  if (typeof resource!=="string" || !resource || /[^A-Za-z0-9-]/.test(resource)
      || currency!=="CAD" || !Number.isSafeInteger(minor) || minor<0) return hold;
  const start=localToUTC(normalized.start), end=localToUTC(normalized.end);
  if (start===null || end===null || start>=end) return hold;
  return {status:"mapped",terms:{action:"reserve",resource,start,end,currency,minor:minor===0?0:minor}};
}

function auditStore(db) {
  const keyPath=db+".key.pem";
  fs.mkdirSync(path.dirname(path.resolve(db)),{recursive:true});
  if (!fs.existsSync(keyPath)) {
    if (fs.existsSync(db)&&fs.statSync(db).size>0) throw Error("missing key for existing ledger");
    const {privateKey}=generateKeyPairSync("ed25519");
    fs.writeFileSync(keyPath,privateKey.export({type:"pkcs8",format:"pem"}),{flag:"wx",mode:0o600,flush:true});
  }
  const key=createPrivateKey(fs.readFileSync(keyPath));
  const pub=createPublicKey(key);
  const hash = b=>createHash("sha256").update(b).digest("hex");
  const fingerprint=hash(pub.export({type:"spki",format:"der"}));
  let mapped=0, held=0, previous=null;
  if (fs.existsSync(db)) {
    const raw=fs.readFileSync(db,"utf8");
    if (raw && !raw.endsWith("\n")) throw Error("partial ledger record");
    for (const line of raw.split("\n").filter(Boolean)) {
      const {entry,signature}=JSON.parse(line);
      if (entry.sequence!==mapped+held+1 || entry.previous!==previous ||
          !verify(null,Buffer.from(JSON.stringify(entry)),pub,Buffer.from(signature,"base64")))
        throw Error("ledger integrity check failed");
      if (entry.result.status==="mapped") mapped++;
      else if (entry.result.status==="hold") held++;
      else throw Error("unknown ledger disposition");
      previous=hash(line);
    }
  }
  return {fingerprint, counts:()=>({mapped,hold:held,total:mapped+held}), append(raw,result) {
    const entry={sequence:mapped+held+1,previous,request_sha256:hash(raw),result};
    const signature=sign(null,Buffer.from(JSON.stringify(entry)),key).toString("base64");
    const line=JSON.stringify({entry,signature});
    fs.appendFileSync(db,line+"\n",{mode:0o600,flush:true});
    previous=hash(line);
    if (result.status==="mapped") mapped++; else held++;
  }};
}

function send(res,status,result) {
  res.writeHead(status,{"content-type":"application/json","cache-control":"no-store"});
  res.end(JSON.stringify(result));
}

const args = process.argv.slice(2);
const port=Number(args[args.indexOf("--port")+1]), db=args[args.indexOf("--db")+1];
if (!args.includes("--port") || !args.includes("--db") || !db || !Number.isInteger(port) || port<1 || port>65535)
  throw Error("usage: node service.mjs --port PORT --db PATH");
const audit=auditStore(db);
const server=http.createServer((req,res)=>{
  if (req.method==="GET"&&req.url==="/health") return send(res,200,{status:"ok",runtime:"node",key_sha256:audit.fingerprint});
  if (req.method==="GET"&&req.url==="/events") return send(res,200,audit.counts());
  if (req.method!=="POST"||req.url!=="/map") return send(res,404,{error:"not found"});
  const chunks=[];
  let bytes=0, rejected=false;
  req.on("data",chunk=>{
    bytes+=chunk.length;
    if (bytes>65536) {
      if (!rejected) send(res,413,{error:"body too large"});
      rejected=true;
    } else chunks.push(chunk);
  });
  req.on("end",()=>{
    if (rejected) return;
    const raw=Buffer.concat(chunks);
    let result=hold;
    try { result=mapBusiness(parse(new TextDecoder("utf-8",{fatal:true}).decode(raw))); } catch { /* fail closed */ }
    try {
      audit.append(raw,result);
      send(res,200,result);
    } catch (error) {
      // No acknowledged commercial decision if local durable audit failed.
      console.error(error.message);
      send(res,503,{error:"ledger unavailable"});
      server.close(()=>process.exit(1));
    }
  });
});
server.listen(port,"127.0.0.1");
