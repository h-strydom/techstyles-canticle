# 0005: The checks are apart, and run with uv

Status: proposed
Date: 2026-12-24

## Context

One command must run every check with the same answer on Windows and Linux ([CHK-1](../checks.md#chk-1)). The owner has Windows, VS Code and uv, and should not have to install more before there is an interface.

The checks need a home. `tools/` holds parts that projects use, and a tool grows only when a project needs it. No project uses the checks, and the checks look at `tools/` too.

For the command there were two options: [just](https://just.systems/), which starts recipes, or a small Python program that uv installs.

## Decision

- The checks are in a new top folder, `checks/`. Nothing may import from it, and it imports nothing of ours.
- The command is `uv run check`. Just would be one more program, and it needs a shell that differs between the two systems.
- The hooks are in `checks/hooks/`. Each has one line that starts the command. Git brings the shell for them, also on Windows. `uv run check --setup` sets them up.
- The quick run writes the staged files to a temporary folder and checks those. So it judges what will be committed, not what is open in the editor.
- The full run looks at the files as they are, and at every commit. A secret that a later commit removed would still be published.
- Changed lines are compared with the place where the branch left `main`. On `main` itself, they are compared with the commit before the last merge.
- A language without checks is refused. So Rust and TypeScript have no settings now, and no gap later.
- Game scripts (PER, XS, RMS and Lua) are accepted. The checks for folders, private details, secrets and commits apply to them. They have no size limit. Only Lua is searched for copies, because the others have no functions to share or are written as long lists of rules.

## Consequences

- A copy needs only git and uv. The first run downloads about 150 MB.
- Reading every commit gets slower as the history grows. It takes less than a second now.
- A rule that is broken in a published commit cannot be repaired, because [COM-5](../commits.md#com-5) forbids it. The gate then stays red until a new decision says how to accept that commit.
- Windows has not run this yet. The GitHub workflow does that at the owner's first push.
