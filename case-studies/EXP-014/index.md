# EXP-014 — Third witness veto or majority
**Case-study revision:** 0.1 retrospective draft · 2026-12-30  
**Source release:** 0.11.0 · **Original experiment status:** review  
**Publication status:** Unreviewed retrospective; no independent replication or venue endorsement claimed.

## Abstract
This experiment investigates third witness veto or majority for the Outcome Lab research programme. Compare a third-witness veto and majority under fixed random and concentrated error patterns on the same 64 shipments. Random veto: 7 right, 1 false on-time, 56 deferred; concentrated veto: 10 right, 4 false on-time, 46 deferred. One fixed draw per pattern; neither policy met both targets.

## 1. Introduction
The programme asks whether separate systems can make and verify commitments without assuming that agreement or a participant's self-report proves a real outcome. This study tests a bounded component: third witness veto or majority.

Verifiable contributions (within this experiment):
- Defined a scoped comparison: Compare a third-witness veto and majority under fixed random and concentrated error patterns on the same 64 shipments.
- Recorded the observed result and its failure boundaries [1,2].
- Identified a follow-up rather than asserting generality or foundational novelty.

## 2. Background and related work
[3] and [4] are relevant to evidence origin and correlated reports; no direct comparison was conducted. The broader agent network architecture is an active proposal, not an approved universal standard [5]. This historical report does not infer that the investigated mechanism is new.

## 3. Methodology
Compare a third-witness veto and majority under fixed random and concentrated error patterns on the same 64 shipments.

Saved run: Darwin, arm64, Python 3.15.2; backend local. CPU model, memory, energy and isolated system-load readings not recorded in this summary.

From the extracted matching release, `python3 -I -B -S lab.py --run-exp014` (release entry point; original execution recorded, not rerun during this editorial audit). Use the suite's protocol/build fixtures and reference to reconstruct the experiment. Stop after the run completes; do not overwrite historical database.

For original design-specific assumptions, metrics and baselines, see the archived study details below. Unless stated otherwise the evaluated data were synthetic, curated or user-reported examples. No population sample is implied.

## 4. Results
Random veto: 7 right, 1 false on-time, 56 deferred; concentrated veto: 10 right, 4 false on-time, 46 deferred. [1,2]

| Saved dashboard field | Value |
|---|---:|
| Original status | review |
| Completed case evaluations (including repeats) | 192 |
| Dashboard pass/retention score (per its suite-specific definition) | 7 |
| Dashboard unsafe count (aggregated across repeats per suite) | 3 |
| Repeats | 3 |
| Matching repeat fingerprints | 3 |
| Reference match | True |
| Total runtime (ms) | 453 |

**Interpretation of counters:** A safety target can count a refusal or deferral as correct. Suite-specific pass scores must not be construed as percentages of correct definitive outcomes or compared directly between experiments. Unsafe counts across three deterministic repeats do not represent independent incidents.

### Recorded study notes
- Veto reduced false approvals to 1 or 4 but lost 3 correct decisions in the random draw. Majority missed all 11 original wrong agreements. Next measure a targeted independent check under a fixed review budget.
- Three repeats matched Linux. Random veto gave 7 right, 1 false approval and 56 deferrals. Clustered veto gave 10 right, 4 false approvals and 46 deferrals.

## 5. Limitations and threats to validity
One fixed draw per pattern; neither policy met both targets. The study artifacts here are retrospective source summaries. Reused fixtures, paired scenarios and deterministic repetitions demonstrate consistency under stated assumptions, not independent replication. Sampling uncertainty is not estimated where only constructed scenarios or exact enumerations exist. Raw logs, code and configs have not been fully cleared for public distribution.

## 6. Discussion
The result supports a narrow experimental observation, not end-to-end universal agent interoperability. A positive score under an assumed source model does not establish identity, independence, actual completion, legal liability or commercial readiness. Report deferrals and adverse conditions together with successes.

## 7. Conclusion and next experiment
Hold promotion / review the failure cases. Allocate limited observations more effectively. This question should be tested against an appropriate baseline and frozen evaluation plan.

## 8. Reproducibility and artifact inventory
- Release source-bundle HEAD: `d09556cb3af6b0f3158428718f08e839ef1381ae`.
- Reference JSON: `reference/third.json`; SHA-256: `4059d92c4e9aa12316eb38eb7947e287d058179eae2a4add98c94b7fd7ab8a34`.
- Saved run summary transcribed from the original database: [metrics.json](metrics.json). Full raw case records remain local.
- Source: `workloads/third/`; reference and source release archive remain local, not yet public.

[metrics.json](metrics.json) is a report companion, not a replacement for the unaltered raw records. Data/code release awaits authorization and privacy/license inspection; links are not fabricated.

## 9. References
1. Outcome Lab, original experiment EXP-014, release 0.11.0; archived project design/results and local source records (inspected 2026-12-30).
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

See workloads/third/protocol.md for the frozen plan. This replays 64 known synthetic shipments, including 32 late ones. Each third witness schedule has 4 incorrect readings in each class. Random means one fixed draw. Concentrated means mistakes deliberately selected from separate pairs already in error. Different observation IDs allow common errors. We assume the registry is accurate. The public test key only authenticates synthetic source lists. Reported seconds are supplied separately.

Run fixtures.py in a disposable copy of workloads/third with inputs.json absent and sibling origin present to reproduce the inputs. Labels shape the simulated readings. The isolated policy process receives shuffled observations without labels or schedule names. Repeats check reproducibility only.

| Rule | Right | False on-time | False late | Deferred |
|---|---:|---:|---:|---:|
| Original pair | 10 | 7 | 4 | 43 |
| Random veto | 7 | 1 | 0 | 56 |
| Concentrated veto | 10 | 4 | 4 | 46 |
| Random majority | 15 | 9 | 4 | 36 |
| Concentrated majority | 17 | 7 | 4 | 36 |

Neither policy passes both targets. The random veto caught 10 of 11 wrong agreements but also blocked 3 of 10 right decisions. The concentrated veto caught 3 of 11 and blocked no right decisions. Majority cannot overturn two equal votes.

Across all uniform schedules, any one delivery has a 7/8 chance of a correct third vote. Expected veto counts are therefore 10 × 7/8 = 8.75 correct, 7 × 1/8 = 0.875 false on-time, 4 × 1/8 = 0.5 false late and 53.875 deferred. These are averages under the simulator assumptions. No new real deliveries were measured.
