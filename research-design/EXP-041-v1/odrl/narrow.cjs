// SPDX-License-Identifier: Apache-2.0
// Uses the actual pinned upstream ODRL Evaluator and N3 reasoner.
const fs=require("node:fs"),path=require("node:path")
const upstream=process.argv[2],output=process.argv[3]
const {ODRLEngineMultipleSteps,ODRLEvaluator,turtleStringToStore}=require(path.resolve(upstream,"dist/index.js"))
const prefix='@prefix odrl: <http://www.w3.org/ns/odrl/2/>. @prefix ex: <https://example.invalid/outcome/>. @prefix dct: <http://purl.org/dc/terms/>. @prefix xsd: <http://www.w3.org/2001/XMLSchema#>. @prefix temp: <http://example.com/request/>. '
const world=prefix+'temp:currentTime dct:issued "2026-12-31T12:00:00Z"^^xsd:dateTime.'
function policy(target,duty){
 return prefix+`ex:policy a odrl:Agreement; odrl:permission ex:permission. ex:permission a odrl:Permission; odrl:action odrl:read; odrl:target ex:${target}; odrl:assignee ex:buyer; odrl:assigner ex:merchant`+(duty?'; odrl:duty ex:payment. ex:payment a odrl:Duty; odrl:action odrl:compensate; odrl:target ex:fee; odrl:assignee ex:buyer.':'.')
}
function request(target,actor,act){
 return prefix+`ex:request a odrl:Request; odrl:permission ex:asked. ex:asked a odrl:Permission; odrl:assignee ex:${actor}; odrl:action odrl:${act}; odrl:target ex:${target}.`
}
async function quads(x){return (await turtleStringToStore(x)).getQuads(null,null,null,null)}
async function main(){
 const rows=[]
 for(const domain of ['data-cleaning','equipment-reservation']){
  for(const [tag,actor,target,action,duty] of [['match','buyer',domain,'read',false],['wrong_party','intruder',domain,'read',false],['wrong_asset','buyer','other','read',false],['wrong_action','buyer',domain,'delete',false],['unproven_payment_duty','buyer',domain,'read',true]]){
   let p=policy(domain,duty),r=request(target,actor,action)
   try{
     const result=await new ODRLEvaluator(new ODRLEngineMultipleSteps()).evaluate(await quads(p),await quads(r),await quads(world))
     const states=result.filter(x=>x.predicate.value.endsWith('#activationState')).map(x=>x.object.value)
     rows.push({domain,case:tag,policy:p,request:r,world,states,report:result.map(q=>({s:q.subject.value,p:q.predicate.value,o:q.object.value,t:q.object.termType})),active:states.some(x=>x.endsWith('#Active'))})
   }catch(e){rows.push({domain,case:tag,policy:p,request:r,world,error:String(e.message)})}
  }
 }
 fs.mkdirSync(output);fs.writeFileSync(path.join(output,'odrl-results.json'),JSON.stringify(rows,null,2)+'\n');console.log(rows.map(x=>[x.domain,x.case,x.active,x.error]))
}
main().catch(e=>{console.error(e);process.exit(1)})
