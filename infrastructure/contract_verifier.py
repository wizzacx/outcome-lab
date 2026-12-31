"""Apache-2.0. Bounded contract adapter for upstream in-toto 3.1/DSSE.
No arbitrary contract-provided commands. Only supported typed digital predicates.
"""
import hashlib,json,re
from pathlib import Path
from in_toto.models.layout import Layout,Step,Inspection
from in_toto.models.metadata import Envelope
from in_toto.verifylib import in_toto_verify

def canonical(x):return json.dumps(x,sort_keys=True,separators=(",",":"),ensure_ascii=True,allow_nan=False).encode()
def digest(x):return hashlib.sha256(canonical(x)).hexdigest()
def filehash(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def load(p):return json.loads(Path(p).read_text())
def write(p,x):Path(p).write_bytes(canonical(x))
def contract_ok(c):
    if set(c)!={"version","transaction","kind","input_sha256","parameters"} or c["version"]!=1 or not re.fullmatch(r"[a-z0-9-]{1,100}",c["transaction"]) or not re.fullmatch(r"[0-9a-f]{64}",c["input_sha256"]):raise ValueError("unsupported contract")
    p=c["parameters"]
    if c["kind"]=="eligible-records":
        if set(p)!={"minimum"} or type(p["minimum"]) is not int or not 0<=p["minimum"]<=1000:raise ValueError("threshold")
    elif c["kind"]=="bounded-allocation":
        if set(p)!={"budget","minimum_each"} or type(p["budget"]) is not int or type(p["minimum_each"]) is not int or not 0<=p["minimum_each"]<=p["budget"]<=1000:raise ValueError("budget")
    else:raise ValueError("unsupported predicate")
def compile_layout(c,provider,witness,expiry):
    """One contract-specific signed policy, restricted program and identity allowlist."""
    contract_ok(c)
    if provider.keyid==witness.keyid:raise ValueError("distinct signer roles")
    kh=lambda k:{"keyid":k.keyid,**k.to_dict()}
    mats=["contract.json","input.json"]
    def allow(names):return [["REQUIRE",n] for n in names]+[["ALLOW",n] for n in names]+[["DISALLOW","*"]]
    def matches(names,kind,step):return [["MATCH",n,"WITH",kind,"FROM",step] for n in names]
    deliver=Step(name="deliver",pubkeys=[provider.keyid],threshold=1,
      expected_materials=allow(mats),expected_products=allow(["result.json"]))
    observe=Step(name="observe",pubkeys=[witness.keyid],threshold=1,
      expected_materials=[["REQUIRE",n] for n in mats+["result.json"]]+matches(mats,"MATERIALS","deliver")+matches(["result.json"],"PRODUCTS","deliver")+[["DISALLOW","*"]],
      expected_products=allow(["verdict.json"]))
    # Independent local inspection evaluates current bytes and contract, not only the witness label.
    # Flat cwd contains only these four evidence artifacts plus trusted inspection.py.
    all_names=mats+["result.json","verdict.json"]
    check=Inspection(name="contract-check",run=["python3","-B","inspection.py",digest(c)],
       expected_materials=[["REQUIRE",n] for n in all_names]+matches(mats+["result.json"],"MATERIALS","observe")+matches(["verdict.json"],"PRODUCTS","observe")+[["ALLOW","inspection.py"],["DISALLOW","*"]],
       expected_products=[]) # the inspection is read-only; recorded materials bind actual delivered files.
    return Layout(steps=[deliver,observe],inspect=[check],keys={provider.keyid:kh(provider),witness.keyid:kh(witness)},expires=expiry,readme="Outcome Commons typed contract: "+digest(c))
def signed_layout(layout,owner):
    e=Envelope.from_signable(layout);e.create_signature(owner);return e
def verify_layout(envelope,owner,link_dir):
    return in_toto_verify(envelope,{owner.keyid:{"keyid":owner.keyid,**owner.to_dict()}},link_dir_path=str(link_dir),persist_inspection_links=False,inspect_timeout=10)

def verify_contract(c,envelope,owner,provider,witness,expiry,link_dir):
    """Use trusted local agreed contract + pinned keys, not caller-supplied commands.
    Reject a layout that differs from the locally compiled policy before execution.
    The upstream verifier checks signatures, expiry, link chain, and inspection.
    """
    expected=Envelope.from_signable(compile_layout(c,provider,witness,expiry))
    if envelope.payload_type!=expected.payload_type or envelope.payload!=expected.payload:
        raise ValueError("layout does not equal the accepted contract-derived policy")
    return verify_layout(envelope,owner,link_dir)
