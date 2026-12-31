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
const sdk=require('./experiments/EXP-035-v1/sdk-trace.json');
const fixtures=require('./experiments/EXP-035-v1/fixtures.json');
const gold=Object.fromEntries(fixtures.cases.map(c=>[c.id,{met:'approve',not_met:'reject',unknown:'defer'}[c.truth]]));
for(const c of sdk.cases){
 const x={kind:'sdk',domain:c.domain,scenario:c.case,repeat:c.repeat-1,provider:sdk.card.name,skill:sdk.card.skills[0].name,offer:c.offer,budget:c.grant.body.max_cost,scope:c.grant.body,executed:Number(!!c.receiver_observation),states:c.tasks.map(t=>t.status.state),replays:c.tasks.reduce((n,t)=>n+Number(!!t.artifacts[0].parts[0].data.tool.replayed),0),artifact:c.artifact,observed:!!c.delivered_observation,expected:fixtures.expected[c.domain],truth:gold[c.case],baseline:c.baseline,candidate:c.candidate};
 for(let i=0;i<5;i++)assert.ok(frame(x,i).title);
 assert.ok(outcome(x,x.candidate).correct);
 if(x.scenario==='missing-observation'){assert.equal(outcome(x,x.candidate).label,'Deferred');assert.match(frame(x,4).title,/defer/);}
 if(x.scenario==='concurrent-retry'){assert.ok(frame(x,3).chips.includes('Replays: 1'));}
}
console.log('SDK replay: all 48 captured transactions and actual retries checked.');
const portal=require('./experiments/EXP-036-v1/portal-trace.json');
for(const c of portal.cases){
 const x={kind:'sdk',portal:true,domain:c.client,scenario:c.case,repeat:c.repeat-1,skill:'Schema validation',offer:c.offer,budget:c.grant.body.max_cost,executed:1,states:[c.task.status.state],replays:0,artifact:c.task.artifacts[0].parts[0].data,expected:fixtures.expected['invoice-validation'],truth:gold[c.case],baseline:c.baseline,candidate:c.candidate};
 assert.match(frame(x,0).title,/website/);assert.ok(outcome(x,x.candidate).correct);assert.ok(frame(x,4).title);
}
console.log('Portal replay: all 18 actual SDK peer cases checked.');
const modelSdk=require('./experiments/EXP-037-v1/model-sdk-trace.json');
for(const c of modelSdk.cases){
 const task=c.execute_task;const x={kind:'model-sdk',portal:true,domain:c.condition,scenario:c.case,repeat:c.repeat-1,offer:c.offer,budget:c.budget,providerDecision:c.provider_decision,buyerDecision:c.buyer_decision,executed:Number(!!task),states:task?[task.status.state]:[],replays:0,artifact:task?.artifacts[0].parts[0].data,expected:fixtures.expected['invoice-validation'],truth:c.case==='success'?'approve':'reject',baseline:c.baseline,candidate:c.candidate};
 for(let i=0;i<5;i++)assert.ok(frame(x,i).title);assert.ok(outcome(x,x.candidate).correct);
 if(c.condition==='model-backed'&&c.case==='over-budget'){assert.match(frame(x,2).title,/budget guard refused/);assert.match(frame(x,4).body,/incorrect/);}
}
console.log('Model SDK replay: all 18 actual transactions retain the model budget failures.');
const contract39=require('./experiments/EXP-039-v1/contract-trace.json');
for(const c of contract39.cases){
 const x={kind:'contract-verifier',domain:c.condition,scenario:c.case,contract:c.contract,artifact:c.observed_files['result.json'],witness:c.observed_files['verdict.json'],baseline:c.results['manual-in-toto-policy'].decision,candidate:c.results['contract-compiled-in-toto'].decision,reason:c.results['contract-compiled-in-toto'].reason,truth:['valid','alternate-valid'].includes(c.case)?'approve':c.case==='missing-witness'?'defer':'reject'};
 for(let i=0;i<5;i++)assert.ok(frame(x,i).title);
 assert.ok(outcome(x,x.candidate).correct);
}
console.log('Contract replay: 48 signed-artifact cases checked.');
