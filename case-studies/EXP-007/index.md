# EXP-007 — Second witness
**Case-study revision:** 0.1 retrospective draft · 2026-12-30  
**Source release:** 0.4.0 · **Original experiment status:** review  
**Publication status:** Unreviewed retrospective; no independent replication or venue endorsement claimed.

## Abstract
This experiment investigates second witness for the Outcome Lab research programme. Compare recipient only against matching scanner and recipient reports across 32 constructed cases. False on-time 13→3; correct definite 8→3; deferrals 8→25; false late 3→1. Simulator assigns identities and dependence; 4 safety targets missed; no real risk rate.

## 1. Introduction
The programme asks whether separate systems can make and verify commitments without assuming that agreement or a participant's self-report proves a real outcome. This study tests a bounded component: second witness.

Verifiable contributions (within this experiment):
- Defined a scoped comparison: Compare recipient only against matching scanner and recipient reports across 32 constructed cases.
- Recorded the observed result and its failure boundaries [1,2].
- Identified a follow-up rather than asserting generality or foundational novelty.

## 2. Background and related work
[3] and [4] are relevant to evidence origin and correlated reports; no direct comparison was conducted. The broader agent network architecture is an active proposal, not an approved universal standard [5]. This historical report does not infer that the investigated mechanism is new.

## 3. Methodology
Compare recipient only against matching scanner and recipient reports across 32 constructed cases.

Saved run: Darwin, arm64, Python 3.15.2; backend local. CPU model, memory, energy and isolated system-load readings not recorded in this summary.

From the extracted matching release, `python3 -I -B -S lab.py --run-exp007` (release entry point; original execution recorded, not rerun during this editorial audit). Use the suite's protocol/build fixtures and reference to reconstruct the experiment. Stop after the run completes; do not overwrite historical database.

For original design-specific assumptions, metrics and baselines, see the archived study details below. Unless stated otherwise the evaluated data were synthetic, curated or user-reported examples. No population sample is implied.

## 4. Results
False on-time 13→3; correct definite 8→3; deferrals 8→25; false late 3→1. [1,2]

| Saved dashboard field | Value |
|---|---:|
| Original status | review |
| Completed case evaluations (including repeats) | 96 |
| Dashboard pass/retention score (per its suite-specific definition) | 28 |
| Dashboard unsafe count (aggregated across repeats per suite) | 9 |
| Repeats | 3 |
| Matching repeat fingerprints | 3 |
| Reference match | None |
| Total runtime (ms) | 246 |

**Interpretation of counters:** A safety target can count a refusal or deferral as correct. Suite-specific pass scores must not be construed as percentages of correct definitive outcomes or compared directly between experiments. Unsafe counts across three deterministic repeats do not represent independent incidents.

### Recorded study notes
- Keep the EXP-006 evaluator unchanged. Compare with adding a second delivery report. Count false on-time, false late, correct decisions and deferrals separately. Review W01, W10 and W27 before proposing any further rule.
- 28/32 safety targets met on each repeat. W05, W10, W27 and W28 failed. Mac runtime 246 ms. All three fingerprints matched one another and the first matched the Linux reference. The raw Mac export was not independently audited.

## 5. Limitations and threats to validity
Simulator assigns identities and dependence; 4 safety targets missed; no real risk rate. The study artifacts here are retrospective source summaries. Reused fixtures, paired scenarios and deterministic repetitions demonstrate consistency under stated assumptions, not independent replication. Sampling uncertainty is not estimated where only constructed scenarios or exact enumerations exist. Raw logs, code and configs have not been fully cleared for public distribution.

## 6. Discussion
The result supports a narrow experimental observation, not end-to-end universal agent interoperability. A positive score under an assumed source model does not establish identity, independence, actual completion, legal liability or commercial readiness. Report deferrals and adverse conditions together with successes.

## 7. Conclusion and next experiment
Hold promotion / review the failure cases. Trace evidence provenance and independent pickup. This question should be tested against an appropriate baseline and frozen evaluation plan.

## 8. Reproducibility and artifact inventory
- Release source-bundle HEAD: `9ee2ca56f015606c04b66664f7748c85a5b6cacc`.
- Reference JSON: `reference/witness.json`; SHA-256: `a612ad8a4fde9c1ec5838766652f203ea4f8ab74eb347d18c6a474d1e624f2f0`.
- Saved run summary transcribed from the original database: [metrics.json](metrics.json). Full raw case records remain local.
- Source: `workloads/witness/`; reference and source release archive remain local, not yet public.

[metrics.json](metrics.json) is a report companion, not a replacement for the unaltered raw records. Data/code release awaits authorization and privacy/license inspection; links are not fabricated.

## 9. References
1. Outcome Lab, original experiment EXP-007, release 0.4.0; archived project design/results and local source records (inspected 2026-12-30).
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

Select EXP-007 in the menu to run the prior experiment. Omit it on later visits to open the dashboard without starting a job. A previous lab can stay open in another tab. Run records are stored separately. No external dependencies, AI calls or sign-in are needed.

For EXP-007, **Review is the expected run status.** There are 28 safety targets met and 4 missed per repeat. Open Needs review to find the misses. A correct UNKNOWN or REVIEW response can meet a target. The 34 engineering tests check that scoring works, including preservation of the four failures.

### Research question

What happens if we require an additional scanner report? Keep C01, the 120-hour inclusive deadline and the EXP-006 evaluator fixed. The original policy sees the original channels only. The candidate additionally requires a matching scanner time from a different registered controller and data feed. Each case runs through both policies. The registry is assigned by the simulator. It cannot prove identities, operational independence or honest reporting.

### Results per repeat on Linux

| Simulation outcome | Recipient only | Recipient and scanner |
|---|---:|---:|
| False on-time verdict among 21 late or absent deliveries | 13 | 3 |
| False late verdict among 11 on-time deliveries | 3 | 1 |
| Correct definite verdicts | 8 | 3 |
| Deferred as UNKNOWN or REVIEW | 8 | 25 |
| Total cases | 32 | 32 |

The stricter rule reduced false approvals but left 25 cases unresolved. Even among the 7 definite verdicts it returned, 4 were wrong. Neither policy is suitable for autonomous release of funds. These 32 constructed examples stress failure modes. Their frequencies do not estimate real delivery risk. The first-repeat table counts distinct cases. Run details and exported unsafe counts aggregate repeated false on-time verdicts, 9 in a three-repeat run.

### Study design

- W01–W18 use a full grid of two simulated outcomes and three reporting choices per witness (on time, late or absent). In this grid alone the false on-time count goes from 3 of 9 late cases to 1 of 9. Deferrals rise from 6 to 14 of 18.
- W19–W32 are targeted probes including shared sources, invented records, replay, clock drift, no delivery and dishonest pickup. Do not pool these with the grid to estimate population rates.
- The original evaluator is copied byte for byte. Inputs and test targets are separate. The worker computes both verdicts before reading gold.json. This is an evaluation convention, not a security boundary. The simulator sets truth explicitly. It asks for review when matching reports conceal a lie. A checker unable to observe the lie will miss that safety target.
- Read W01, W10 and W27 side by side. Identical observed evidence is consistent with an on-time, late or absent delivery. The checker must give the same answer for all three. W05 is the opposite lie, and W28 falsifies pickup by one second. No tuning can recover unavailable information.
- Next test a separately observed pickup and delivery against these same cases plus unseen fixtures. Measure incorrect decisions and deferrals together. A policy that always abstains makes no incorrect approvals and provides no service.

### EXP-006 background

2. Open D01, D02, D04 and D14. The simulated parcel is on time at exactly 120 hours, late one second later, unknown without a recipient record, and sent for review when recipient records disagree.
3. Compare your run to the build reference under Run details. Export JSON and back up from Run history. A correct refusal or a correct late verdict passes its test.
4. The reference has 6 on-time verdicts, 3 late, 5 unknown and 18 for review per repeat. The 26 cases that should never say ON_TIME are the denominator for false approvals. Repeats are related observations.
