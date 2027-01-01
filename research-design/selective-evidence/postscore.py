"""Post-score controls, not part of frozen primary matrix."""
import argparse,json,secrets,time
from pathlib import Path
from run import *
def main(out,report):
    trace=loads((out/'trace.json').read_bytes());obs=loads((out/'observations.json').read_bytes())
    by={(x['domain'],x['case']):x for x in obs}
    count=0
    for t in trace:
        o=by[t['domain'],t['case']]
        for name,value in t['disclosed'].items():
            assert value==o['observed'][name];count+=1
    # A deliberately dishonest trusted witness can sign internally correct but
    # false facts instead of the actual wrong-value response; no external proof
    # of truth is in this credential. This is an explicit trust-boundary control.
    controls=[]
    for domain,terms in DOMAINS.items():
        c={'kind':domain,'terms':terms};actual=by[domain,'wrong-value']
        assert actual['observed']['state']!=terms['state'] and actual['status']==200
        false={**actual['observed'],'state':terms['state']}
        for arm in PLAN['arms']:
            ik,hk,other=key(),key(),key();now=int(time.time());ctx={'now':now,'aud':'urn:outcome:synthetic-reviewer','nonce':secrets.token_hex(16)}
            token=make(arm,c,false,'valid',ik,hk,other,now,ctx['aud'],ctx['nonce'])
            verdict,reason,disclosed,_=strict(arm,token,JWK.from_json(json.dumps(pub(ik))),JWK.from_json(json.dumps(pub(hk))),c,ctx,set())
            controls.append({'domain':domain,'arm':arm,'actual_observed_sha256':actual['sha256'],'actual_state':actual['observed']['state'],'signed_state':false['state'],'decision':verdict,'false_relative_to_actual_observation':verdict=='confirmed','issuer_public':pub(ik),'holder_public':pub(hk),'presentation':token,'agreement':c,'context':ctx})
    wr(report,{'status':'post-score exploratory dishonest-witness control','observed_disclosed_claims_checked':count,'controls':controls})
    print('Actual observation cross-check',count,'claims; dishonest trusted witness confirmations',sum(x['false_relative_to_actual_observation'] for x in controls),'/',len(controls))
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('out',type=Path);p.add_argument('report',type=Path);a=p.parse_args();main(a.out,a.report)
