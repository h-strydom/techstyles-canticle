# Standards

The rules of this repository. Each rule has an id, one place, and four parts:

- **The rule**, in plain words.
- **Source**: where it comes from. "None" means we chose it without one.
- **Mark**: how sure we are.
- **Check**: what fails when the rule is broken.

## Marks

| Mark | Meaning |
|---|---|
| proven | A study measured it, or a calculation shows it |
| common practice | Official documentation or a recognised author says to do it |
| our own judgement | We chose it. A source may support the direction, but not the exact rule |

## Checks

| Check | Meaning |
|---|---|
| in place | A check does it today. Its name follows |
| locked | No file of this language is accepted. The first package brings this check and opens the language |
| planned (#4065) | It comes with the findings register and the experiment records |
| reviewer | No tool can check it, or none is planned. A reviewer asks |

The checks are in [checks/](../checks/). Until #4065 is done, a reviewer checks its planned rules too.

## Files

| File | Ids | About |
|---|---|---|
| [layout.md](layout.md) | LAY | Folders and what may use what |
| [sharing.md](sharing.md) | SHA | When to copy, share or split code |
| [size.md](size.md) | SIZ | How large files and functions may become |
| [checks.md](checks.md) | CHK | The check command, hooks and exceptions |
| [python.md](python.md) | PY | Python |
| [rust.md](rust.md) | RS | Rust |
| [react.md](react.md) | UI | React, TypeScript and interface parts |
| [commits.md](commits.md) | COM | Commits, branches and what may be public |
| [tests.md](tests.md) | TST | Tests |
| [review.md](review.md) | REV | Review, and what proves each kind of work |
| [research.md](research.md) | RES | The research cycle |
| [experiments.md](experiments.md) | RUN | Plans, matches and results |
| [findings.md](findings.md) | FND | What we know, and how sure we are |
| [opponents.md](opponents.md) | OPP | Other people's AIs, and staying independent |
| [borrowed.md](borrowed.md) | BOR | Files that come from elsewhere |
| [decisions.md](decisions.md) | DEC | Decision records |
| [writing.md](writing.md) | WRI | How we write, and how rules are written |

Forms to copy are in [templates/](templates/). Decisions already taken are in [decisions/](decisions/).
