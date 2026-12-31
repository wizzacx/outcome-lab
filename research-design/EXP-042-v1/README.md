# Integrated digital lifecycle test

From repository root, Python 3.12 and a new output directory:

```sh
python -m venv .venv-integrated
. .venv-integrated/bin/activate
pip install -r research-design/EXP-042-v1/requirements.txt
python research-design/EXP-042-v1/run.py --output /tmp/outcome-integrated-new
python research-design/EXP-042-v1/audit.py /tmp/outcome-integrated-new/trace.json
```

Test an independently implemented Node JSON-RPC client against the same actual official A2A server:

```sh
npm ci --prefix research-design/EXP-040-v1/canonical
python research-design/EXP-042-v1/peer_smoke.py /tmp/outcome-peer-new.json
```

The unscored peer smoke initially received version-not-supported because the Node client omitted A2A-Version (server defaulted to 0.3). Reading the actual upstream SDK header constant and using the advertised protocolVersion resolved it; the retained smoke artifact contains the successful exchange. This is a separate client implementation, not a second official SDK or independently administered business.

The scored design hash was recorded locally before the full execution. The exact source and design were committed afterward; this is not public preregistration. A direct strong standards composition and an envelope wrapper exercise identical actual SDK, JWT/JCS, durable effect and full in-toto controls. Separate witness HTTP fetches do not query receiver storage. Scope is restricted to two digital predicates and locally simulated role operators; no physical reservation or independent firm claim. The experimental fault injection modes are synthetic only and must not be publicly exposed as service controls.
