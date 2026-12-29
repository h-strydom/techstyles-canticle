"""Examples for the checks on TypeScript and CSS. Each starts from the accepted example and breaks one rule."""

from breaking.example import refused
from repo import Repo
from screens import APP, PARTS, SCREEN, TEST, add_screens, mark_installed

LOOK = f"{APP}/look.css"
DOOR = f"{APP}/door.ts"
OTHER = f"{APP}/other.tsx"
PAGE = f"{APP}/index.html"


def _add(repo: Repo, path: str, code: str) -> None:
    """Add the accepted example, and then more code at the end of one of its files or in a new one."""
    add_screens(repo)
    file = repo.root / path
    before = file.read_text(encoding="utf-8") if file.exists() else ""
    repo.write(path, before + code)


def _change(repo: Repo, path: str, old: str, new: str) -> None:
    add_screens(repo)
    repo.change(path, old, new)


@refused("UI-5", "typescript", "is not assignable")
def wrong_type(repo: Repo) -> None:
    _add(repo, DOOR, 'export const count: number = "many";\n')


@refused("CHK-4", "typescript", "Unused '@ts-expect-error'")
def expectation_of_nothing(repo: Repo) -> None:
    _add(repo, DOOR, "// @ts-expect-error TS2322: there was an error here\nexport const count: number = 1;\n")


@refused("UI-1", "ts-lint", "forbid-elements")
def raw_button_in_a_screen(repo: Repo) -> None:
    _change(repo, SCREEN, "<p>{battle}</p>", '<button type="button">{battle}</button>')


@refused("UI-1", "ts-lint", "no-static-element-interactions")
def clickable_block(repo: Repo) -> None:
    _change(repo, SCREEN, "<p>{battle}</p>", "<div onClick={() => setBattle(battle)}>{battle}</div>")


@refused("UI-3", "ts-lint", "forbid-dom-props")
def style_in_a_screen(repo: Repo) -> None:
    _change(repo, SCREEN, "<p>{battle}</p>", "<p style={{ margin: 0 }}>{battle}</p>")


@refused("UI-4", "ts-lint", "no-deriving-state-in-effects")
def state_kept_by_an_effect(repo: Repo) -> None:
    code = """import { type ReactNode, useEffect, useState } from "react";

export function Double({ count }: { count: number }): ReactNode {
  const [double, setDouble] = useState(0);
  useEffect(() => {
    setDouble(count * 2);
  }, [count]);
  return <p>{double}</p>;
}
"""
    _add(repo, OTHER, code)


@refused("UI-5", "ts-lint", "no-explicit-any")
def any_type(repo: Repo) -> None:
    _add(repo, DOOR, "export function read(answer: any): void {\n  console.log(answer);\n}\n")


@refused("UI-5", "ts-lint", "no-unsafe-type-assertion")
def type_claimed_without_proof(repo: Repo) -> None:
    _add(repo, DOOR, "export const pay = (answer: unknown): number => answer as number;\n")


@refused("UI-6", "ts-lint", "no-restricted-globals")
def screen_that_asks_by_itself(repo: Repo) -> None:
    _add(repo, SCREEN, 'export const ask = (): Promise<Response> => fetch("core/pay");\n')


@refused("UI-6", "ts-lint", "no-restricted-properties")
def screen_that_opens_the_window(repo: Repo) -> None:
    _add(repo, SCREEN, 'export const core = (): unknown => Reflect.get(window.pywebview, "api");\n')


@refused("UI-6", "ts-lint", "no-restricted-imports")
def screen_with_data_of_the_game(repo: Repo) -> None:
    _add(repo, SCREEN, 'export { default as boons } from "./boons.json";\n')


@refused("UI-7", "ts-lint", "no-debugger")
def debugger_left_in(repo: Repo) -> None:
    _add(repo, DOOR, "export function stop(): void {\n  debugger;\n}\n")


@refused("SIZ-2", "ts-lint", "max-lines-per-function")
def long_function(repo: Repo) -> None:
    lines = "".join(f"  console.log({number});\n" for number in range(80))
    _add(repo, DOOR, f"export function tell(): void {{\n{lines}}}\n")


@refused("SIZ-3", "ts-lint", "complexity")
def function_with_many_paths(repo: Repo) -> None:
    paths = "".join(f"  if (number === {step}) {{\n    return {step};\n  }}\n" for step in range(10))
    _add(repo, DOOR, f"export function pick(number: number): number {{\n{paths}  return number;\n}}\n")


@refused("LAY-9", "ts-lint", "no-cycle")
def files_that_import_each_other(repo: Repo) -> None:
    _add(repo, f"{APP}/one.ts", 'import { two } from "./two.ts";\nexport const one = (): number => two();\n')
    repo.write(f"{APP}/two.ts", 'import { one } from "./one.ts";\nexport const two = (): number => one();\n')


@refused("TST-6", "ts-lint", "no-disabled-tests")
def test_that_is_switched_off(repo: Repo) -> None:
    _add(repo, TEST, 'test.skip("waits", () => {\n  expect(1).toBe(1);\n});\n')


@refused("TST-6", "ts-lint", "expect-expect")
def test_that_expects_nothing(repo: Repo) -> None:
    _add(repo, TEST, 'test("looks", () => {\n  roll();\n});\n')


@refused("TST-6", "tests", "did not run")
def test_that_is_switched_off_through_a_name(repo: Repo) -> None:
    code = 'const off = { skip: true };\ntest("waits", off, () => {\n  expect(1).toBe(1);\n});\n'
    _add(repo, TEST, code)


@refused("CHK-4", "ts-lint", "disable directive")
def exception_that_covers_nothing(repo: Repo) -> None:
    _add(repo, DOOR, "// oxlint-disable-next-line no-debugger -- there was one\nexport const calm = 1;\n")


@refused("UI-7", "ts-style", "Run: uv run check --format")
def format_that_is_not_ours(repo: Repo) -> None:
    _add(repo, DOOR, "export const one   =    1\n")


@refused("UI-7", "ts-style", "noUnknownProperty")
def style_that_does_not_exist(repo: Repo) -> None:
    _change(repo, LOOK, "margin: 0;", "margn: 0;")


@refused("UI-3", "tokens", "#ff0000 is written out here")
def colour_in_a_style_sheet(repo: Repo) -> None:
    _change(repo, LOOK, "var(--ink)", "#ff0000")


@refused("UI-3", "tokens", "12px is written out here")
def size_in_a_style_sheet(repo: Repo) -> None:
    _change(repo, LOOK, "var(--gap)", "12px")


@refused("UI-3", "tokens", "red is written out here")
def colour_in_a_drawing(repo: Repo) -> None:
    _add(repo, OTHER, 'export const dot = <circle fill="red" />;\n')


@refused("UI-3", "tokens", "rgb( is written out here")
def colour_in_a_screen(repo: Repo) -> None:
    _add(repo, DOOR, 'export const ink = "rgb(0 0 0)";\n')


@refused("LAY-7", "imports", "A relative import stays in its package")
def import_past_the_declaration(repo: Repo) -> None:
    _change(repo, SCREEN, 'from "interface";', 'from "../../../tools/interface/src/button.tsx";')


@refused("LAY-1", "imports", "may not use projects")
def tool_that_uses_a_project(repo: Repo) -> None:
    _add(repo, f"{PARTS}/peek.ts", 'export { roll } from "crucible";\n')


@refused("LAY-7", "ts-dependencies", "knip finds under unlisted: react-dom")
def package_that_is_not_declared(repo: Repo) -> None:
    _change(repo, "projects/crucible/package.json", ',\n    "react-dom": "19.3.1"', "")
    mark_installed(repo)


@refused("LAY-7", "ts-dependencies", "Name one exact version")
def version_that_may_move(repo: Repo) -> None:
    _change(repo, "projects/crucible/package.json", '"react": "19.3.1"', '"react": "^19.3.1"')


@refused("LAY-7", "ts-dependencies", "in src/ or tests/")
def script_outside_a_package(repo: Repo) -> None:
    _add(repo, "projects/crucible/loose.ts", "export const loose = 1;\n")


@refused("UI-8", "ts-dependencies", "knip finds under files")
def file_that_nobody_uses(repo: Repo) -> None:
    _add(repo, f"{APP}/forgotten.ts", "export const forgotten = 1;\n")


@refused("UI-8", "ts-dependencies", "knip finds under exports: spare")
def export_that_nobody_uses(repo: Repo) -> None:
    _add(repo, DOOR, "export const spare = 1;\n")


@refused("TST-3", "tests", "This test fails: fails")
def failing_script_test(repo: Repo) -> None:
    _add(repo, TEST, 'test("fails", () => {\n  expect(1).toBe(2);\n});\n')


@refused("TST-3", "tests", "of the changed lines")
def script_without_a_test(repo: Repo) -> None:
    lines = "".join(f"  console.log({number});\n" for number in range(40))
    _add(repo, DOOR, f"export function tell(): void {{\n{lines}}}\n")


@refused("CHK-4", "exceptions", "This switches a tool")
def linter_switched_off_in_a_file(repo: Repo) -> None:
    _add(repo, DOOR, "/* oxlint-disable */\n")


@refused("CHK-4", "exceptions", "has no exception")
def exception_from_the_shared_parts(repo: Repo) -> None:
    _add(repo, OTHER, "// oxlint-disable-next-line react/forbid-elements -- quicker so\n")


@refused("CHK-4", "languages", "would change a check")
def settings_of_one_package(repo: Repo) -> None:
    _add(repo, "projects/crucible/tsconfig.json", "{}\n")


def _part(repo: Repo, code: str) -> None:
    """Add a part to the shared ones, and name it in their list."""
    _add(repo, f"{PARTS}/index.ts", 'export * from "./spare.tsx";\n')
    repo.write(f"{PARTS}/spare.tsx", code)


@refused("TST-3", "tests", "This test fails: every part is in the catalogue")
def part_without_an_entry(repo: Repo) -> None:
    _part(repo, "export function Spare(): null {\n  return null;\n}\n")


@refused("TST-3", "tests", "This test fails: every part is in the catalogue")
def part_under_another_name(repo: Repo) -> None:
    _part(repo, "function x(): null {\n  return null;\n}\nexport { x as HPBar };\n")


@refused("UI-2", "catalogue", "Export the parts of this file")
def part_beside_the_list(repo: Repo) -> None:
    _add(repo, f"{PARTS}/spare.tsx", "export function Spare(): null {\n  return null;\n}\n")


@refused("UI-2", "catalogue", "Export the parts of this file")
def part_of_a_project_beside_its_list(repo: Repo) -> None:
    _add(repo, f"{APP}/parts/flag.tsx", "export function Flag(): null {\n  return null;\n}\n")


@refused("UI-2", "catalogue", "compares all of this list")
def parts_of_a_project_without_their_test(repo: Repo) -> None:
    _add(repo, f"{APP}/parts/index.ts", "export {};\n")


@refused("UI-9", "pages", "A page is this")
def page_with_a_control(repo: Repo) -> None:
    _change(repo, PAGE, '<div id="root"></div>', '<div id="root"></div><button></button>')


@refused("UI-9", "pages", "A page is this")
def page_with_code_in_an_attribute(repo: Repo) -> None:
    _change(repo, PAGE, "<body>", '<body onload="run()">')


@refused("UI-9", "pages", "A page is this")
def page_with_code_of_its_own(repo: Repo) -> None:
    _change(repo, PAGE, 'src="./main.tsx"></script>', 'src="./main.tsx">run();</script>')


@refused("UI-9", "pages", "A page is this")
def page_with_a_script_from_elsewhere(repo: Repo) -> None:
    _change(repo, PAGE, "./main.tsx", "https://example.org/a.ts")


@refused("UI-9", "pages", "A page is this")
def page_without_a_program(repo: Repo) -> None:
    _change(repo, PAGE, '<script type="module" src="./main.tsx"></script>', "")


@refused("UI-9", "pages", "A web page is an index.html")
def page_beside_the_program(repo: Repo) -> None:
    _add(repo, f"{APP}/help.html", "<p>help</p>\n")


@refused("UI-9", "pages", "This page does not build")
def page_that_does_not_build(repo: Repo) -> None:
    _change(repo, PAGE, "./main.tsx", "./missing.tsx")


@refused("CHK-4", "languages", "would change a check")
def settings_of_the_builder(repo: Repo) -> None:
    _add(repo, "projects/crucible/vite.config.ts", "export default {};\n")


@refused("UI-9", "pages", "A page is this")
def page_with_a_second_source(repo: Repo) -> None:
    _change(repo, PAGE, 'src="./main.tsx"', 'src="https://example.org/a.js" src="./main.tsx"')


@refused("UI-9", "pages", "A page is this")
def page_with_a_hidden_block(repo: Repo) -> None:
    _change(repo, PAGE, "<body>", "<body><![CDATA[ ><script>run()</script> ]]>")


@refused("UI-9", "pages", "A page is this")
def page_with_a_script_outside_its_folder(repo: Repo) -> None:
    repo.write("projects/crucible/away.ts", "export const away = 1;\n")
    _change(repo, PAGE, "./main.tsx", "./../away.ts")


@refused("CHK-4", "languages", "would change a check")
def settings_of_the_styles(repo: Repo) -> None:
    _add(repo, "projects/crucible/postcss.config.json", "{}\n")


AWAY = "../../../tools/interface/src/button.tsx"


@refused("LAY-7", "imports", "A relative import stays in its package")
def style_sheet_that_reaches_past(repo: Repo) -> None:
    _add(repo, f"{APP}/reach.css", f".a {{\n  background: url({AWAY});\n}}\n")


@refused("LAY-7", "imports", "A relative import stays in its package")
def address_that_reaches_past(repo: Repo) -> None:
    _add(repo, OTHER, f'export const reach = new URL("{AWAY}", import.meta.url);\n')


@refused("LAY-7", "imports", "A relative import stays in its package")
def glob_that_reaches_past(repo: Repo) -> None:
    _add(repo, OTHER, f'export const reach = import.meta.glob(["./*.ts", "{AWAY}"]);\n')


@refused("LAY-7", "imports", "A relative import stays in its package")
def template_import_that_reaches_past(repo: Repo) -> None:
    name = AWAY.replace("button", "${name}")
    _add(repo, OTHER, f"export const reach = (name: string): Promise<unknown> => import(`{name}`);\n")


@refused("UI-7", "languages", "JavaScript")
def script_without_types(repo: Repo) -> None:
    _add(repo, f"{APP}/old.js", "var old = 1;\n")


@refused("CHK-4", "exceptions", "This switches a tool")
def types_switched_off_in_capitals(repo: Repo) -> None:
    _add(repo, OTHER, "// @TS" + "-NOCHECK\n")


@refused("CHK-4", "exceptions", "no-explicit-any has no exception")
def any_with_an_excuse(repo: Repo) -> None:
    _add(repo, OTHER, "// oxlint-disable-next-line typescript/no-explicit-any -- quicker so\n")


# The next four have no TypeScript: npm installs from these files all the same.
@refused("LAY-7", "ts-dependencies", "elsewhere than the npm registry")
def lock_file_from_elsewhere(repo: Repo) -> None:
    repo.write("package-lock.json", '{"packages": {"node_modules/a": {"resolved": "https://example.org/a.tgz"}}}\n')


@refused("LAY-7", "ts-dependencies", "latest. Name one exact version")
def version_that_is_whatever_is_newest(repo: Repo) -> None:
    repo.write("research/try/package.json", '{"name": "try", "private": true, "dependencies": {"a": "latest"}}\n')


@refused("CHK-4", "ts-dependencies", "The key scripts")
def package_with_a_script_of_its_own(repo: Repo) -> None:
    repo.write("research/try/package.json", '{"name": "try", "private": true, "scripts": {"postinstall": "x"}}\n')


@refused("LAY-7", "ts-dependencies", "elsewhere than the npm registry")
def registry_of_its_own(repo: Repo) -> None:
    repo.write(".npmrc", "ignore-scripts=true\nregistry=https://example.org/\n")


@refused("UI-1", "controls", "button")
def tag_in_a_constant(repo: Repo) -> None:
    _add(repo, OTHER, 'const Tag = "button";\nexport const go = <Tag />;\n')


@refused("UI-1", "controls", "select")
def tag_in_a_list_of_parts(repo: Repo) -> None:
    _add(repo, OTHER, 'const parts = { Go: "select" } as const;\nexport const go = <parts.Go />;\n')


@refused("UI-1", "ts-lint", "createElement")
def element_built_under_another_name(repo: Repo) -> None:
    _add(repo, OTHER, 'import { createElement as h } from "react";\nexport const go = h("button");\n')


@refused("UI-1", "ts-lint", "cloneElement")
def element_copied(repo: Repo) -> None:
    _add(repo, OTHER, 'import { cloneElement } from "react";\nexport const copy = cloneElement;\n')


@refused("UI-1", "ts-lint", "jsx-runtime")
def element_from_the_runtime(repo: Repo) -> None:
    _add(repo, OTHER, 'import { jsx } from "react/jsx-runtime";\nexport const go = jsx("button", {});\n')


@refused("UI-1", "ts-lint", "createElement")
def element_built_in_the_page(repo: Repo) -> None:
    _add(repo, OTHER, 'export const go = (): Element => document.createElement("button");\n')


@refused("UI-1", "ts-lint", "no-danger")
def page_written_as_text(repo: Repo) -> None:
    _change(repo, SCREEN, "<p>{battle}</p>", "<p dangerouslySetInnerHTML={{ __html: battle }} />")


@refused("UI-3", "tokens", "#ff0000 is written out here")
def style_sheet_named_as_a_test(repo: Repo) -> None:
    _add(repo, f"{APP}/look_test.css", ".a {\n  color: #ff0000;\n}\n")


@refused("UI-3", "tokens", "red is written out here")
def colour_of_a_drawing_in_braces(repo: Repo) -> None:
    _add(repo, OTHER, 'export const dot = <circle fill={"red"} />;\n')


@refused("UI-3", "tokens", "<style>")
def style_element(repo: Repo) -> None:
    _add(repo, OTHER, "export const look = <style>{battle}</style>;\n")


@refused("UI-3", "tokens", "style in a spread")
def style_in_a_spread(repo: Repo) -> None:
    _add(repo, OTHER, "export const box = <p {...{ style: { margin: 0 } }} />;\n")


@refused("UI-6", "ts-lint", "no-restricted-properties")
def fetch_through_another_window(repo: Repo) -> None:
    _add(repo, SCREEN, 'export const ask = (): unknown => top?.fetch("core/pay");\n')


@refused("UI-6", "ts-lint", "no-restricted-properties")
def fetch_through_the_view(repo: Repo) -> None:
    _add(repo, SCREEN, 'export const ask = (): unknown => document.defaultView?.fetch("core/pay");\n')


@refused("UI-6", "ts-lint", "no-restricted-properties")
def fetch_under_another_name(repo: Repo) -> None:
    _add(repo, SCREEN, 'const all = globalThis;\nexport const ask = (): unknown => all.fetch("core/pay");\n')


@refused("UI-6", "ts-lint", "no-restricted-properties")
def beacon(repo: Repo) -> None:
    _add(repo, SCREEN, 'export const tell = (): boolean => navigator.sendBeacon("core/pay");\n')


@refused("UI-6", "ts-lint", "no-restricted-properties")
def cookie(repo: Repo) -> None:
    _add(repo, SCREEN, "export const kept = (): string => document.cookie;\n")
