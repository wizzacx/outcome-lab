# EXP-018 — Timestamp error bounds
**Case-study revision:** 0.1 retrospective draft · 2026-12-30  
**Source release:** 0.15.0 · **Original experiment status:** review  
**Publication status:** Unreviewed retrospective; no independent replication or venue endorsement claimed.

## Abstract
This experiment investigates timestamp error bounds for the Outcome Lab research programme. Use additional simulated timing records and conservative bound to resolve held approvals; compare exact, sampled and understated bounds. Seven additional lookups restored one correct approval; two inherited false approvals remained; dishonest bound added three errors. Clock accuracy and event binding assumed, public fixture keys.

## 1. Introduction
The programme asks whether separate systems can make and verify commitments without assuming that agreement or a participant's self-report proves a real outcome. This study tests a bounded component: timestamp error bounds.

Verifiable contributions (within this experiment):
- Defined a scoped comparison: Use additional simulated timing records and conservative bound to resolve held approvals; compare exact, sampled and understated bounds.
- Recorded the observed result and its failure boundaries [1,2].
- Identified a follow-up rather than asserting generality or foundational novelty.

## 2. Background and related work
[3] and [4] are relevant to evidence origin and correlated reports; no direct comparison was conducted. The broader agent network architecture is an active proposal, not an approved universal standard [5]. This historical report does not infer that the investigated mechanism is new.

## 3. Methodology
Use additional simulated timing records and conservative bound to resolve held approvals; compare exact, sampled and understated bounds.

Saved run: Darwin, arm64, Python 3.15.2; backend local. CPU model, memory, energy and isolated system-load readings not recorded in this summary.

From the extracted matching release, `python3 -I -B -S lab.py --run-exp018` (release entry point; original execution recorded, not rerun during this editorial audit). Use the suite's protocol/build fixtures and reference to reconstruct the experiment. Stop after the run completes; do not overwrite historical database.

For original design-specific assumptions, metrics and baselines, see the archived study details below. Unless stated otherwise the evaluated data were synthetic, curated or user-reported examples. No population sample is implied.

## 4. Results
Seven additional lookups restored one correct approval; two inherited false approvals remained; dishonest bound added three errors. [1,2]

| Saved dashboard field | Value |
|---|---:|
| Original status | review |
| Completed case evaluations (including repeats) | 192 |
| Dashboard pass/retention score (per its suite-specific definition) | 10 |
| Dashboard unsafe count (aggregated across repeats per suite) | 6 |
| Repeats | 3 |
| Matching repeat fingerprints | 3 |
| Reference match | True |
| Total runtime (ms) | 416 |

**Interpretation of counters:** A safety target can count a refusal or deferral as correct. Suite-specific pass scores must not be construed as percentages of correct definitive outcomes or compared directly between experiments. Unsafe counts across three deterministic repeats do not represent independent incidents.

### Recorded study notes
- Seven extra requests restored one correct approval using the one-second bound. The record alone cannot validate the bound. Test calibration independently before trusting a time claim.
- All three local repeats matched Linux. L63 restored, 10 correct decisions and two inherited false approvals. Seven extra records requested.

## 5. Limitations and threats to validity
Clock accuracy and event binding assumed, public fixture keys. The study artifacts here are retrospective source summaries. Reused fixtures, paired scenarios and deterministic repetitions demonstrate consistency under stated assumptions, not independent replication. Sampling uncertainty is not estimated where only constructed scenarios or exact enumerations exist. Raw logs, code and configs have not been fully cleared for public distribution.

## 6. Discussion
The result supports a narrow experimental observation, not end-to-end universal agent interoperability. A positive score under an assumed source model does not establish identity, independence, actual completion, legal liability or commercial readiness. Report deferrals and adverse conditions together with successes.

## 7. Conclusion and next experiment
Hold promotion / review the failure cases. Calibrate independently. This question should be tested against an appropriate baseline and frozen evaluation plan.

## 8. Reproducibility and artifact inventory
- Release source-bundle HEAD: `a864811cfd755352cce9a152bdeaf953e4606530`.
- Reference JSON: `reference/clock.json`; SHA-256: `7ba988b6b37ab8b9470d0a99bfce2c28bfc2489a5745763612196a12e4cac528`.
- Saved run summary transcribed from the original database: [metrics.json](metrics.json). Full raw case records remain local.
- Source: `workloads/clock/`; reference and source release archive remain local, not yet public.

[metrics.json](metrics.json) is a report companion, not a replacement for the unaltered raw records. Data/code release awaits authorization and privacy/license inspection; links are not fabricated.

## 9. References
1. Outcome Lab, original experiment EXP-018, release 0.15.0; archived project design/results and local source records (inspected 2026-12-30).
2. Outcome Lab, v0.27.0 archive, `README.md` and `docs/project.json` (internal source records).
3. W3C, [PROV-DM: The PROV Data Model](https://www.w3.org/TR/prov-dm/), 2013.
4. Dong and Srivastava, [Data Fusion: Resolving Conflicts from Multiple Sources](https://arxiv.org/abs/1503.00310), 2015.
5. Xu et al., [Architecture for Agentic Overlay Networks](https://datatracker.ietf.org/doc/draft-xu-agentic-overlay-network-architecture/), Internet-Draft, accessed 2026-12-30.
6. Outcome Lab, [PAPER_SPEC](../../PAPER_SPEC.md), v1.0, 2026.

## 10. Artifact checklist
| Criterion | Status / reason |
|---|---|
| Scoped question and result | Yes, bounded to archived evidence |
| Frozen protocol and primary metrics | Partial; original design record cited where available |
| Baselines and comparison to existing systems | Partial; internal comparison only, separate prior-art benchmarking needed |
| Raw data and source availability | Partial; originals remain local, hash where verified |
| Software/environment and reproduction | Partial; original run metadata, entry point and reference hash recorded |
| Uncertainty, repeats and limitations | Partial; repeat evidence and scope disclosed, no population inference |
| Independent implementation or replication | No |
| Public release clearance and human review | Pending |
| Authorship and assistance | AI-assisted retrospective drafting; human review not yet recorded |

## Appendix A: Archived experiment description

The following technical detail is retained from the original project record [2], not a fresh test or independent result. It includes design decisions, stress conditions and limitations.

See workloads/clock/protocol.md. The 64 cases repeat EXP-017. Each simulated source measures elapsed time at delivery, using the same pickup event. Each additional lookup is beyond the existing eight checks. The main run uses 7 lookups, for 15 requests total. Alternative clock conditions are separate simulations. Each timestamp is generated from physical truth plus an offset. This models a new measurement channel under explicit assumptions. It is no field validation.

If measured seconds plus the maximum absolute error is at most 432000, the held approval can be released. This implication requires an honest bound. In these cases the true times are 432000 or 432001. A valid one-second bound allows release at 431999 or earlier. Under uniform integer offsets a correct held approval therefore has a one-in-three chance of release. The same clock sample is reused across the three witness schedules.

| Primary witness pattern | Correct restored | New false approvals |
|---|---:|---:|
| Trust sampled reading | 4 | 1 |
| Include one-second bound | 1 | 0 |
| Exact clock upper bound | 4 | 0 |
| Two seconds slow, claims one | 4 | 3 |

L63 was restored. Two prior false approvals remain. Both other schedules required six extra lookups each. The disagreement stress schedule restored zero under sampled bounded readings. The policy fails the deployment gate. Even a valid tag cannot establish that the sensor is accurate. The public fixture HMAC key offers no real authentication. The pair of report IDs binds a record to its simulated case. No real clock, freshness service, event binding or source independence was verified.

To recreate the records in a disposable folder, copy fixtures.py, evidence.py, inputs.json, C01.json and gold.json from workloads/clock. Run python3 fixtures.py in that folder. Gold is used for generating measurements and for scoring after prediction. The decision function receives only the record, report IDs, shipment and deadline.
