# 0004: Other people's AIs are opponents only

Status: accepted
Date: 2026-12-24

## Context

In earlier work the game's own AI kept pulling our design in its direction. The research also has to show that our AI is our own work. Several older repositories held AIs from other people without a clear licence.

## Decision

The game's own AI, Naga, Bright Spark and other people's AIs are used as opponents and for nothing else. Agents do not open their files. Zeus, an earlier copy of the game's own AI, is retired.

Older findings are checked for this influence before they come into the register.

## Consequences

- We solve again some problems that others have solved.
- We can say which inputs our AI had. We cannot say that the language model never met these AIs in its training, and the thesis says so.
- Rules: [OPP-1](../opponents.md#opp-1) to [OPP-4](../opponents.md#opp-4).
