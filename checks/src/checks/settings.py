"""Every list and number that a check compares with. The rules in standards/ explain them."""

import re

# LAY-6. A new top folder needs a decision record, and then its name here.
TOP_FOLDERS = frozenset({".github", "ai", "borrowed", "checks", "projects", "research", "standards", "tools"})
REFUSED_FOLDER_NAMES = frozenset({"common", "helper", "helpers", "misc", "util", "utils"})

# SIZ-1. Blank lines and comments do not count.
MAX_LINES = 500
MAX_TEST_LINES = 800

# SIZ-4. The one list of paths without a size limit. Files in borrowed/ are left out of every check of our own style.
NO_SIZE_LIMIT = ("uv.lock", "*.per", "*.xs", "*.rms", "*.lua")

# SHA-1. A copy is at least this long. A copy in this many places is refused.
COPY_MIN_TOKENS = 50
COPY_MIN_LINES = 5
COPY_REFUSED_PLACES = 3
COPY_LANGUAGES = ("python", "lua")

# TST-3. The part of the changed lines that must run in the tests, in percent.
MIN_CHANGED_LINES_TESTED = 90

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

# Files whose checks are not set up yet: the file ending, the rule that speaks first, and the file with the rules.
# The package that brings the language adds its checks and removes its line here.
LOCKED_LANGUAGES = {
    "Rust": ((".rs", "cargo.toml", "cargo.lock"), "RS-1", "standards/rust.md"),
    "an interface": (
        (".tsx", ".jsx", ".html", ".css", ".scss", ".vue", ".svelte"),
        "UI-1",
        "standards/react.md",
    ),
    "TypeScript or JavaScript": (
        (".ts", ".mts", ".cts", ".js", ".mjs", ".cjs", "package.json"),
        "UI-5",
        "standards/react.md",
    ),
    "a Python notebook": ((".ipynb",), "PY-1", "standards/python.md"),
    "a language without rules": (
        (
            *(".sh", ".bash", ".ps1", ".psm1", ".bat", ".cmd", ".c", ".h", ".cc", ".cpp", ".hpp", ".cs"),
            *(".go", ".java", ".kt", ".swift", ".rb", ".php", ".pl", ".r", ".jl", ".gd", ".zig"),
        ),
        "CHK-1",
        "standards/checks.md",
    ),
}
# Git starts its hooks with its own small shell, also on Windows. They only start the check command.
SHELL_FILES = frozenset({"checks/hooks/pre-commit", "checks/hooks/commit-msg"})

# LAY-1, LAY-2 and LAY-3: what the code in each top folder may import from the others.
MAY_USE = {
    "tools": frozenset({"tools"}),
    "ai": frozenset({"ai", "tools"}),
    "projects": frozenset({"projects", "tools"}),
    "research": frozenset({"research", "ai", "tools"}),
    "checks": frozenset({"checks"}),
}

BORROWED_FILE = re.compile(r"^borrowed/[^/]+/")
