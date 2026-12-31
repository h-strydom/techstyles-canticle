"""Every list and number that a check compares with. The rules in standards/ explain them."""

import re

# LAY-6. A new top folder needs a decision record, and then its name here.
TOP_FOLDERS = frozenset({".github", "ai", "borrowed", "checks", "cli", "projects", "research", "standards", "tools"})
REFUSED_FOLDER_NAMES = frozenset({"common", "helper", "helpers", "misc", "util", "utils"})

# SIZ-1. Blank lines and comments do not count.
MAX_LINES = 500
MAX_TEST_LINES = 800

# SIZ-4. The one list of paths without a size limit. Files in borrowed/ are left out of every check of our own style.
NO_SIZE_LIMIT = (
    "uv.lock",
    "*.per",
    "*.xs",
    "*.rms",
    "*.lua",
    "research/experiments/*.jsonl",
    "package-lock.json",
    "LICENSE",  # the text of the GPL
    "tools/scenarios/records.json",
)

# SHA-1. A copy is at least this long. A copy in this many places is refused.
COPY_MIN_TOKENS = 50
COPY_MIN_LINES = 5
COPY_REFUSED_PLACES = 3
COPY_LANGUAGES = ("python", "lua", "typescript", "tsx", "css")

# UI-1. The one folder where the raw controls may stand. The same names are in .oxlintrc.json.
SHARED_PARTS = "tools/interface/src/"
RAW_CONTROLS = (
    *("a", "button", "details", "dialog", "input", "menu", "meter"),
    *("optgroup", "option", "progress", "select", "summary", "textarea"),
)

# UI-2. The files that name the shared parts: the one of tools/interface, and the one of a project's own.
PARTS_INDEX = re.compile(r"(?:tools/interface/src|projects/[^/]+(?:/[^/]+)?/src/parts)/index\.ts")
PARTS_FILE = re.compile(r"(?:tools/interface/src|projects/[^/]+(?:/[^/]+)?/src/parts)/[^/]+\.tsx")
CATALOGUE_TEST = "tests/catalogue.test.tsx"

# UI-2. The pages of the catalogue. `uv run catalogue` shows the first of a project, which holds the shared one too.
PROJECT_CATALOGUES = ("projects/*/*/src/catalogue/index.html", "projects/*/src/catalogue/index.html")
CATALOGUE = "tools/interface/src/catalogue/"

# The page of each program with screens. `uv run pages` builds it into `src/<name>/dist` of its project.
APP_PAGES = "projects/*/screens/src/index.html"

# UI-3. The files of named colours and sizes: the shared one, and one for the look of a project.
TOKENS = "tools/interface/src/tokens.css"
PROJECT_TOKENS = re.compile(r"projects/[^/]+(?:/[^/]+)?/src/tokens\.css")

# CHK-4. Rules of the linter for TypeScript that guard a border: a comment cannot switch them off.
NEVER_DISABLED = frozenset(
    {
        *("forbid-elements", "no-restricted-globals", "no-restricted-properties", "no-restricted-imports"),
        *("no-cycle", "no-disabled-tests", "no-focused-tests", "no-explicit-any"),
    }
)

# CHK-4. Files that would change a check for TypeScript. The ones at the root stand in the list of known files.
SETTINGS_FILES = re.compile(
    r"(?:tsconfig|jsconfig)[\w.-]*\.json|biome\.jsonc?|knip\.(?:jsonc?|ts)|oxlintrc\.json|package-lock\.json"
    + r"|npm-shrinkwrap\.json|(?:vite|vitest|postcss)\.(?:config|workspace)\.[\w.]+"
)

# TST-3. The part of the changed lines that must run in the tests, in percent.
MIN_CHANGED_LINES_TESTED = 90

# The memory that each test process gets, and all of them together. So a computer runs at most 4 at once, and fewer
# when less memory is free. On Linux, the check reports a test file whose process took more than the first.
TEST_PROCESS_MEMORY = 1024**3
TEST_MEMORY = 4 * 1024**3

# WRI-4: "under 200 lines". DEC-2: two pages, at about 500 words a page.
MAX_AGENTS_FILE_LINES = 199
MAX_DECISION_WORDS = 1000

# COM-1
COMMIT_TYPES = (
    "feat",
    "fix",
    "refactor",
    "perf",
    "test",
    "docs",
    "build",
    "chore",
    "revert",
    "research",
)

# CHK-4. The only problems that an exception of ours can cover. The rest is repaired, or has the form of its tool.
MAY_BE_EXCEPTED = frozenset({"SIZ-1", "SHA-1", "COM-7/details"})

# The kinds of files that we have. A new kind needs a check that reads it, or a reason why none has to.
# A .bib file lists literature. It is plain text, so `private`, `secrets` and `size` read it. A reviewer opens links.
# An .ai file is empty: the game lists a computer player by its name. The .per file beside it holds the rules.
KNOWN_ENDINGS = frozenset(
    {".ai", ".bib", ".py", ".md", ".json", ".yml", ".per", ".xs", ".rms", ".lua", ".ts", ".tsx", ".css", ".html"}
)
KNOWN_NAMES = frozenset({"pyproject.toml", "py.typed", "package.json"})
KNOWN_FILES = frozenset(
    {
        *(".editorconfig", ".gitattributes", ".gitignore", ".python-version", "LICENSE", "uv.lock"),
        # The settings for TypeScript, one of each, at the root.
        *("package-lock.json", "tsconfig.json", "biome.json", ".oxlintrc.json", ".npmrc"),
        # Git starts its hooks with its own small shell, also on Windows. They only start the check command.
        *("checks/hooks/pre-commit", "checks/hooks/commit-msg", "checks/hooks/pre-push"),
        # A player double-clicks it on Windows. It only starts the command `canticle`; `private` and `secrets` read it.
        "canticle.cmd",
        # The same for the command `crucible`.
        "crucible.cmd",
        # `git take` runs it with git's own sh. It only starts the install command (decision 0020).
        "after-take.sh",
    }
)

# Languages with rules but without checks: the file ending, the rule that speaks first, and the file with the rules.
# The package that brings the language adds its checks, and moves the ending to the list above.
LOCKED_LANGUAGES = {
    "Rust": ((".rs", "cargo.toml", "cargo.lock"), "RS-1", "standards/rust.md"),
    "JavaScript or another kind of style sheet": (
        (".jsx", ".htm", ".scss", ".vue", ".svelte", ".mts", ".cts", ".js", ".mjs", ".cjs"),
        "UI-7",
        "standards/react.md",
    ),
    "a Python notebook": ((".ipynb",), "PY-1", "standards/python.md"),
    "a file with settings for the type checker": (("pyrightconfig.json",), "CHK-4", "standards/checks.md"),
}

# RUN-4 and RUN-8. The only files with one record on each line, and what stays outside git.
EXPERIMENTS = "research/experiments/"
MATCHES = re.compile(rf"(?P<folder>{EXPERIMENTS}[^/]+/)matches-(?P<date>\d{{8}})\.jsonl")
OUTSIDE_GIT = (".aoe2record", ".mgz", ".log")

# LAY-7. Programs that a package starts as a command, so that no import shows that they are used.
STARTED_AS_COMMANDS = {
    "checks": (
        *("basedpyright", "betterleaks-cli", "coverage", "deptry"),
        *("diff-cover", "jscpd", "pytest", "ruff"),
    ),
}

# LAY-1, LAY-2 and LAY-3: what the code in each top folder may import from the others.
MAY_USE = {
    "tools": frozenset({"tools"}),
    "ai": frozenset({"ai", "tools"}),
    "projects": frozenset({"projects", "tools"}),
    "research": frozenset({"research", "ai", "tools"}),
    "checks": frozenset({"checks"}),
    "cli": frozenset({"cli", "tools", "projects"}),  # Decision 0043. Nothing imports from it.
}

# BOR-5. The one folder for the games' own art.
GAME_ART = "borrowed/game-art/"
# LAY-7, decision 0044. The one folder for the letters of our screens. Like the art, it is in no package.
FONT = "borrowed/tex-gyre-pagella/"
MISSION_FILES = "borrowed/aoe1-de/"
# BOR-7: everything that may be there. A mission is text in our own form, so no scenario with an AI in it can come.
MISSION_FILES_ALLOWED = re.compile(
    r"ORIGIN\.md|LICENSE\.md|campaigns\.json|texts\.json"
    + r"|missions/[a-z0-9-]+\.json|(maps|campaigns|victories|screen|pins)/[a-z0-9-]+\.webp|voices/\d+\.mp3"
)
MISSION_WORDS = frozenset(
    {
        *(
            "campaign",
            "number",
            "title",
            "sha256",
            "width",
            "height",
            "victory",
            "messages",
            "terrain",
            "heights",
            "players",
        ),
        *("neutral", "ownerless", "conquest", "ruins", "artifacts", "discoveries", "exploration", "gold", "mode"),
        *("all conditions", "name", "human", "civilization", "age", "food", "wood", "stone", "population"),
        *("switched_off", "switched_off_unknown", "stances", "objects", "conditions", "wins_with_allies"),
    }
)
MISSION_TILES = frozenset({"terrain", "heights"})  # Rows of the map, two letters for each tile.
LONGEST_MISSION_WORD = 64
PICTURES = (".png", ".jpg", ".jpeg", ".webp", ".gif", ".bmp", ".ico", ".svg", ".tga", ".dds")

BORROWED_FILE = re.compile(r"^borrowed/[^/]+/")
