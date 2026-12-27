# F-0046: In Return of Rome `up-create-group` takes the number of the goal as the count of the group, and not what stands in the goal

- Status: proposed
- Confidence: low
- Game: return-of-rome 101.103.57257

## Evidence

Seen on 2026-12-27 in the test `landing, again and again` of the [suite](../../projects/ror-missions/tries.md), two runs at normal speed on Hard. The script finds a Stone Thrower and 8 Clubmen, and the goal with the size of the landing holds 5.

| Script | Who went aboard |
|---|---|
| `(up-create-group 0 gl-landing-size c: landing)`, and the goal has the number 3 | 3, then 3, then 3 |
| `(up-remove-objects search-local -1 g:>= gl-landing-size)` and then `(up-create-group 0 0 c: landing)` | 5, then 4 |

Before that, the same command with goal 103 gave no group at all, and with goal 37 it gave one. That fits: 103 is more than the 40 that a group holds.

[The public list of commands](https://airef.github.io/commands/commands-details.html) says that the goal holds the count. Its list of faults has a report of 2024 that the command works only with 0 for both numbers.

**What to do instead:** cut the list of the search by its index, and give 0 and 0, which takes all that are left. The tests of `ror-missions` refuse every other form in our scripts.

## Limits

One goal number was seen to give its own number as the count. That 40 is the limit is our reading of the two older observations. The first number of the command, where the group begins, was not tried. AoE2 DE was not tried.

## Rechecks
