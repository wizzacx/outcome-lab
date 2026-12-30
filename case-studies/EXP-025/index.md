# EXP-025 — Two reference clocks
**Case-study revision:** 0.1 retrospective draft · 2026-12-30  
**Source release:** 0.22.0 · **Original experiment status:** review  
**Publication status:** Unreviewed retrospective; no independent replication or venue endorsement claimed.

## Abstract
This experiment investigates two reference clocks for the Outcome Lab research programme. Replay 312 deliveries with single, alternating, staggered or double measurements; stress hidden shared bias. Alternating blocked errors with one correct reference; hidden common bias yielded 10/144 late approvals under all schedules. Staggered comparison confounded by timing; distinct source names do not prove independence.

## 1. Introduction
The programme asks whether separate systems can make and verify commitments without assuming that agreement or a participant's self-report proves a real outcome. This study tests a bounded component: two reference clocks.

Verifiable contributions (within this experiment):
- Defined a scoped comparison: Replay 312 deliveries with single, alternating, staggered or double measurements; stress hidden shared bias.
- Recorded the observed result and its failure boundaries [1,2].
- Identified a follow-up rather than asserting generality or foundational novelty.

## 2. Background and related work
[3] supplies a provenance vocabulary; [4] studies dependencies between sources. These were not executed as comparative baselines. The broader agent network architecture is an active proposal, not an approved universal standard [5]. This historical report does not infer that the investigated mechanism is new.

## 3. Methodology
Replay 312 deliveries with single, alternating, staggered or double measurements; stress hidden shared bias.

Saved run: Darwin, arm64, Python 3.15.2; backend local. CPU model, memory, energy and isolated system-load readings not recorded in this summary.

From the extracted matching release, `python3 -I -B -S lab.py --run-exp025` (release entry point; original execution recorded, not rerun during this editorial audit). Use the suite's protocol/build fixtures and reference to reconstruct the experiment. Stop after the run completes; do not overwrite historical database.

For original design-specific assumptions, metrics and baselines, see the archived study details below. Unless stated otherwise the evaluated data were synthetic, curated or user-reported examples. No population sample is implied.

## 4. Results
Alternating blocked errors with one correct reference; hidden common bias yielded 10/144 late approvals under all schedules. [1,2]

| Saved dashboard field | Value |
|---|---:|
| Original status | review |
| Completed case evaluations (including repeats) | 936 |
| Dashboard pass/retention score (per its suite-specific definition) | 106 |
| Dashboard unsafe count (aggregated across repeats per suite) | 0 |
| Repeats | 3 |
| Matching repeat fingerprints | 3 |
| Reference match | True |
| Total runtime (ms) | 1968 |

**Interpretation of counters:** A safety target can count a refusal or deferral as correct. Suite-specific pass scores must not be construed as percentages of correct definitive outcomes or compared directly between experiments. Unsafe counts across three deterministic repeats do not represent independent incidents.

### Recorded study notes
- Alternating references blocked the errors when one reference was accurate. Two apparently distinct sources with the same hidden bias missed ten. Staggered timing alone caught the intermittent pattern.
- Three repeats matched Linux in 1.97 seconds. 106/312 correct approvals, zero primary false approvals. Ten false approvals under hidden shared bias across every schedule.

## 5. Limitations and threats to validity
Staggered comparison confounded by timing; distinct source names do not prove independence. The study artifacts here are retrospective source summaries. Reused fixtures, paired scenarios and deterministic repetitions demonstrate consistency under stated assumptions, not independent replication. Sampling uncertainty is not estimated where only constructed scenarios or exact enumerations exist. Raw logs, code and configs have not been fully cleared for public distribution.

## 6. Discussion
The result supports a narrow experimental observation, not end-to-end universal agent interoperability. A positive score under an assumed source model does not establish identity, independence, actual completion, legal liability or commercial readiness. Report deferrals and adverse conditions together with successes.

## 7. Conclusion and next experiment
Hold promotion / review the failure cases. Test active dependency diagnostics. This question should be tested against an appropriate baseline and frozen evaluation plan.

## 8. Reproducibility and artifact inventory
- Release source-bundle HEAD: `1f62148f7888e33329e4cad34d51e4c7b63545b4`.
- Reference JSON: `reference/references.json`; SHA-256: `36a3f9a87cf32c60f1660eedfb04a65946aa9d752eed9d197ca18e19dc57a5aa`.
- Saved run summary transcribed from the original database: [metrics.json](metrics.json). Full raw case records remain local.
- Source: `workloads/references/`; reference and source release archive remain local, not yet public.

[metrics.json](metrics.json) is a report companion, not a replacement for the unaltered raw records. Data/code release awaits authorization and privacy/license inspection; links are not fabricated.

## 9. References
1. Outcome Lab, original experiment EXP-025, release 0.22.0; archived project design/results and local source records (inspected 2026-12-30).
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

See workloads/references/protocol.md for the original comparison. Replay the same 312 synthetic deliveries. The fixed main case alternates A and B every six hours. A shares the bias and B is accurate. The preflight and dock jump stay unchanged. During the trip we take the largest measured allowance across all selected one-hour windows. Costs count observations, excluding the common preflight.

| False approvals among 144 late | A | B | Alternate | Stagger | Double |
|---|---:|---:|---:|---:|---:|
| A biased | 10 | 0 | 0 | 0 | 0 |
| B biased | 0 | 10 | 0 | 0 | 0 |
| Both accurate | 0 | 0 | 0 | 0 | 0 |
| Hidden common bias | 10 | 10 | 10 | 10 | 10 |
| Intermittent drift | 5 | 5 | 5 | 0 | 5 |

Each single or alternating plan costs 20 observations. Double costs 40. Stagger delays every B check by three hours. When B is absent or the two declared origins match, paired plans defer all 312 cases. Zero approvals then means no coverage.

After seeing the initial results, we added an exploratory control with only A at exactly the staggered times. It also caught all five intermittent errors. The pattern was designed to avoid six-hour checkpoints. This single result cannot establish which schedule performs best on unseen patterns.

The two synthetic issuers use distinct public test keys. Their ideal and biased readings come from the matched EXP-024 timer histories in windows.json. Different declared sources do not prove physical independence. Hidden bias and disclosed duplication use identical readings but different origin declarations. A known duplicate is blocked. A hidden dependency still defeats the check. No promotion.
