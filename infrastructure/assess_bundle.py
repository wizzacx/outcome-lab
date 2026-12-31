"""Additional assessment dimensions for the bounded in-toto digital profile.
The existing complete verifier remains the only approval gate. This adapter
does not infer business failure from an invalid signature or missing witness.
"""
import argparse,datetime,hashlib,json,shutil,tempfile
from pathlib import Path
from in_toto.models.metadata import Metadata,Envelope
from in_toto.exceptions import SignatureVerificationError,RuleVerificationError,LayoutExpiredError,ThresholdVerificationError
from contract_verifier import compile_layout,contract_ok,digest
from verify_bundle import verify,key
from inspection import evaluate

def assess(accepted,evidence):
    def result(enforcement,binding,fulfillment,reason,witness='unestablished'):
        return {'version':1,'enforcement':enforcement,'evidence_binding':binding,'fulfillment':fulfillment,'witness_claim':witness,'reason':reason}
    try:
        c=accepted['contract'];contract_ok(c)
        owner,provider,witness=(key(accepted['keys'][n]) for n in ('owner','provider','witness'))
        if len({owner.keyid,provider.keyid,witness.keyid})!=3:raise ValueError('distinct roles')
        pname=f'deliver.{provider.keyid[:8]}.link';wname=f'observe.{witness.keyid[:8]}.link'
        source=Path(evidence)
        # The bound offline verifier and separate evidence appraisal consume
        # one private snapshot; do not run any delivered executable.
        with tempfile.TemporaryDirectory() as td:
            snap=Path(td)
            for n in ('contract.json','input.json','result.json','verdict.json','layout.json',pname,wname):
                p=source/n
                if not p.exists():return result('hold','missing','not-established','required evidence absent')
                if p.is_symlink() or not p.is_file() or p.stat().st_size>1_000_000:raise ValueError('unsafe evidence')
                shutil.copyfile(p,snap/n)
            gate=verify(accepted,snap)
            # Need the same buyer-approved policy and pinned identities.
            layout=Metadata.load(snap/'layout.json')
            expected=Envelope.from_signable(compile_layout(c,provider,witness,accepted['expiry']))
            if layout.payload_type!=expected.payload_type or layout.payload!=expected.payload:raise ValueError('layout mismatch')
            if datetime.datetime.fromisoformat(accepted['expiry'].replace('Z','+00:00'))<=datetime.datetime.now(datetime.timezone.utc):raise ValueError('expired')
            layout.verify_signature({'keyid':owner.keyid,**owner.to_dict()})
            links={}
            for n,k,role in ((pname,provider,'deliver'),(wname,witness,'observe')):
                link=Metadata.load(snap/n);link.verify_signature({'keyid':k.keyid,**k.to_dict()})
                b=link.get_payload()
                if b.name!=role or b.byproducts.get('return-value')!=0:raise ValueError('role evidence')
                links[role]=b
            names=['contract.json','input.json','result.json','verdict.json']
            hs={n:{'sha256':hashlib.sha256((snap/n).read_bytes()).hexdigest()} for n in names}
            check=lambda ns:{n:hs[n] for n in ns}
            if links['deliver'].materials!=check(names[:2]) or links['deliver'].products!=check(names[2:3]) or links['observe'].materials!=check(names[:3]) or links['observe'].products!=check(names[3:]):raise ValueError('material binding')
            supplied,src,artifact,verdict=[json.loads((snap/n).read_bytes()) for n in names]
            if supplied!=c or digest(src)!=c['input_sha256']:raise ValueError('contract/input mismatch')
            relation=evaluate(c,src,artifact)
            expected_verdict={'contract_sha256':digest(c),'input_sha256':digest(src),'result_sha256':digest(artifact),'decision':'met' if relation else 'not_met'}
            agree=verdict==expected_verdict
            if gate['decision']=='approve' and relation and agree:return result('approve','valid','verified-met','existing full in-toto verifier approved','consistent')
            if not relation:return result('block','valid','verified-not-met','bound artifact fails agreed predicate','consistent' if agree else 'conflicting')
            return result('block','valid','not-established','existing full verifier did not approve','consistent' if agree else 'conflicting')
    except (ValueError,KeyError,TypeError,SignatureVerificationError,RuleVerificationError,LayoutExpiredError,ThresholdVerificationError) as e:
        return result('block','invalid','not-established',type(e).__name__)
    except Exception as e:
        # Operational errors are not evidence of invalid signatures or bad work.
        return result('block','unknown','not-established',type(e).__name__)

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--accepted',type=Path,required=True);p.add_argument('--evidence',type=Path,required=True);a=p.parse_args()
    x=assess(json.loads(a.accepted.read_text()),a.evidence)
    print(json.dumps(x));raise SystemExit(0 if x['enforcement']=='approve' else 1)
