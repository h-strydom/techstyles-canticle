# 0003: The brain is apart from the game connection

Status: accepted
Date: 2026-12-24

## Context

The AI must play by what a human can see and do. Matches are slow, so testing only in the game would take too long. The way to connect to the game may change. Writing our own connection now would mean guessing what the AI needs.

## Decision

The brain never talks to the game. It receives what a player could see and returns orders. The connection is a separate, replaceable part. AoE2Control is the first one. We write our own only when the needs of the AI have given us its specification.

The AI gets no hidden information and no free resources. Fast actions are accepted. A mission may give it a stronger start, because that is the design of the mission.

## Consequences

- A saved situation can be answered without the game, in milliseconds, and can run as a test.
- Changing the connection does not change the brain.
- The connection must hide what a player could not see.
- The missions for Return of Rome use only scripting inside the game, so that they run with nothing installed. They do not use the brain.
- Rule: [LAY-4](../layout.md#lay-4).
