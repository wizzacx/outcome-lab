#!/usr/bin/env python3
"""Read-only research design snapshot and release diagnostics (stdlib only)."""
from argparse import ArgumentParser
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlsplit, unquote
import json
import re
import subprocess
import sys
import urllib.request

ROOT = Path(__file__).resolve().parents[1]
GATES = ("research_portal", "author", "knowledge", "architecture", "references", "study_scope")

class Page(HTMLParser):
    def __init__(self, source):
        super().__init__(convert_charrefs=True)
        self.links, self.ids, self.images, self.headings, self.assets = [], set(), [], [], []
        self.module = False
        self.has_main = self.has_lang = self.has_viewport = False
        self.feed(source)
    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if "id" in a:
            self.ids.add(a["id"])
        if tag == "html":
            self.has_lang = bool(a.get("lang"))
        if tag == "main":
            self.has_main = True
        if tag == "meta" and a.get("name") == "viewport":
            self.has_viewport = True
        if re.fullmatch(r"h[1-6]", tag):
            self.headings.append(tag)
        if tag == "a" and "href" in a:
            self.links.append((self.getpos()[0], a["href"]))
        if tag == "script" and a.get("src"):
            self.assets.append((self.getpos()[0], a["src"]))
            self.module |= a.get("type") == "module"
        if tag == "link" and a.get("href") and a.get("rel") in {"stylesheet", "modulepreload"}:
            self.assets.append((self.getpos()[0], a["href"]))
        if tag == "img" and "alt" not in a:
            self.images.append(self.getpos()[0])

def read_json(root, relative):
    return json.loads((root / relative).read_text(encoding="utf-8"))

def closure_gate(public, scope):
    """Fail closed: bounded-local tests cannot establish the research mission."""
    claims = public["claims"]
    by_id = {c["id"]: c for c in claims}
    dimensions = {d["id"]: d for d in scope["dimensions"]}
    coverage = set(by_id) == set(dimensions) | {"novelty"} and len(by_id) == len(claims)
    evidence = all(c.get("evidence") for c in claims) and bool(claims)
    open_claims = [c["id"] for c in claims if c["status"] in {"open", "not-demonstrated"}]
    bounded = [c["id"] for c in claims if c["status"] == "bounded-local"]
    consistent = coverage and all(by_id[k]["status"] == d["status"] for k, d in dimensions.items())
    # The current evidence schema deliberately has no independently verified
    # status. A future closure decision needs a reviewed schema/gate extension,
    # independent acceptance evidence and explicit assessment, not just counts.
    return {"eligible": False, "open_or_not_demonstrated": open_claims,
            "bounded_local": bounded, "scope_matches_claims": consistent,
            "all_claims_have_evidence_links": evidence,
            "reason": "Current evidence schema establishes bounded local results only; independent scope acceptance and an explicit verified closure schema are required."}

def snapshot(root):
    public = read_json(root, "site/research-snapshot.json")
    scope = read_json(root, "study-scope.json")
    return {"as_of": public["updated"], "verdict": public["verdict"],
            "counts": public["counts"], "latest_case": public["latest"],
            "claims": public["claims"], "priorities": public["priorities"],
            "closure_gate": closure_gate(public, scope),
            "scope": "Inventory is not mission completion; use research_portal --check and the evidence gates."}

def check_static(root):
    site = root / "site"
    catalog = read_json(root, "catalog.json")
    public = read_json(root, "site/research-snapshot.json")
    scope = read_json(root, "study-scope.json")
    findings = []
    def flag(code, detail):
        findings.append({"code": code, "detail": detail})

    def check_url(href, source, require_local=False):
        url = urlsplit(href)
        if url.scheme or url.netloc:
            if require_local:
                flag("snapshot-nonlocal-link", f"{source} {href}")
            return
        name = unquote(url.path) or source.split(":")[0]
        target = (site / name).resolve()
        if not target.is_relative_to(site.resolve()):
            flag("local-link-outside-site", href)
        elif not target.is_file():
            if name in {"LICENSE", "COPYRIGHT.md", "research-archive.zip"} and (root / name).is_file():
                return
            flag("broken-local-link", f"{source} {href}")
        elif url.fragment and target.suffix == ".html":
            parsed = Page(target.read_text())
            if not parsed.module and unquote(url.fragment) not in parsed.ids:
                flag("fragment-missing", href)

    active, archive = public["active"], public["archive"]
    rows = active + archive
    ids = [row["id"] for row in rows]
    expected = {row["id"] for row in catalog}
    if len(ids) != len(set(ids)) or set(ids) != expected:
        flag("snapshot-inventory", "active/archive must uniquely cover the catalog")
    counts = public["counts"]
    actual_open = sum(c["status"] in {"open", "not-demonstrated"} for c in public["claims"])
    if counts != {"active":len(active), "archived":len(archive), "total":len(rows), "open":actual_open}:
        flag("snapshot-counts", "public counts diverge from classified evidence")
    gate = closure_gate(public, scope)
    if not gate["scope_matches_claims"] or not gate["all_claims_have_evidence_links"]:
        flag("snapshot-claim-coverage", "status/evidence mismatch with study scope")
    canonical = {row["id"]: row["href"] for row in rows}
    for row in catalog:
        case = row.get("html", row["id"] + ".html")
        if canonical.get(row["id"]) != case:
            flag("snapshot-case-href", row["id"])
        for name in {case, row["id"] + ".html"}:
            if not (site / name).is_file():
                flag("archive-route-missing", name)
        if not (root / row["path"] / "index.md").is_file():
            flag("case-source-missing", row["path"])
    for row in rows:
        check_url(row["href"], "snapshot", True)
        if row in archive:
            if row.get("successorHref") != canonical.get(row.get("successor")):
                flag("snapshot-successor", row["id"])
            check_url(row["successorHref"], "snapshot", True)
    for claim in public["claims"]:
        for item in claim["evidence"]:
            if item["href"] != canonical.get(item["id"]):
                flag("snapshot-claim-href", claim["id"])
            check_url(item["href"], "snapshot", True)
    check_url(public["latest"]["href"], "snapshot", True)
    check_url(public["update"], "snapshot", True)

    # Rendered HTML may be a module shell, so semantics of hydrated content
    # belong to the browser pass rather than a static source check.
    for name in ("index.html", "archive.html"):
        path = site / name
        if not path.is_file():
            flag("portal-route-missing", name)
            continue
        p = Page(path.read_text())
        for test, label in ((p.has_lang,"lang"), (p.has_viewport,"viewport"),
                            (p.module or p.has_main,"main"),
                            (p.module or p.headings.count("h1")==1,"single h1")):
            if not test:
                flag("landing-structure", f"{name}: {label}")
        for line in p.images:
            flag("missing-img-alt", f"{name}:{line}")
        for line, href in p.links + p.assets:
            check_url(href, f"{name}:{line}")
    return findings

def run_gates(root):
    results = []
    for name in GATES:
        args = [sys.executable, str(root / "tools" / (name + ".py")), "--check"]
        try:
            run = subprocess.run(args, cwd=root, capture_output=True, text=True, timeout=180)
            results.append({"gate": name, "passed": run.returncode == 0,
                            "output": (run.stdout + run.stderr)[-1600:]})
        except subprocess.TimeoutExpired:
            results.append({"gate": name, "passed": False, "output": "timed out"})
    return results

class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *args, **kwargs):
        return None

def critique_local(model, data):
    # No pull, no remote provider, no environment-selected URL or proxy.
    if "cloud" in model.lower():
        raise ValueError("Cloud model names are not permitted.")
    opener = urllib.request.build_opener(urllib.request.ProxyHandler({}), NoRedirect())
    with opener.open("http://127.0.0.1:11434/api/tags", timeout=5) as response:
        installed = {r["name"] for r in json.load(response)["models"] if not r.get("remote_host") and not r.get("remote_model")}
    if model not in installed:
        raise ValueError("Selected model is not already installed locally; no download attempted.")
    prompt = ("Review this public research snapshot for concise editorial hierarchy. "
              "Offer suggestions only; do not invent claims or imply verification.\n" + json.dumps(data))
    body = json.dumps({"model": model, "prompt": prompt, "stream": False}).encode()
    req = urllib.request.Request("http://127.0.0.1:11434/api/generate", data=body, headers={"Content-Type": "application/json"})
    with opener.open(req, timeout=120) as response:
        return json.load(response)["response"]

def main():
    ap = ArgumentParser(description=__doc__)
    mode = ap.add_mutually_exclusive_group(required=True)
    mode.add_argument("--snapshot", action="store_true")
    mode.add_argument("--check", action="store_true")
    mode.add_argument("--critique-local", metavar="INSTALLED_OLLAMA_MODEL")
    args = ap.parse_args()
    data = snapshot(ROOT)
    if args.snapshot:
        print(json.dumps(data, indent=2))
        return 0
    if args.critique_local:
        try:
            print(critique_local(args.critique_local, data))
            return 0
        except (OSError, ValueError, KeyError) as error:
            print(f"Local critique unavailable: {error}", file=sys.stderr)
            return 1
    findings, gates = check_static(ROOT), run_gates(ROOT)
    print(json.dumps({"snapshot": data, "static_findings": findings, "evidence_gates": gates,
                      "manual_required": ["responsive screenshots", "keyboard and focus order", "contrast", "reduced motion", "editorial critique"]}, indent=2))
    return int(bool(findings) or not all(g["passed"] for g in gates))

if __name__ == "__main__":
    sys.exit(main())
