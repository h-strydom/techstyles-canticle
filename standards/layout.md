# Layout and dependencies

What belongs in each top folder is in that folder's README.

### LAY-1

`ai/` and `projects/` may use `tools/`. `tools/` never uses them. No code imports from `research/` or `checks/`. `cli/` may use `tools/` and `projects/`, and nothing imports from it ([decision 0043](decisions/0043-one-command-for-the-whole-repository.md)).

- Source: [import-linter, layers](https://import-linter.readthedocs.io/en/stable/contract_types/layers/) for the method. The split is ours: [decision 0001](decisions/0001-projects-pull-tools-follow.md).
- Mark: our own judgement
- Check: in place (`imports`) for Python and TypeScript: every file with an `import`, also tests. It cannot see a package that is loaded by a name in a string. It cannot judge a dynamic import whose name is only a variable, so the reviewer does.

### LAY-2

Projects never use each other. What two projects need moves to `tools/`.

- Source: [import-linter, independence](https://import-linter.readthedocs.io/en/stable/contract_types/independence/) for the method
- Mark: our own judgement
- Check: in place (`imports`) for Python and TypeScript, as in [LAY-1](#lay-1)

### LAY-3

`ai/` and `projects/` do not import each other. The first project that needs the brain brings a decision record on how it connects.

- Source: none
- Mark: our own judgement
- Check: in place (`imports`) for Python and TypeScript, as in [LAY-1](#lay-1)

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

Name a package after its subject, such as `scenarios`. Names such as `utils`, `helpers` and `common` are refused. A new top folder needs a decision record.

- Source: [Fowler, layering](https://martinfowler.com/bliki/PresentationDomainDataLayering.html)
- Mark: our own judgement
- Check: in place (`layout`) for the top folders and for folders with a refused name. A reviewer judges other names.

### LAY-7

A package declares every dependency it imports, and none it does not use.

- Source: [uv workspaces](https://docs.astral.sh/uv/concepts/projects/workspaces/) do not catch this for Python. [deptry](https://deptry.com/) does.
- Mark: common practice
- Check: in place (`dependencies`) for Python, with deptry. It looks at `src/`, not at what only the tests import. In place (`ts-dependencies`, `imports`) for TypeScript: each package is a folder with a `package.json`, names exact versions from the npm registry, and is imported by its name. A picture in `borrowed/game-art/` and a font in `borrowed/tex-gyre-pagella/` are in no package and are imported by their path.

### LAY-8

Return of Rome and AoE2 DE are separate targets. The README of each tool says which it supports.

- Source: none
- Mark: our own judgement
- Check: reviewer

### LAY-9

TypeScript files do not import each other in a circle.

- Source: [import/no-cycle](https://oxc.rs/docs/guide/usage/linter/rules/import/no-cycle.html)
- Mark: common practice
- Check: in place (`ts-lint`)
