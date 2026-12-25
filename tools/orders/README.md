# orders

Hands the orders of a program outside to a script inside the running game, through two files.

- **Supports:** AoE2 DE. Not Return of Rome.
- **Belongs here:** the way between the game and a program outside.
- **Does not belong here:** how an AI decides. For now the program only answers the test [EXP-20261225-05](../../research/experiments/EXP-20261225-05-orders-from-outside-the-game/plan.md): it sends a scout 3 tiles away. When that test passes, a decision record says how a brain is connected.

## Use

`uv run orders --think 50`, before the match starts. It needs the [local settings](../matches/README.md#setting-it-up) of the match runner, and Python on the computer of the game. It ends by itself four minutes after the last match, or after `--seconds`, and prints how much it read, and how many orders it sent in each match. Keep that output for the reader.

## How it works

1. The script begins its file again in each run, and writes a state: the mark of the match, a number, the time, the order that it waits for, and 8 numbers for each object.
2. [courier.py](src/orders/courier.py) reads it, thinks for the time that `--think` says, writes the answer under another name and renames it. A script never sees half of it.
3. The script opens `canticle-orders` in each run. It takes only an answer with the mark of this match and the number of a state that it wrote.

`courier.py` is sent to the computer of the game when it starts, and nothing stays there. So it imports nothing of ours.
