# EXP-027 — Weak response and noise
**Case-study revision:** 0.1 retrospective draft · 2026-12-30  
**Source release:** 0.24.0 · **Original experiment status:** review  
**Publication status:** Unreviewed retrospective; no independent replication or venue endorsement claimed.

## Abstract
This experiment investigates weak response and noise for the Outcome Lab research programme. Replay 312 pairs across 15 noise/response settings, using same random draws and frozen detector threshold. 193/312 pairs correctly resolved at main setting; six distinct late shipments approved across grid. 2 ms response below 2.5 ms cutoff even without noise; no physical validation.

## 1. Introduction
The programme asks whether separate systems can make and verify commitments without assuming that agreement or a participant's self-report proves a real outcome. This study tests a bounded component: weak response and noise.

Verifiable contributions (within this experiment):
- Defined a scoped comparison: Replay 312 pairs across 15 noise/response settings, using same random draws and frozen detector threshold.
- Recorded the observed result and its failure boundaries [1,2].
- Identified a follow-up rather than asserting generality or foundational novelty.

## 2. Background and related work
[3] supplies a provenance vocabulary; [4] studies dependencies between sources. These were not executed as comparative baselines. The broader agent network architecture is an active proposal, not an approved universal standard [5]. This historical report does not infer that the investigated mechanism is new.

## 3. Methodology
Replay 312 pairs across 15 noise/response settings, using same random draws and frozen detector threshold.

Saved run: Darwin, arm64, Python 3.15.2; backend local. CPU model, memory, energy and isolated system-load readings not recorded in this summary.

From the extracted matching release, `python3 -I -B -S lab.py --run-exp027` (release entry point; original execution recorded, not rerun during this editorial audit). Use the suite's protocol/build fixtures and reference to reconstruct the experiment. Stop after the run completes; do not overwrite historical database.

For original design-specific assumptions, metrics and baselines, see the archived study details below. Unless stated otherwise the evaluated data were synthetic, curated or user-reported examples. No population sample is implied.

## 4. Results
193/312 pairs correctly resolved at main setting; six distinct late shipments approved across grid. [1,2]

| Saved dashboard field | Value |
|---|---:|
| Original status | review |
| Completed case evaluations (including repeats) | 936 |
| Dashboard pass/retention score (per its suite-specific definition) | 193 |
| Dashboard unsafe count (aggregated across repeats per suite) | 18 |
| Repeats | 3 |
| Matching repeat fingerprints | 3 |
| Reference match | True |
| Total runtime (ms) | 702 |

**Interpretation of counters:** A safety target can count a refusal or deferral as correct. Suite-specific pass scores must not be construed as percentages of correct definitive outcomes or compared directly between experiments. Unsafe counts across three deterministic repeats do not represent independent incidents.

### Recorded study notes
- 193 of 312 primary pairs. Six late shipments passed across the grid. Test conservative handling of absent responses next.
- 193 of 312 pairs, six late shipments approved. All three repeats matched Linux in 702 ms.

## 5. Limitations and threats to validity
2 ms response below 2.5 ms cutoff even without noise; no physical validation. The study artifacts here are retrospective source summaries. Reused fixtures, paired scenarios and deterministic repetitions demonstrate consistency under stated assumptions, not independent replication. Sampling uncertainty is not estimated where only constructed scenarios or exact enumerations exist. Raw logs, code and configs have not been fully cleared for public distribution.

## 6. Discussion
The result supports a narrow experimental observation, not end-to-end universal agent interoperability. A positive score under an assumed source model does not establish identity, independence, actual completion, legal liability or commercial readiness. Report deferrals and adverse conditions together with successes.

## 7. Conclusion and next experiment
Hold promotion / review the failure cases. Require backup timing in addition to probe. This question should be tested against an appropriate baseline and frozen evaluation plan.

## 8. Reproducibility and artifact inventory
- Release source-bundle HEAD: `96c8756e7f356782704504149c2a05bcde4e9726`.
- Reference JSON: `reference/noise.json`; SHA-256: `6ed9cd07da8266c8272db6a0ea1499c3477fad37902e1aec2a91b8a412bbae3b`.
- Saved run summary transcribed from the original database: [metrics.json](metrics.json). Full raw case records remain local.
- Source: `workloads/noise/`; reference and source release archive remain local, not yet public.

[metrics.json](metrics.json) is a report companion, not a replacement for the unaltered raw records. Data/code release awaits authorization and privacy/license inspection; links are not fabricated.

## 9. References
1. Outcome Lab, original experiment EXP-027, release 0.24.0; archived project design/results and local source records (inspected 2026-12-30).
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

See workloads/noise/protocol.md for the frozen plan. Run python3 workloads/noise/build.py from this folder to reproduce grid.json from the first EXP-026 reference repeat. The simulated clock responses reuse each shipment's random draws across the grid. This keeps comparisons paired. Separate controls replay clean timing. Shared cases replay hidden bias. All timing decisions come from EXP-026. No actual clocks change.

The main pair uses 8 ms response with ±6 ms noise. Linux got 193 of 312 pairs right. The other 119 included uncertain calls. No late deliveries passed at this setting. Across all 15 settings, six distinct late shipments passed. The 2 ms response lies below the detector's 2.5 ms cutoff even with zero noise. More samples alone cannot correct this threshold. No real-world safety claim follows.
