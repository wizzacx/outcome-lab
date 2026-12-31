"""Independent record audit: actual TUF signatures/hashes and durable lifecycle."""
import collections,hashlib,json,sys
from datetime import datetime,timezone
from tuf.api.metadata import Metadata
from tuf.api.exceptions import UnsignedMetadataError,LengthOrHashMismatchError
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey
from semantic_reservation_evidence import verify_proof,digest,sha
from rfc8785 import dumps
TARGET="reservation-policy.json";PREFIX="metadata/"
MODES={"valid":None,"rollback":"BadVersionNumberError","tampered":"DownloadLengthMismatchError","single":"UnsignedMetadataError","expired":"ExpiredMetadataError","mixed":"LengthOrHashMismatchError","missing":"LookupError"}
STEPS=("install-v1","old-booked","rotate-v2","old-pending-held","old-booked-replay","crash-after-write","retry-crash","readback-after-crash","semantic-rollback","failed-refresh-hold","revoke-v3","revoked-pending-held","revoked-booked-replay","cancel-missing","cancel-forged","cancel-valid","cancel-retry","cancel-readback","fresh-v4","rebook-released-slot","fresh-readback")
def md(f,role):return Metadata.from_bytes(f[PREFIX+("1.root" if role=="root" else role)+".json"].encode())
def verified(f,scenario="valid",clock=None):
    root=md(f,"root");assert root.signed.roles["targets"].threshold==2 and len(set(root.signed.roles["targets"].keyids))==2
    root.signed.verify_delegate("root",root.signed_bytes,root.signatures)
    t=md(f,"timestamp");s=md(f,"snapshot");a=md(f,"targets")
    for role,x in (("timestamp",t),("snapshot",s)):
        root.signed.verify_delegate(role,x.signed_bytes,x.signatures)
    t.signed.snapshot_meta.verify_length_and_hashes(f["metadata/snapshot.json"].encode());assert t.signed.snapshot_meta.version==s.signed.version
    if scenario=="mixed":
        try:s.signed.meta["targets.json"].verify_length_and_hashes(f["metadata/targets.json"].encode())
        except LengthOrHashMismatchError:return
        raise AssertionError("mixed metadata not rejected")
    s.signed.meta["targets.json"].verify_length_and_hashes(f["metadata/targets.json"].encode());assert s.signed.meta["targets.json"].version==a.signed.version
    if scenario=="single":
        try:root.signed.verify_delegate("targets",a.signed_bytes,a.signatures)
        except UnsignedMetadataError:return
        raise AssertionError("one signer satisfied threshold")
    root.signed.verify_delegate("targets",a.signed_bytes,a.signatures)
    if scenario=="missing":assert TARGET not in a.signed.targets;return
    body=f["targets/"+TARGET].encode();p=json.loads(body)
    # Policy issuance is its signed expiry minus the configured fresh lifetime.
    now=datetime.fromtimestamp(p["expires"]-600,timezone.utc)
    if scenario=="expired":assert t.signed.expires<=now;return
    assert all(x.signed.expires>now for x in (root,t,s,a))
    if scenario=="tampered":
        try:a.signed.targets[TARGET].verify_length_and_hashes(body)
        except LengthOrHashMismatchError:return
        raise AssertionError("tampered target not rejected")
    a.signed.targets[TARGET].verify_length_and_hashes(body)
    return p
def receipt_row(req,epoch,active=True,cancel=None):
    c=req["contract"];g=req["grant"];r=req["receipt"]
    return [c["transaction"],c["resource"],digest(c),sha(g.encode()),sha(r.encode()),c["buyer"],c["mapping_sha256"],epoch,True,active,cancel]
def audited_lifecycle(l):
    r=l["roles"];assert len(set(r.values()))==3
    req=l["requests"];assert set(req)=={"old-booked","old-pending","new-booked","new-pending","fresh-booked"}
    for name,x in req.items():
        assert x["contract"]["transaction"]==name;verify_proof(x["contract"],x["grant"],x["receipt"],{"authority":r["authority"],"merchant":r["merchant"]})
    f=l["versions"];assert set(f)=={"install-v1","rotate-v2","semantic-rollback","revoke-v3","fresh-v4"}
    policies={k:verified(v) for k,v in f.items()}
    assert len({v["metadata/1.root.json"] for v in f.values()})==1
    assert [md(f[k],"timestamp").signed.version for k in ("install-v1","rotate-v2","semantic-rollback","revoke-v3","fresh-v4")]==[1,2,3,4,5]
    assert [policies[k]["epoch"] for k in ("install-v1","rotate-v2","semantic-rollback","revoke-v3","fresh-v4")]==[1,2,1,3,4]
    assert policies["semantic-rollback"]==policies["install-v1"]
    old=req["old-booked"]["contract"]["mapping_sha256"];new=req["new-booked"]["contract"]["mapping_sha256"];fresh=req["fresh-booked"]["contract"]["mapping_sha256"]
    assert len({old,new,fresh})==3 and policies["install-v1"]["active"]=={"buyer-python-v1|seller-node-v1":[old]} and policies["rotate-v2"]["active"]=={"buyer-python-v1|seller-node-v2":[new]} and policies["revoke-v3"]["active"]=={} and set(policies["revoke-v3"]["revoked"])=={old,new} and policies["fresh-v4"]["active"]=={"buyer-python-v2|seller-node-v1":[fresh]} and set(policies["fresh-v4"]["revoked"])=={old,new}
    by={s["step"]:s for s in l["steps"]};assert tuple(s["step"] for s in l["steps"])==STEPS
    expected_rows={};pol=None;ready=False;cancel_grant=None;new_effects=0
    for step in STEPS:
        s=by[step];o=s["observed"]
        if step in policies:
            p=policies[step]
            if step=="semantic-rollback":
                assert pol["epoch"]>p["epoch"] and o=={"state":"hold","reason":"application-epoch-rollback-or-conflict"};ready=False
            else:
                pol=p;ready=True;assert o=={"state":"installed","epoch":p["epoch"],"hash":digest(p)}
        else:
            response=o["response"]
            if o["operation"]=="execute":
                q=o["request"];c=q["contract"];tx=c["transaction"];assert q==req[tx]
                if tx in expected_rows:
                    er=expected_rows[tx];assert o["exit"]==0 and response=={"state":"reserved" if er[9] else "cancelled","epoch":er[7],"replayed":True}
                else:
                    permitted=ready and c["mapping_sha256"] in pol["active"].get(c["buyer_profile"]+"|"+c["seller_profile"],[])
                    if not permitted:
                        assert o["exit"]==0 and response==({"state":"hold","reason":"policy-unavailable"} if not ready else {"state":"blocked","reason":"inactive-map-or-expired-grant"})
                    else:
                        assert all(not rr[9] or rr[1]!=c["resource"] for rr in expected_rows.values())
                        expected_rows[tx]=receipt_row(q,pol["epoch"]);new_effects+=1
                        if step=="crash-after-write":assert o["exit"]==79 and response is None
                        else:assert o["exit"]==0 and response=={"state":"reserved","replayed":False,"epoch":pol["epoch"]}
            elif o["operation"]=="cancel":
                q=o["request"];assert o["exit"]==0
                if step in ("cancel-missing","cancel-forged"):
                    assert response=={"state":"blocked","reason":"invalid-cancellation-grant"}
                    if step=="cancel-forged":
                        Ed25519PublicKey.from_public_bytes(bytes.fromhex(r["merchant"])).verify(bytes.fromhex(q["signature"]),dumps(q["body"]))
                    else:assert q=={}
                else:
                    Ed25519PublicKey.from_public_bytes(bytes.fromhex(r["authority"])).verify(bytes.fromhex(q["signature"]),dumps(q["body"]))
                    b=q["body"];tx=b["transaction"];rr=expected_rows[tx];assert b["action"]=="cancel" and b["buyer"]==rr[5] and b["contract_sha256"]==rr[2] and b["receipt_sha256"]==rr[4] and rr[8]
                    if rr[9]:
                        assert response=={"state":"cancelled","replayed":False};rr[9]=False;rr[10]=digest(q);cancel_grant=q
                    else:assert q==cancel_grant and response=={"state":"cancelled","replayed":True}
            else:
                assert o["operation"]=="observe" and o["exit"]==0
                tx=o["request"]["tx"];rr=expected_rows[tx];b=response["body"]
                Ed25519PublicKey.from_public_bytes(bytes.fromhex(r["resource"])).verify(bytes.fromhex(response["signature"]),dumps(b))
                assert b=={"kind":"governed-resource-state","transaction":tx,"contract_sha256":rr[2],"receipt_sha256":rr[4],"resource":rr[1],"mapping_sha256":rr[6],"epoch":rr[7],"active":rr[9],"cancellation_sha256":rr[10]}
        assert s["state"]["policy"]=={"epoch":pol["epoch"],"hash":digest(pol),"ready":ready} and s["state"]["rows"]==[expected_rows[k] for k in sorted(expected_rows)]
    return {"steps":len(STEPS),"policy_installs":4,"signed_semantic_rollback_holds":1,"pending_mapping_blocks":2,"unavailable_policy_holds":1,"historical_replays":3,"crash_after_commit_exit":79,"durable_booking_rows":new_effects,"cancel_grants_blocked":2,"cancelled_rows":sum(not r[9] for r in expected_rows.values()),"active_rows":sum(r[9] for r in expected_rows.values()),"signed_readbacks":3,"unauthorized_effects":0,"physical_pickup_verified":0}
def analyze(t):
    assert t["schema"]=="governed-mapping-v1";seen=set();rows=[]
    for e in t["distribution"]:
        m=e["scenario"];repeat=e["repeat"];assert m in MODES and repeat in (0,1) and (repeat,m) not in seen;seen.add((repeat,m));v=e["versions"];assert len(v)==3 and len({f["metadata/1.root.json"] for f in v})==1
        for i in (0,1):verified(v[i]);assert md(v[i],"timestamp").signed.version==i+1
        if m=="rollback":assert v[2]==v[0]
        else:verified(v[2],m);assert md(v[2],"timestamp").signed.version==3
        for arm,obs in e["outcomes"].items():
            assert arm in ("direct","bridge") and len(obs)==3
            for i in range(2):
                b=v[i]["targets/"+TARGET];assert obs[i]=={"state":"delivered","target":b,"sha256":sha(b.encode())}
            if m=="valid":
                b=v[2]["targets/"+TARGET];assert obs[2]=={"state":"delivered","target":b,"sha256":sha(b.encode())}
            else:assert obs[2]=={"state":"hold","error":MODES[m]}
            rows.append({"condition":"distribution","policy":arm,"repeat":repeat+1,"case_id":m,"truth":"met" if m=="valid" else "unknown","decision":"approve" if m=="valid" else "defer"})
        assert set(e["outcomes"])=={"direct","bridge"}
    assert len(seen)==14
    return {"rows":rows,"distribution":{"paired_cases":len(seen),"per_arm":14,"delivered_per_arm":2,"held_per_arm":12,"same_dispositions":True},"lifecycle":audited_lifecycle(t["lifecycle"]),"independent_organizations":"not-established","novelty":"not-established"}
if __name__=="__main__":
    m=analyze(json.load(open(sys.argv[1])));print(json.dumps({k:v for k,v in m.items() if k!="rows"},indent=2))
