# F-0054: In Return of Rome the sight of a Wonder's foundation stayed black while a second trigger could take it away

- Status: proposed
- Confidence: very-low
- Game: return-of-rome 101.103.57257

## Evidence

Seen in matches of 2026-12-30, noted as [try 108](../../projects/ror-missions/tries.md).

In The Conquest of Nineveh with the mod of commit ef65ce5 the foundation stood and its site stayed black to 2:50. A trigger made Map Revealers when "a Wonder of his as a foundation, or a finished one" was in the area. A second one took them away when neither was, both said with "inverted". On the same day the suite's map "Wonder sight" showed that a condition for the state "foundation" does see it, by 0:05, and that one for a finished Wonder or one with no state does not. With the same revealers, made and taken away by the signals of the script instead, the site was light from 0:11 and stayed so.

So the revealers and their places are good. What is left is the conditions. The likeliest reading, **not shown**: "no foundation is there" holds although one is, the two triggers then make and take the revealers in turn, and the ground is never lit.

## Limits

One mission, one build. The inverted condition was not asked by itself. The suite's "Wonder sight" map was taken out, because its player could not lay a foundation.

## What we do

Where the place of a Wonder is not known, a trigger gives the sight on a positive condition for the foundation and nothing takes it away ([wonder_sight.py](../../projects/ror-missions/src/ror_missions/wonder_sight.py)).

## Rechecks
