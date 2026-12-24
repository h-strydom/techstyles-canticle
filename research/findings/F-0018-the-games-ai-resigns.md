# F-0018: The game's own computer player resigns while it still has villagers and buildings

- Status: proposed
- Confidence: low
- Game: aoe2-de 101.103.57257

## Evidence

- On 2026-10-30 it resigned in a mission after one building of a camp fell. The mission ended early.
- On 2026-12-17 it lost seven recorded matches on Hardest, all by resigning (experiment 57). It still had 15 to 54 villagers, and 29 to 71 buildings with its farms. The page says that it resigned. Page: `057-from-outside.md`, SHA-256 `ca50e11761954fa7b3924e308d4e93f21b4a16ae8ebcdd1b29db2b49f0f81ab2`. Log: `20261217-140333.jsonl`, SHA-256 `3c7ef45a04c4b1b8e9454af0109ee3eed31a6f94070effcfe3d67776891cd73c`.

Source: fact 139 in `engine-facts.md` of the old mission editor (SHA-256 `5f8a524fd022c3215fe83b4a8c82bf9b915e0da3d432f81db9d6348817eeea20`), [sorted here](../old-findings.md#players-and-victory).

## Limits

This was seen from outside. When it resigns is not known, and we do not look it up ([OPP-2](../../standards/opponents.md#opp-2)). The first case was on an older build, and Return of Rome was not tested. The seven matches are all on Arabia.

## Rechecks
