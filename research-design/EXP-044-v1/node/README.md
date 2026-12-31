# Independent Node.js business mapping implementation

This is one independently authored implementation of the experiment's synthetic business adapter, written against the common wire contract, without consulting its Python counterpart. It needs Node 24 (tested on v24.24.0) and no third-party dependencies.

```sh
node service.mjs --port 18442 --db /tmp/exp044-node/events.jsonl
node --test smoke.test.mjs
```

POST JSON to `/map` specifying mode, schema version, local record and (in profile mode) the approved profile. `/health` returns status, runtime and the local Ed25519 key fingerprint; `/events` returns mapped, hold and total event counts. It binds loopback only. Example v1 local record:

```json
{"machine":"asset-1","begin":"2028-02-29T07:00:00-05:00","finish":"2028-02-29T13:00:00Z","quotedMinor":100,"denom":"CAD","intent":"book"}
```

- Direct mode uses explicit independent version-specific modules (`direct-v1.mjs`, `direct-v2.mjs`); profile mode compares the caller's exact mapping profile to the locally approved version (`profile-v1.json`, `profile-v2.json`) and generically extracts its fields.
- Both modes share the exact normalized-term checks; invalid dates (including rollover), fractional seconds, timezone omission, offset beyond 14 hours, non-integer *lexemes* (even `100.0` or `1e2`), non-safe integer values, duplicate JSON members (including escaped names), ambiguous/missing/extra record fields, non-CAD currency, invalid resource identifiers or incompatible intent hold. JSON's `-0` is understood as zero. The mapper does not infer synonyms, approve spending or create bookings.
- Local operator key is created alongside the ledger with restricted file permissions. Events are signed and chained, appended and flushed before success is acknowledged. Restart revalidates the local history and refuses to start if the key is missing for a nonempty ledger, a row is altered or a partial last row remains. This is local tamper detection only: an operator controlling the key and store can rewrite history or truncate the chain. No external trust anchor, revocation, network identity, independent witness, or real organization is claimed.
- The local state files are excluded from the experiment deliverables. Use a private directory and a fresh database for separate trial runs. Do not start multiple service instances against the same ledger.

## Measured development artifacts

| Mapping artifact | v1 lines | v2 lines | Removed / added lines from v1 to v2 |
|---|---:|---:|---:|
| Direct mapping source | 5 | 5 | 4 / 4 |
| Exact approved profile JSON | 12 | 12 | 8 / 8 |

Counts include comments/formatting, using `wc -l` and `diff -U0`. Shared runtime is 168 lines and the separate smoke test 89 lines at this revision. Line counts are not engineering hours, maintenance time, interoperability superiority, or an estimate of production cost. The baseline's direct mappings deliberately reuse shared validators and are not a straw man. Adding a new version currently requires registration in the common runtime for both modes, not an independently distributed profile loader.

The independent HTTP smoke (not the shared experiment scoring matrix) passed 46 requests, 5 mapped and 41 held, across both modes; durable counts survived restart and a deliberately tampered signed row caused startup rejection. The smoke includes literal decimal/exponent input and duplicate keys, exercising real HTTP JSON parsing. It does not demonstrate independent business administration: code authorship, local state and keys are separated, but the common test operator and host are not.
