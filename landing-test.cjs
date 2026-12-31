'use strict';
const assert=require('node:assert/strict');
const {initial,advance,presentation,receipt,services,scenarios}=require('./site/landing.js');
for(const service of Object.keys(services)) for(const scenario of scenarios){
  let s=initial(service,scenario);assert.equal(s.effects,0);assert.equal(s.step,0);assert.throws(()=>receipt(s));
  for(let step=1;step<=6;step++){
    s=advance(s);assert.equal(s.step,step);assert.equal(s.events.length,step);assert.ok(presentation(s).title);
    assert.equal(s.effects,step>=4&&scenario!=='expired'?1:0);
  }
  const r=receipt(s);assert.equal(r.real_transaction,false);assert.equal(r.mock_effects,scenario==='expired'?0:1);assert.equal(r.outcome,scenario==='expired'?'blocked':scenario==='missing'?'defer':'verified-in-demo');
  assert.equal(r.mock_credits_used,scenario==='expired'?0:services[service].cost);assert.equal(r.events.length,6);assert.equal(advance(s).step,0);
}
assert.throws(()=>initial('unknown','complete'));assert.throws(()=>initial('camera','unknown'));
console.log('6 illustrative service/scenario paths pass: permission, mocked effects, verification/defer/block and restart.');
