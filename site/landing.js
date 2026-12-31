/* Deliberately small, model-independent concept demo. No network calls or real authority. */
(function(root){
  'use strict';
  const services = Object.freeze({
    camera: {business:'Northline Camera', domain:'camera.example', service:'Reserve a camera for one day', unit:'one camera reservation', cost:12, evidence:'A separate reservation ledger confirms the booking.'},
    build: {business:'Northline Build', domain:'build.example', service:'Verify a software build', unit:'one software build verification', cost:8, evidence:'A separate build verifier confirms the expected artifact.'}
  });
  const scenarios = Object.freeze(['complete','missing','expired']);
  const stages = ['Discover','Authorize','Commit','Execute','Verify','Audit'];
  function initial(service='camera',scenario='complete'){
    if(!Object.hasOwn(services,service) || !scenarios.includes(scenario)) throw new Error('Unknown demo option');
    return {service,scenario,step:0,events:[],effects:0,outcome:'not-started'};
  }
  function presentation(state){
    const s=services[state.service], expired=state.scenario==='expired',missing=state.scenario==='missing';
    switch(state.step){
      case 0:return {title:'Ready to connect?',detail:'The business opts in. The agent has no permission to act yet.',action:'Connect an agent',tone:'neutral'};
      case 1:return {title:'Service discovered',detail:`The agent read the example service profile: ${s.unit}, ${s.cost} demo credits. Discovery cannot spend or execute.`,action:'Review permission',tone:'neutral'};
      case 2:return {title:'You control the permission',detail:`Allow only ${s.unit}, up to ${s.cost} demo credits. Nothing outside this scope is authorized.`,action:'Authorize demo',tone:'neutral'};
      case 3:return {title:'Commitment recorded',detail:`A mock accepted promise binds the service, limit and expiry. ${expired?'In this scenario, the permission will expire before execution.':'The service is ready to execute.'}`,action:'Execute mock service',tone:'neutral'};
      case 4:return expired?{title:'Execution blocked',detail:'Permission expired before execution. The mock service refused the request; no effect or simulated charge occurred.',action:'Check outcome',tone:'blocked'}:{title:'Provider reports completion',detail:`One mock action was performed within the approved limit. Its receipt is a claim, not independent evidence of fulfillment.`,action:'Check evidence',tone:'neutral'};
      case 5:return expired?{title:'Not executed',detail:'The mock record shows zero effects and no settlement. The request cannot be silently retried with expired permission.',action:'View traceable record',tone:'blocked'}:missing?{title:'Needs evidence',detail:'The provider says it completed the work, but the independent report is missing. The verification rule defers instead of guessing.',action:'View traceable record',tone:'warning'}:{title:'Verified in this simulation',detail:`${s.evidence} The illustrative outcome matches the accepted promise.`,action:'View traceable record',tone:'positive'};
      case 6:return expired?{title:'Record: blocked',detail:'The audit trail records why this request was refused. No action occurred.',action:'Start over',tone:'blocked'}:missing?{title:'Record: review required',detail:'The audit trail preserves the completion claim and the missing observation. It does not pretend that the promise was verified.',action:'Start over',tone:'warning'}:{title:'Record: verified',detail:'The example trace connects the permission, commitment, mock action and independent check.',action:'Start over',tone:'positive'};
      default:throw new Error('Invalid demo stage');
    }
  }
  function advance(state){
    if(state.step===6)return initial(state.service,state.scenario);
    const s=services[state.service],step=state.step+1,expired=state.scenario==='expired',missing=state.scenario==='missing';
    let effects=state.effects,outcome=state.outcome,entry;
    switch(step){
      case 1:entry='Found an opt-in mock service profile.';break;
      case 2:entry='Presented explicit permission for one action and a cost limit.';break;
      case 3:entry='Recorded illustrative consent and matching accepted terms.';break;
      case 4:if(expired){entry='Refused execution: simulated permission expired.';outcome='blocked';}else{effects=1;entry='Mock provider executed once and reported completion.';outcome='claimed';}break;
      case 5:if(expired){entry='Confirmed no mock service effect.';outcome='blocked';}else if(missing){entry='Independent evidence unavailable; decision deferred.';outcome='defer';}else{entry='Illustrative separate observation agrees with commitment.';outcome='verified-in-demo';}break;
      case 6:entry='Produced a traceable illustrative record.';break;
      default:throw new Error('Invalid demo step');
    }
    return {...state,step,effects,outcome,events:[...state.events,{order:step,stage:stages[step-1],description:entry}]};
  }
  function receipt(state){
    if(state.step!==6)throw new Error('Finish the concept demo first');
    const s=services[state.service];
    return {kind:'illustrative-concept-demo',real_transaction:false,note:'Synthetic example only; no real service or payment, no signatures or independent verification of physical events.',business:s.business,service:s.unit,scenario:state.scenario,allowed_demo_credits:s.cost,mock_effects:state.effects,mock_credits_used:state.effects?s.cost:0,outcome:state.outcome,events:state.events};
  }
  if(typeof module==='object'&&module.exports)module.exports={initial,advance,presentation,receipt,services,scenarios};
  if(typeof document==='undefined')return;
  const $=id=>document.getElementById(id),service=$('oc-service'),scenario=$('oc-scenario');
  if(!service||!scenario)return;
  const next=$('oc-next'),reset=$('oc-reset'),download=$('oc-download'),record=$('oc-record'),panel=$('oc-state');
  let state=initial(service.value,scenario.value);
  function update(animate=false){
    const s=services[state.service], p=presentation(state);$('oc-domain-url').textContent=s.domain;$('oc-business-name').textContent=s.business;$('oc-service-name').textContent=s.service;$('oc-cost').textContent=s.cost;
    $('oc-state-index').textContent=`${String(state.step).padStart(2,'0')} / 06`;$('oc-state-title').textContent=p.title;$('oc-state-detail').textContent=p.detail;panel.dataset.tone=p.tone;
    next.textContent=p.action+' ';const arrow=document.createElement('span');arrow.setAttribute('aria-hidden','true');arrow.textContent=state.step===6?'↻':'↗';next.append(arrow);
    service.disabled=state.step>0;scenario.disabled=state.step>0;reset.disabled=state.step===0;
    for(const el of $('oc-steps').children){const n=Number(el.dataset.step);el.classList.toggle('is-past',n<state.step);if(n===state.step)el.setAttribute('aria-current','step');else el.removeAttribute('aria-current');}
    record.hidden=state.step!==6;
    if(state.step===6){$('oc-receipt-title').textContent=p.title;const events=$('oc-events');events.replaceChildren(...state.events.map(ev=>{const el=document.createElement('li');el.textContent=ev.stage+': '+ev.description;return el;}));}
    if(animate){panel.classList.remove('is-updated');void panel.offsetWidth;panel.classList.add('is-updated');}
  }
  function restart(){state=initial(service.value,scenario.value);update(true);}
  service.addEventListener('change',restart);scenario.addEventListener('change',restart);next.addEventListener('click',()=>{state=advance(state);update(true);});reset.addEventListener('click',()=>{restart();next.focus();});
  download.addEventListener('click',()=>{const url=URL.createObjectURL(new Blob([JSON.stringify(receipt(state),null,2)+'\n'],{type:'application/json'}));const a=document.createElement('a');a.href=url;a.download='outcome-commons-demo-record.json';document.body.append(a);a.click();a.remove();setTimeout(()=>URL.revokeObjectURL(url),1000);});
  // Read the first generated archive card, so future reports never leave a stale hero link.
  const latest=document.querySelector('#experiments .grid .entry h3 a');if(latest)$('oc-latest').href=latest.getAttribute('href');
  update();
})(typeof globalThis!=='undefined'?globalThis:this);
