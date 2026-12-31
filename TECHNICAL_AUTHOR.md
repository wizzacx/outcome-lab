# Evidence-bound technical author and release bot

The project uses **two distinct components**.

1. **Copilot custom agent**: select **Evidence-bound Technical Author** in the repository's Copilot Agents menu where a supported Copilot plan is available. It is a repository-local writing specialist restricted to read/search/edit, not an unattended model subscription or publisher. Its instructions require reading PAPER_SPEC plus original artifacts, writing methods/results first, then the front matter last. The repository does not enable or pay for a Copilot plan, model API, or external service. GitHub’s [native Copilot Automations](https://docs.github.com/en/copilot/concepts/agent-capabilities/agent-powered-workflows-and-operations/about-automations) are limited to private/internal repositories with eligible paid plans and use AI credits; the public Outcome Commons repository deliberately uses GitHub Actions for continuous publication, with the optional Copilot profile for supervised technical drafting. The scheduled research process prepares and commits evidence; the Actions publisher does not need a Copilot session.
2. **GitHub Actions research-author bot**: runs on main pushes, pull requests, and manual workflow dispatch. It independently checks artifacts and produces the article in a deterministic template. Only validated data becomes a new public case study. It verifies all existing historical reports and preserves their partial-evidence status. On main it commits versioned generated Markdown, HTML and metrics/catalog updates, stages the allowlisted public website, and deploys via Pages. The workflow does not run arbitrary experiment source, make AI API calls, or need a private token.

A valid negative/inconclusive outcome is publishable and labeled REVIEW; a missing or inconsistent artifact fails the release. The checks establish structural integrity and recomputation, not correctness of physical claims or independent replication. GitHub's public repository is public as soon as files are pushed: **sanitize before committing**, not after CI. Do not store private evidence here.

## After an experiment finishes

From the authorized local research workspace, prepare a sanitized, immutable folder in `experiments/EXP-NNN-vN/` (e.g. `EXP-031-v1`). Do not reuse or overwrite a version. Keep original files separate. If the experiment does not fit the decision-case schema, define a new reviewed schema before using the publisher; do not coerce or invent observations.

| Required file | Contract |
|---|---|
| `record.json` | ID, positive revision, title, question, hypothesis, method, related work, limitations, next hypothesis, ISO date, original source commit, frozen design commit, exact run command, source filename, stated public clearance, references, distinct protocol assumptions. |
| `config.json` | actual experiment design: baseline and candidate policies, conditions, deterministic flag, repeat count, seeds, input source/selection and generator, model/hyperparameters or explicit not applicable, uncertainty method, predefined primary condition/policy and integer thresholds. |
| `hardware.json` | actual recorded OS, CPU, architecture, memory, runtime, model, compute cost/elapsed ms and log provenance. Do not invent absent fields; missing required data blocks this new workflow. |
| `results.jsonl` | actual sanitized normalized observations. One row per case/policy/condition/repeat with `case_id`, `condition`, `policy`, `repeat` (1..N), `truth` (met/not_met/unknown), `decision` (approve/reject/defer). Truth is scoring only. The same case IDs/truth must recur for each policy and repeat in a condition. |
| `metrics.json` | original/independently exported aggregate in the normalized format; validator recomputes and checks exact equality. Use `python3 tools/author.py --calculate experiments/EXP-NNN-vN` to emit the expected structure from actual raw rows, then compare with lab's recorded outputs before attesting. |
| source artifact and input fixture | actual sanitized source and input snapshot (text formats), preserved in the same version folder, referenced by record. Source commit may refer to the original lab bundle; hash checks the supplied snapshot, not availability/authenticity of the original git repository. |
| `manifest.json` | all files except manifest listed by exact SHA-256. Record changes require new version. Run only after local privacy/license inspection; hash integrity is not authorship or independent verification. |

The `tools/author.py` code is the authoritative schema for the first decision-report format. It rejects unknown fields, malformed identities/URLs, duplicate rows, differing case populations, missing conditions/repeats, invalid file paths and symlinks, obvious secrets/private paths, unsupported numerical claims in narrative, metric disagreement, inconsistent status claims, legacy alteration, and invalid manifest hashes. Text metadata is not a substitute for human scientific judgment. Model-provided prose is confined to nonnumeric scope/limitations; computed tables and headline quantities come solely from rows. Existence and accuracy of the source, true freeze timing, and independent source reliability require separate review.

### Commands

```sh
python3 -m unittest discover -s tests -v
python3 tools/author.py --check
python3 tools/author.py --publish
python3 tools/author.py --stage _site
```

Run `--check` before commit. `--publish` writes only derived reports, catalog, homepage, release index and archive. `--stage` copies public allowlisted files and verified experiment bundles. Negative gate outcomes are retained; no automatic "passed" claim for simulations. Correct a previously released artifact using a higher revision and preserve earlier case-study folders. The live site links latest revisions and the research index records all previous revisions. The root historical EXP-001–030 are explicitly exempted from full raw-artifact requirements; frozen legacy records are checked against the reviewed archive manifest, not promoted.

The first schema covers matched binary outcome decisions and explicit abstention. Analytic probability calculations, free-form semantic scoring and different result types need a separately reviewed adapter and test suite. No unsupported experiments are silently published.

## Sources and technical standards
See [PAPER_SPEC.md](PAPER_SPEC.md) for the full human-authored standards and sources (ACM, IEEE, NeurIPS, ICML, ACM Artifact Review, SIGPLAN, Pineau, Peyton Jones, Widom, Zobel). The rules are enforced through the case-study contract, computed metrics, and a structured artifact checklist. Copilot profile format: [GitHub custom agents](https://docs.github.com/en/copilot/how-tos/copilot-on-github/customize-copilot/customize-cloud-agent/create-custom-agents). Custom instructions alone cannot guarantee compliance; the Actions gate is the enforcement mechanism.

### Typed recovery evidence extension (EXP-032 onward, when supplied)

For a stateful execution experiment, the decision-case labels measure agreement with the frozen expected disposition, not whether the actual side effect count was correct. A separate `recovery-v1` extension is mandatory for the EXP-032 design: `recovery-plan.json`, `recovery.jsonl`, `traces.jsonl`, and the frozen `fixtures.json`. The publisher matches every decision, effect row and submitted execution trace; checks frozen labels, counts actual sink rows, rejects duplicated sink identifiers, checks the final recorded decision and conflict response, and recomputes both decision and recovery metrics. A candidate that passes decision scoring but has extra/missing/unauthorized effects or misses a conflict can fail the combined gate. Existing decision-only releases remain unchanged. The publisher validates submitted traces and hashes; it does not independently execute the source or establish genuine external effects. Extra and missing effect counts are included in the generated report, and valid negative results remain publishable.
