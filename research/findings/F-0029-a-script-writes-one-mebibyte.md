# F-0029: A file that a script in the game writes stops growing at 1 MiB, and the match goes on without a message

- Status: current
- Confidence: very-low
- Game: aoe2-de 101.103.57257

## Evidence

Seen once, in [match 2 of a batch](../experiments/EXP-20261225-03-a-batch-without-a-person/results.md) on 2026-12-25. The script opened its file to add to it, wrote a record and closed it, in every game second. The file stopped at 1,048,574 bytes, two below 1 MiB, in the middle of a record. Second 3766 is the last one that is whole. The recording goes on to second 4779, where a player resigned.

Every value has 4 bytes, and strings of another length stand at the start. That explains why two bytes were left.

## Limits

One file in one match. The other files so far were smaller, up to 970,854 bytes. Whether a script can go on in a second file, or by starting the file again, was not tested. Nor was Return of Rome.

## Rechecks
