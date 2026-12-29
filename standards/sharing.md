# Sharing and splitting code

Interface parts have a stricter rule: [UI-1](react.md#ui-1).

### SHA-1

A second copy is fine. A third is shared, or carries a comment that says why not.

- Source: [Metz, the wrong abstraction](https://sandimetz.com/blog/2016/1/20/the-wrong-abstraction): a bad shared part costs more than a copy
- Mark: our own judgement
- Check: in place (`copies`) for Python, Lua, TypeScript and CSS, from 50 tokens and 5 lines, with [jscpd](https://github.com/kucherenko/jscpd). It finds copied text, not the same idea written again. That part is [REV-2](review.md#rev-2).

### SHA-2

Code that must change together is shared at once. Examples: a file format, a protocol, a validation.

- Source: [Juergens et al.](https://arxiv.org/pdf/1701.05472): in five systems, nearly half of the accidental differences between copies led to a fault
- Mark: our own judgement
- Check: reviewer

### SHA-3

When one caller needs a shared function to behave differently, do not add a switch. Write a second function, or split the shared one.

- Source: [Metz, the wrong abstraction](https://sandimetz.com/blog/2016/1/20/the-wrong-abstraction)
- Mark: our own judgement
- Check: reviewer

### SHA-4

When a shared part replaces a raw call, the raw call is banned. The error message names the shared part.

- Source: [clippy configuration](https://doc.rust-lang.org/clippy/lint_configuration.html), [ESLint no-restricted-imports](https://eslint.org/docs/latest/rules/no-restricted-imports)
- Mark: our own judgement
- Check: reviewer. The first shared part that replaces a raw call adds the ban to the linter of its language.
