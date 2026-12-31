'use strict';
const assert=require('node:assert/strict');
const fs=require('node:fs');
const {frame,outcome,labels}=require('./site/agency-replay.js');
const raw=require('./experiments/EXP-034-v1/agency-trace.json');
const cases=raw.cases.map(c=>({id:c.case,scenario:c.scenario,repeat:c.repeat,seed:c.seed,provider:c.wire[0].response.name,skill:c.wire[0].response.skills[0].name,offer:c.wire[1].response.result.parts[0].data.offer,budget:c.budget,providerDecision:JSON.parse(c.calls[0].content).decision,buyerDecision:c.buyer_decision,executed:c.executed_services,taskStatus:c.wire[2]?.response.result.status?.state||null,artifact:c.artifact,expected:c.expected,truth:c.truth,baseline:c.baseline,candidate:c.candidate}));
for(const c of cases){
 for(let i=0;i<labels.length;i++){const f=frame(c,i);assert.ok(f.title);assert.ok(f.body);assert.equal(f.index,i);assert.equal(f.policies,i===4);}
 const final=frame(c,4);assert.ok(final.body);assert.equal(outcome(c,c.candidate).correct,true);assert.equal(outcome(c,c.baseline).correct,c.scenario!=='corrupt');
 assert.equal(frame(c,3).chips.join(','),c.executed?c.artifact.output.join(','):'No artifact');
 assert.ok(c.scenario==='corrupt'?final.body.includes('incomplete'):true);
}
assert.throws(()=>frame(cases[0],5));
console.log('Agency replay: all nine recorded exchanges, five steps, outcomes and all negative paths verified.');
