# Checks and hooks

### CHK-1

One command runs every check. It gives the same answer on Windows and Linux.

- Source: [Fowler, continuous integration](https://martinfowler.com/articles/continuousIntegration.html)
- Mark: common practice
- Check: planned (#4062)

### CHK-2

The quick checks run before each commit, in about 10 seconds. All checks run before work reaches the owner's copy, in about 10 minutes. Slow checks run at night.

- Source: [Fowler](https://martinfowler.com/articles/continuousIntegration.html) for the 10 minutes and the later stage. The 10 seconds are ours.
- Mark: common practice
- Check: planned (#4062). [Git lets anyone skip a commit hook](https://git-scm.com/docs/githooks), so the full run decides.

### CHK-3

Prototypes follow the same rules as finished code.

- Source: none
- Mark: our own judgement
- Check: planned (#4062)

### CHK-4

An exception stands next to the code it covers, names one rule and gives a reason. An exception that is no longer needed is removed.

- Source: [ruff](https://docs.astral.sh/ruff/linter/) can report unused exceptions
- Mark: our own judgement
- Check: planned (#4062)

### CHK-5

Every check has an example that breaks its rule, and a test that shows the example is refused.

- Source: none
- Mark: our own judgement
- Check: planned (#4062)

### CHK-6

The owner reviews the rules after the first mission port. A rule that caught nothing and cost time is removed.

- Source: none
- Mark: our own judgement
- Check: reviewer
