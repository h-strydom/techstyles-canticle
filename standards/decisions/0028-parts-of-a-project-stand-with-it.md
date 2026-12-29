# 0028: The parts that speak a project's words stand with the project

Status: accepted
Date: 2026-12-29

## Context

The first shared parts held Crucible's modifiers, rewards and slots in `tools/`. A tool knows nothing about one project ([tools](../../tools/README.md)), and projects never use each other ([LAY-2](../layout.md#lay-2)).

## Decision

`projects/crucible/screens` is a package of its own with Crucible's parts, colours and catalogue entries. `tools/interface` keeps the parts that any screen needs. One catalogue page shows both, and the same checks hold for both ([UI-2](../react.md#ui-2), [UI-3](../react.md#ui-3)).

## Consequences

- A part that a second project needs moves to `tools/` and loses the first project's words.
- Each place has its own list of parts and its own test of the catalogue.
