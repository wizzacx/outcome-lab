"""Apache-2.0. Model-independent offline verifier for the adopted bounded profile.
Accepted configuration comes from the buyer's trusted local store, NOT delivery.
Only fixed artifact names are copied; a delivered executable is never run.
"""
import argparse,json,os,re,shutil,tempfile
from pathlib import Path
from securesystemslib.signer import SSlibKey
from in_toto.models.metadata import Metadata
from in_toto.exceptions import LinkNotFoundError,BadReturnValueError,RuleVerificationError,SignatureVerificationError,ThresholdVerificationError,LayoutExpiredError
from contract_verifier import verify_contract,contract_ok

def key(x):
    v=dict(x);i=v.pop("keyid")
    if not re.fullmatch(r"[0-9a-f]{64}",i) or v["keytype"]!="ed25519" or v["scheme"]!="ed25519":raise ValueError("pinned Ed25519 key required")
    return SSlibKey.from_dict(i,v)
def verify(accepted,evidence):
    c=accepted["contract"];contract_ok(c)
    owner,provider,witness=(key(accepted["keys"][n]) for n in ("owner","provider","witness"))
    if len({k.keyid for k in (owner,provider,witness)})!=3:raise ValueError("distinct pinned roles required")
    evidence=Path(evidence).resolve()
    def read(n,dst):
        p=evidence/n
        if p.is_symlink() or not p.is_file() or p.stat().st_size>1_000_000:raise ValueError("missing or unsafe evidence file: "+n)
        shutil.copyfile(p,dst/n)
    witness_name=f"observe.{witness.keyid[:8]}.link"
    with tempfile.TemporaryDirectory() as t:
        work=Path(t);links=work/"links";data=work/"data";links.mkdir();data.mkdir()
        for n in ("contract.json","input.json","result.json"):read(n,data)
        if not (evidence/witness_name).is_file():return {"decision":"defer","reason":"designated witness evidence absent"}
        read("verdict.json",data);read("layout.json",work)
        for n in (f"deliver.{provider.keyid[:8]}.link",witness_name):read(n,links)
        shutil.copyfile(Path(__file__).with_name("inspection.py"),data/"inspection.py")
        layout=Metadata.load(work/"layout.json");cwd=Path.cwd()
        try:
            os.chdir(data)
            verify_contract(c,layout,owner,provider,witness,accepted["expiry"],links)
            return {"decision":"approve","reason":"verified in-toto policy"}
        except LinkNotFoundError:return {"decision":"defer","reason":"required evidence absent"}
        except (BadReturnValueError,RuleVerificationError,SignatureVerificationError,ThresholdVerificationError,LayoutExpiredError,ValueError) as e:return {"decision":"reject","reason":type(e).__name__}
        finally:os.chdir(cwd)
def main():
    p=argparse.ArgumentParser();p.add_argument("--accepted",type=Path,required=True);p.add_argument("--evidence",type=Path,required=True);a=p.parse_args()
    try:result=verify(json.loads(a.accepted.read_text()),a.evidence)
    except (OSError,ValueError,KeyError,TypeError) as e:result={"decision":"reject","reason":type(e).__name__}
    print(json.dumps(result));return 0 if result["decision"]=="approve" else 1
if __name__=="__main__":raise SystemExit(main())
