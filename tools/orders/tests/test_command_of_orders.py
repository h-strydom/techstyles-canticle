"""The command that starts the program on another computer. Here that computer is this one."""

import json
import sys
from pathlib import Path

from orders.command import main

RUNS = """import sys
from pathlib import Path
script = sys.argv[-1]
Path(sys.argv[1], "script").write_text(script)
Path(sys.argv[1], "source").write_bytes(sys.stdin.buffer.read())
sys.exit(int(Path(sys.argv[1], "code").read_text()))
"""


def test_the_program_goes_through_the_input(tmp_path: Path):
    settings = {
        "run": [sys.executable, "-c", RUNS, str(tmp_path)],
        **{name: ["true"] for name in ("status", "start", "stop")},
        **dict.fromkeys(("window", "program", "store"), "x"),
        "user_folder": "user of the game",
    }
    file = tmp_path / "settings.json"
    _ = file.write_text(json.dumps(settings))
    for code, answer in (("0", 0), ("7", 2)):
        _ = (tmp_path / "code").write_text(code)
        assert main(["--settings", str(file), "--seconds", "9", "--think", "50"]) == answer
    assert (tmp_path / "script").read_text() == "exec python3 - 'user of the game/profile' 9.0 50.0"
    assert b"class Courier" in (tmp_path / "source").read_bytes()
