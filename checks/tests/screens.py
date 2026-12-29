"""The accepted example of TypeScript: shared parts, and an app with one screen and its door to the core."""

import json
import subprocess
import sys
from pathlib import Path
from typing import cast

import pytest

from checks import node
from checks.context import Context
from checks.tested import base_of_the_change
from checks.tree import working_tree
from checks.ts_tested import needs_node
from repo import ROOT, Repo

SETTINGS = ("tsconfig.json", "biome.json", ".oxlintrc.json")
PARTS = "tools/interface/src"
APP = "projects/crucible/src"
SCREEN = f"{APP}/screen.tsx"
TEST = "projects/crucible/tests/screen.test.tsx"

BUTTON = """import type { ReactNode } from "react";

export function Button({ text, onPress }: { text: string; onPress: () => void }): ReactNode {
  return (
    <button type="button" className="button" onClick={onPress}>
      {text}
    </button>
  );
}
"""

TOKENS = """:root {
  --ink: #e8e4da;
  --gap: 8px;
}
"""

DOOR = """export async function roll(): Promise<string> {
  const answer = await fetch("core/roll");
  return await answer.text();
}
"""

LOOK = """@import "interface/tokens.css";

.screen {
  color: var(--ink);
  margin: 0;
  padding: var(--gap);
  width: 100%;
}
"""

SCREEN_CODE = """import { Button } from "interface";
import { type ReactNode, useState } from "react";
import { roll } from "./door.ts";

export function Screen(): ReactNode {
  const [battle, setBattle] = useState("none");
  return (
    <main className="screen">
      <p>{battle}</p>
      <Button text="Roll" onPress={() => void roll().then(setBattle)} />
    </main>
  );
}
"""

PAGE = """<!doctype html>
<html lang="en">
  <head>
    <meta charset="utf-8">
    <title>Crucible</title>
  </head>
  <body>
    <div id="root"></div>
    <script type="module" src="./main.tsx"></script>
  </body>
</html>
"""

INDEX = """export { Button } from "./button.tsx";
"""

CATALOGUE_TEST = """import { expect, test } from "vitest";
import { ENTRIES } from "../src/catalogue/entries.ts";
import * as parts from "../src/index.ts";

test("every part is in the catalogue", () => {
  const shown = new Set<unknown>(ENTRIES.map((entry) => entry.part));
  expect(Object.values(parts).filter((part) => !shown.has(part))).toEqual([]);
});
"""

ENTRIES = """import { Button } from "../button.tsx";

export const ENTRIES = [{ part: Button }];
"""

MAIN = """import { createRoot } from "react-dom/client";
import { Screen } from "./screen.tsx";
import "./look.css";

const place = document.getElementById("screen");
if (place) {
  createRoot(place).render(<Screen />);
}
"""

SCREEN_TEST = """import { renderToStaticMarkup } from "react-dom/server";
import { expect, test, vi } from "vitest";
import { roll } from "../src/door.ts";
import { Screen } from "../src/screen.tsx";

// There is no page here: the button presses itself, and the window of the app only takes what is shown.
vi.mock("interface", () => ({
  Button: ({ onPress }: { onPress: () => void }) => {
    onPress();
    return null;
  },
}));
vi.mock("react-dom/client", () => ({ createRoot: () => ({ render: () => undefined }) }));

test("shows that nothing is rolled yet", () => {
  vi.stubGlobal("fetch", () => Promise.resolve(new Response("Arabia")));
  expect(renderToStaticMarkup(<Screen />)).toContain("none");
});

test("asks the core for a battle", async () => {
  vi.stubGlobal("fetch", () => Promise.resolve(new Response("Arabia")));
  await expect(roll()).resolves.toBe("Arabia");
});

test("shows the screen where the page has a place for it", async () => {
  vi.stubGlobal("document", { getElementById: () => ({}) });
  await expect(import("../src/main.tsx")).resolves.toBeDefined();
});
"""


BUTTON_TEST = """import { renderToStaticMarkup } from "react-dom/server";
import { expect, test } from "vitest";
import { Button } from "../src/button.tsx";

test("shows its text", () => {
  expect(renderToStaticMarkup(<Button text="Roll" onPress={() => undefined} />)).toContain("Roll");
});
"""


def _package(name: str, exports: dict[str, str], dependencies: dict[str, str]) -> str:
    data = {"name": name, "private": True, "type": "module", "exports": exports, "dependencies": dependencies}
    return json.dumps(data, indent=2) + "\n"


FILES = {
    "tools/interface/package.json": _package(
        "interface",
        {".": "./src/index.ts", "./catalogue": "./src/catalogue/entries.ts", "./tokens.css": "./src/tokens.css"},
        {"react": "19.3.1", "react-dom": "19.3.1"},
    ),
    f"{PARTS}/button.tsx": BUTTON,
    f"{PARTS}/index.ts": INDEX,
    f"{PARTS}/catalogue/entries.ts": ENTRIES,
    f"{PARTS}/tokens.css": TOKENS,
    "tools/interface/tests/button.test.tsx": BUTTON_TEST,
    "tools/interface/tests/catalogue.test.tsx": CATALOGUE_TEST,
    "projects/crucible/package.json": _package(
        "crucible", {".": "./src/main.tsx"}, {"interface": "*", "react": "19.3.1", "react-dom": "19.3.1"}
    ),
    f"{APP}/door.ts": DOOR,
    f"{APP}/index.html": PAGE,
    f"{APP}/look.css": LOOK,
    f"{APP}/main.tsx": MAIN,
    SCREEN: SCREEN_CODE,
    TEST: SCREEN_TEST,
}
WORKSPACES = {"interface": "tools/interface", "crucible": "projects/crucible"}


def _link(target: Path, link: Path) -> None:
    """Link a folder. Windows lets everybody make a junction, and not everybody a symbolic link."""
    if sys.platform == "win32":
        _ = subprocess.run(["cmd", "/c", "mklink", "/J", str(link), str(target)], check=True, capture_output=True)
    else:
        link.symlink_to(target, target_is_directory=True)


def add_screens(repo: Repo) -> None:
    """Add the example, with the settings of the real repository and the packages that are installed there.

    A copy that has no TypeScript and changes no package file never needs those packages, so there the tests of
    TypeScript are left out.
    """
    real = Context(ROOT, working_tree(ROOT))
    if not node.is_installed(ROOT) and not needs_node(real, base_of_the_change(ROOT)):
        pytest.skip("The packages of npm are not installed, and nothing here needs them.")
    node.install(ROOT)
    for name in SETTINGS:
        repo.write(name, (ROOT / name).read_text(encoding="utf-8"))
    repo.write("package-lock.json", (ROOT / "package-lock.json").read_text(encoding="utf-8"))
    package = cast("dict[str, object]", json.loads((ROOT / "package.json").read_text(encoding="utf-8")))
    package["workspaces"] = sorted(WORKSPACES.values())
    package["knip"] = {"workspaces": {".": {"ignoreDependencies": ["@biomejs/biome", "oxlint", "oxlint-tsgolint"]}}}
    repo.write("package.json", json.dumps(package, indent=2) + "\n")
    repo.write(".gitignore", "node_modules/\n__pycache__/\n")
    for path, text in FILES.items():
        repo.write(path, text)
    modules = repo.root / node.MODULES
    modules.mkdir()
    for folder in (ROOT / node.MODULES).iterdir():
        if folder.is_dir() and folder.name not in WORKSPACES:
            _link(folder, modules / folder.name)
    for name, folder in WORKSPACES.items():
        _link(repo.root / folder, modules / name)
    mark_installed(repo)


def mark_installed(repo: Repo) -> None:
    """Say that the linked packages are what the package files ask for, so that npm does not install again."""
    _ = (repo.root / node.MODULES / node.STAMP).write_text(node.stamp(repo.root), encoding="utf-8")
