"""Generate the narrow upstream authority finding from audited observations."""
import argparse,html,json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
def render():
    e=html.escape;m=json.loads((ROOT/"experiments/EXP-047-v1/metrics.json").read_text())["live_authority"];g=m["groups"]
    cases=sum(x["cases"] for x in g);assert cases==16 and all(x["revocation_same_token"]==x["authority_process_outage"]==1 for x in g)
    title="A valid signature is not current permission"
    sections=[("What was executed",f"Actual Ory Hydra OAuth authority issued synthetic machine-client JWTs. Two executions of the same eight-case frozen design yielded {cases} paired observations. Offline signed-token checks accepted {sum(x['static_allows'] for x in g)}; live introspection plus exact resource policy accepted {sum(x['live_allows'] for x in g)}, refused {sum(x['live_denies'] for x in g)} and held {sum(x['live_holds'] for x in g)}. This is an authorization probe with no requested business effects."),
    ("Example 1 · Revoked, yet still signed","A usable access token is revoked on the actual issuer. Although the unexpired JWT still passes offline signature validation, live token introspection on that same redacted token digest returns inactive. Existing OAuth supports this narrow primitive; we do not need to invent a new revocation protocol."),
    ("Example 2 · Active is not enough","The actual issuer reports wrong-scope and wrong-audience tokens as active. Exact resource-side scope and recipient checks refuse them. When the issuer process is stopped, live verification holds the fresh request because permission is unknown; offline validation still accepts its signed bytes."),
    ("What this does not prove","No actual end-user delegation or RAR integration, independent authority owner, durable effect, external fulfillment, or real transaction took place. The next acceptance test must integrate existing live authorization with the signed merchant/receiver boundary and revoke before durable execution, including interruption and lock races. Static token checking is complementary integrity evidence, not proof of current permission.")]
    md="# "+title+"\n\n**December 31, 2026 | EXP-047**\n\n"+"\n\n".join("## "+h+"\n\n"+p for h,p in sections)+"\n\n[Case study and references](../case-studies/EXP-047-v1/index.md) · [Runnable source](../research-design/EXP-047-v1/README.md) · [Study acceptance gates](../STUDY_SCOPE.md)\n"
    page='<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>'+e(title)+'</title><link rel="stylesheet" href="style.css"><link rel="stylesheet" href="landing.css"></head><body class="oc-landing"><header class="oc-header"><nav><a class="wordmark" href="index.html">Outcome Commons.</a><div class="navlinks"><a href="index.html">Research</a><a href="archive.html">Archive</a></div></nav></header><main class="wrap oc-wrap"><section class="hero"><span class="oc-kicker">RESEARCH UPDATE · CURRENT AUTHORITY</span><h1>'+e(title)+'</h1><p>Actual upstream OAuth, matched observations, and the next effect-boundary test.</p></section>'+''.join('<section class="oc-section"><h2>'+e(h)+'</h2><p class="oc-lead">'+e(p)+'</p></section>' for h,p in sections)+'<p><a class="oc-primary" href="EXP-047-v1.html#agency-replay">Replay actual token checks ↗</a> <a href="study-scope.html#authority">Next acceptance gate ↗</a></p></main></body></html>\n'
    return md,page
if __name__=="__main__":
    p=argparse.ArgumentParser();g=p.add_mutually_exclusive_group(required=True);g.add_argument("--publish",action="store_true");g.add_argument("--check",action="store_true");a=p.parse_args()
    for name,c in zip(("docs/UPDATE-2026-12-31-AUTHORITY.md","site/update-authority-2026-12-31.html"),render()):
        f=ROOT/name
        if a.publish:f.write_text(c)
        else:assert f.read_text()==c
    print("Current authority update derived from actual evidence.")
