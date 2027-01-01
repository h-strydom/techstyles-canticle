# 0078: Every upgrade is sold, and achievements are accepted

Status: accepted
Date: 2027-01-01

## Context

The stores sold only what a match had shown, so most of the owner's list could not be bought, and some masteries were missing. An achievement came by itself and was played past: "otherwise you never know they were even there". Those of the harder rows could be had against the easiest enemy.

## Decision

- The owner asked for all upgrades and their masteries. Both stores sell everything that a battle can be given, whether a match has shown it or not. `seen` still names the proof.
- Old Soldiers stays out: only the script of a computer player could make an ally stronger.
- An achievement that was met waits, lit, until a click accepts it, and its buff works from then on. This supersedes the last line of [0077](0077-crucible-a-feat-pays-when-it-is-claimed.md).
- Each row of achievements counts only battles of its difficulty or a harder one: any, Moderate, Hard, Extreme.

## Consequences

An upgrade can turn out not to work in the game, and is then a bug to mend. A save from before accepts its achievements once more, and loses those of the harder rows that were won on an easy enemy.
