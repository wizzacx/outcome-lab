"""Generate the public research update exclusively from archived observations."""
import argparse,json,html,re
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
def render():
 m=json.loads((ROOT/'experiments/EXP-038-v1/metrics.json').read_text());root=ROOT/'research-design/EXP-040-v1/results';h=json.loads((root/'history-results.json').read_text());c=json.loads((root/'canonical-results.json').read_text());s=json.loads((root/'stateful-results.json').read_text())
 def tally(p,k):return sum(x[k] for x in m['closed_kernel']['groups'] if x['policy']==p)
 old,new='legacy-fixture','closed-kernel';races=tally(new,'races');bad=tally(old,'invalid_attempts');dp=tally(old,'double_commit_accept');effects=tally(old,'invalid_effects')
 assert tally(new,'double_commit_accept')==tally(new,'loser_receiver_accept')==tally(new,'invalid_effects')==0
 assert tally(old,'loser_receiver_accept')==races
 assert all(x['result']==('Illegal' if x['policy']==old else 'Ok') for x in h)
 assert len(h)==2*races
 j=len(c['rows']);diff=sum(not x['legacy_matches'] for x in c['rows']);assert all(x['agreement'] for x in c['rows'])
 assert all(x['rejected'] for x in c['invalid'])
 n=s['counts'];seq=len(s['sequences']);assert all(x.get('expected')==x.get('actual') for log in s['sequences'] for x in log if 'expected' in x)
 assert n['commit']==sum(x['op']=='commit' for log in s['sequences'] for x in log)
 assert n['perform']==sum(x['op']=='perform' for log in s['sequences'] for x in log)
 assert 'No error has been found' in (root/'Safe.log').read_text()
 assert 'Invariant CommitmentUnique is violated' in (root/'LegacyCommit.log').read_text()
 assert 'Invariant AuthorizedEffect is violated' in (root/'LegacyEffect.log').read_text()
 states=int(re.search(r'(\d+) distinct states found, 0 states left', (root/'Safe.log').read_text()).group(1))
 sections=[
 ('What changed',f'The local service kernel now requires an authority grant and a separate merchant-signed commitment with exact matching transaction and terms. SQLite serializes commitment and effect writes. Acknowledgments are returned only after a durable commit. A recorded effect is not a fulfillment claim. The older public test fixture remains immutable.'),
 ('Example 1: permission is not an order',f'A buyer has valid authority to reserve equipment but the merchant has not accepted. Earlier receiver logic accepted such direct calls. In the full matched grid, {effects}/{bad} invalid direct-path requests produced a recorded effect in the old fixture and {tally(new,"invalid_effects")}/{bad} did in the hardened path. The new receiver refuses missing, forged, wrong-scope, expired and over-budget proofs. Booking still does not establish physical pickup.'),
 ('Example 2: two agents ask for the same commitment',f'Two buyers submit different authorized grants for one transaction. The old merchant acknowledged both in {dp}/{races} overlapping pairs; its receiver accepted the losing grant in {races}/{races}. The new merchant chose one durable commitment and refused the other in every pair; the losing receiver grant succeeded in {tally(new,"loser_receiver_accept")}/{races}. The winning receiver path recorded {tally(new,"race_effects")} effects. Success responses in the old system do not prove two physical effects.'),
 ('How we checked it',f'Actual local HTTP requests, independently checked signatures, call/return histories and durable state underpin EXP-038. Porcupine retrospectively classified {races} original histories illegal and {races} hardened histories valid under the sequential contract. TLC exhausted {states} safe model states and found both legacy counterexamples. Independently implemented RFC 8785 canonicalizers agreed on {j}/{j} inputs; old restricted serialization differs on {diff}. Hypothesis generated {seq} local operation sequences with {n["invariant_checks"]} durable state invariant checks. These are bounded preliminary follow-up observations, not population estimates.'),
 ('Why this matters and what is still missing','A universal AI button cannot confer authority by itself. Existing cryptography, atomic storage, history checking and canonicalization address the tested flaws; none is a new protocol invented here. The candidate research gap is interoperable meaning and independently assessed fulfillment across organizations with different service commitments and trust administrators. The official SDK path still needs the hardened kernel; existing in-toto fulfillment is separate. RAR, ODRL, procurement profiles and SCITT need actual fit-gap implementations and independent operation. No claim of a real business transaction or a novel foundational technology yet.')]
 title='Research update: from authorized intent to committed execution'
 md='# '+title+'\n\n**December 31, 2026 | EXP-038 validated locally; preliminary follow-up tests executed**\n\n'+'\n\n'.join('## '+a+'\n\n'+b for a,b in sections)+'\n\n[Case study](../case-studies/EXP-038-v1/index.md) · [Raw metrics](../experiments/EXP-038-v1/metrics.json) · [Runnable follow-up tests and sources](../research-design/EXP-040-v1/README.md)\n'
 e=html.escape
 page='<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>'+e(title)+'</title><link rel="stylesheet" href="style.css"><link rel="stylesheet" href="landing.css"></head><body class="oc-landing"><header class="oc-header"><nav><a class="wordmark" href="index.html">Outcome Commons.</a><div class="navlinks"><a href="architecture.html">Architecture</a><a href="knowledge.html">Sources</a><a href="index.html#experiments">Research</a></div></nav></header><main class="wrap oc-wrap"><section class="hero"><span class="oc-kicker">RESEARCH UPDATE · DECEMBER 31, 2026</span><h1>'+e(title)+'</h1><p>The change, the measured results and why it matters.</p><a class="oc-primary" href="EXP-038-v1.html">Inspect the evidence ↗</a></section>'+''.join('<section class="oc-section"><h2>'+e(x)+'</h2><p class="oc-lead">'+e(y)+'</p></section>' for x,y in sections)+'<section class="oc-section"><a class="oc-primary" href="https://github.com/wizzacx/outcome-lab/tree/main/research-design/EXP-040-v1">Run the open-source checks ↗</a><p><a href="experiments/EXP-038-v1/metrics.json">Raw validated metrics</a> · <a href="architecture.html">Architecture map</a></p></section></main><footer>Outcome Commons · Open research, bounded evidence.</footer></body></html>\n'
 return md,page
if __name__=='__main__':
 a=argparse.ArgumentParser();g=a.add_mutually_exclusive_group(required=True);g.add_argument('--publish',action='store_true');g.add_argument('--check',action='store_true');v=a.parse_args()
 md,page=render()
 for f,data in [('docs/UPDATE-2026-12-31-COMMITMENT.md',md),('site/update-2026-12-31.html',page)]:
  p=ROOT/f
  if v.publish:p.write_text(data)
  else:assert p.read_text()==data,f"{f} out of sync"
 print('Research update grounded in archived observations.')
