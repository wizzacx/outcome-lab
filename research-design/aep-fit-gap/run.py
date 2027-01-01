"""Pinned upstream AEP vector checker plus its documented semantic rule.
Only synthetic published test vectors; no production keys, network or effects."""
import argparse, base64, copy, hashlib, importlib.util, itertools, json, platform, subprocess, sys
from pathlib import Path
from cryptography import __version__ as cryptography_version
from cryptography.exceptions import InvalidSignature

HERE=Path(__file__).resolve().parent
CONFIG=json.loads((HERE/"config.json").read_text())
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
def dump(v): return json.dumps(v,indent=2,sort_keys=True)+"\n"
def audit(rows):
    assert len(rows)==10 and len({r["case"] for r in rows})==10
    matrix=[r for r in rows if r["case"].startswith("matrix-")]
    signed=[r for r in matrix if r["resigned"]]
    inconsistent=[r for r in signed if not r["logical_consistency"]]
    consistent=[r for r in signed if r["logical_consistency"]]
    invalid=[r for r in matrix if not r["resigned"]]
    return {
      "paired_matrix_cases":len(matrix), "controls":len(rows)-len(matrix),
      "integrity_pass_matrix":sum(r["integrity_pass"] for r in matrix),
      "consistent_claim_pass_matrix":sum(r["consistent_claim_pass"] for r in matrix),
      "matching_address_signal_matrix":sum(r["matching_address_signal"] for r in matrix),
      "signed_inconsistent_claims":len(inconsistent),
      "signed_inconsistent_claims_accepted_by_integrity":sum(r["integrity_pass"] for r in inconsistent),
      "signed_inconsistent_claims_accepted_by_recompute":sum(r["consistent_claim_pass"] for r in inconsistent),
      "signed_consistent_claims":len(consistent),
      "signed_consistent_claims_accepted_by_recompute":sum(r["consistent_claim_pass"] for r in consistent),
      "tampered_invalid_signature_cases":len(invalid),
      "tampered_invalid_signature_accepted":sum(r["integrity_pass"] for r in invalid),
      "legitimate_nonmatching_address_retained":sum(r["consistent_claim_pass"] and not r["equal"] for r in signed),
      "actual_independent_delivery_observations":0,
      "controls_pass": [r["integrity_pass"] for r in rows if not r["case"].startswith("matrix-")],
    }
def execute(upstream):
    head=subprocess.check_output(["git","-C",str(upstream),"rev-parse","HEAD"],text=True).strip()
    assert head==CONFIG["upstream_commit"]
    assert not subprocess.check_output(["git","-C",str(upstream),"status","--porcelain"],text=True).strip()
    checker=upstream/"vectors/tools/gen_vectors.py"
    spec=importlib.util.spec_from_file_location("aep_upstream",checker)
    m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
    vd=upstream/"vectors/v1.0.3"
    sk,pk,_=m.load_keys(vd/"keys.json")
    bundle=json.loads((vd/"b-chain.json").read_text())
    original=bundle["artifacts"]
    assert original[-1]["artifact_type"]=="fulfillment"
    cart=next(x for x in original if x["artifact_type"]=="cart")
    expected_hash=cart["hash_input"]["payload"]["shipping_address_hash"]
    other_hash="sha256:"+hashlib.sha256(b"synthetic distinct address, not a real address").hexdigest()
    assert other_hash!=expected_hash
    def row(case,arts,resigned):
        previous=None; valid=True; error=None; checked=0
        try:
            for a in arts:
                previous=m.check_artifact(a,pk,previous);checked+=1
        except (m.Fail,InvalidSignature,ValueError) as exc:
            valid=False;error=type(exc).__name__
        last=arts[-1];p=last["hash_input"]["payload"]
        equal=expected_hash==p["delivery_address_hash"]
        consistency=type(p["delivery_address_match"]) is bool and p["delivery_address_match"]==equal
        return {"case":case,"resigned":resigned,"equal":equal,"asserted":p["delivery_address_match"],
                "logical_consistency":consistency,"integrity_pass":valid,
                "consistent_claim_pass":valid and consistency,
                "matching_address_signal":valid and consistency and equal,
                "artifacts_checked":checked,"error":error,"last_artifact":last}
    rows=[]
    for i,(equal,asserted,resigned) in enumerate(itertools.product((True,False),repeat=3),1):
        arts=copy.deepcopy(original);a=arts[-1];p=a["hash_input"]["payload"]
        p.update(delivery_address_hash=expected_hash if equal else other_hash,
                 delivery_address_match=asserted,idempotency_key=f"synthetic-fit-gap-{i}")
        a["canonical_json"]=m.canonicalize(a["hash_input"])
        raw=m.digest(a["canonical_json"]);a["current_hash"]=m.hash_str(raw)
        if resigned:a["server_signature"]=base64.b64encode(sk.sign(raw)).decode()
        rows.append(row(f"matrix-{i}",arts,resigned))
    rows.append(row("control-original",copy.deepcopy(original),True))
    tampered=copy.deepcopy(original);tampered[-1]["hash_input"]["payload"]["status"]="returned"
    rows.append(row("control-byte-tamper",tampered,False))
    return rows

def main():
    p=argparse.ArgumentParser();p.add_argument("upstream",type=Path);p.add_argument("output",type=Path);a=p.parse_args()
    u=a.upstream.resolve();out=a.output;out.mkdir(parents=True,exist_ok=True)
    checker=u/"vectors/tools/gen_vectors.py"
    # Run pinned external checker as a subprocess against both snapshots.
    vectors={}
    for version in ("v1.0.3-rc.2","v1.0.3"):
        r=subprocess.run([sys.executable,str(checker),"check",str(u/"vectors"/version)],capture_output=True,text=True,check=True)
        vectors[version]={"stdout":r.stdout,"stderr":r.stderr,"exit":r.returncode}
    rows=execute(u);repeat=execute(u);assert rows==repeat
    metrics=audit(rows);metrics["deterministic_repeat_equal"]=rows==repeat
    assert metrics["controls_pass"]==[True,False]
    provenance={"upstream_commit":CONFIG["upstream_commit"],"source_sha256":sha(Path(__file__)),
        "config_sha256":sha(HERE/"config.json"),"python":platform.python_version(),
        "cryptography":cryptography_version,"system":platform.system(),"machine":platform.machine(),
        "processor":platform.processor(),
        "source_hashes":{str(p.relative_to(u)):sha(p) for p in [checker,u/"spec/aep-v1.0.3.html",u/"vectors/v1.0.3/README.md",u/"vectors/v1.0.3/b-chain.json",u/"vectors/v1.0.3/a-genesis.json",u/"vectors/v1.0.3/h-canonicalization.json"]}}
    for name,value in [("raw.json",rows),("metrics.json",metrics),("provenance.json",provenance),("upstream-check.json",vectors)]:
        (out/name).write_text(dump(value))
    print(dump(metrics))
if __name__=="__main__": main()
