# Contributing to Outcome Commons

We welcome reproducibility reports, prior-art corrections, falsifying examples and constructive design discussion through [GitHub Issues](https://github.com/wizzacx/outcome-lab/issues). The project is research, not a production network.

## Before proposing a change

1. Read the [mission and architecture](ARCHITECTURE.md) and [source ledger](knowledge/README.md).
2. Identify the component or acceptance gate your proposed work affects. Prefer an existing protocol, tool or paper when it can solve the problem.
3. Distinguish a hypothesis, an external source claim, an internal experimental finding and an independent reproduction.
4. If reporting an experiment, use [PAPER_SPEC.md](PAPER_SPEC.md) and the [artifact contract](TECHNICAL_AUTHOR.md). Preserve raw evidence and failure cases. Don't edit earlier immutable versions.

## Verification

Run the commands in [README.md](README.md). New experiments require a matching architecture entry and numerical claim check. A source claim requires its primary URL, revision, reviewed location, review depth, design impact and evidence boundary. CI catches missing references and mismatched numbers; humans must still review interpretation and scientific merit.

Do not post passwords, private keys, personal data, real commerce records, or private local archives. Use synthetic fixtures. If you propose source code, identify its origin and applicable license; original project software is under [Apache 2.0](LICENSE), with the scope and non-code reservations explained in [COPYRIGHT.md](COPYRIGHT.md). Third-party licenses and permissions remain in force.
