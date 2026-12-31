import test from "node:test";
import assert from "node:assert/strict";
import {spawnSync} from "node:child_process";

function run(source){
  const r=spawnSync(process.execPath,[new URL("normalize.mjs",import.meta.url).pathname],{input:source,encoding:"utf8",timeout:5000});
  assert.equal(r.status,0,r.stderr);
  return r.stdout.trim();
}
test("CLI exact integral JSON normalization, without binary-float rounding",()=>{
  const good=[
    ['{"minor":2000.0}', '{"minor":2000}'],
    ['{"minor":2e3}', '{"minor":2000}'],
    ['{"minor":9007199254740991.000000000}', '{"minor":9007199254740991}'],
    ['{"minor":9.007199254740991e15}', '{"minor":9007199254740991}'],
    ['{"minor":900719925474099100e-2}', '{"minor":9007199254740991}'],
    ['{"minor":-9007199254740991}', '{"minor":-9007199254740991}'],
    ['{"minor":100e-2}', '{"minor":1}'],
    ['{"minor":100.00e-2}', '{"minor":1}'],
    ['{"minor":0.000e-10000}', '{"minor":0}'],
    ['{"minor":-0}', '{"minor":0}'],
    ['{"minor":1e+0000000000}', '{"minor":1}'],
    ['{"z":[true,false,null,2e3,{"b":2.0,"a":"2e3"}],"10":1,"2":2,"a":"\\""}',
     '{"10":1,"2":2,"a":"\\"","z":[true,false,null,2000,{"a":"2e3","b":2}]}'],
    ['{"a":'+'['.repeat(63)+'0'+']'.repeat(63)+'}', '{"a":'+'['.repeat(63)+'0'+']'.repeat(63)+'}'],
    ['{"a":"\\uD83D\\uDE00"}', '{"a":"😀"}'],
    ['{"__proto__":{},"constructor":true}', '{"__proto__":{},"constructor":true}'],
  ];
  const bad=[
    '{"minor":9007199254740991.0000000001}',
    '{"minor":9.0071992547409911e15}',
    '{"minor":9007199254740992}',
    '{"minor":-9007199254740992}',
    '{"minor":900719925474099200e-2}',
    '{"minor":1.0000000000000001}',
    '{"minor":0.99999999999999999999}',
    '{"minor":1e-10000}',
    '{"minor":1e10000}',
    '{"minor":0e10001}',
    '{"minor":0e99999999999999999999}',
    '{"minor":2e-1}',
    '{"minor":1.5}',
    '{"minor":NaN}',
    '{"minor":Infinity}',
    '{"minor":01}',
    '{"minor":1.}',
    '{"minor":1e}',
    '{"minor":1e+}',
    '{"a":1,"a":2}',
    '{"a":1,"\\u0061":2}',
    '{"nested":[{"a":1,"a":2}]}',
    '{"a":[1,]}',
    '{"a":1,}',
    '{"a":1} {}',
    '{"a":"\\q"}',
    '{"a":"\\uD800"}',
    '["root"]',
    '{"a":'+'['.repeat(64)+'0'+']'.repeat(64)+'}',
    '{"a":"'+'x'.repeat(65536)+'"}',
    Buffer.from([0x7b,0x22,0x61,0x22,0x3a,0x22,0xff,0x22,0x7d]),
  ];
  for(const [input,want] of good)assert.equal(run(input),want,input.slice(0,100));
  for(const input of bad)assert.equal(run(input),"null",String(input).slice(0,100));
  console.log(JSON.stringify({accepted:good.length,rejected:bad.length,node:process.version}));
});
