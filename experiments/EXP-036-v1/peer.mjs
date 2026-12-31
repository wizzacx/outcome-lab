// SPDX-License-Identifier: Apache-2.0
import {ClientFactory,DefaultAgentCardResolver,JsonRpcTransportFactory} from '@a2a-js/sdk/client';
import {Message,Task} from '@a2a-js/sdk';
import {createHash} from 'node:crypto';
const [origin,tx,mode]=process.argv.slice(2);
if(!/^http:\/\/127\.0\.0\.1:[0-9]+$/.test(origin??'')||!['success','tamper','missing-observation'].includes(mode)||!tx)throw Error('local fixture only');
const document={invoice:'demo-invoice',total:-1};
const canonical=x=>JSON.stringify(x,(_,v)=>v&&typeof v==='object'&&!Array.isArray(v)?Object.fromEntries(Object.keys(v).sort().map(k=>[k,v[k]])):v);
const hash=x=>createHash('sha256').update(canonical(x)).digest('hex');
let wire=[];
const capture=async(input,init)=>{
  const req=new Request(input,init), u=new URL(req.url);
  if(u.origin!==origin)throw Error('off-origin interface');
  const body=await req.clone().text(), response=await fetch(req,{redirect:'error',signal:AbortSignal.timeout(15000)});
  const raw=await response.clone().text();
  let parsed;try{parsed=JSON.parse(raw)}catch{parsed=raw}
  wire.push({method:req.method,path:u.pathname,status:response.status,request:body?JSON.parse(body):null,response:parsed});
  return response;
};
const page=await(await capture(origin)).text();
const link=page.match(/<link rel="alternate" type="application\/json" title="A2A Agent Card" href="([^"]+)">/)?.[1];
if(link!=='/.well-known/agent-card.json')throw Error('card link missing');
const factory=new ClientFactory({transports:[new JsonRpcTransportFactory({fetchImpl:capture})],cardResolver:new DefaultAgentCardResolver({fetchImpl:capture})});
const client=await factory.createFromUrl(origin,link);
const send=async(op,payload)=>{
  const msg=Message.fromJSON({messageId:tx+'-'+op,role:'ROLE_USER',parts:[{data:{op,...payload}}]});
  const result=await client.sendMessage({message:msg,configuration:{acceptedOutputModes:['application/json'],returnImmediately:false}});
  if(!result.status)throw Error('SDK returned no task');
  return Task.toJSON(result);
};
const quote=await send('quote',{transaction:tx,domain:'invoice-validation',document});
const offer=quote.artifacts[0].parts[0].data.offer;
if(canonical(offer)!==canonical({transaction:tx,service:'schema-check',domain:'invoice-validation',cost:2,input_sha256:hash(document)}))throw Error('unexpected terms');
const issued=await capture(origin+'/demo/authorize',{method:'POST',headers:{'content-type':'application/json','origin':origin},body:JSON.stringify(offer)});
if(!issued.ok)throw Error('test issuer refused');
const {grant,authority_public}=await issued.json();
const task=await send('execute',{terms:offer,document,grant,fault:mode==='tamper'?'tamper':''});
console.log(JSON.stringify({client:'typescript-sdk',transaction:tx,case:mode,link,quote,offer,grant,authority_public,task,wire}));
