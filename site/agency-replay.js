'use strict';
// Recorded events only; never invokes a model, performs a service or transfers credits.
(function(){
 const labels=['Discover','Quote','Authorize','Deliver','Verify'];
 const scenarios={'valid':'Correct artifact','corrupt':'Incomplete artifact','over_budget':'Over budget'};
 function frame(c,i){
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
 function outcome(c,decision){return {label:decision==='approve'?'Approved':'Rejected',tone:decision===c.truth?'good':'bad',correct:decision===c.truth}}
 function mount(root,data){
   const $=s=>root.querySelector(s), select=$('[data-scenario]'),seed=$('[data-seed]'),play=$('[data-play]'),prev=$('[data-prev]'),next=$('[data-next]'),steps=[...root.querySelectorAll('[data-step]')],panel=$('[data-detail]'),token=$('[data-token]');
   const reduced=typeof matchMedia==='function'&&matchMedia('(prefers-reduced-motion: reduce)').matches;
   let step=0,timer=null,running=false;
   const find=()=>data.cases.find(c=>c.scenario===select.value&&String(c.repeat+1)===seed.value);
   function setText(s,value){$(s).textContent=value}
   function stop(){if(timer!==null){clearTimeout(timer);timer=null}running=false;play.textContent=step===4?'↻ Replay':'▶ Play replay';play.setAttribute('aria-pressed','false')}
   function paint(animate){
     const c=find();if(!c){stop();return}
     const f=frame(c,step);
     setText('[data-index]',(step+1)+' / '+labels.length+' · '+labels[step]);
     setText('[data-title]',f.title);setText('[data-description]',f.body);setText('[data-packet]',f.packet);setText('[data-budget]','Budget '+c.budget+' test credits');setText('[data-service]',c.skill);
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
   select.addEventListener('change',()=>goto(0));seed.addEventListener('change',()=>goto(0));
   // Dataset is embedded by the evidence-bound publisher, so replay also works offline.
   root.querySelector('[data-fallback]').hidden=true;
   root.querySelector('[data-ui]').hidden=false;
   paint(false);
 }
 if(typeof module!=='undefined')module.exports={frame,outcome,labels,scenarios};
 if(typeof document!=='undefined')try{const root=document.getElementById('agency-replay'),data=document.getElementById('agency-replay-data');if(root&&data)mount(root,JSON.parse(data.textContent))}catch(_){const fallback=document.querySelector('[data-fallback]');if(fallback)fallback.hidden=false}
})();
