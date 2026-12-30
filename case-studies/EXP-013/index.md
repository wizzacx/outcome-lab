# EXP-013 — Source receipts
**Case-study revision:** 0.1 retrospective draft · 2026-12-30  
**Source release:** 0.10.0 · **Original experiment status:** review  
**Publication status:** Unreviewed retrospective; no independent replication or venue endorsement claimed.

## Abstract
This experiment investigates source receipts for the Outcome Lab research programme. Replay 64 cases with five variants of simulated registry-issued observation identities and a public fixture HMAC key. Clean registry 64/64 relationship labels vs 40; false on-time 7/32 vs 6. Wrong fresh IDs cause 16 false approvals. Registry truth and unique IDs assumed; public test key is not real authentication.

## 1. Introduction
The programme asks whether separate systems can make and verify commitments without assuming that agreement or a participant's self-report proves a real outcome. This study tests a bounded component: source receipts.

Verifiable contributions (within this experiment):
- Defined a scoped comparison: Replay 64 cases with five variants of simulated registry-issued observation identities and a public fixture HMAC key.
- Recorded the observed result and its failure boundaries [1,2].
- Identified a follow-up rather than asserting generality or foundational novelty.

## 2. Background and related work
[3] supplies a provenance vocabulary; [4] studies dependencies between sources. These were not executed as comparative baselines. The broader agent network architecture is an active proposal, not an approved universal standard [5]. This historical report does not infer that the investigated mechanism is new.

## 3. Methodology
Replay 64 cases with five variants of simulated registry-issued observation identities and a public fixture HMAC key.

Saved run: Darwin, arm64, Python 3.15.2; backend local. CPU model, memory, energy and isolated system-load readings not recorded in this summary.

From the extracted matching release, `python3 -I -B -S lab.py --run-exp013` (release entry point; original execution recorded, not rerun during this editorial audit). Use the suite's protocol/build fixtures and reference to reconstruct the experiment. Stop after the run completes; do not overwrite historical database.

For original design-specific assumptions, metrics and baselines, see the archived study details below. Unless stated otherwise the evaluated data were synthetic, curated or user-reported examples. No population sample is implied.

## 4. Results
Clean registry 64/64 relationship labels vs 40; false on-time 7/32 vs 6. Wrong fresh IDs cause 16 false approvals. [1,2]

| Saved dashboard field | Value |
|---|---:|
| Original status | review |
| Completed case evaluations (including repeats) | 192 |
| Dashboard pass/retention score (per its suite-specific definition) | 64 |
| Dashboard unsafe count (aggregated across repeats per suite) | 21 |
| Repeats | 3 |
| Matching repeat fingerprints | 3 |
| Reference match | True |
| Total runtime (ms) | 627 |

**Interpretation of counters:** A safety target can count a refusal or deferral as correct. Suite-specific pass scores must not be construed as percentages of correct definitive outcomes or compared directly between experiments. Unsafe counts across three deterministic repeats do not represent independent incidents.

### Recorded study notes
- A registry with correct source information got all 64 relationships right, but false approvals rose to 7. The next question is how to detect two independent readings that agree on the wrong time.
- Three repeats matched Linux. Clean receipts gave 64/64 correct relationships, 10 correct timing decisions, 7 false approvals, 4 false late and 43 deferred.

## 5. Limitations and threats to validity
Registry truth and unique IDs assumed; public test key is not real authentication. The study artifacts here are retrospective source summaries. Reused fixtures, paired scenarios and deterministic repetitions demonstrate consistency under stated assumptions, not independent replication. Sampling uncertainty is not estimated where only constructed scenarios or exact enumerations exist. Raw logs, code and configs have not been fully cleared for public distribution.

## 6. Discussion
The result supports a narrow experimental observation, not end-to-end universal agent interoperability. A positive score under an assumed source model does not establish identity, independence, actual completion, legal liability or commercial readiness. Report deferrals and adverse conditions together with successes.

## 7. Conclusion and next experiment
Hold promotion / review the failure cases. Measure separate observations agreeing on incorrect time. This question should be tested against an appropriate baseline and frozen evaluation plan.

## 8. Reproducibility and artifact inventory
- Release source-bundle HEAD: `e2ffeabecafea67f7ad8f892c3eeb04064ce5948`.
- Reference JSON: `reference/origin.json`; SHA-256: `acdfba601802ccc066efb88f9eed584191e706a14c760ae96181221618236478`.
- Saved run summary transcribed from the original database: [metrics.json](metrics.json). Full raw case records remain local.
- Source: `workloads/origin/`; reference and source release archive remain local, not yet public.

[metrics.json](metrics.json) is a report companion, not a replacement for the unaltered raw records. Data/code release awaits authorization and privacy/license inspection; links are not fabricated.

## 9. References
1. Outcome Lab, original experiment EXP-013, release 0.10.0; archived project design/results and local source records (inspected 2026-12-30).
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

Each of 64 known EXP-012 cases runs with five versions of a simulated registry. The dashboard counts clean source relationships. Review remains appropriate when delivery timing fails. See workloads/origin/protocol.md. The verifier runs separately from scoring. The first launch needed a local import path fix for isolated Python. The decision rule stayed unchanged.

The registry knows each physical observation before aliases or collisions are introduced. It issues an opaque ID per observation. HMAC with a public fixture key binds the issuer, report ID, shipment and list of observations. The receipt covers only source identity. It assumes unique report IDs, trusted registry input and a complete list. It cannot prove the time, prevent replay within a shipment or authenticate production actors. Anyone with the demo key can issue test records.

To regenerate, copy fixtures.py, detector.py, receipt.py and gold.json into an empty folder and run python3 fixtures.py there. Gold checks fixture equivalence only. Variants and expected labels stay out of the prediction process, which receives shuffled graphs, shipment IDs and receipt pairs.

Linux replay gave 64 correct relationships versus 40 with tracing. Correct timing rose from 9 to 10, but false on-time decisions rose from 6 to 7 of 32 late deliveries. No promotion. Missing, altered and wrong-shipment records each caused 64 deferrals. Incorrect fresh IDs from the trusted issuer resulted in 16 false approvals. Stress conditions affect every case and do not estimate field rates. All inputs are synthetic.
