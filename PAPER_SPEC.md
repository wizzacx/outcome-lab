# Outcome Lab — PAPER_SPEC v1.0
**Effective:** 2026-12-30 · internal editorial and artifact release specification  
**Scope:** every experiment, including failed, exploratory and historical experiments. Not a claim of venue acceptance, peer review, ACM badges or standards conformance.

## Mission and decision rule
Investigate whether an interoperable, provider-neutral infrastructure primitive is needed for agents to interpret requirements, make explicit commitments, execute tasks, verify outcomes and allocate accountability. Shipping is a benchmark, not the product. Establish a narrow, falsifiable research claim; test it against appropriate existing techniques; record negative results and stop or revise a direction when evidence refutes it. A successful simulation does not establish novelty, physical truth, legal accountability, production security, scalability or adoption.

## 1. Required order of work
1. **Prior art and question:** Cite the relevant primary specifications, papers and implementations. Map overlap, missing guarantees and alternatives; distinguish a draft from a standard and a proposal from a deployment.
2. **Freeze:** Before collecting results, record hypothesis, threat model, assumptions, inclusion/exclusion, sample size, inputs and provenance, seed, baseline(s), candidate, configuration, threshold(s), primary/secondary metrics, denominators and stopping criterion. Commit the design. Label later changes exploratory; retain the original plan and failed outcomes.
3. **Execute:** Preserve exact commands, source commit and hash, build/runner hashes, software and hardware versions, platform, model/digest/config, resource costs, raw per-case observations, errors, timing, repeat fingerprints and all parameter sets. Keep sensitive data private. Record missing evidence as missing. Do not reconstruct logs.
4. **Analyze and verify:** Compute every table directly from recorded artifacts. Confirm counts, denominators, units and aggregation. For deterministic repeats state whether fingerprints agree; do not call repeats independent observations. For stochastic experiments describe independent runs, mean and dispersion, intervals with method and assumptions; avoid unsupported significance/error bars and pseudoreplication. Separate exploratory controls, reused fixtures and unseen test sets. Record false approvals, false rejections, deferrals and availability/coverage together. Never hide failures by always abstaining.
5. **Write methods and results first.** Draft limitations and related work next, then introduction/contribution list, abstract and title last. Every material claim must connect to a result, artifact, proof or cited source. Review as a skeptical technical reader.
6. **Release gate:** Review source licenses, authorship and privacy; remove secrets, machine/user identifiers, private paths and sensitive metadata. Keep immutable originals in private storage; expose only authorized, sanitized artifacts. Read-only review is not independent replication. Publish only to the verified public Outcome Lab repository/site, verify actual Pages rendering and links, record public commit and version, and fix errors by dated correction rather than silently rewriting history.

## 2. Canonical case study (public HTML/Markdown)
Use a descriptive title, experiment ID, version, date, authorship/assistance disclosure, status (exploratory, review, passed under stated model, failed, or incomplete), and a plain-language finding in one sentence. The following section order is stable across experiments:
1. **Abstract** — question, method, exact primary result, principal limitation, no marketing. 
2. **Introduction** — motive, why this question matters, specific measurable question, two to four checkable contributions (not claimed inventions).
3. **Background and related work** — define terms; cite primary sources; explain overlap and actual baselines, not straw men.
4. **Methodology** — inputs/units, sample and splits, generator/seeds, control and candidate, conditions and threat assumptions, metrics and thresholds, software/hardware, repetitions, deviations, exact reproduction commands. Distinguish simulation vs physical observation.
5. **Results** — compact table with units, counts/denominators, uncertainty where applicable, failures, costs, comparators, and figure captions where useful. Evidence identifiers on each table. Charts must match raw data.
6. **Limitations and threats to validity** — construct/internal/external/statistical, authentication, independence, representativeness, uncertainty, confounds, incomplete evidence. Distinguish proof under assumptions from measurement.
7. **Discussion** — what results support and what they do not; alternatives and tradeoffs; link to mission.
8. **Conclusion and next experiment** — explicit stop/hold/promote decision and next falsifiable hypothesis.
9. **Reproducibility and artifacts** — immutable source/release, config, input/gold, metrics and raw logs, exact command, environment and manifest checksums, independent run scope, license and access. Provide availability status per artifact, not invented links.
10. **References** — numbered references in first-citation order; author/org, title, year/version, DOI or stable URL, access date where appropriate. Internal citations include experiment / release / path, and public links only after verified deployment.
11. **Artifact checklist** — Yes / Partial / No / N/A with evidence or reason; mark public release gate separately; record disclosure of AI assistance and human review status.

Use semantic headings and accessible tables, alt text for figures, no jargon without definition, accessible equation notation, consistent units, active precise verbs and short paragraphs. Prefer one explanatory figure only when data warrant it. Use ACM or IEEE official template for actual venue submissions, applying selected venue's current instructions at that time. Public case studies are not venue-formatted papers and not submissions.

## 3. Required artifacts and release checklist
| Check | Required evidence |
|---|---|
| Claims bounded and falsifiable | claim register: ID, statement, supporting artifact/result, assumptions, counterexamples |
| Question and baselines stated | frozen protocol + source version; appropriate prior art comparisons, or explicitly missing |
| Reproducible data | source descriptions, counts, generation command, seeds, exclusions/splits, immutable hashes |
| Reproducible implementation | immutable source commit, dependencies, exact invocation, version, license, hardware/OS, model settings |
| Relevant metrics | numerator/denominator, unit, positive/negative/defer outcomes, resource costs, uncertainty and sensitivity |
| Adequate analysis | all repeats, variance/uncertainty as applicable; paired vs independent and exploratory vs preregistered |
| Threats and limitations | alternative explanations, failure boundary, unknowns, ethics/security/privacy |
| Artifacts | machine-readable config and metrics; raw per-case and error records; reference and source hashes; public sanitized availability |
| Reproduction | original execution, deterministic replay or independent implementation explicitly distinguished |
| Release clearance | verified destination, private-data/secret scan, licensing, actual URLs, claim audit, correction policy |
| Writing | no unsubstantiated superlatives; accessible HTML; exact citations; report negative results and missing evidence |
| Disclosure | AI-assisted drafting/analysis; human author review, independent audit, peer review and badge status accurately stated |

**Gate states:** A report with incomplete artifact evidence may be shared as a clearly labeled retrospective draft, with every gap disclosed; it cannot be promoted as reproducible or release-cleared. No external publication without verified user-authorized destination. Benchmark thresholds are research criteria, not safety certification. Never invent a git commit, model parameter, hardware log or CI result. 
   
## 4. Standards and guidance (adapted, not reproduced)
- ACM, [Primary Article Template](https://www.acm.org/publications/proceedings-template); [ACM template instructions](https://authors.acm.org/binaries/content/assets/publications/taps/acm_master_article_template_instructions.pdf). Use for actual ACM formatting.
- IEEE, [Authoring Tools and Templates](https://journals.ieeeauthorcenter.ieee.org/create-your-ieee-journal-article/authoring-tools-and-templates/). Use official templates and validation for venue-specific output.
- NeurIPS, [Paper Checklist](https://neurips.cc/public/guides/PaperChecklist). Claims, limitations, reproducibility, ethics, data, compute and uncertainty.
- ICML, [2025 Author Instructions](https://icml.cc/Conferences/2025/AuthorInstructions). Reference example for structure and supplementary material; recheck current venue requirements for submission.
- ACM, [Artifact Review and Badging](https://www.acm.org/publications/policies/artifact-review-and-badging-current). Distinguish tested artifacts from independently reproduced/replicated results; never self-award an ACM badge. Direct page was inaccessible during preparation; confirm current policy before any formal claim.
- ACM SIGPLAN, [Empirical Evaluation Guidelines](https://www.sigplan.org/Resources/EmpiricalEvaluation/). Basis for explicit claims, suitable comparisons, metrics, empirical design and analysis.
- Joelle Pineau, [Machine Learning Reproducibility Checklist v2.0 (2020)](https://www.cs.mcgill.ca/~jpineau/ReproducibilityChecklist.pdf). Exact data/model parameters, runs, measures, computing environment and code.
- Simon Peyton Jones, [How to Write a Great Research Paper](https://www.microsoft.com/en-us/research/academic-program/write-great-research-paper/). State the core idea and checkable contributions; reader-first structure.
- Jennifer Widom, [Tips for Writing Technical Papers](https://cs.stanford.edu/people/widom/paper-writing.html). Clear abstract, question, related work, experimental argument and presentation.
- Justin Zobel, [Writing for Computer Science, third edition (2014)](https://doi.org/10.1007/978-1-4471-6639-9). Bibliographic/overview reference; full subscription text was not accessed.

This project-specific rulebook synthesizes principles rather than asserting one universal mandated section order across incompatible venues.

## Implementation amendment — 2026-12-30
The repository's [evidence-bound technical author](TECHNICAL_AUTHOR.md) implements the writing process. The GitHub Copilot specialist reads this file and produces bounded narrative proposals; the GitHub Actions publisher independently enforces required artifact fields, file hashes, raw-row recomputation, denominator matching, explicit gating, deterministic repeat equality and immutable version locks. Missing or inconsistent evidence blocks a new release. A valid negative result is published as review. Numerical findings in new decision-case reports are computed by code, not supplied by a language model. Historical EXP-001–030 remain marked partial-evidence retrospectives and are checked by the frozen archive manifest. The automated process validates structure and internal consistency, not physical truth, prior-art novelty, independent replication, or human review. New result types require a reviewed schema instead of forcing a different metric into the existing decision-case contract.

## Infrastructure-led experiment amendment — 2026-12-30
Every new experiment names a concrete defect, conflicting result or missing capability in the working architecture; binds a proposed fix to relevant primary prior art and a reusable implementation or design decision; compares a competent existing baseline where feasible; and identifies exactly which source, protocol contract, conformance test or architecture gate changes after the outcome. Preserve negative results and rejected alternatives. Reports alone do not constitute infrastructure progress. The public ledger records what upstream code was inspected or exercised and the exact scope and version; never conflate subset execution with full conformance.
