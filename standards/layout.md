# Layout and dependencies

What belongs in each top folder is in that folder's README.

### LAY-1

`ai/` and `projects/` may use `tools/`. `tools/` never uses them. No code imports from `research/`.

- Source: [import-linter, layers](https://import-linter.readthedocs.io/en/stable/contract_types/layers/) for the method. The split is ours: [decision 0001](decisions/0001-projects-pull-tools-follow.md).
- Mark: our own judgement
- Check: planned (#4062)

### LAY-2

Projects never use each other. What two projects need moves to `tools/`.

- Source: [import-linter, independence](https://import-linter.readthedocs.io/en/stable/contract_types/independence/) for the method
- Mark: our own judgement
- Check: planned (#4062)

### LAY-3

`ai/` and `projects/` do not import each other. The first project that needs the brain brings a decision record on how it connects.

- Source: none
- Mark: our own judgement
- Check: planned (#4062)

### LAY-4

The brain in `ai/` receives only what a player could see, and returns orders. Only the game connection in `tools/` talks to the game.

- Source: none. See [decision 0003](decisions/0003-brain-apart-from-the-game.md).
- Mark: our own judgement
- Check: reviewer

### LAY-5

One project leads at a time. A tool grows only when that project needs it today.

- Source: none. See [decision 0001](decisions/0001-projects-pull-tools-follow.md).
- Mark: our own judgement
- Check: reviewer

### LAY-6

Name a package after its subject, such as `scenarios`. Names such as `utils`, `helpers` and `common` are refused.

- Source: [Fowler, layering](https://martinfowler.com/bliki/PresentationDomainDataLayering.html)
- Mark: our own judgement
- Check: planned (#4062)

### LAY-7

A package declares every dependency it imports, and none it does not use.

- Source: [uv workspaces](https://docs.astral.sh/uv/concepts/projects/workspaces/) do not catch this for Python. [deptry](https://deptry.com/) does.
- Mark: common practice
- Check: planned (#4062)

### LAY-8

Return of Rome and AoE2 DE are separate targets. The README of each tool says which it supports.

- Source: none
- Mark: our own judgement
- Check: reviewer
