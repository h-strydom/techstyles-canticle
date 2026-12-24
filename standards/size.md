# Size

**The numbers here are our own judgement.** No research supports a particular limit. [One study of three systems](https://www.ehealthinformation.ca/web/default/files/wp-files/1074.pdf) found that faults rise steadily with size, with no point where they jump. [ESLint](https://eslint.org/docs/latest/rules/max-lines) also says there is no objective maximum. We set limits because unlimited growth has already hurt us.

### SIZ-1

A file has at most 500 lines, a test file 800. Blank lines and comments do not count.

- Source: [ESLint max-lines](https://eslint.org/docs/latest/rules/max-lines) reports advice from 100 to 500
- Mark: our own judgement
- Check: in place (`size`)

### SIZ-2

A function has at most 50 statements in Python, 100 lines in Rust, 80 lines in TypeScript.

- Source: defaults of [ruff](https://docs.astral.sh/ruff/settings/) and [clippy](https://doc.rust-lang.org/clippy/lint_configuration.html). The TypeScript number is ours.
- Mark: our own judgement
- Check: in place (`python-style`) for Python. No Rust or TypeScript file is accepted yet.

### SIZ-3

A Python or TypeScript function has a cyclomatic complexity of at most 10. That is about the number of paths through it.

- Source: default of [ruff](https://docs.astral.sh/ruff/settings/)
- Mark: our own judgement
- Check: in place (`python-style`) for Python. No TypeScript file is accepted yet.

### SIZ-4

Generated files, lock files, borrowed files and game script files are exempt. One list names their paths. Any other exception follows [CHK-4](checks.md#chk-4).

- Source: none
- Mark: our own judgement
- Check: in place (`size`). The list is in [settings.py](../checks/src/checks/settings.py). The first generated file adds its path.
