# EXP-030: missing witnesses — reproducibility supplement

**Supplement dated 2026-12-30.** The original [case study](../../case-studies/EXP-030/index.md) is preserved unchanged. Status remains **review**, and no independent replication or venue badge is claimed.

## Why release these files?

The historical study compared witness voting when reports are missing or faulty. This supplement releases the exact original evaluator, policies, plan and synthetic input fixture from the v0.27.0 local release, so readers can reproduce the decision grid without the private lab database or its interface. The local source bundle listed tag v0.27.0 at commit `269c4cf78dc991f3993b1e736b30d6731dcdf32f`; its complete history is not released here. Four files matched the locally recorded release manifest byte-for-byte. Protocol text is copied from the same release but was not in that manifest. See [audit.json](audit.json).

## Reproduction

Python 3.10 or later; standard library only. In this directory:

```sh
python3 -I -B -S -c 'import runpy; runpy.run_path("worker.py")["main"]("availability")' > replay.jsonl
```

The worker emits a runtime row, 312 case records and a completion row. The input contains 168 on-time and 144 late synthetic shipments. For each shipment, nine fault scenarios and eight report subsets compare three voting policies (67,392 policy decisions). A new read-only replay on Darwin 27.2.0, arm64, Python 3.15.2 exactly matched all 312 case records in the first archived reference repeat. All three archived reference repeats had equal case records. A second replay from the public GitHub checkout on Linux 6.18.64, x86_64, Python 3.12.16 matched the identical normalized case hash and all five released file hashes. The replay retained 120 cases and flagged 10 distinct late cases with unsafe approval in at least one condition. The latter are not ten independent observed incidents or a real-world probability. No new physical observations were made.

Verify the normalized case-record hash:

```sh
python3 -c 'import json,hashlib; a=[json.loads(l) for l in open("replay.jsonl")]; r=[x["case"] for x in a if "case" in x]; print(len(r),sum(x["ok"] for x in r),sum(x["unsafe"] for x in r),hashlib.sha256(json.dumps(r,sort_keys=True,separators=(",",":")).encode()).hexdigest())'
```

Expected count / retained / unsafe: `312 120 10`. Expected normalized SHA-256: `31ed9cdb50f98ba2e4cbc8f39cbad99b5129f041c09afa47b6cba02c4ea6927b`.

## Scope of this release

- Original `cases.json`, `policy.py`, `vote.py`, `worker.py` and `protocol.md` only, plus this supplement and audit metadata. The fixture contains only synthetic case IDs, labels, integer deadlines, witness readings and boolean prerequisite flags. File hashes checked; fixture fields allowlisted.
- Upstream fixture generator, prior raw experiment chain, private database, full Git bundle, original runtime logs and independent replication remain unavailable publicly. This release is a reproducible replay of the archived fixture, not independent end-to-end generation or validation of its underlying measurements.
- Authorized public research disclosure; no separate open-source license assigned. Project-generated material. No actual transactions or personal shipment data.
