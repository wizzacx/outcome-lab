"""Publish a living architecture map; every released case belongs to an evidence group."""
import argparse
import html
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
LABELS = {"loopback":"Loopback tested","concept":"Concept only","fixture":"Fixture-tested","local":"Local recovery tested",
          "open":"Not established","partial":"Partial evidence","next":"Next acceptance test"}
def esc(value): return html.escape(str(value), quote=True)
def load_map(root):
    data = json.loads((root/"architecture.json").read_text())
    expected = {f"EXP-{i:03d}" for i in range(1,31)}
    expected |= {p.name for p in (root/"experiments").iterdir() if p.is_dir() and (p/"record.json").is_file()}
    groups = {g["id"]:g for g in data["groups"]}
    assert len(groups) == len(data["groups"]), "Duplicate evidence group"
    refs = [r for g in groups.values() for r in g["refs"]]
    assert len(refs) == len(set(refs)), "Duplicate primary experiment assignment"
    assert set(refs) == expected, f"Map must cover every study: missing {sorted(expected-set(refs))}; unexpected {sorted(set(refs)-expected)}"
    ids = [s["id"] for s in data["stages"]]
    assert ids == ["discover","authorize","commit","execute","verify","audit"], "Lifecycle ordering"
    assert all(s["status"] in LABELS and set(s["groups"]) <= set(groups) for s in data["stages"])
    assert set.union(*(set(s["groups"]) for s in data["stages"])) == set(groups), "Orphan evidence group"
    assert all(g["status"] in LABELS for g in data["gates"])
    return data, groups, expected
def publish(root):
    d,groups,expected = load_map(root)
    catalog = json.loads((root/"catalog.json").read_text())
    by_ref = {r["path"].rstrip("/").split("/")[-1]: r for r in catalog}
    assert set(by_ref) == expected, "Publish validated catalog before architecture"
    md = ["# Architecture and evidence map", "", f"Updated {d['as_of']} — **{d['maturity']}**.", "", d["summary"], "", f"**Next:** {d['next']}", "",
          "[Interactive architecture map](https://wizzacx.github.io/outcome-lab/architecture.html) · [Research decisions](RESEARCH_DECISIONS.md)", "",
          "## Proposed system", "", "A user authorizes an ordinary script or AI agent. The client discovers a merchant-owned service, agrees exact terms, and calls the merchant. A downstream receiver performs the authorized effect. An observer and verifier check commitment-bound evidence; the user receives an auditable disposition. The proposed system does not require a central AI service. The diagram is an intended design, not a deployed network.", "",
          "Discovery → Authorization → Commitment → Execution and recovery → Verification → Audit", "",
          "## Component-by-component progress", ""]
    stage_html = []
    for i,s in enumerate(d["stages"],1):
        g_links = ", ".join(f"[{groups[g]['title']}](#evidence-{g})" for g in s["groups"])
        md += [f"### {i}. {s['title']} — {LABELS[s['status']]}","", f"**Actors:** {s['actor']}  ", f"**Input:** {s['input']}  ", f"**Output:** {s['output']}", "", f"**Evidence:** {s['established']}", "", f"**Missing:** {s['gap']}", "", f"**Acceptance test:** {s['acceptance']}", "", "Evidence groups: "+g_links, ""]
        links = "".join(f'<a href="#evidence-{esc(g)}">{esc(groups[g]["title"])} ↘</a>' for g in s["groups"])
        stage_html.append(f'<article class="ar-stage" id="{esc(s["id"])}"><div class="ar-stage-head"><span class="ar-num">{i:02}</span><div><span class="ar-actor">{esc(s["actor"])}</span><h3>{esc(s["title"])}</h3></div><span class="ar-tag {esc(s["status"])}">{esc(LABELS[s["status"]])}</span></div><div class="ar-io"><div><small>INPUT</small>{esc(s["input"])}</div><span aria-hidden="true">→</span><div><small>OUTPUT</small>{esc(s["output"])}</div></div><div class="ar-evidence"><strong>What we have learned</strong><p>{esc(s["established"])}</p></div><div class="ar-gap"><strong>What we have not built or proved</strong><p>{esc(s["gap"])}</p></div><details><summary>Acceptance test and supporting studies</summary><p>{esc(s["acceptance"])}</p><div class="ar-links">{links}</div></details></article>')
    md += ["## Evidence to engineering decisions", "", "Each study has a primary evidence group; multiple architectural components may refer to it. Numbers are specific to the underlying case and are not a progress percentage.", ""]
    evidence_html = []
    for g in d["groups"]:
        refs = g["refs"]
        md += [f'<a id="evidence-{g["id"]}"></a>',f"### {g['title']}", "", f"**Finding:** {g['finding']}", "", f"**Design decision:** {g['decision']}", "", f"**Boundary:** {g['boundary']}", ""]
        links=[]
        for r in refs:
            c=by_ref[r]
            md.append(f"- [{r}: {c['title']}](case-studies/{r}/index.md): {c['summary']} Boundary: {c['limitations']}")
            links.append(f'<li><a href="{esc(r)}.html">{esc(r)} · {esc(c["title"])}</a><p>{esc(c["summary"])}</p><p class="ar-boundary">Boundary: {esc(c["limitations"])}</p></li>')
        md.append("")
        evidence_html.append(f'<article class="ar-group" id="evidence-{esc(g["id"])}"><div class="ar-group-head"><h3>{esc(g["title"])}</h3><span class="ar-actor">{len(refs)} {"study" if len(refs)==1 else "studies"}</span></div><p>{esc(g["finding"])}</p><p class="ar-decision"><b>Design decision:</b> {esc(g["decision"])}</p><p class="ar-boundary"><b>Boundary:</b> {esc(g["boundary"])}</p><details><summary>Inspect {len(refs)} supporting {"study" if len(refs)==1 else "studies"}</summary><ul class="ar-case-list">{"".join(links)}</ul></details></article>')
    md += ["## Road to the mission", "", "No percentage is assigned. Gates close on evidence, not on study count.",""]
    gate_html=[]
    for i,g in enumerate(d["gates"],1):
        md += [f"### {g['title']} — {LABELS[g['status']]}", "", g["evidence"], "", f"**Done when:** {g['done_when']}", ""]
        gate_html.append(f'<li><span class="ar-num">{i:02}</span><div><span class="ar-tag {esc(g["status"])}">{esc(LABELS[g["status"]])}</span><h3>{esc(g["title"])}</h3><p>{esc(g["evidence"])}</p><p class="ar-boundary"><b>Done when:</b> {esc(g["done_when"])}</p></div></li>')
    md += ["## Existing technology we intend to reuse", "", "See [primary references and comparison](RESEARCH_DECISIONS.md).", ""]
    reuse_html=[]
    for r in d["reuse"]:
        md += [f"- **{r['area']}** ({r['standards']}): {r['treatment']}"]
        reuse_html.append(f'<div><h3>{esc(r["area"])}</h3><b>{esc(r["standards"])}</b><p>{esc(r["treatment"])}</p></div>')
    md += ["", "An internal check or a synthetic experiment is not peer review, deployment, adoption, or evidence of novelty. The evidence map is a reviewed synthesis, not a new experiment.", ""]
    (root/"ARCHITECTURE.md").write_text("\n".join(md))
    chain = "".join(f'<a href="#{esc(s["id"])}"><span>0{i} · {esc(LABELS[s["status"]])}</span><b>{esc(s["title"])}</b></a>' for i,s in enumerate(d["stages"],1))
    page = f"""<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="description" content="A living architecture and evidence map showing what Outcome Commons has established, what remains unproven, and the next acceptance tests."><title>Architecture &amp; progress — Outcome Commons</title><link rel="stylesheet" href="style.css"><link rel="stylesheet" href="landing.css"><link rel="stylesheet" href="architecture.css"></head><body class="oc-landing ar"><a class="oc-skip" href="#main">Skip to content</a><header class="oc-header"><nav aria-label="Main navigation"><a class="wordmark" href="index.html"><span class="oc-symbol" aria-hidden="true"><i></i><i></i><i></i><i></i></span> Outcome Commons<span aria-hidden="true">.</span></a><div class="navlinks"><a href="architecture.html" aria-current="page">Architecture</a><a href="knowledge.html">Sources</a><a href="index.html#experiments">Research archive</a><a href="lab.html">Interactive lab</a><a href="https://github.com/wizzacx/outcome-lab" class="oc-nav-source">GitHub ↗</a></div></nav></header>
<main id="main" class="wrap oc-wrap"><section class="ar-intro"><span class="oc-kicker"><span class="oc-dot"></span> LIVING RESEARCH MAP · {esc(d["as_of"])}</span><h1>From the button<br>to a verifiable outcome.</h1><div class="ar-intro-grid"><div><p class="oc-lead">{esc(d["summary"])}</p><a class="oc-primary" href="#lifecycle">Explore the architecture ↓</a></div><aside class="ar-status"><span class="oc-kicker">CURRENT STAGE</span><strong>{esc(d["maturity"])}</strong><p>Next: {esc(d["next"])}</p><span class="ar-actor">{len(expected)} published studies · evidence count, not completion</span></aside></div></section>
<section id="lifecycle" class="ar-section"><span class="oc-kicker">01 / SYSTEM DESIGN</span><h2>The intended architecture</h2><p class="ar-lead">A user gives permission to an AI agent or an ordinary program. The business retains control of its services. A distinct receiver performs the work and an observer supplies evidence; a verifier checks that evidence against the promise. No mandatory central AI service.</p>
<div class="ar-actors"><div><small>CLIENT SIDE</small><b>Person → compatible client</b><span>AI is optional</span></div><div><small>BUSINESS SIDE</small><b>Website → merchant → receiver</b><span>Owns service and execution</span></div><div><small>EVIDENCE SIDE</small><b>Observer → verifier → user</b><span>Trust boundaries must be tested</span></div></div><div class="ar-chain" aria-label="Lifecycle navigation">{chain}</div><p class="ar-boundary">Proposed component interfaces, not a deployed network. Select a step to examine its actual research evidence.</p><div class="ar-stages">{"".join(stage_html)}</div></section>
<section class="ar-section" id="gates"><span class="oc-kicker">02 / ACCEPTANCE GATES</span><h2>How far are we from the mission?</h2><p class="ar-lead">Progress is measured by demonstrated capabilities, not the number of experiments. No invented completion percentage.</p><ol class="ar-gates">{"".join(gate_html)}</ol></section>
<section class="ar-section" id="evidence"><span class="oc-kicker">03 / EVIDENCE MAP</span><h2>What each experiment changed</h2><p class="ar-lead">Every published case belongs to a research decision below. Expand its supporting studies to inspect the actual measurements and limitations.</p><div class="ar-groups">{"".join(evidence_html)}</div></section>
<section class="ar-section"><span class="oc-kicker">04 / REUSE BEFORE INVENTION</span><h2>We are not rebuilding the web.</h2><p class="ar-lead">The candidate gap is independently assessed fulfillment bound to exact commitments across services under failure. It may be a compatible profile rather than a new protocol. It is not yet established.</p><div class="ar-reuse">{"".join(reuse_html)}</div><p><a href="https://github.com/wizzacx/outcome-lab/blob/main/RESEARCH_DECISIONS.md">Inspect the primary references and comparison ↗</a></p></section>
<section class="ar-final"><h2>Read the evidence, not just the claim.</h2><p>This map synthesizes reviewed case studies. Internal checks do not establish peer review, safety, novelty, actual adoption or production readiness.</p><a class="oc-primary" href="index.html#experiments">Read the experiment archive ↗</a> <a class="oc-text-action" href="ARCHITECTURE.md">Technical architecture document ↗</a></section></main><footer>Outcome Commons · Open research, bounded evidence.</footer></body></html>"""
    (root/"site"/"architecture.html").write_text(page+"\n")
    # Homepage summary generated from the same reviewed map, not a manually growing statistic.
    p=root/"site"/"index.html"
    start="<!-- ARCHITECTURE:START -->"; end="<!-- ARCHITECTURE:END -->"
    text=p.read_text()
    assert text.count(start)==text.count(end)==1
    summary=f'<section class="oc-section oc-stack oc-map-preview" aria-labelledby="architecture-preview"><span class="oc-kicker">RESEARCH PROGRESS · {esc(d["as_of"])}</span><h2 id="architecture-preview">{esc(d["maturity"])}.</h2><p>{esc(d["summary"])}</p><div class="oc-map-chain">{chain}</div><p><strong>Next:</strong> {esc(d["next"])}</p><a class="oc-primary" href="architecture.html">See what the experiments established ↗</a></section>'
    # Use the architecture page links instead of unavailable homepage anchors.
    for s in d["stages"]: summary=summary.replace(f'href="#{s["id"]}"',f'href="architecture.html#{s["id"]}"')
    before,rest=text.split(start); _,after=rest.split(end)
    p.write_text(before+start+summary+end+after)
if __name__=="__main__":
    parser=argparse.ArgumentParser(); mode=parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--check",action="store_true");mode.add_argument("--publish",action="store_true")
    args=parser.parse_args()
    if args.check: print(f"Architecture map: {len(load_map(ROOT)[2])} studies mapped.")
    else: publish(ROOT); print("Architecture map generated.")
