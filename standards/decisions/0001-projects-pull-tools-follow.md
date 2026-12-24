# 0001: Projects pull, tools follow

Status: accepted
Date: 2026-12-24

## Context

Earlier work was spread over several repositories. The same parts were built again in each one. Tools and projects need each other, so building all tools first would mean guessing.

## Decision

One repository holds shared tools, the AI, the projects and the research. One project leads at a time, and a tool grows only when that project needs it.

The order is: the AoE1 DE campaigns in Return of Rome, then Crucible. Research on the AI runs beside both.

Pieces of the old repositories come in one at a time, when a project needs them.

## Consequences

- Every tool has a real user from its first day.
- A tool may lack features that a later project needs. They are added then.
- Use goes one way, from projects to tools: [LAY-1](../layout.md#lay-1), [LAY-2](../layout.md#lay-2), [LAY-5](../layout.md#lay-5).
