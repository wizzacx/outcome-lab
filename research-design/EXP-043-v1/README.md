# Two internal models, one agreed time-bound reservation

From repository root (Python 3.12 on Linux x86_64):

```sh
python -m venv .venv-semantics
. .venv-semantics/bin/activate
pip install -r research-design/EXP-043-v1/requirements.txt
python research-design/EXP-043-v1/run.py --output /tmp/outcome-semantics-new
python research-design/EXP-043-v1/audit.py /tmp/outcome-semantics-new/trace.json
```

The actual PostgreSQL binaries are supplied by pgserver, on a disposable loopback TCP cluster; no Unix socket, Docker, externally deployed service or paid API. The runner starts separate resource-owner HTTP process with distinct signing key, buyer uses relational SQLite/JSON, seller RDF graph is validated with actual upstream SHACL; the resource scheduler uses built-in GiST exclusion. Source design was frozen in a Git object before full scoring. The first unscored smoke exposed a SQL_ASCII text bytes issue; initialize PostgreSQL UTF-8 to preserve strings. The signed booking observation is from a resource scheduler distinct from merchant commitment storage, not an independent physical pickup observation. The same host administrator controls all roles.

Manual explicit standards mapping and declarative profile (pinned version and SKOS exact links) performed identically on the tested grid. Do not infer authority from semantic equivalence. Both hold mismatches before sending work, then the actual resource receiver enforces signed authority/commitment and time range exclusivity; neither validates arbitrary ontologies or independently operated businesses. Read [PLAN](PLAN.md), [formal case](../../case-studies/EXP-043-v1/index.md), and [raw evidence](../../experiments/EXP-043-v1/semantic-reservation-trace.json).
