# EXP-034 design history

The source docstrings and fixture constants are the frozen design, not this retrospective navigation note.

- Pilot freeze [4f4db64](https://github.com/wizzacx/outcome-lab/blob/4f4db6415cf353be23c3f54244a9c3f6ea0614f6/infrastructure/agency_pilot.py).
- [Actual pilot trace](../agency-pilot/trace-v1.json): both policies classified three cases correctly, but the buyer declined the corrupted case and hence the intended failure was untested. The case identifier leaked a fault clue.
- Blinded follow-up frozen [e641815](https://github.com/wizzacx/outcome-lab/blob/e64181525a6e26c68999b4f16646b4277266cb72/infrastructure/agency_blind.py): three named scenario types, three seeds, opaque IDs omitted from buyer prompt, actual service execution coverage checked.
- The [immutable evidence bundle](../../experiments/EXP-034-v1/) includes both traces, frozen sources, normalized outcomes and reproducibility metadata.
- [Generated case study](../../case-studies/EXP-034-v1/index.md).

The original seed-run captured genuine local Ollama responses. No real businesses, payments, or external actions. The publisher replays the recorded data and verifies model choices, task messages, budget gate and artifacts; it does not reproduce the model inference on GitHub.
