"""Verify traceable research claims. This checks references and local numbers, not truth of external prose."""
import argparse
import hashlib
import html
import json
import re
from pathlib import Path
from urllib.parse import urlparse
ROOT=Path(__file__).resolve().parents[1]
def require(ok,msg):
    if not ok: raise ValueError(msg)
def read(root):
    d=json.loads((root/"knowledge/ledger.json").read_text())
    require(d["schema"]=="outcome-knowledge-v1","Unsupported ledger")
    ids=set()
    for s in d["sources"]:
        require(s["id"] not in ids,"Duplicate source")
        ids.add(s["id"])
        require(urlparse(s["url"]).scheme=="https" and urlparse(s["url"]).netloc,"Source URL must be HTTPS")
        for k in ["title","revision","reviewed","depth","locator","claim","impact","boundary"]:
            require(isinstance(s[k],str) and len(s[k].strip())>0,f"Missing {k} on {s['id']}")
        if s["sha256"] is not None:
            require(bool(re.fullmatch("[0-9a-f]{64}",s["sha256"])),"Malformed source digest")
            require(bool(re.fullmatch("[0-9a-f]{40}",s["revision"])) and s["revision"] in s["url"],"Digest requires pinned repository reference")
    for h in d["hypotheses"]:
        require(h["status"]=="unproved" and h["sources"] and set(h["sources"]) <= ids and h["test"],"Hypotheses require existing source links and a test")
    expected={p.name for p in (root/"experiments").iterdir() if p.is_dir() and (p/"record.json").is_file()}
    mapped=[m["study"] for m in d["measurements"]]
    require(len(set(mapped))==len(mapped) and set(mapped)==expected, "Each immutable versioned experiment must have one numerical claim entry")
    for m in d["measurements"]:
        p=root/"experiments"/m["study"]/"metrics.json"
        metrics=json.loads(p.read_text())
        require(m["claim"] and m["boundary"] and m["checks"],"Measurement requires a numeric check and boundary")
        for c in m["checks"]:
            rows=metrics
            for k in c["path"]: rows=rows[k]
            require(type(rows)==list and c["where"] and c["equals"] and c["count"]>0,"Malformed metric check")
            selected=[r for r in rows if all(r.get(k)==v for k,v in c["where"].items())]
            require(len(selected)==c["count"] and all(all(r.get(k)==v for k,v in c["equals"].items()) for r in selected),f"Measured claim does not match metrics: {m['study']}")
    return d
def render(root):
    d=read(root);e=lambda x:html.escape(str(x),quote=True)
    md=["# Source and claim ledger","","Updated "+d["as_of"]+". This is not independent peer review. It identifies exactly what was read or inspected and what it changes. A pinned file digest verifies bytes, not truth; the release workflow checks local numerical assertions, not the correctness of natural-language inference.","","## External evidence",""]
    cards=[]
    for s in d["sources"]:
        md += [f"### {s['id']} · {s['title']}","",f"[Primary source]({s['url']}) · {s['revision']} · {s['depth']} · reviewed {s['reviewed']}","","**Location:** "+s["locator"],"","**Source claim (paraphrased):** "+s["claim"],"","**Research impact:** "+s["impact"],"","**Limit:** "+s["boundary"],""]
        if s["sha256"]:md += [f"SHA-256 of inspected file: `{s['sha256']}`",""]
        cards.append(f'<article class="entry" id="{e(s["id"])}"><div class="meta">{e(s["id"])} · {e(s["depth"])}</div><h3><a href="{e(s["url"])}">{e(s["title"])} ↗</a></h3><p>{e(s["claim"])}</p><p><b>Changes our research:</b> {e(s["impact"])}</p><details><summary>Source location, version and evidence boundary</summary><p>{e(s["locator"])} · {e(s["revision"])} · reviewed {e(s["reviewed"])}</p><p>{e(s["boundary"])}</p><p class="limit">File SHA-256: {e(s["sha256"] or "not captured; published document locator")}</p></details></article>')
    md += ["## Local measured claims","","Values checked by code against versioned metrics; the artifact publisher separately recomputes metrics from raw rows and verifies manifest hashes. Older EXP-001–030 are retrospective partial-evidence records, not part of this stronger gate.",""]
    measurements=[]
    for m in d["measurements"]:
        study=m["study"];p=root/"experiments"/study/"metrics.json";digest=hashlib.sha256(p.read_bytes()).hexdigest()
        md += [f"### {study}","","**Claim:** "+m["claim"],"","**Limit:** "+m["boundary"],"",f"[Metrics](../experiments/{study}/metrics.json) · [Manifest](../experiments/{study}/manifest.json) · [Case study](../case-studies/{study}/index.md)","",f"Metrics SHA-256: `{digest}`","", "Structured checks are in [ledger.json](ledger.json).",""]
        measurements.append(f'<article class="entry"><div class="meta">MEASURED LOCALLY · {e(study)}</div><h3>{e(m["claim"])}</h3><p>{e(m["boundary"])}</p><p><a href="{e(study)}.html">Case study ↗</a> · <a href="experiments/{e(study)}/metrics.json">Metrics</a> · <a href="experiments/{e(study)}/manifest.json">Manifest</a></p><details><summary>Metrics digest</summary><code>{e(digest)}</code></details></article>')
    md += ["## Open hypotheses",""]
    hs=[]
    for h in d["hypotheses"]:
        md += [f"### {h['id']} — Unproved","",h["statement"],"","**Test:** "+h["test"],"","Source IDs: "+", ".join(h["sources"]),""]
        links=" · ".join(f'<a href="#{e(s)}">{e(s)}</a>' for s in h["sources"])
        hs.append(f'<article class="entry"><div class="meta">HYPOTHESIS · UNPROVED</div><h3>{e(h["statement"])}</h3><p>{e(h["test"])}</p><p>{links}</p></article>')
    md += ["## How to verify","", "From the repository root: `python3 tools/knowledge.py --check`, `python3 tools/author.py --check`, `python3 tools/architecture.py --check`. For pinned GitHub files use the linked commit's raw file and compare SHA-256. A reviewed or exercised subset of upstream code is not a full conformance test; inspect the individual source review depths. Report incorrect interpretations or missing citations through GitHub Issues. No claim receives independent credibility simply because CI passes.",""]
    (root/"knowledge/README.md").write_text("\n".join(md))
    (root/"site/knowledge.html").write_text(f'<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Source and claim ledger — Outcome Commons</title><link rel="stylesheet" href="style.css"><link rel="stylesheet" href="landing.css"></head><body class="oc-landing"><header class="oc-header"><nav><a class="wordmark" href="index.html">Outcome Commons.</a><div class="navlinks"><a href="architecture.html">Architecture</a><a href="knowledge.html" aria-current="page">Sources</a><a href="index.html#experiments">Research</a><a href="https://github.com/wizzacx/outcome-lab">GitHub ↗</a></div></nav></header><main class="wrap oc-wrap"><section class="hero"><span class="oc-kicker">TRANSPARENCY · {e(d["as_of"])}</span><h1>Where does our knowledge come from?</h1><p>Trace external research to its original source, see exactly what was inspected, and examine how it changes our next experiment. Our own measured results and unproved hypotheses are separate.</p><div class="callout"><b>What this cannot prove:</b> a citation or a valid hash cannot guarantee a conclusion is true. An exercised subset does not establish upstream conformance or independent replication. Inspect the review depth of each record.</div><a class="btn" href="#external">Inspect sources ↓</a> <a href="knowledge/ledger.json">Machine-readable ledger ↗</a></section><section id="external"><h2>External research and implementations</h2><div class="grid">{"".join(cards)}</div></section><section><h2>Our measured results</h2><p>Recorded numbers checked against released experiment metrics; historical records have partial evidence.</p><div class="grid">{"".join(measurements)}</div></section><section><h2>What remains a hypothesis</h2><div class="grid">{"".join(hs)}</div></section><section><h2>Verify it yourself</h2><p><a href="knowledge/README.md">Read the technical source ledger</a> or run the documented repository checks. A passing validation gate is not peer review.</p><a class="btn" href="architecture.html">Architecture and progress ↗</a></section></main><footer>Outcome Commons · Open research, bounded evidence.</footer></body></html>\n')
if __name__=="__main__":
    p=argparse.ArgumentParser();g=p.add_mutually_exclusive_group(required=True);g.add_argument("--check",action="store_true");g.add_argument("--publish",action="store_true")
    a=p.parse_args()
    if a.check:
        d=read(ROOT);print(f"Claim ledger: {len(d['sources'])} reviewed sources, {len(d['measurements'])} checked local claims.")
    else:render(ROOT);print("Published knowledge ledger.")
