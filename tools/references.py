#!/usr/bin/env python3
"""Deterministic bibliography inventory; no network checks or source claims during generation."""
import argparse
from collections import defaultdict
import hashlib
import html
import json
from pathlib import Path
import re
from urllib.parse import urlsplit, urlunsplit, quote

ROOT=Path(__file__).resolve().parents[1]
SCHEMA="outcome-reference-index-v1"
URL=re.compile(r"""https?://[^\s)\]<>"""+'"'+r"""'`|{}\\]+""",re.I)
LINK=re.compile(r"\[([^\[\]]+)\]\((https?://[^\s)]+)\)")
STUDY=re.compile(r"EXP-\d{3}(?:-v\d+(?:\.\d+)*)?")
OUTPUTS=("knowledge/references.json","knowledge/REFERENCES.md","site/references.html")
SKIP_ROOT={"ARCHITECTURE.md","RESEARCH_INDEX.md"}
DATA_FILENAMES={"manifest.json","metrics.json","fixtures.json","hardware.json","package-lock.json","catalog.json","legacy-archive.json","config.json","recovery-plan.json"}
EXCLUDED_SUFFIXES={"trace.json","results.json","timings.json","audit.json","cases.json"}

def read_json(p):
    return json.loads(p.read_text(encoding="utf-8"))

def canonical(url):
    s=urlsplit(url)
    if s.scheme not in ("https","http") or not s.hostname or s.username or s.password:
        raise ValueError("Nonpublic or malformed URL: "+url)
    # Exact path, revision, query and fragment are significant. Only normalize host
    # casing and redundant trailing slash at the end of a non-root path.
    return urlunsplit((s.scheme.lower(),s.netloc.lower(),s.path.rstrip("/") or "/",s.query,s.fragment))

def excluded(url):
    s=urlsplit(url); host=(s.hostname or "").lower()
    return (host=="localhost" or host.startswith("127.") or host in {"0.0.0.0","::1"} or
        host.endswith((".invalid",".example",".local",".internal")) or host in {"example.com","example.org","example.net"} or
        host=="wizzacx.github.io" or (host=="github.com" and s.path.lower().startswith("/wizzacx/outcome-lab")) or
        host in {"img.shields.io","shields.io","badgen.net","raw.githubusercontent.com"} and "wizzacx/outcome-lab" in s.path)

def scope_paths(root):
    """Canonical authored inputs; generated derivatives and result telemetry excluded."""
    docs=[p for p in root.glob("*.md") if p.name not in SKIP_ROOT]
    dirs=("docs","protocol","infrastructure","research-design","historical-artifacts","experiments","knowledge","security")
    for directory in dirs:
        d=root/directory
        if not d.exists(): continue
        docs += [p for p in d.rglob("*") if p.is_file() and p.suffix in {".md",".py",".js",".mjs",".cjs",".ts",".txt"} and
                 not any(x in p.parts for x in ("node_modules","__pycache__",".venv")) and p.relative_to(root).as_posix() not in {"knowledge/README.md","knowledge/REFERENCES.md"}]
    # Reviewed source records and all study record JSON are handled structurally below.
    return sorted(set(docs),key=lambda p:p.relative_to(root).as_posix())

def study_for(path):
    for part in Path(path).parts:
        if STUDY.fullmatch(part): return part
    return None

def type_guess(url):
    s=urlsplit(url); host=s.hostname or ""; path=s.path
    if host in {"arxiv.org","doi.org"} or path.endswith(".pdf") and ("papers/" in path or "rifl.pdf" in path):return "research paper / publication"
    if host=="datatracker.ietf.org" and "draft-" in path:return "Internet-Draft"
    if host in {"www.rfc-editor.org","rfc-editor.org","www.w3.org","w3.org"}:return "standard / recommendation"
    if host in {"github.com","raw.githubusercontent.com"}:return "repository / source"
    if host=="in-toto.io" and path.startswith("/Statement/"):return "protocol identifier (not bibliography landing page)"
    return "documentation / guidance"

def collect(root):
    root=Path(root);entries={};legacy=[];study_sources={};skipped=set();published=set()
    def add(url,title,path,location,role,experiment=None,extra=None):
        url=url.rstrip(".,;")
        if excluded(url):skipped.add(url);return
        key=canonical(url)
        d=entries.setdefault(key,{"key":key,"urls":[],"labels":[],"occurrences":[],"ledger_records":[],"metadata":None})
        if url not in d["urls"]:d["urls"].append(url)
        if title and title not in d["labels"]:d["labels"].append(title)
        rec={"path":path,"location":location,"role":role,"experiment":experiment,"cited_url":url}
        if title:rec["label"]=title
        if extra:rec.update(extra)
        if rec not in d["occurrences"]:d["occurrences"].append(rec)
        if experiment:study_sources.setdefault(experiment,set()).add(key)
        return d

    # Historical citations (unchanged archive; only references section). Be explicit
    # about the provenance gap instead of claiming the bibliography drove original runs.
    for p in sorted((root/"case-studies").glob("EXP-*/index.md")):
        study=p.parent.name
        if not re.fullmatch(r"EXP-\d{3}",study):continue
        path=p.relative_to(root).as_posix();inside=False;artifact=False;refs=[];gaps=[];artifacts=[]
        for n,line in enumerate(p.read_text(encoding="utf-8").splitlines(),1):
            if re.match(r"^##\s+\d+\.\s+References\b",line):inside=True;artifact=False;continue
            if line.startswith("## "):
                inside=False;artifact="Reproducibility and artifact inventory" in line
            if artifact and line.startswith("- `"):
                artifacts.append({"line":n,"availability":"unreleased artifact detail omitted from public index"})
            if not inside:continue
            m=re.match(r"^(\d+)\.\s+(.*)$",line)
            if not m:continue
            item={"number":int(m[1]),"line":n,"recorded":m[2]}
            links=LINK.findall(line)
            if not links:
                # A public reference index discloses the existence and location of an
                # archival gap, not names, digests or text of unreleased source records.
                item["recorded"]="Historical source detail omitted from public index."
                if re.search(r"\]\([^)]*\)",line):item["availability"]="internal repository reference"
                else:item["availability"]="no public URL recorded; original artifact not fully released";gaps.append(item)
            else:
                item["availability"]="external citation (retrospective; original use unestablished)"
                for title,url in links:add(url,title,path,f"line {n}, reference {m[1]}","retrospective citation",study)
            refs.append(item)
        if not refs:raise ValueError(f"{path}: no numbered historical reference list found")
        legacy.append({"experiment":study,"report":path,"references":refs,"missing_public_url":gaps,"artifact_inventory":artifacts})
        study_sources.setdefault(study,set())

    # Versioned record fields are authoritative; don't re-scan generated reports.
    for p in sorted((root/"experiments").glob("EXP-*/record.json")):
        obj=read_json(p);path=p.relative_to(root).as_posix();study=p.parent.name
        study_sources.setdefault(study,set());published.add(study)
        refs=obj.get("references")
        if not isinstance(refs,list) or not refs:raise ValueError(f"{path}: explicit nonempty references array required")
        for i,ref in enumerate(refs):
            if not isinstance(ref,dict) or not ref.get("title") or not ref.get("url"):raise ValueError(f"{path}: incomplete reference {i}")
            add(ref["url"],ref["title"],path,f"/references/{i}","versioned experiment citation",study,{"generated_report":f"case-studies/{study}/index.md"})

    # Primary source/claim ledger retains exact version and review boundaries.
    ledger_path=root/"knowledge/ledger.json"; ledger=read_json(ledger_path)
    for i,s in enumerate(ledger["sources"]):
        if not s.get("url") or not s.get("id") or not s.get("title"):raise ValueError("Ledger source lacks ID, title or URL")
        d=add(s["url"],s["title"],"knowledge/ledger.json",f"/sources/{i}","reviewed ledger source",None)
        if d is None:raise ValueError("Reviewed ledger source points to excluded URL")
        d["ledger_records"].append({k:s.get(k) for k in ("id","title","revision","reviewed","depth","locator","sha256","bytes","claim","impact","boundary")})
    # Architecture JSON may acquire sources later. Do not silently miss a link.
    a=root/"architecture.json"
    if a.exists():
        for n,line in enumerate(a.read_text(encoding="utf-8").splitlines(),1):
            for u in URL.findall(line):add(u,None,"architecture.json",f"line {n}","architecture reference")

    for p in scope_paths(root):
        path=p.relative_to(root).as_posix()
        role=("technical writing guidance" if p.name in {"PAPER_SPEC.md","TECHNICAL_AUTHOR.md"} else
              "candidate / design reference" if path.startswith("research-design/") or p.name in {"PROTOCOL_RESEARCH.md","RESEARCH_DECISIONS.md"} else
              "implementation attribution" if p.name=="THIRD_PARTY.md" else
              "implementation source mention" if p.suffix in {".py",".js",".mjs",".cjs",".ts"} else "documentation reference")
        if "LICENSE" in p.name:role="license reference"
        for n,line in enumerate(p.read_text(encoding="utf-8",errors="strict").splitlines(),1):
            labels={url:title for title,url in LINK.findall(line)}
            for raw in URL.findall(line):
                url=raw.rstrip(".,;")
                tag="protocol identifier in implementation" if url.rstrip("/")=="https://in-toto.io/Statement/v1" else role
                add(url,labels.get(url),path,f"line {n}",tag,study_for(path))

    # Optional reviewed bibliographic metadata: records actual source checks, not new sources.
    metadata=read_json(root/"knowledge/reference-metadata.json")
    if metadata["schema"]!="outcome-reference-metadata-v1":raise ValueError("Unknown reference metadata schema")
    for m in metadata["verified"]:
        key=canonical(m["url"])
        if key not in entries or entries[key]["metadata"] is not None:raise ValueError("Missing or duplicate metadata source "+m["url"])
        entries[key]["metadata"]=m
    result=[]
    for d in entries.values():
        d["urls"].sort(); d["labels"].sort()
        d["occurrences"].sort(key=lambda o:(o["path"],o["location"],o["role"],o["cited_url"]))
        d["ledger_records"].sort(key=lambda o:o["id"])
        d["roles"]=sorted({o["role"] for o in d["occurrences"]})
        d["experiments"]=sorted({o["experiment"] for o in d["occurrences"] if o["experiment"]})
        m=d["metadata"]; lr=d["ledger_records"]
        cited=[o["label"] for o in d["occurrences"] if o["role"]=="versioned experiment citation" and "label" in o]
        d["title"]=(m["title"] if m else lr[0]["title"] if lr else cited[0] if cited else d["labels"][0] if d["labels"] else d["urls"][0])
        d["kind"]=m["kind"] if m else type_guess(d["key"])
        d["id"]="REF-"+hashlib.sha256(d["key"].encode()).hexdigest()[:12]
        d["review_status"]="ledger-reviewed (see depth and boundary)" if lr else "bibliographic metadata checked" if m else "indexed citation only; not independently checked in this index"
        result.append(d)
    result.sort(key=lambda e:(e["kind"],e["title"].casefold(),e["key"]))
    ids={d["key"]:d["id"] for d in result}
    studies=[{"experiment":e,"references":sorted(ids[k] for k in keys),"status":"retrospective citation only; original derivation not established" if re.fullmatch(r"EXP-\d{3}",e) else "recorded versioned study sources; check per-source review depth" if e in published else "research design / implementation mention only; no published experiment reference record"} for e,keys in sorted(study_sources.items())]
    legacy_gap=sum(len(e["missing_public_url"]) for e in legacy)
    return {"schema":SCHEMA,"scope":"All recorded external URLs in canonical authored repository documents/source and experiment reference lists plus reviewed ledger. Historical references are retrospective; not a claim to recover original unseen research. Generated duplicates, local project navigation, fixture endpoints, dependency tarballs, raw telemetry and internal nonpublic artifact names, hashes and source text excluded from the public index. Historical gap counts and reference locations retained.","counts":{"unique_references":len(result),"exact_url_spellings":sum(len(x["urls"]) for x in result),"reviewed_ledger_entries":len(ledger["sources"]),"additional_bibliographic_checks":len(metadata["verified"]),"studies":len(studies),"versioned_experiment_records":len(published),"planned_or_supplement_only":sum(s["experiment"] not in published and not re.fullmatch(r"EXP-\d{3}",s["experiment"]) for s in studies),"historical_reports":len(legacy),"historical_unlinked_reference_occurrences":legacy_gap},"references":result,"studies":studies,"historical_source_records":legacy}

def markdown(d):
    c=d["counts"];by_id={r["id"]:r for r in d["references"]}
    out=["# Research reference index","",f"**{c['unique_references']} distinct external references** ({c['exact_url_spellings']} URL spellings), {c['reviewed_ledger_entries']} reviewed ledger entries, {c['additional_bibliographic_checks']} additional bibliographic checks, {c['studies']} study records.","",d["scope"],"","The [source and claim ledger](README.md) records what was actually reviewed, what code was exercised, and the limits of each claim. This index records all citations and reference links in the defined public corpus; **a citation is not proof it was read, implemented, tested, or used to derive a historical experiment**. No paywalled works have been copied. A current URL may change or be unavailable; only entries with recorded review metadata have an indicated level of checked evidence.","","[Machine-readable index](references.json) · [Public interactive index](https://wizzacx.github.io/outcome-lab/references.html)","","## Bibliography"]
    for x in d["references"]:
        out+=["",f"### {x['id']} — {x['title']}","",f"**Type:** {x['kind']} · **Review:** {x['review_status']}","",f"**URL:** [{x['urls'][0]}]({x['urls'][0]})"]
        for u in x["urls"][1:]:out.append(f"- Alternate recorded spelling: [{u}]({u})")
        if x["metadata"]:
            m=x["metadata"];out += ["",f"**Correct attribution:** {', '.join(m['authors'])}; {m['identifier']}. Checked {m['checked_on']}. {m['depth']}. {m['note']}"]
        for r in x["ledger_records"]:out += ["",f"**Ledger [{r['id']}](README.md#{r['id']}):** {r['depth']} · {r['revision']}. {r['boundary']}"]
        out+=["","**Role(s):** "+", ".join(x["roles"])]
        if x["experiments"]:out.append("**Study references:** "+", ".join(x["experiments"]))
        # All occurrence locations in JSON; Markdown retains full source paths/locations.
        grouped=defaultdict(list)
        for o in x["occurrences"]:grouped[(o["path"],o["role"])].append(o["location"])
        out += ["", "**Recorded at:**"]
        for (path,role),locs in sorted(grouped.items()):out.append(f"- [{path}](../{path}) ({role}; {', '.join(locs)})")
    out+=["","## References by experiment","","Versioned studies point to their structured record citations plus other authored source mentions. Legacy references were assembled retrospectively; the original study's contemporaneous literature is not established."]
    for s in d["studies"]:
        out += ["",f"### {s['experiment']}",""]+[f"- [{by_id[i]['title']}]({by_id[i]['urls'][0]}) · {i}" for i in s["references"]]
    out+=["","## Historical citations without public URLs",f"{c['historical_unlinked_reference_occurrences']} unlinked citation occurrences are indexed across {c['historical_reports']} historical reports. These are repeated internal citations, not necessarily distinct works. Historical artifact releases may be partial; an archive hash is not a public download link."]
    for s in d["historical_source_records"]:
        out += ["",f"### [{s['experiment']}](../{s['report']})"]
        for g in s["missing_public_url"]:out.append(f"- Ref {g['number']} (line {g['line']}): {g['recorded']} **No public URL recorded.**")
    return "\n".join(out)+"\n"

def webpage(d):
    e=html.escape;c=d["counts"];by_id={r["id"]:r for r in d["references"]}
    def link(path,location):
        target="https://github.com/wizzacx/outcome-lab/blob/main/"+quote(path,safe="/")
        m=re.search(r"line (\d+)",location)
        if m:target+="#L"+m[1]
        return f'<a href="{e(target,quote=True)}">{e(path)}</a> <span class="loc">{e(location)}</span>'
    cards=[]
    for x in d["references"]:
        labels=" · ".join(x["roles"])
        meta=""
        if x["metadata"]:
            m=x["metadata"];meta=f'<p><b>Bibliographic check:</b> {e(", ".join(m["authors"]))}; {e(m["identifier"])}. {e(m["depth"])}. {e(m["note"])}</p>'
        led="".join(f'<p><b>Ledger {e(r["id"])}:</b> {e(r["depth"])} · {e(str(r["revision"]))}<br>{e(r["boundary"])}</p>' for r in x["ledger_records"])
        occ="".join(f'<li>{link(o["path"],o["location"])} · {e(o["role"])}</li>' for o in x["occurrences"])
        urls="".join(f'<li><a href="{e(u,quote=True)}">{e(u)}</a></li>' for u in x["urls"])
        cards.append(f'<article class="reference" id="{x["id"]}"><div class="eyebrow">{x["id"]} · {e(x["kind"])}</div><h2><a href="{e(x["urls"][0],quote=True)}">{e(x["title"])} ↗</a></h2><p class="review">{e(x["review_status"])}</p><p>{e(labels)}</p>{meta}{led}<details><summary>{len(x["occurrences"])} recorded citation locations · {len(x["experiments"])} study IDs</summary><p>{e(", ".join(x["experiments"]))}</p><ul>{urls}</ul><ul>{occ}</ul></details></article>')
    studies=[]
    for s in d["studies"]:
        refs="".join(f'<li><a href="#{i}">{e(by_id[i]["title"])}</a></li>' for i in s["references"])
        studies.append(f'<details class="study"><summary>{s["experiment"]} — {len(s["references"])} indexed references</summary><p>{e(s["status"])}</p><ul>{refs}</ul></details>')
    gaps=[]
    for s in d["historical_source_records"]:
        rows="".join(f'<li>{e(g["recorded"])} (reference {g["number"]}, line {g["line"]})</li>' for g in s["missing_public_url"])
        gaps.append(f'<details class="study"><summary>{s["experiment"]} — {len(s["missing_public_url"])} unlinked citations</summary><ul>{rows}</ul></details>')
    return f'''<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Research reference index · Outcome Commons</title><link rel="stylesheet" href="style.css">
<style>
.ref-shell{{max-width:1120px;margin:0 auto;padding:28px 18px 64px;overflow-wrap:anywhere}}.ref-nav{{display:flex;gap:16px;flex-wrap:wrap;margin:0 0 24px}}.ref-summary{{display:grid;grid-template-columns:repeat(auto-fit,minmax(150px,1fr));gap:12px;margin:24px 0}}.ref-stat,.reference,.study{{border:1px solid #bbb;padding:16px;border-radius:7px;margin:0 0 12px;background:var(--paper,#fff);color:var(--ink,#202020)}}.ref-stat b{{display:block;font-size:1.5rem}}.reference h2{{font-size:1.2rem;margin:8px 0}}.review{{font-weight:600}}.eyebrow,.loc{{font-size:.85rem}}.ref-search{{width:100%;box-sizing:border-box;padding:12px;font:inherit;border:1px solid #888;border-radius:6px}}.ref-shell summary{{cursor:pointer;font-weight:600}}.ref-shell a:focus-visible,.ref-shell input:focus-visible,.ref-shell summary:focus-visible{{outline:3px solid #1269bf;outline-offset:3px}}.ref-shell [hidden]{{display:none!important}}.ref-notice{{border-left:4px solid #a66a00;padding:12px 16px;background:#fff5db;color:#262626}}@media(max-width:500px){{.ref-shell{{padding:20px 12px 40px}}.ref-summary{{grid-template-columns:1fr 1fr}}}}
</style></head><body><main class="ref-shell"><nav class="ref-nav" aria-label="Research navigation"><a href="index.html">Outcome Commons</a><a href="architecture.html">Architecture</a><a href="knowledge.html">Source and claim ledger</a><a href="knowledge/references.json">Download JSON</a><a href="knowledge/REFERENCES.md">Markdown</a></nav>
<h1>Research reference index</h1><p>Follow every recorded citation back to its source and the experiment or design document that cites it.</p>
<div class="ref-summary"><div class="ref-stat"><b>{c["unique_references"]}</b>unique reference URLs</div><div class="ref-stat"><b>{c["reviewed_ledger_entries"]}</b>reviewed ledger records</div><div class="ref-stat"><b>{c["studies"]}</b>study records</div><div class="ref-stat"><b>{c["historical_unlinked_reference_occurrences"]}</b>unlinked historical citation occurrences</div></div>
<p class="ref-notice"><strong>Evidence boundary.</strong> {e(d["scope"])} A link or citation does not prove its contents were read, implemented or applied. Only entries with explicit review metadata have a recorded level of checking.</p>
<label for="ref-search">Find a paper, standard, source ID or experiment</label><input class="ref-search" id="ref-search" type="search" placeholder="Try EXP-033, RIFL, UCP, or provenance"><p id="ref-count" role="status" aria-live="polite">{c["unique_references"]} references shown</p>
<section id="bibliography" aria-label="Bibliography">{"".join(cards)}</section>
<section><h2>References by experiment</h2>{"".join(studies)}</section>
<section><h2>Historical citations without recorded public URLs</h2><p>These internal source citations repeat across historical reports and do not establish public access or original derivation. Full original research records may remain unavailable.</p>{"".join(gaps)}</section>
</main><script>
const q=document.getElementById('ref-search'),cards=[...document.querySelectorAll('.reference')],count=document.getElementById('ref-count');
q.addEventListener('input',()=>{{const s=q.value.toLowerCase().trim();let n=0;for(const card of cards){{card.hidden=!!s&&!card.textContent.toLowerCase().includes(s);if(!card.hidden)n++;}}count.textContent=n+' references shown';}});
</script></body></html>\n'''

def render(root):
    d=collect(root)
    return {OUTPUTS[0]:json.dumps(d,indent=2,ensure_ascii=False,sort_keys=True)+"\n",OUTPUTS[1]:markdown(d),OUTPUTS[2]:webpage(d)},d["counts"]

def main():
    p=argparse.ArgumentParser(description=__doc__);g=p.add_mutually_exclusive_group(required=True)
    g.add_argument("--check",action="store_true",help="Recompute and validate canonical source metadata, no writes")
    g.add_argument("--publish",action="store_true",help="Recompute and write all generated outputs")
    g.add_argument("--check-generated",action="store_true",help="Ensure all generated outputs exactly match source corpus")
    args=p.parse_args();outputs,counts=render(ROOT)
    if args.publish:
        for name,content in outputs.items():(ROOT/name).write_text(content,encoding="utf-8")
    if args.check_generated:
        for name,content in outputs.items():
            if not (ROOT/name).is_file() or (ROOT/name).read_text(encoding="utf-8")!=content:
                raise SystemExit(f"Reference index stale or missing: {name}; run --publish")
    print(json.dumps(counts,sort_keys=True))
if __name__=="__main__":main()
