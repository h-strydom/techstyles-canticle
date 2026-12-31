# React, TypeScript and interface parts

The settings stand at the root: [tsconfig.json](../tsconfig.json), [.oxlintrc.json](../.oxlintrc.json) and [biome.json](../biome.json). Why these programs: [decision 0023](decisions/0023-typescript-with-react.md).

### UI-1

Buttons, menus, inputs and other controls come from the shared parts in `tools/interface/src/`. They are shared the first time, not the third. The raw elements are refused everywhere else, and so is a block that reacts to a click.

- Source: [forbid-elements](https://oxc.rs/docs/guide/usage/linter/rules/react/forbid-elements.html) for the method
- Mark: our own judgement
- Check: in place (`ts-lint`, `controls`). A reviewer looks for what gets past them, such as a tag that is put together from pieces or handed in from elsewhere, or a part of React reached with `Reflect.get`.

### UI-2

Every shared interface part has a page in the visible catalogue. A page that does not render fails. Shared are the parts of `tools/interface`, and those in the `src/parts/` of a project: what speaks the words of one project stands with it. The parts are what the `index.ts` beside them exports.

- Source: [Storybook, writing tests](https://storybook.js.org/docs/writing-tests)
- Mark: our own judgement
- Check: in place (`catalogue`) for a file of parts that its `index.ts` does not export, and for a missing `tests/catalogue.test.tsx`. That test compares what the list exports with the parts that the catalogue shows, and renders the page. A reviewer looks for a part that stands outside these folders, for a single export of a file that the list leaves out, for a test that compares too little, and whether an entry shows every state. `uv run catalogue` opens it.

### UI-3

Colours and sizes come from files of named values: `tools/interface/src/tokens.css`, and a project's own `src/tokens.css` for its look. Nothing else writes a colour or a length with a unit, and a screen sets no `style` on an element. Shares such as `%` and `fr` are free.

- Source: [Tailwind theme](https://tailwindcss.com/docs/theme) for one method
- Mark: our own judgement
- Check: in place (`tokens`, `ts-lint`). A reviewer looks for what gets past them, such as `element.style` in code or a spread of a value that holds a `style`.

### UI-4

Calculate a value while rendering when you can, and do not store it. Use an effect only to reach something outside React.

- Source: [You might not need an effect](https://react.dev/learn/you-might-not-need-an-effect), [Rules of React](https://react.dev/reference/rules)
- Mark: common practice
- Check: in place (`ts-lint`) for state that an effect sets and for the rules of hooks. A reviewer judges the rest.

### UI-5

TypeScript runs in `strict` mode with `noUncheckedIndexedAccess`. There is no `any`, and no value is claimed to have a type that was not checked.

- Source: [TypeScript options](https://www.typescriptlang.org/tsconfig/)
- Mark: common practice
- Check: in place (`typescript`, `ts-lint`)

### UI-6

A screen holds no rules of the game. It gets everything from the core through one typed file, `src/door.ts` of its package. Outside that file there is no call to the core or the network, nothing is kept in the browser, and no data file is imported.

- Source: none. The plan of Crucible asks for it.
- Mark: our own judgement
- Check: in place (`ts-lint`) for the ways out of a screen and the data files. A reviewer looks for rules that are calculated in a screen, and for a way out that is named only while running, such as with `Reflect.get`.

### UI-7

All TypeScript and CSS has one format and passes the linters. JavaScript and other kinds of interface files are refused.

- Source: [oxlint](https://oxc.rs/docs/guide/usage/linter), [Biome formatter](https://biomejs.dev/formatter/)
- Mark: common practice
- Check: in place (`ts-style`, `ts-lint`, `languages`)

### UI-8

No file and no export lies unused.

- Source: [knip](https://knip.dev/)
- Mark: our own judgement
- Check: in place (`ts-dependencies`)

### UI-9

A web page is only the frame of a program: an `index.html` in the `src/` of a package. It is one fixed page, in which only the title and the name of the script beside it are free. The builder, [Vite](https://vite.dev/), takes no settings file.

- Source: [Vite, index.html](https://vite.dev/guide/#index-html-and-project-root)
- Mark: our own judgement
- Check: in place (`pages`) for what a page holds, and the full run builds each page. A settings file of the builder is refused as for the other programs ([CHK-4](checks.md#chk-4)).

### UI-10

Screens are square and ordered: what belongs together shares its left and right edges, buttons of one kind have one width and height in every row, text stands in the middle of its button, and equal gaps come from named values. Measure the boxes; the eye is not enough.

- Source: the owner's wish, 2026-12-31
- Mark: our own judgement
- Check: reviewer

### UI-11

A screen states what a thing gives and does not argue for it: an upgrade or a piece shows its values, with no line on why it is worth having and no note beside them.

- Source: the owner's words, 2026-12-31: "we never need to justify an upgrade or piece, it's all factual just state the value"
- Mark: our own judgement
- Check: reviewer

### UI-12

How far something is in levels is shown as separate blocks, one for each level, filled up to the level reached (`Blocks`). A bar that fills without steps is for amounts, not for levels.

- Source: the owner's wish, 2026-12-31
- Mark: our own judgement
- Check: reviewer

### UI-13

What a thing gives is written with its number first: "+1 range: ...", "+25% training speed: Barracks", "-25% build time: Military Buildings". Who or what gets it is named by a group whose name leaves no doubt what is in it ("Military Units, except Siege"), by the name that the data has for the group where it has one.

- Source: the owner's wish, 2026-12-31
- Mark: our own judgement
- Check: reviewer
