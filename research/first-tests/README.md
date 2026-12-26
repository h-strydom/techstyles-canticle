# first-tests

Turns the records of [EXP-20261225-05](../experiments/EXP-20261225-05-orders-from-outside-the-game/plan.md), [06](../experiments/EXP-20261225-06-an-army-at-a-palisade/plan.md) and [07](../experiments/EXP-20261225-07-stepping-back/plan.md) into the numbers that their plans ask for.

```
uv run first-tests orders   research/experiments/EXP-20261225-05-orders-from-outside-the-game speed-2.json speed-4.json speed-8.json
uv run first-tests palisade research/experiments/EXP-20261225-06-an-army-at-a-palisade speed-2.json speed-8.json
uv run first-tests stepping research/experiments/EXP-20261225-07-stepping-back speed-2.json speed-8.json
```

[EXP-20261225-14](../experiments/EXP-20261225-14-stepping-back-without-other-orders/plan.md) plays 07 again, and compares itself with it:

```
uv run first-tests stepping-alone research/experiments/EXP-20261225-14-stepping-back-without-other-orders speed-2.json speed-8.json --earlier research/experiments/EXP-20261225-07-stepping-back
```

[EXP-20261225-13](../experiments/EXP-20261225-13-stepping-back-from-more-enemies/plan.md) asks what the steps alone give, against 5 and against 8. For a trial, the same command prints the shots of B as a part of those of A:

```
uv run first-tests steps research/experiments/EXP-20261225-13-stepping-back-from-more-enemies speed-2.json speed-8.json
```

When a match of an experiment ended with `computer orders`, the verdict is undecided, whatever was played after it.

With the batches of the trials, `stepping` also compares their settings, and marks the best one among those that step back well.

It takes the matches of the named batches that are not void, and compares each raw file with the hash in its line. It prints the numbers of each match, whether the plan leaves the match out, and what the marks say. A match that is left out is played again in a batch of its own, whose name is then added.

It stops when a raw file is missing, cut or changed, and when the script did not come to its end.

A match in which no order from outside arrived does not count, unless the program outside says that it answered. `--outside FILE` gives what [orders](../../tools/orders/README.md) printed at its end.
