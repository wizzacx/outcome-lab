# Governed publication, revocation, explicit cancellation and interrupted response

Use the actual upstream TUF reference implementation, trusted root and two distinct
target signing keys, versioned local HTTP metadata, separate direct and bridge
client trust caches, actual temporary PostgreSQL and independent local merchant
receipt keys. The signed target supplies application-level mapping policy; TUF
does not itself revoke business authority or execute a business transition.
No real organization or production identity is represented.

```sh
python -m venv .venv
. .venv/bin/activate
pip install -r research-design/EXP-046-v1/requirements.txt
python research-design/EXP-046-v1/run.py --output /tmp/governed-new
python tools/governed_profile_evidence.py /tmp/governed-new/trace.json
python tools/cancellation_expiry_regression.py /tmp/cancel-expiry-new.json
```

Frozen design commit: `e1daae0a9a211e51309db190236b1da33d0a7735`.
Verify design hashes at that commit. The current code incorporates a subsequent
expiry-while-waiting fix, separately documented with actual negative evidence in
[post-score](post-score/). The original study bundle [EXP-046](../../experiments/EXP-046-v1)
remains immutable.

The profile update and transaction boundary are local fixtures, not OAuth revocation,
legal cancellation, external trust, evidence of actual pickup, or a novel update
framework. Fresh independently operated TUF origins/target signers and a real business
authority remain open requirements; use the EXP-044 independent operator kit.
