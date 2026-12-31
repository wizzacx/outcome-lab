"""Render EXP-046 update from audited raw metrics and post-score fault traces."""
import argparse,json,html
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
def render():
    a=json.loads((ROOT/"experiments/EXP-046-v1/metrics.json").read_text())["governed_mapping"];g=a["distribution"];l=a["lifecycle"]
    b=json.loads((ROOT/"research-design/EXP-046-v1/post-score/cancellation-expiry-initial.json").read_text());c=json.loads((ROOT/"research-design/EXP-046-v1/post-score/cancellation-expiry-repeat.json").read_text())
    assert all([x["row"][9] for x in t["cases"]]==[False,True] for t in (b,c))
    title="A signed mapping update is not a business authorization"
    sections=[
      ("Research result: adopt established update security",f"Actual Python TUF reference clients, direct and bridge, correctly handled {g['per_arm']} cases each, delivering {g['delivered_per_arm']} valid target updates and holding {g['held_per_arm']} faulty updates. Both reject rollback, tampered targets, insufficient signatures, expiry, mixed metadata and absent targets. The bridge has no demonstrated cryptographic advantage. TUF already supplies secure distribution; application policy still decides which effects may execute."),
      ("Example 1: valid signature, wrong business version","Two approved mapping-version signers authorize published metadata. The client verifies signatures, version, expiry and hashes. A newer valid TUF metadata version deliberately contains an older application policy. The resource refuses the older policy epoch even though its distribution is authentic. Pending effects using a retired or revoked mapping do not execute, but an already booked contract is not silently rewritten or cancelled."),
      ("Example 2: interrupted response and explicit cancellation",f"An actual resource-owner child writes its reservation to PostgreSQL and exits with code {l['crash_after_commit_exit']} before acknowledging. The exact retry recovers the recorded booking; prior rows retain their original contract and map digest. Revocation is not cancellation: only a separately signed, scoped cancellation frees the slot. {l['cancel_grants_blocked']} missing/forged cancellation grants blocked; {l['cancelled_rows']} durable cancellation, {l['active_rows']} active rows, {l['durable_booking_rows']} total rows including an authorized rebooking. {l['signed_readbacks']} signed resource observations; no verified physical pickup."),
      ("What the stress regression found","Checking grant expiration only before acquiring the database lock allowed an expired cancellation to change a booking. The actual post-score regression confirmed a waiting advisory lock and released it after expiry. In both before/after trials the old code cancelled after expiry; the corrected code checked again under the lock and refused. The original negative evidence and frozen case are preserved."),
      ("What remains open","TUF profile publication is not an OAuth authorization server, real access-token revocation, legal settlement, or independent physical proof. The two signers, merchant and resource roles were all locally administered. The next test needs actual live token introspection/revocation, durable cross-service outbox/inbox under interruption, and independently administered operators. A new foundational gap remains unestablished.")
    ]
    md="# "+title+"\n\n**December 31, 2026 | EXP-046**\n\n"+"\n\n".join("## "+h+"\n\n"+p for h,p in sections)+"\n\n[Formal case](../case-studies/EXP-046-v1/index.md) · [Reproduction and raw evidence](../research-design/EXP-046-v1/README.md) · [Study scope](../STUDY_SCOPE.md)\n"
    esc=html.escape
    page='<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>'+esc(title)+'</title><link rel="stylesheet" href="style.css"><link rel="stylesheet" href="landing.css"></head><body class="oc-landing"><header class="oc-header"><nav><a class="wordmark" href="index.html">Outcome Commons.</a><div class="navlinks"><a href="architecture.html">Architecture</a><a href="study-scope.html">Study scope</a></div></nav></header><main class="wrap oc-wrap"><section class="hero"><span class="oc-kicker">RESEARCH UPDATE · SIGNED GOVERNANCE</span><h1>'+esc(title)+'</h1><p>Existing secure distribution, separate transaction authority, real local recovery.</p></section>'+''.join('<section class="oc-section"><h2>'+esc(h)+'</h2><p class="oc-lead">'+esc(p)+'</p></section>' for h,p in sections)+'<section class="oc-section"><a class="oc-primary" href="EXP-046-v1.html#agency-replay">Replay actual outcomes ↗</a><p><a href="https://github.com/wizzacx/outcome-lab/tree/main/research-design/EXP-046-v1">Reproduce locally</a> · <a href="study-scope.html">Full study gates</a></p></section></main></body></html>\n'
    return md,page
if __name__=="__main__":
    p=argparse.ArgumentParser();g=p.add_mutually_exclusive_group(required=True);g.add_argument("--publish",action="store_true");g.add_argument("--check",action="store_true");a=p.parse_args()
    for name,contents in zip(("docs/UPDATE-2026-12-31-GOVERNANCE.md","site/update-governance-2026-12-31.html"),render()):
        f=ROOT/name
        if a.publish:f.write_text(contents)
        else:assert f.read_text()==contents,name
    print("Governance update derived from recorded TUF and resource evidence.")
