# F-0024: AoE2Control 1.1.5 names two stances the wrong way round: units on stance 2 stand and shoot, and on stance 3 they do not attack

- Status: proposed
- Confidence: low
- Game: aoe2-de 101.103.57257

## Evidence

Seen twice in the owner's matches of 2026-12-17:

- Experiment 46: a group set to 2 for "no attack" shot. Set to 3 for "stand ground", it watched. Five villagers died in ten minutes beside 25 archers and skirmishers.
- Experiment 67: riders and militia had been given 3 by the library's name since experiment 61. They fought only when ordered.

Use the numbers and not the names. The match tool gives them as constants since its commit `18f9fad` of the same day: 2 for standing ground and 3 for no attack.

[Sorted here](../old-findings.md#experiments). SHA-256: `046-stay-on-his-gold.md` `0ec2637641f43778ab8dc78652948c74fe72953dabddadd5f9bebdf53fca0538`, `067-hitting-back.md` `f88cc70680d902f7f3cfe0ab1a746b092fb8721277310d2804ccedfad49d89d6`.

## Limits

Seen in play and not in a test made for it. Other versions of the library may differ. The build follows from the date: [builds](../old-findings.md#builds).

## Rechecks
