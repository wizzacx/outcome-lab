import test from "node:test";
import assert from "node:assert/strict";
import fs from "node:fs";
import os from "node:os";
import path from "node:path";
import net from "node:net";
import {spawn} from "node:child_process";
import {once} from "node:events";
import {setTimeout as sleep} from "node:timers/promises";

async function unusedPort() {
  const socket=net.createServer();
  socket.listen(0,"127.0.0.1");
  await once(socket,"listening");
  const p=socket.address().port;
  await new Promise(resolve=>socket.close(resolve));
  return p;
}
const profiles=Object.fromEntries(["v1","v2"].map(v=>[v,JSON.parse(fs.readFileSync(new URL("profile-"+v+".json",import.meta.url)))]));
const record1={machine:"asset-1",begin:"2028-02-29T07:00:00-05:00",finish:"2028-02-29T13:00:00Z",quotedMinor:100,denom:"CAD",intent:"book"};
const record2={unit:"asset-1",windowStart:"2028-02-29T12:00:00+00:00",windowEnd:"2028-02-29T13:00:00+00:00",amount:100,currencyCode:"CAD",activity:"reserve-time"};
const good={status:"mapped",terms:{action:"reserve",resource:"asset-1",start:"2028-02-29T12:00:00Z",end:"2028-02-29T13:00:00Z",currency:"CAD",minor:100}};
const hold={status:"hold"};

test("independent HTTP service: strict mapping, durable signed event history and restart",async()=>{
  const tmp=fs.mkdtempSync(path.join(os.tmpdir(),"exp044-node-"));
  const db=path.join(tmp,"events.jsonl");
  const port=await unusedPort(), origin="http://127.0.0.1:"+port;
  let child;
  const start=async()=>{
    child=spawn(process.execPath,[new URL("service.mjs",import.meta.url).pathname,"--port",String(port),"--db",db],{stdio:["ignore","ignore","inherit"]});
    for(let i=0;i<100;i++){
      if(child.exitCode!==null) throw Error("server exited");
      try{const r=await fetch(origin+"/health"); if(r.ok)return r.json();}catch{}
      await sleep(25);
    }
    throw Error("server didn't start");
  };
  const stop=async()=>{if(child && child.exitCode===null){child.kill("SIGTERM");await once(child,"exit");}};
  const post=async(body)=>{const r=await fetch(origin+"/map",{method:"POST",headers:{"content-type":"application/json"},body:typeof body==="string"?body:JSON.stringify(body)}); assert.equal(r.status,200);return r.json();};
  const b=(mode,version,record,profile=profiles[version])=>({mode,version,record,profile});
  let mapped=0,held=0;
  async function check(body,want){assert.deepEqual(await post(body),want);if(want.status==="mapped")mapped++;else held++;}
  try{
    const initial=await start();
    for(const mode of ["direct","profile"]){
      await check(b(mode,"v1",record1),good);
      await check(b(mode,"v2",record2),good);
      for(const override of [
        {intent:"pickup"}, {quotedMinor:true}, {quotedMinor:9007199254740992}, {quotedMinor:-1},
        {denom:"USD"}, {machine:"asset-1\n"}, {begin:"2028-02-30T07:00:00-05:00"},
        {begin:"2028-02-29T07:00:00"}, {begin:"2028-02-29T07:00:00+14:01"},
        {begin:"2028-02-29T07:00:00.000-05:00"}, {finish:record1.begin},
        {unknown:null}, {machine:""}
      ]) await check(b(mode,"v1",{...record1,...override}),hold);
      const raw=JSON.stringify(b(mode,"v1",record1));
      for(const lexical of ["100.0","1e2","100.00000000000000001"])
        await check(raw.replace('"quotedMinor":100','"quotedMinor":'+lexical),hold);
      await check(raw.replace('"intent":"book"','"intent":"pickup","intent":"book"'),hold);
      await check(raw.replace('"intent":"book"','"intent":"pickup","i\\u006etent":"book"'),hold);
    }
    await check(b("direct","v99",record1),hold);
    await check(b("profile","v1",record1,{...profiles.v1,action_value:"pickup"}),hold);
    await check(b("profile","v1",record1,profiles.v2),hold);
    await check(b("profile","v1",record1,{...profiles.v1,fields:{...profiles.v1.fields,resource:"denom"}}),hold);
    await check("{bad json",hold);
    assert.deepEqual(await(await fetch(origin+"/events")).json(),{mapped,hold:held,total:mapped+held});
    const lines=fs.readFileSync(db,"utf8").trim().split("\n").map(JSON.parse);
    assert.equal(lines.length,mapped+held);
    assert.ok(lines.every(l=>typeof l.signature==="string"&&l.signature.length>0));
    await stop();
    const after=await start();
    assert.deepEqual(after,initial);
    assert.deepEqual(await(await fetch(origin+"/events")).json(),{mapped,hold:held,total:mapped+held});
    await check(b("profile","v2",record2),good);
    await stop();
    // A local signature chain detects unauthorized modifications to an
    // existing row. It does not independently prove external fulfillment.
    const tampered=fs.readFileSync(db,"utf8").replace('"minor":100','"minor":101');
    fs.writeFileSync(db,tampered);
    child=spawn(process.execPath,[new URL("service.mjs",import.meta.url).pathname,"--port",String(port),"--db",db],{stdio:"ignore"});
    const [exitCode]=await once(child,"exit");
    assert.notEqual(exitCode,0);
    console.log(JSON.stringify({mapped,hold:held,total:mapped+held,restarted:true,tamperedLedgerRejected:true,node:process.version}));
  } finally {
    await stop();
    fs.rmSync(tmp,{recursive:true,force:true});
  }
});
