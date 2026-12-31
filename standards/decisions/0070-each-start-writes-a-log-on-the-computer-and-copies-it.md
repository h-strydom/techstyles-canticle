# 0070: Each start writes a log on the computer, and copies it from there

Status: accepted
Date: 2026-12-31

## Context

A fault on the owner's computer could only be found by asking him to run a command and send what it printed. He asked for logs of the Crucible and of `canticle`, in the repository by default and in a folder of his choice, such as a drive of his network, which may be off or slow.

## Decision

- A small package of our own, `tools/logbook`, on Python's `logging`, with no new dependency. One file for each start.
- A program writes on the computer only. A daemon thread copies to the chosen folder, so no start, click or end waits for that folder for more than the 1.5 seconds that the last copy gets.
- The chosen folder stands in one file in the player's own folder, not in the repository.
- Each place keeps 50 starts or 200 MB. Only names that the programs gave are removed.
- Logs never go into git. The programs have no passwords or keys, and the logs do hold folder names.

## Consequences

A copy can be behind the log by a few seconds, and by a whole run when the folder was away. A program that is killed leaves no `end` line.
