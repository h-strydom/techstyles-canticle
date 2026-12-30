# 0040: A published campaign is played online

Status: accepted
Date: 2026-12-30

## Context

Reign of the Hittites is published on the official mod site. `git take` installed it as a local mod too ([0020](0020-git-take-installs.md)), so a subscriber saw it twice. The owner wants to go on with the online version, and to be told at the take, not to have something removed for him.

## Decision

- The published campaigns are data: `ror_missions/live.json`, one entry each with the campaign, the number on the mod site, the title and the address.
- `git take`, and an install without `--only`, neither build nor update them.
- Nothing is removed by itself. While a local copy is there, the last lines of each take say so, with the command that removes it.
- Without a local copy and without a subscription, one line gives the address.
- `install --only` still installs one, for a version that is not published yet.

## Consequences

- A local copy of a published campaign grows old until the owner removes it.
- A player of the online version gets a change only when the mod is published again. The news says so beside the campaign.
- The game shows a subscribed mod as `mods/subscribed/<number>_<title>`. Only the number is used.
