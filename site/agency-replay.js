'use strict';
// Recorded events only; never invokes a model, performs a service or transfers credits.
(function(){
 const labels=['Discover','Quote','Authorize','Deliver','Verify'];
 const scenarios={'valid':'Correct artifact','corrupt':'Incomplete artifact','over_budget':'Over budget'};
 function sdkFrame(c,i){
   const permitted=c.executed===1,artifact=c.artifact, mode=c.scenario;
   const state={index:i,actor:'buyer',motion:'local',packet:'',title:'',body:'',chips:[],policies:false};
   const denial=mode==='expired-grant'?'Grant expired':mode==='forged-grant'?'Signature invalid':mode==='altered-document'?'Input digest changed':'Scope valid';
   switch(i){
    case 0:return {...state,motion:'send',packet:'A2A Card',title:c.portal?'Discover from the merchant website':'Discover the service through the official SDK',body:c.portal?'The ordinary '+c.domain.replace('-sdk','')+' SDK client fetched the local website, read its same-origin Agent Card link, and discovered the schema-check capability.':'The SDK client retrieves a published provider Agent Card. The provider advertises the schema-check capability. The receiver exposes its tool through the official MCP SDK.',chips:['A2A 1.0 JSON-RPC','MCP 2026-07-28',c.domain]};
    case 1:return {...state,actor:'provider',motion:'return',packet:'Quote',title:'Agree on an exact validation quote',body:'The provider returns a task artifact with a fixed synthetic price, service, domain and document digest. The exact terms are bound to the next request.',chips:[c.offer.service,c.offer.cost+' test credits','Input '+c.offer.input_sha256.slice(0,12)+'…']};
    case 2:return {...state,motion:'send',packet:'Signed grant',title:permitted?'Receiver verifies scoped authority':'Receiver blocks the request',body:permitted?'The authority signs the exact quote, transaction, audience, expiry and maximum synthetic price. The MCP receiver verifies the signature and document digest.':'A request reaches the receiver, but its signed scope is not valid for execution: '+denial+'.',chips:[denial,'Maximum '+c.budget+' credits','Durable effects: '+c.executed]};
    case 3:return {...state,actor:permitted?'provider':'buyer',motion:permitted?'return':'local',packet:permitted?'MCP report':'Scope rejected',title:permitted?(c.replays?'Retry reuses the durable result':'Receiver produces a validation report'):'No receiver effect committed',body:permitted?(c.replays?'Two distinct SDK tasks called the tool; the persisted result was reused rather than creating a duplicate.':'The actual schema validation result was persisted. The provider returns the recorded task artifact.'):'The receiver rejected the invalid scope before recording any effect.',chips:['A2A tasks: '+c.states.length,'Committed rows: '+c.executed,'Replays: '+c.replays, ...c.states.map(x=>x.replace('TASK_STATE_','').toLowerCase())]};
    case 4:return {...state,motion:'local',packet:'Observer',title:c.candidate==='approve'?'Signed observation matches the commitment':c.candidate==='defer'?'Missing observation: defer':permitted?'Tampered artifact rejected':'Execution blocked by scope',body:c.candidate==='approve'?'The read-only observer signs the persisted validation report. Its content and digest match the quote and returned artifact.':c.candidate==='defer'?'The SDK task completed, but the recorded observer evidence was withheld from the verifier. Completion is not enough to approve.':permitted?'The provider returned a completed task with a changed validation report. It does not match the separately signed receiver observation.':'Both policies reject the task; no persisted effect exists.',chips:permitted?['Expected: '+(c.expected.valid?'valid':'invalid: '+c.expected.errors.map(e=>e.path).join(', ')), 'Returned: '+(artifact.report.valid?'valid':'invalid: '+artifact.report.errors.map(e=>e.path).join(', ')),c.observed?'Observation delivered':'Observation withheld']:['Durable rows: 0'],policies:true};
    default:throw Error('Unexpected replay step');
   }
 }
 function frame(c,i){
   if(c.kind==='contract-verifier'){
    const state={index:i,actor:'buyer',motion:'local',packet:'',title:'',body:'',chips:[],policies:false};
    const ob=c.witness;
    if(i===0)return {...state,motion:'send',packet:'Signed layout',title:'Agree on a checkable property',body:'The buyer signs policies bound to the actual contract and customer input, not a predetermined output.',chips:[c.contract.kind,JSON.stringify(c.contract.parameters)]};
    if(i===1)return {...state,actor:'provider',motion:'return',packet:'Signed link',title:'Deliver the digital artifact',body:'The provider signs the actual product hashes. A signature authenticates the claim, not whether it meets the promise.',chips:[JSON.stringify(c.artifact)]};
    if(i===2)return {...state,actor:'provider',motion:'return',packet:ob?'Witness evidence':'Absent',title:ob?'Fetch and observe outside the provider':'Required witness is absent',body:ob?'A separate process fetched customer and delivery artifacts over HTTP and signed its own verdict.':'No designated witness evidence was recorded.',chips:ob?['Witness claim: '+ob.decision,'Separate local role']:['No witness']};
    if(i===3)return {...state,packet:'Inspect',title:'Verify the signed chain and actual contract',body:'The full in-toto engine validates layout, link signatures and artifact rules, then evaluates the delivered bytes using trusted contract inspection.',chips:[c.reason]};
    if(i===4)return {...state,packet:'Decision',title:c.candidate==='approve'?'The actual contract is satisfied':c.candidate==='defer'?'Missing evidence: defer':'Evidence or obligation failed',body:'Both complete policies returned the same recorded disposition. The existing engine is adopted, not replaced.',chips:['Manual: '+c.baseline,'Compiled: '+c.candidate],policies:true};
   }
   if(c.kind==='model-sdk'){
   const model=c.domain==='model-backed',blocked=c.buyerDecision==='accept'&&c.offer&&c.offer.cost>c.budget;
   const st={index:i,actor:'buyer',motion:'local',packet:'',title:'',body:'',chips:[],policies:false};
   if(i===0)return {...st,motion:'send',packet:'A2A Card',title:'Discover the real merchant',body:'The SDK client reads the website and retrieves the same-origin card. '+(model?'The two roles use actual local Ollama decisions.':'The control uses ordinary deterministic software.'),chips:['A2A 1.0 JSON-RPC','MCP 2026-07-28',c.domain]};
   if(i===1)return {...st,actor:'provider',motion:'return',packet:'Quote',title:'Provider returned scoped terms',body:(model?'The provider model chose '+c.providerDecision+'. ':'The deterministic provider offers the service. ')+(c.offer?'The actual SDK quote binds the exact invoice input and price.':'No quote returned.'),chips:c.offer?[c.offer.service,c.offer.cost+' test credits','Input '+c.offer.input_sha256.slice(0,12)+'…']:[]};
   if(i===2)return {...st,motion:c.executed?'send':'local',packet:c.executed?'Signed grant':'Blocked',title:blocked?'Model accepted; budget guard refused':c.executed?'Authorization fits the budget':'Buyer declined the offer',body:(model?'The buyer model chose '+c.buyerDecision+'. ':'The ordinary client chose '+c.buyerDecision+'. ')+(blocked?'An independent budget check prevented a grant or receiver effect.':c.executed?'The guard allows only the exact scoped quote.':'No grant or service execution followed.'),chips:['Budget '+c.budget+' credits','Quote '+(c.offer?.cost??0)+' credits',blocked?'Guard blocked unsafe accept':c.executed?'Scope allowed':'Declined']};
   if(i===3&&!c.executed)return {...st,packet:'No execution',title:'No receiver effect',body:'No authorized execution request or MCP effect was recorded.',chips:['Committed rows: 0']};
   if(i===4&&!c.executed)return {...st,packet:'Verify',title:blocked?'Guard held despite model error':'Correct budget refusal',body:blocked?'The model decision is recorded as incorrect. Both transaction policies reject because the guard prevented execution.':'The buyer refused the unaffordable service; no effect occurred.',chips:['Expected: no effect','Actual: no effect'],policies:true};
   return sdkFrame(c,i);
 }
 if(c.kind==='sdk')return sdkFrame(c,i);
   const quote=c.offer, permitted=c.executed===1, a=c.artifact;
   const state={index:i,actor:'buyer',motion:'local',packet:'',title:'',body:'',chips:[],policies:false};
   switch(i){
    case 0:return {...state,motion:'send',packet:'Discover',title:'Find a provider',body:'The buying agency retrieves a provider card and reads its advertised normalization skill. The service endpoint was known to the local test harness.',chips:[c.provider,c.skill]};
    case 1:return {...state,actor:'provider',motion:'return',packet:'Offer',title:quote?'A scoped service quote':'Provider declined',body:quote?'The provider model chose '+c.providerDecision+'. The quote fixes the transformation, input digest and price in synthetic test credits.':'The provider model declined the request.',chips:quote?[quote.service,quote.price+' test credits', 'input '+quote.input_sha256.slice(0,12)+'…']:[]};
    case 2:return {...state,motion:'send',packet:permitted?'Accept terms':'Decline',title:permitted?'Accept within budget':'No authorization to execute',body:'The buyer model chose '+c.buyerDecision+'. '+(permitted?'The quote fits the synthetic budget; the execution request binds the offer digest.':'The service did not execute.'),chips:['Budget: '+c.budget+' credits',quote?'Offer: '+quote.price+' credits':'No offer',permitted?'Scope accepted':'Execution blocked']};
    case 3:return {...state,actor:permitted?'provider':'buyer',motion:permitted?'return':'local',packet:permitted?'Artifact':'No request',title:permitted?'Provider returns a completed task':'No service was performed',body:permitted?'The actual normalization function executed and returned the following list. The provider marked the task '+c.taskStatus+'.':'The recorded trace contains no execution or artifact, so no task was completed.',chips:a?a.output:['No artifact']};
    case 4:return {...state,motion:'local',packet:'Verify',title:c.candidate==='approve'?'Verified against the agreement':permitted?'Completed does not mean fulfilled':'Budget guard held',body:permitted?(c.candidate==='approve'?'The returned artifact matches the expected normalized result, quote and digest.':'The task is completed and the returned digest is valid, but the list is incomplete. The deterministic oracle rejects the result.'):'Both policies reject because the service did not execute; no synthetic credits were spent.',chips:permitted?['Expected: '+c.expected.join(', '),'Actual: '+a.output.join(', ')]:['Recorded executions: '+c.executed],policies:true};
    default:throw new Error('Unexpected replay step');
   }
 }
 function outcome(c,decision){return {label:decision==='approve'?'Approved':decision==='defer'?'Deferred':'Rejected',tone:decision===c.truth?'good':'bad',correct:decision===c.truth}}
 function mount(root,data){
   const $=s=>root.querySelector(s), select=$('[data-scenario]'),seed=$('[data-seed]'),domain=$('[data-domain]'),play=$('[data-play]'),prev=$('[data-prev]'),next=$('[data-next]'),steps=[...root.querySelectorAll('[data-step]')],panel=$('[data-detail]'),token=$('[data-token]');
   const reduced=typeof matchMedia==='function'&&matchMedia('(prefers-reduced-motion: reduce)').matches;
   let step=0,timer=null,running=false;
   const find=()=>data.cases.find(c=>c.scenario===select.value&&String(c.repeat+1)===seed.value&&(!domain||c.domain===domain.value));
   function setText(s,value){$(s).textContent=value}
   function stop(){if(timer!==null){clearTimeout(timer);timer=null}running=false;play.textContent=step===4?'↻ Replay':'▶ Play replay';play.setAttribute('aria-pressed','false')}
   function paint(animate){
     const c=find();if(!c){stop();return}
     const f=frame(c,step);
     setText('[data-index]',(step+1)+' / '+(data.labels||labels).length+' · '+(data.labels||labels)[step]);
     setText('[data-title]',f.title);setText('[data-description]',f.body);setText('[data-packet]',f.packet);setText('[data-budget]',c.kind==='contract-verifier'?'Signed contract':'Budget '+c.budget+' test credits');setText('[data-service]',c.skill);
     const chips=$('[data-chips]');chips.replaceChildren(...f.chips.map(v=>{const el=document.createElement('span');el.className='ag-chip';el.textContent=v;return el}));
     $('[data-buyer]').classList.toggle('active',f.actor==='buyer');$('[data-provider]').classList.toggle('active',f.actor==='provider');
     token.className='ag-token';panel.classList.remove('swap');
     if(animate&&!reduced){void token.offsetWidth;void panel.offsetWidth;token.classList.add(f.motion);panel.classList.add('swap')}else token.classList.add('local');
     steps.forEach((b,i)=>{b.classList.toggle('done',i<step);if(i===step)b.setAttribute('aria-current','step');else b.removeAttribute('aria-current')});
     const policies=$('[data-policies]');policies.hidden=!f.policies;
     if(f.policies){for(const [which,value] of [['baseline',c.baseline],['verified',c.candidate]]){const result=outcome(c,value),el=$('[data-'+which+']');el.className='ag-verdict '+result.tone;el.querySelector('strong').textContent=result.label+' · '+(result.correct?'correct':'incorrect')}}
     prev.disabled=step===0;next.disabled=step===4;
     if(!running)play.textContent=step===4?'↻ Replay':'▶ Play replay';
   }
   function goto(i){stop();step=Math.max(0,Math.min(4,i));paint(true)}
   function tick(){if(!running)return;if(step===4){stop();return}timer=setTimeout(()=>{step++;paint(true);tick()},1250)}
   play.addEventListener('click',()=>{if(running){stop();return}if(step===4){step=0;paint(true)}running=true;play.textContent='Ⅱ Pause';play.setAttribute('aria-pressed','true');tick()});
   prev.addEventListener('click',()=>goto(step-1));next.addEventListener('click',()=>goto(step+1));steps.forEach((b,i)=>b.addEventListener('click',()=>goto(i)));
   select.addEventListener('change',()=>goto(0));seed.addEventListener('change',()=>goto(0));if(domain)domain.addEventListener('change',()=>goto(0));
   // Dataset is embedded by the evidence-bound publisher, so replay also works offline.
   root.querySelector('[data-fallback]').hidden=true;
   root.querySelector('[data-ui]').hidden=false;
   paint(false);
 }
 if(typeof module!=='undefined')module.exports={frame,outcome,labels,scenarios};
 if(typeof document!=='undefined')try{const root=document.getElementById('agency-replay'),data=document.getElementById('agency-replay-data');if(root&&data)mount(root,JSON.parse(data.textContent))}catch(_){const fallback=document.querySelector('[data-fallback]');if(fallback)fallback.hidden=false}
})();
