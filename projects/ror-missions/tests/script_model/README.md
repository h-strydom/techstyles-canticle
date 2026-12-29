# A model that runs the opponents' scripts

`tests/test_script_model.py` runs the rules of every opponent's `.per` script, pass after pass, for 40 minutes of game
time, with men who have a place, a kind and a mark. It finds waves that never leave or stop, guards who are taken or
never called back, orders that cancel each other and marks that are lost. It is no proof of what the game does (#4318).

```
uv run pytest tests/test_script_model.py                                      # four processes
SCRIPT_MODEL_PROCESSES=3 uv run pytest tests/test_script_model.py -k guards
```

| File | Job |
|---|---|
| `script.py`, `facts.py`, `actions.py`, `searches.py` | Read a script and turn its facts and actions into functions |
| `state.py`, `men.py`, `kinds.py`, `model.py` | What a running script holds, the men, and the passes |
| `opponents.py` | Script, start objects and settings of one opponent |
| `play.py`, `judge.py`, `run.py` | Play him, hold it against his settings, in all the ways he is judged |
| `places.py` | The gather places of the trained on the start map |
| `unjudged.py` | What the model cannot judge, with the reason, and the words that it leaves out |

## What it asks

On Easy, Moderate and Hard, and once more on Hard with both open assumptions switched.

| Check | Fault |
|---|---|
| first | The first wave, landing or raid leaves more than 4 s early or 60 s late |
| goes on | No group for longer than his pause and 15 minutes, though he still has men to send. Not for one who follows a thing |
| size | More than his settings allow (twice on Hard, 40 at most), or a raid with fewer than his first size |
| calm | Somebody leaves who attacks nobody, or before the trigger of his war, his town or the taken thing |
| guards | At minute 10, 20 or 30 fewer of the stated number are at home, at what they guard when that is a thing |
| called | One put 20 tiles off at minute 27 gets no order |
| to and fro | Between minutes 10 and 20 a man at home is sent four times back to where he was just called from |
| hero | A hero leaves with a group |
| orders | Two rules of one pass send one man to different places |
| mark | A man of a group that left has no mark three passes later |
| from nobody | With no soldier at the start, and 0 read for no mark, no wave ever leaves |
| gather places | On closed ground, beside a farm, wall, gate or building, in a doorway, or across water |

The triggers that start a war, a town or a taken thing are sent at minute 5. A thing that is followed is taken from him
then.

## What the model assumes

| In the model | Rests on |
|---|---|
| `up-create-group 0 0` takes what the search holds, 40 at the most | F-0046. That 40 is the limit is a reading there |
| A man left out of a group made anew keeps his mark. Taken off, or never given, it reads -2 | F-0052. Switched: reads 0 |
| A count of one id holds its whole upgrade line, a search only that id | F-0048 |
| A new group has a size, members and marks to give only in the next pass | Assumption (comments in our scripts). Switched: at once |
| Making a group anew leaves the old one counted until the next pass; `up-reset-group` empties it at once | Assumption |
| `up-get-search-state` writes four numbers, and the third is that of the others | Assumption, from how our scripts use it |
| Our own are found oldest first. A search keeps what it holds from rule to rule until a reset | Assumption (comments in `waves.py` and `mixing.py`) |
| Division rounds, a half to the even number | A comment in `surplus.py`. The half is not known |
| A pass takes 2 seconds, a man walks a tile in a second, straight, over water and through walls | Assumption |
| Every 20 seconds one of each unit can be trained, at its building; he walks to the gather point set there | Assumption |
| A hero is a man on foot when his name is no unit | Assumption |
| The person is one spot where the first wave is sent. It shows buildings, villagers, ships, a Dock and soldiers | Assumption |
| A fighter within 8 tiles of that spot dies after 90 seconds on average, the same ones in every run | Assumption |

F-0046, F-0048 and F-0052 are proposed, with low confidence.

Left out: fights away from the person, ways, prices and stocks (always 500), villagers (always 20), room for people,
buildings, research, ages. A fact that the model does not know is never true and an action does nothing. The test fails
on a new such word until it is in `unjudged.LEFT_OUT` or in the model.

## Against what was seen in the game

Each build of the version that was played, on Hard. A wave is `minute x size`.

| Mission | Seen | In the model | Verdict |
|---|---|---|---|
| Acropolis, 716 | 5, 8, 11, 14, 16, 16 from 4:12 to 19:04 | the same sizes from 3:46 to 18:14 | Right within a minute |
| Acropolis, 704 | 3:50x5, 8:20x8, no third by 10:00 | 3:46x5, 6:18x8, 10:50x11 | The second is 2 minutes early |
| Ionia, 704 | Pirates 6:00x3, 8:40x4; Luwians 11:15x3 | 6:00x3, 9:18x4; 11:16x3 | Right within 40 seconds |
| Ionia, 716 | Pirates 3 to 8 about every 3 minutes; Luwians 3 to 7 from 11:17 | every 2.5 minutes; the same from 11:16 | Right |
| Raid on Babylon, 577dfbe | first raid of 3 at 25:01 | 25:00x3 | Right |
| Kadesh, a771f63 | Ramesses every 3 to 4 minutes: 15, 17, 24 up to 38 until 39:30 | every 3.5 minutes: 15, 17, 19 up to 21 until 39:32 | Times right, later waves too small |
| Kadesh, a771f63 | red 9 to 12 every 4 to 5 minutes | 8 to 12 every 4 to 7 minutes | Roughly right |
| Siege in Canaan, 704 | 8, 10, 12, 14, 16 from 9:20 to 19:45, then 19 at 24:15 and 28:25 | 9:00x8, 12:08x10, 15:56x12, 20:28x19, then 25 to 32 | Wrong after minute 12: too slow, then too large |
| Naval Warfare, 704 | 7:35x3, 12:50x4, no third by 17:41 | 7:30x3, 10:48x4, 14:06x5 | Wrong after the first: ships come too often |
| Alexander the Great, 716 | a guard at the Wonder left with a wave | guards gone by minute 30 | Agrees; its wave times were not noted |

So the minutes of first waves can be trusted, and sizes and later pauses of a town that grows rich cannot: the model
has no prices and no stocks.
