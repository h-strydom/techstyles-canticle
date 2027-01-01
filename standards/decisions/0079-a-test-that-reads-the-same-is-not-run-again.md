# 0079: A test that reads the same is not run again

Status: accepted
Date: 2027-01-01

## Context

All checks before a push took 38 minutes, and 37 of them were the Python tests. Each push ran all of them, so a change of the Crucible waited for the tests of every mission. The owner asked to run only what a change can affect.

## Decision

- Each test file notes what it read while it ran: modules, data, listed folders, and files that it looked for and did not find. When it passes, the note is kept with the digest of each and with its coverage.
- Where a note fits the files of now, that test file is not run, and its coverage of then counts.
- A test that started another program may have read anything, so for it every file of the repository counts.
- The notes are in the folder of git that all worktrees share. What passed on a branch is not run again after a merge that changes nothing it read.
- GitHub has no notes, so it runs every test on both systems after each push.
- Eight test files run at once where the memory allows it, and no longer four.

We chose reading over a list of which package needs which, because a list is wrong as soon as a test opens a file elsewhere.

## Consequences

A change in a module that much imports still runs much. A test that only asks whether a file exists, and never opens it, does not see that file come or go; GitHub does. A test that sometimes fails shows itself less often here, so the run on GitHub has to be looked at.
