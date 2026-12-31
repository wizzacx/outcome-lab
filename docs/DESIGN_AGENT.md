# Outcome Commons design agent

An independent repository-scoped design skill and read-only validation CLI.
No subscription, installed AI model, or cloud API is needed. Snapshot and static diagnostics use only Python's standard library. Full --check invokes the existing study validators, which may require the repository's pinned free dependencies. It complements rather than replaces the technical author.

## Use it

```sh
python3 tools/design_agent.py --snapshot
python3 tools/design_agent.py --check
python3 skills/outcome-commons-design/test_design_agent.py
```

Read or load `skills/outcome-commons-design/SKILL.md` in a compatible agent.
The repository agent `.github/agents/outcome-design.agent.md` specifies the
same policy for GitHub Copilot, if available under your existing account.
It does not require or purchase Copilot. These files are a project skill,
not an automatically registered global plugin.

The snapshot reads the generated site/research-snapshot.json and the acceptance dimensions in study-scope.json. research_portal.py --check verifies the generated snapshot against research-status.json, source records and archive inventory. The active/archive classifications and claim statuses are authoritative; do not demand every historical case link appear on the homepage.
The check diagnoses missing historical/versioned case routes, missing case
sources and snapshot hrefs, successor references, case sources, literal landing/archive links and fragments, image alt attributes and elementary HTML semantics. For module-driven React shells, hydrated headings, navigation and semantics require browser testing; a static parser does not reject them for missing rendered content. The known staging-only assets are checked at their actual
repository paths because the existing author stages them separately. It runs
the current research portal, author, knowledge, architecture, references and study scope
validators with their read-only --check flags. Run --check with the Python environment used for the research-author CI. Nonzero exit means review findings, including missing validator dependencies; scientific validity and visual accessibility cannot be guaranteed
by static checks. Read actual reports before quoting results; do not treat
the snapshot itself as scientific proof. Closure remains explicitly ineligible under this schema: open/not-demonstrated claims, bounded-local-only results, or incomplete acceptance coverage cannot support mission completion. A future independently verified evidence schema and reviewed acceptance gate are required, even if the open count reaches zero.

For an explicitly chosen **already installed, local** Ollama model, optionally
run `python3 tools/design_agent.py --critique-local qwen3.5:4b`. The command
only sends this public repository snapshot to the loopback Ollama server, and
checks the model inventory first. It does not pull a model, use a remote API,
consume a paid token budget, or edit files. The textual critique is advice,
not a scientific validation. Ollama availability and runtime depend on the
machine; the default works without it. No scheduler or background execution
is implied.

## Upstream examination and licensing (2026-12-31)

Verified actual Git HEAD commits using read-only `git ls-remote` and fetched
the named raw text and available license files into an isolated disposable
directory. These were inspected as reference data, not executed or activated.
The original project skill above was independently written; it does not
bundle, link or redistribute their scripts. There is no upstream plugin
installation in the repository or on the user's machine. In particular,
never activate an entire external plugin just to use a design idea: some have
hooks, downloads, deployment commands, or paid-provider options.

| Requested source | Inspected immutable revision and path | License observed | Adopted own approach / limitations |
|---|---|---|---|
| Anthropic frontend-design | [719bc4d…/skills/frontend-design/SKILL.md](https://github.com/anthropics/skills/blob/719bc4d770751e89b8937629f83a2f87bcdef070/skills/frontend-design/SKILL.md) | Associated LICENSE.txt Apache-2.0 | Subject-specific editorial typography and critique before building. |
| Taste design-taste-frontend | [033b4aa…/skills/taste-skill/SKILL.md](https://github.com/Leonxlnx/taste-skill/blob/033b4aa63209158a6a8dd90c8a20bc2e782efbca/skills/taste-skill/SKILL.md) | MIT | Brief-specific visual plan and responsive browser review. Requested named skill now resides in taste-skill folder; old path 404. Contains executable Stop hook; not activated. |
| Emil design engineering | [3ee2f06…/skills/emil-design-eng/SKILL.md](https://github.com/emilkowalski/skills/blob/3ee2f065beba5b627beba0217d79d17b9c2a8423/skills/emil-design-eng/SKILL.md) | MIT | Consider whether motion improves comprehension; review details, avoid generic animation. |
| Impeccable | [98b3a9d…/plugin/skills/impeccable/SKILL.md](https://github.com/pbakaus/impeccable/blob/98b3a9d307d5e2477bac5fba66b557c8728bf3ad/plugin/skills/impeccable/SKILL.md) | Apache-2.0 | Critique, distill, clarify, audit. Installer can create hooks or install globally; no installer execution. |
| Vercel web-design-guidelines | [18e8440…/skills/web-design-guidelines/SKILL.md](https://github.com/vercel-labs/agent-skills/blob/18e8440f8e9eebe072fe1617bf19af957e942a97/skills/web-design-guidelines/SKILL.md) | README declares MIT; root LICENSE returned 404 at inspected pin | Accessibility review and terse diagnostics. No redistribution of missing-license upstream material. Source guideline pin in upstream: [434b7f9…](https://github.com/vercel-labs/web-interface-guidelines/blob/434b7f91364665f2f733b310ec54809bf8f37937/command.md). |
| Anthropic skill-creator | [719bc4d…/skills/skill-creator/SKILL.md](https://github.com/anthropics/skills/blob/719bc4d770751e89b8937629f83a2f87bcdef070/skills/skill-creator/SKILL.md) | Associated LICENSE.txt Apache-2.0 | Focused trigger, executable validation and testable behavior. |
| Ponytail | [c018488…/AGENTS.md](https://github.com/DietrichGebert/ponytail/blob/c01848810e995f356b91dfcf5d1d24fa8c5dda67/AGENTS.md) | MIT | Reuse existing code, stdlib, smallest complete change. Marketplace/plugin can add hooks and affect GitHub workflows; not installed. |

The shadcn/ui [official component documentation](https://ui.shadcn.com/docs)
supports using actual open-code composable components when a compatible UI
framework already exists. The new research portal uses React and actual shadcn components for appropriate interactive UI; historic case pages remain static. Native HTML is not falsely represented as shadcn. Reuse the existing stack and preserve direct evidence URLs.

## Review workflow

A release needs more than a passing script: inspect the actual page in a
browser at four widths, test keyboard traversal, focus, reduced motion and
contrast, verify archive navigation and inspect the latest exact case
limitations. Record failures, corrections and unverified steps. Do not change
research results to satisfy appearance. Keep source references in the case
study archive and the landing page focused on the motive and current finding.
