# 0023: TypeScript with React, under checks of its own

Status: accepted
Date: 2026-12-28

## Context

Crucible has screens ([decision 0021](0021-one-executable-with-a-core-in-python.md)). The old version had an interface that the owner liked, "but it was horribly inconsistent". So TypeScript comes in only with checks as strict as those for Python. The command stays `uv run check` on Windows and Linux, and a second person needs only git and uv.

## Decision

Screens are written in TypeScript with React. Plain JavaScript is refused.

**Node.js comes from PyPI** ([nodejs-wheel-binaries](https://github.com/njzjz/nodejs-wheel), MIT, Node 24). basedpyright already brought it, and `uv.lock` fixes it. npm, inside it, installs what `package-lock.json` names, with `npm ci --ignore-scripts`. The check does that when the package files changed.

| Program | Licence | For |
|---|---|---|
| [TypeScript](https://www.typescriptlang.org/) 7 | Apache-2.0 | Types |
| [oxlint](https://oxc.rs/docs/guide/usage/linter) with [tsgolint](https://github.com/oxc-project/tsgolint) | MIT | The rules, also those that need types: no `any`, complexity, length of functions, raw elements, circles of imports, rules of React |
| [Biome](https://biomejs.dev/) | MIT or Apache-2.0 | Format of TypeScript and CSS, errors in CSS |
| [Vitest](https://vitest.dev/) with its coverage | MIT | Tests, and which changed lines they run |
| [knip](https://knip.dev/) | ISC | Unused files, exports and dependencies, and imports that nobody declared |

Our own, in Python: the named colours and sizes, the direction of imports, the comments that switch a tool off, and what a `package.json` may hold.

Not taken:

- **ESLint with typescript-eslint** (MIT). It has the most rules. Its type rules do not work with TypeScript 7 (they ask for a version below 6.1), it is much slower, and React, imports and limits need more packages.
- **Biome as the only linter.** It counts cognitive complexity, not the cyclomatic one of [SIZ-3](../size.md#siz-3), and it knows fewer rules on types.
- **Prettier** (MIT). Biome formats the same files and also reads CSS.
- **oxfmt** (MIT). It was below version 1.0.
- **Stylelint** (MIT). The one rule we need, values only from the named ones, is another package on top, and is a short check of ours.
- **pnpm, Bun.** Each is one more program to fetch.

The rules of the game stay out of screens by a simple border: only `src/door.ts` of an app may call the core. A check cannot tell a rule from other arithmetic, so a reviewer looks for that.

## Consequences

- The first run with TypeScript fills `node_modules/` with about 250 MB and needs the network.
- A change without TypeScript pays nothing but the tests of these checks: they do nothing while there is no such file.
- An upgrade is a commit that changes `package-lock.json`. The examples show whether each rule still works. oxlint and tsgolint are young and change often.
- The quick run has no rules that need types, because the copy of the staged files has no installed types. The full run and the push have them.
- A web page (`index.html`) and the program that builds the screens are still refused. The first screen brings them with their checks, as it does the catalogue of [UI-2](../react.md#ui-2) and tests that press a button in a page.
