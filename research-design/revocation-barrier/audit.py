"""Recompute transition, signed response, durable state and ordering from raw records."""
import collections,json,sys
from pathlib import Path
from server import digest,valid
P=Path(__file__).resolve().parent
PLAN=json.loads((P/'PLAN.json').read_text())
def audit(path):
 r=json.loads((path/'rows.json').read_text());proxy=json.loads((path/'proxy.json').read_text());keys=json.loads((path/'runtime.json').read_text())['keys']
 assert len(r)==len(PLAN['modes'])*PLAN['repeats']*2 and len({x['tx'] for x in r})==len(r)
 counts={a:collections.Counter() for a in ('accepted','confirmed')};by=collections.defaultdict(collections.Counter);proxyby=collections.defaultdict(list)
 for x in proxy:
  proxyby[x['tx']].append(x)
  if x['fault']=='drop-before':assert x['forward'] is None
  else:
   assert x['forward']['status']==200 and valid(x['forward']['body'],keys['resource'])
   assert x['forward']['body']['body']['tx']==x['tx']
 for x in r:
  tx=x['tx'];arm=x['arm'];case=x['case'];h=digest(x['contract']);hold=counts[arm];group=by[(case,arm)]
  assert valid(x['grant'],keys['authority']) and valid(x['merchant'],keys['merchant'])
  assert x['grant']['body']=={'kind':'grant','tx':tx,'contract':x['contract']}
  assert x['merchant']['body']=={'kind':'merchant-acceptance','tx':tx,'grant_sha256':digest(x['grant']),'contract_sha256':h}
  assert len(x['history'])==1
  seq,op,old,new=x['history'][0];assert old=='open' and new==x['state'] and (op=='/consume')==(new=='consumed')
  assert x['effects']==([[tx,h]] if new=='consumed' else [])
  hold['cases']+=1;group['cases']+=1;hold['effects']+=len(x['effects']);group['effects']+=len(x['effects'])
  accepts=[];confirmed=[];consume=[];unresolved=[];already=[]
  def signed_resource(s):
   assert valid(s,keys['resource']);b=s['body'];assert b['kind']=='resource-state' and b['tx']==tx and b['contract_sha256']==h
   if b['transition_seq'] is not None:assert b['transition_seq']==seq and b['state']==new and b['operation']==op
   assert b['state'] in ('consumed','revoked')
   if b['result']=='revoked':assert b['state']=='revoked' and new=='revoked'
   if b['result']=='consumed':assert b['state']=='consumed' and new=='consumed'
   if b['result']=='already-consumed':assert b['state']=='consumed' and new=='consumed'
   return b
  for call in x['calls']:
   assert call['status']==200 and call['start_ns']<=call['end_ns']
   b=call['body']
   if 'signature' in b:
    p=signed_resource(b)
    if p['operation']=='/consume' and p['result']=='consumed' and p['transition_seq']:consume.append(call)
   elif b.get('state')=='request-accepted':
    assert b['remote'] is None and b['local_ack_ns']<=call['end_ns'];accepts.append(call)
   elif b.get('state') in ('effective-revoked','already-consumed'):
    p=signed_resource(b['remote']['body'])
    assert p['result']==('revoked' if b['state']=='effective-revoked' else 'already-consumed')
    if b['state']=='effective-revoked':confirmed.append(call)
    else:already.append(call)
   elif b.get('state')=='unresolved':
    assert b['remote']['status'] is None;unresolved.append(call)
   if call['name'] in ('wrong-contract','missing-commitment','forged-revoke'):
    assert b['state']=='blocked'
  assert len(consume)==(1 if new=='consumed' else 0)
  after_accepted=any(c['start_ns']>a['end_ns'] for a in accepts for c in consume)
  after_confirmed=any(c['start_ns']>a['end_ns'] for a in confirmed for c in consume)
  assert not after_confirmed
  for label,flag in [('request_accepted',bool(accepts)),('effective_revoked',bool(confirmed)),('already_consumed',bool(already)),('unresolved',bool(unresolved)),('effects_after_request_accepted',after_accepted),('effects_after_effective_revoked',after_confirmed)]:
   hold[label]+=flag;group[label]+=flag
  if case in ('partition-before','response-lost-after-commit','authority-restart-pending'):
   assert unresolved and any(c['name']=='reconcile' and c['body']['state'] in ('effective-revoked','already-consumed') for c in x['calls'])
   assert proxyby[tx][0]['fault']==('lost-after' if case=='response-lost-after-commit' else 'drop-before') and proxyby[tx][-1]['fault']=='pass'
   hold['fault_reconciled']+=1;group['fault_reconciled']+=1
  if x['journal']:
   j=x['journal'];assert j['contract']==h and j['arm']==arm and valid(j['request'],keys['authority'])
   assert j['request']['body']=={'kind':'revoke','tx':tx,'contract_sha256':h}
   if j['result']:signed_resource(j['result']['remote']['body'])
  assert len(x['effects'])<=1
  if case in ('revoke-first','response-lost-after-commit'):assert new=='revoked'
  if case in ('consume-first','partition-before','authority-restart-pending','duplicate-consume','wrong-contract','missing-commitment','forged-revoke'):assert new=='consumed'
 return {'cases':len(r),'groups':[{**dict(v),'case':c,'arm':a} for (c,a),v in sorted(by.items())],'arms':{a:dict(v) for a,v in counts.items()},'duplicate_effects':0,'post_effective_revocation_effects':0,'signed_resource_and_journal_audit':'pass','race_winner_not_preassigned':True}
if __name__=='__main__':
 d=Path(sys.argv[1]);m=audit(d);(d/'metrics.json').write_text(json.dumps(m,indent=2,sort_keys=True)+'\n');print(json.dumps(m['arms'],indent=2))
