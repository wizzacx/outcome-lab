/* Browser teaching models derived from EXP-010 and EXP-030. No network calls. */
(function (root) {
  "use strict";
  function falseApproval(accuracy, shared) {
    if (!Number.isFinite(accuracy) || !Number.isFinite(shared) || accuracy < 0 || accuracy > 1 || shared < 0 || shared > 1) throw new RangeError("Probabilities must lie between 0 and 1");
    const e = 1 - accuracy;
    return .8 * .8 * ((1 - shared) * e ** 3 + shared * e);
  }
  function votePolicies(prior, votes) {
    if (typeof prior !== "boolean" || !Array.isArray(votes) || votes.length !== 3 || votes.some(v => !["yes","no","missing"].includes(v))) throw new TypeError("Expected three distinct witness votes");
    const present = votes.filter(v=>v!=="missing").length;
    const yes = votes.filter(v=>v==="yes").length;
    return { allThree: prior && present===3 && yes>=2, fixedTwo: prior && yes>=2, availableMajority: prior && yes*2>present, present, yes };
  }
  if (typeof module === "object" && module.exports) { module.exports={falseApproval,votePolicies}; return; }
  root.OutcomeModels={falseApproval,votePolicies};
  const el=id=>document.getElementById(id);
  function format(p) {return (p*100).toFixed(4).replace(/0+$/,"").replace(/\.$/,"")+"%";}
  function renderCorrelation() {
    const acc=Number(el("accuracy").value)/100,c=Number(el("shared").value)/100;
    const base=falseApproval(acc,0), risk=falseApproval(acc,c), max=falseApproval(acc,1);
    el("share-value").textContent=Math.round(c*100)+"%";
    el("risk-value").textContent=format(risk);el("baseline-value").textContent=format(base);
    el("risk-factor").textContent=(risk/base).toLocaleString("en-CA",{maximumFractionDigits:2})+"× the independent case";
    el("baseline-bar").style.width=(100*base/max)+"%";el("risk-bar").style.width=(100*risk/max)+"%";
    el("scale-max").textContent=format(max);
    el("threshold").textContent=risk<=.01+1e-12 ? "Within the experiment's illustrative 1% false-approval limit (this does not establish the other target or real-world safety)." : "Exceeds the experiment's illustrative 1% false-approval limit.";
    el("grid-note").textContent=[0,.1,.5,1].includes(c) ? "This setting was in the original EXP-010 parameter grid." : "Calculated interpolation from the published model; not a separate original experimental run.";
  }
  el("accuracy").addEventListener("change",renderCorrelation);
  el("shared").addEventListener("input",renderCorrelation);
  el("reset-correlation").addEventListener("click",()=>{el("accuracy").value="95";el("shared").value="50";renderCorrelation()});
  function renderVotes() {
    const prior=el("backup").checked,truth=el("truth").value;
    const v=votePolicies(prior,["a","b","c"].map(id=>el(id).value));
    el("vote-count").textContent=v.yes+" yes / "+v.present+" present";
    for(const [id,val] of [["old-out",v.allThree],["fixed-out",v.fixedTwo],["majority-out",v.availableMajority]]) {
      el(id).textContent=val?(truth==="late"?"Approve — false approval":"Approve — correct in this example"):"Defer — not enough qualifying evidence";
      el(id).className=val&&truth==="late"?"decision warning":"decision";
    }
  }
  for(const id of ["backup","truth","a","b","c"]) el(id).addEventListener("change",renderVotes);
  el("reset-votes").addEventListener("click",()=>{el("truth").value="late";el("backup").checked=true;el("a").value="yes";el("b").value="missing";el("c").value="missing";renderVotes()});
  renderCorrelation(); renderVotes();
})(typeof globalThis === "object" ? globalThis : this);
