# F-0026: AoE2ScenarioParser reads a stored effect quantity of 0 on a fractional attribute as -1, and writes -1 when the scenario is saved again

- Status: proposed
- Confidence: low
- Game: none

## Evidence

Tested on 2026-12-25 with versions 0.9.8 and 0.9.9, on an empty scenario with one Modify Attribute effect that sets the work rate to 0:

| Step | `quantity` | `quantity_float` |
|---|---|---|
| Written the first time | -1 | 0.0 |
| Read by the parser | -1 | |
| Written again | -1 | -1.0 |

The old mission editor found it on 2026-11-09 in the source of 0.9.8: `quantity = _quantity_float or quantity`, where 0.0 counts as nothing.

Source: fact 168 in `engine-facts.md` of the old mission editor (SHA-256 `5f8a524fd022c3215fe83b4a8c82bf9b915e0da3d432f81db9d6348817eeea20`), [sorted here](../old-findings.md#known-parser-issue-aoe2scenarioparser-098).

## Limits

One attribute. A scenario that is built in one go is not harmed.

## Rechecks
