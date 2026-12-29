# interface

The shared parts of our screens, in React and TypeScript, and their catalogue. The look is a warm parchment, for Age of Empires II: Definitive Edition. What speaks the words of one project stands with that project, such as [Crucible's parts](../../projects/crucible/screens/README.md).

- **Belongs here:** a part that a screen of the leading project needs today, its place in the catalogue, and the named colours and sizes.
- **Does not belong here:** a finished screen, a rule of a game, or data of a game. A part gets its names, numbers and pictures from whoever uses it.
- **May use:** other tools, and the pictures in `borrowed/game-art/`.

## See the parts

```
uv run catalogue
```

It opens in the browser and reloads when a file changes. Ctrl+C stops it. The page holds the shared parts and those of the project.

## Use them

Import from `interface`, and `interface/base.css` once in the program. The window must know CSS anchor positioning, which the web view of Windows does ([decision 0021](../../standards/decisions/0021-one-executable-with-a-core-in-python.md)).

A part keeps its size when its content changes. A new word that can change goes through `Steady`, and a new length or colour gets a name in [tokens.css](src/tokens.css). Something that is only read goes through `Hint`, which has no stop of its own inside a card that is picked.

A new part is exported in [src/index.ts](src/index.ts) and gets an entry in [src/catalogue](src/catalogue/), or its test fails ([UI-2](../../standards/react.md#ui-2)).

## Tests

The tests press the parts in [happy-dom](https://github.com/capricorn86/happy-dom), a page in memory. It is one package and needs no browser, so git and uv are still all that a second person needs. It draws nothing: how a part looks is judged in the catalogue.

## The pictures of the game

`uv run interface-art INSTALLATION borrowed/game-art` copies them from an installed game, shrunk to the size in which they are shown ([BOR-5](../../standards/borrowed.md#bor-5)).
