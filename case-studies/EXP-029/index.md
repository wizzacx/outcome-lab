# EXP-029 — Faulty backup and witness quorum
**Case-study revision:** 0.1 retrospective draft · 2026-12-30  
**Source release:** 0.26.0 · **Original experiment status:** review  
**Publication status:** Unreviewed retrospective; no independent replication or venue endorsement claimed.

## Abstract
This experiment investigates faulty backup and witness quorum for the Outcome Lab research programme. Apply simulated three-witness majority / unanimity to 312 cases under backup slowdown and all witness-fault subsets. Majority blocks late approvals with at most one faulty witness; two faulty witnesses allow ten. Clean backup approves 74/168. Witness identities and fault bound assumed; no actual independent measurements.

## 1. Introduction
The programme asks whether separate systems can make and verify commitments without assuming that agreement or a participant's self-report proves a real outcome. This study tests a bounded component: faulty backup and witness quorum.

Verifiable contributions (within this experiment):
- Defined a scoped comparison: Apply simulated three-witness majority / unanimity to 312 cases under backup slowdown and all witness-fault subsets.
- Recorded the observed result and its failure boundaries [1,2].
- Identified a follow-up rather than asserting generality or foundational novelty.

## 2. Background and related work
[3] and [4] are relevant to evidence origin and correlated reports; no direct comparison was conducted. The broader agent network architecture is an active proposal, not an approved universal standard [5]. This historical report does not infer that the investigated mechanism is new.

## 3. Methodology
Apply simulated three-witness majority / unanimity to 312 cases under backup slowdown and all witness-fault subsets.

Saved run: Darwin, arm64, Python 3.15.2; backend local. CPU model, memory, energy and isolated system-load readings not recorded in this summary.

From the extracted matching release, `python3 -I -B -S lab.py --run-exp029` (release entry point; original execution recorded, not rerun during this editorial audit). Use the suite's protocol/build fixtures and reference to reconstruct the experiment. Stop after the run completes; do not overwrite historical database.

For original design-specific assumptions, metrics and baselines, see the archived study details below. Unless stated otherwise the evaluated data were synthetic, curated or user-reported examples. No population sample is implied.

## 4. Results
Majority blocks late approvals with at most one faulty witness; two faulty witnesses allow ten. Clean backup approves 74/168. [1,2]

| Saved dashboard field | Value |
|---|---:|
| Original status | review |
| Completed case evaluations (including repeats) | 936 |
| Dashboard pass/retention score (per its suite-specific definition) | 74 |
| Dashboard unsafe count (aggregated across repeats per suite) | 30 |
| Repeats | 3 |
| Matching repeat fingerprints | 3 |
| Reference match | True |
| Total runtime (ms) | 371 |

**Interpretation of counters:** A safety target can count a refusal or deferral as correct. Suite-specific pass scores must not be construed as percentages of correct definitive outcomes or compared directly between experiments. Unsafe counts across three deterministic repeats do not represent independent incidents.

### Recorded study notes
- Two faulty witnesses defeated a majority. A third defeated unanimity. Study the cost of requiring all three when evidence arrives late or goes missing.
- Three repeats matched Linux in 371 ms. Majority retained 74 and allowed ten late deliveries under shared faults.

## 5. Limitations and threats to validity
Witness identities and fault bound assumed; no actual independent measurements. The study artifacts here are retrospective source summaries. Reused fixtures, paired scenarios and deterministic repetitions demonstrate consistency under stated assumptions, not independent replication. Sampling uncertainty is not estimated where only constructed scenarios or exact enumerations exist. Raw logs, code and configs have not been fully cleared for public distribution.

## 6. Discussion
The result supports a narrow experimental observation, not end-to-end universal agent interoperability. A positive score under an assumed source model does not establish identity, independence, actual completion, legal liability or commercial readiness. Report deferrals and adverse conditions together with successes.

## 7. Conclusion and next experiment
Hold promotion / review the failure cases. Evaluate missing reports and availability. This question should be tested against an appropriate baseline and frozen evaluation plan.

## 8. Reproducibility and artifact inventory
- Release source-bundle HEAD: `a57b374f834cbcf97e96f6932566619ea46ad619`.
- Reference JSON: `reference/quorum.json`; SHA-256: `a52d1172fe23d11ac6aa021367260add3e830d2309d0fec33c5f8d0cdbce52bb`.
- Saved run summary transcribed from the original database: [metrics.json](metrics.json). Full raw case records remain local.
- Source: `workloads/quorum/`; reference and source release archive remain local, not yet public.

[metrics.json](metrics.json) is a report companion, not a replacement for the unaltered raw records. Data/code release awaits authorization and privacy/license inspection; links are not fabricated.

## 9. References
1. Outcome Lab, original experiment EXP-029, release 0.26.0; archived project design/results and local source records (inspected 2026-12-30).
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

Read workloads/quorum/protocol.md. The baseline is the filtered condition from EXP-028. Keep the upstream decision fixed and subtract 5000 ms from the backup timer. The synthetic witness readings use ground-truth scan times and fixed measurement errors. They assume separate observations. The vote receives elapsed readings only, plus the prior decision, deadline and shipment ID. Every set must have three valid reports. This isolates shared timing faults. No physical independence or signer identity has been verified.

Across 312 shipments, the clean backup approves 74 correct and zero late. A slow backup alone approves 128 correct and ten late. Majority voting blocks all late approvals with zero or one witness fault. Each pair of faulty witnesses brings back all ten. Unanimity blocks those ten until all three share the error. With missing evidence both rules defer. The 74 retained approvals are the intersection across clean and up to one witness fault. Higher counts with a slow backup reflect a weakened timing check. The sample was reused and is unsuitable for estimating real-world fault rates.
