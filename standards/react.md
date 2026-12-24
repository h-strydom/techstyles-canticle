# React, TypeScript and interface parts

### UI-1

Buttons, menus, inputs and other controls come from the shared interface library in `tools/`. They are shared the first time, not the third. The raw elements are refused everywhere else.

- Source: [forbid-elements](https://github.com/jsx-eslint/eslint-plugin-react/blob/master/docs/rules/forbid-elements.md) for the method
- Mark: our own judgement
- Check: locked (`languages`). The later check may miss a clickable `div`, so a reviewer looks for those.

### UI-2

Every shared interface part has a page in the visible catalogue. A page that does not render fails.

- Source: [Storybook, writing tests](https://storybook.js.org/docs/writing-tests)
- Mark: our own judgement
- Check: locked (`languages`)

### UI-3

Colours and spacing come from one shared file of named values.

- Source: [Tailwind theme](https://tailwindcss.com/docs/theme) for one method
- Mark: our own judgement
- Check: locked (`languages`)

### UI-4

Calculate a value while rendering when you can, and do not store it. Use an effect only to reach something outside React.

- Source: [You might not need an effect](https://react.dev/learn/you-might-not-need-an-effect), [Rules of React](https://react.dev/reference/rules)
- Mark: common practice
- Check: locked (`languages`). [The React hooks rules](https://react.dev/reference/eslint-plugin-react-hooks) will catch a part of it.

### UI-5

TypeScript runs in `strict` mode with `noUncheckedIndexedAccess`.

- Source: [TypeScript options](https://www.typescriptlang.org/tsconfig/)
- Mark: common practice
- Check: locked (`languages`)
