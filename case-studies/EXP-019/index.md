# EXP-019 — Calibration around deadline
**Case-study revision:** 0.1 retrospective draft · 2026-12-30  
**Source release:** 0.16.0 · **Original experiment status:** review  
**Publication status:** Unreviewed retrospective; no independent replication or venue endorsement claimed.

## Abstract
This experiment investigates calibration around deadline for the Outcome Lab research programme. Compare stated error bound with one or two simulated reference clock measurements before and after the deadline. Steady offset recovered four held approvals; three additional false approvals under brief slowdown or shared bias. Synchronized samples, exact reference, steady offset assumed; near-boundary cases.

## 1. Introduction
The programme asks whether separate systems can make and verify commitments without assuming that agreement or a participant's self-report proves a real outcome. This study tests a bounded component: calibration around deadline.

Verifiable contributions (within this experiment):
- Defined a scoped comparison: Compare stated error bound with one or two simulated reference clock measurements before and after the deadline.
- Recorded the observed result and its failure boundaries [1,2].
- Identified a follow-up rather than asserting generality or foundational novelty.

## 2. Background and related work
[3] and [4] are relevant to evidence origin and correlated reports; no direct comparison was conducted. The broader agent network architecture is an active proposal, not an approved universal standard [5]. This historical report does not infer that the investigated mechanism is new.

## 3. Methodology
Compare stated error bound with one or two simulated reference clock measurements before and after the deadline.

Saved run: Darwin, arm64, Python 3.15.2; backend local. CPU model, memory, energy and isolated system-load readings not recorded in this summary.

From the extracted matching release, `python3 -I -B -S lab.py --run-exp019` (release entry point; original execution recorded, not rerun during this editorial audit). Use the suite's protocol/build fixtures and reference to reconstruct the experiment. Stop after the run completes; do not overwrite historical database.

For original design-specific assumptions, metrics and baselines, see the archived study details below. Unless stated otherwise the evaluated data were synthetic, curated or user-reported examples. No population sample is implied.

## 4. Results
Steady offset recovered four held approvals; three additional false approvals under brief slowdown or shared bias. [1,2]

| Saved dashboard field | Value |
|---|---:|
| Original status | review |
| Completed case evaluations (including repeats) | 192 |
| Dashboard pass/retention score (per its suite-specific definition) | 13 |
| Dashboard unsafe count (aggregated across repeats per suite) | 6 |
| Repeats | 3 |
| Matching repeat fingerprints | 3 |
| Reference match | True |
| Total runtime (ms) | 458 |

**Interpretation of counters:** A safety target can count a refusal or deferral as correct. Suite-specific pass scores must not be construed as percentages of correct definitive outcomes or compared directly between experiments. Unsafe counts across three deterministic repeats do not represent independent incidents.

### Recorded study notes
- Four correct approvals restored from the held set under an exact reference. Three new false approvals under a transient or shared error. Test an independent event-time observation next.
- Three repeats matched Linux. Thirteen correct, two inherited false approvals. Four held approvals restored under a steady offset. Hidden shared and transient clock errors remain a risk.

## 5. Limitations and threats to validity
Synchronized samples, exact reference, steady offset assumed; near-boundary cases. The study artifacts here are retrospective source summaries. Reused fixtures, paired scenarios and deterministic repetitions demonstrate consistency under stated assumptions, not independent replication. Sampling uncertainty is not estimated where only constructed scenarios or exact enumerations exist. Raw logs, code and configs have not been fully cleared for public distribution.

## 6. Discussion
The result supports a narrow experimental observation, not end-to-end universal agent interoperability. A positive score under an assumed source model does not establish identity, independence, actual completion, legal liability or commercial readiness. Report deferrals and adverse conditions together with successes.

## 7. Conclusion and next experiment
Hold promotion / review the failure cases. Use independent elapsed timer. This question should be tested against an appropriate baseline and frozen evaluation plan.

## 8. Reproducibility and artifact inventory
- Release source-bundle HEAD: `86723b407a7b3abe8f4c2c55cd3acefcdee806c5`.
- Reference JSON: `reference/calibration.json`; SHA-256: `1e35a54e4917321c935da6b984c9df137c104da639eb0144be954be774656400`.
- Saved run summary transcribed from the original database: [metrics.json](metrics.json). Full raw case records remain local.
- Source: `workloads/calibration/`; reference and source release archive remain local, not yet public.

[metrics.json](metrics.json) is a report companion, not a replacement for the unaltered raw records. Data/code release awaits authorization and privacy/license inspection; links are not fabricated.

## 9. References
1. Outcome Lab, original experiment EXP-019, release 0.16.0; archived project design/results and local source records (inspected 2026-12-30).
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

See workloads/calibration/protocol.md for the plan. The same 64 synthetic deliveries replay EXP-018. We compare the original stated error bound, one calibration before the deadline and two checks straddling it. A lookup contains the two observations. The primary run uses eight original checks, seven record lookups and fourteen simulated clock comparisons. A decision must wait for the second sample ten seconds after the deadline in reference time.

A correction is the reference reading minus the dock reading. Both corrections must match. Add that correction and the larger reference uncertainty to the delivery reading. Release only if the result is no later than the deadline. This assumes synchronized samples, a common time origin and a steady offset through the event. These are idealized integer measurements. The fixture key is public. Record tags do not establish physical accuracy or independence.

| Primary witness pattern | Correct restored from holds | New errors |
|---|---:|---:|
| EXP-018 sampled bound | 1 | 0 |
| Steady offset and exact reference | 4 | 0 |
| Two seconds slow throughout | 4 | 0 |
| Slowdown that persists after delivery | 0 | 0 |
| Brief slowdown during delivery | 4 | 3 |
| Both clocks two seconds slow | 4 | 3 |
| Reference uncertainty of 250 ms | 0 | 0 |

The two-check main run restored L29, L31, L33 and L63, three more than EXP-018. Two inherited false approvals remain. All four correct held cases sit exactly on the deadline. Any positive extra margin blocks them in this fixture. The transient and shared faults intentionally give identical observations. In the first, the dock recovers between samples. In the second, both clocks agree at the wrong time. The shared reference triggers the scheduled measurements two seconds late. These are two explanations for one observable failure, not independent trials. No promotion.

To recreate samples.json, copy fixtures.py, evidence.py, calibrate.py, C01.json, gold.json and records.json from workloads/calibration into an empty directory. Run python3 fixtures.py there. Synthetic truth is used to generate offsets and score predictions. It is unavailable to the decision function. No live clock measurements or real shipments were used.
