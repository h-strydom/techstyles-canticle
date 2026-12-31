# research

**What we ask:** how much strength does a computer player that sees only what a player can see lose in situations it was never prepared for, on what, and why? The [sharper question](literature/question.md) says how we test it.

This folder holds what we ask, what we tried and what we know: questions, experiments, findings, playtest notes, literature and the thesis.

- **Belongs here:** written records and the analysis behind them.
- **Does not belong here:** recordings and raw logs ([RUN-8](../standards/experiments.md#run-8)), and code that a tool, project or the AI needs.
- **May use:** `tools/` and `ai/`, for analysis. No code imports from here ([LAY-1](../standards/layout.md#lay-1)).

| Folder | What is in it |
|---|---|
| [findings/](findings/README.md) | What we know, how to search it, and the current build |
| [literature/](literature/README.md) | What others know, the gap, and the sharper research question |
| [crucible-old-versions.md](crucible-old-versions.md) | What the older Crucible's stronger versions would need to be built again |
| [old-findings.md](old-findings.md) | The findings of the owner's older projects, sorted. Not checked unless a finding says so |
| [rediscovery.md](rediscovery.md) | Which old findings we test again, in which order, and what is missing for it |
| [scenario-editor.md](scenario-editor.md) | What to look at in the scenario editor of AoE2 DE, to compare it with Python |
| `experiments/` | A folder for each experiment, from the first one on |
| [first-tests/](first-tests/README.md) | The program that reads the records of the first three tests of a skill |
| `playtests/` | Notes of what a person saw, from the first one on |

Start with the [research cycle](../standards/research.md).
