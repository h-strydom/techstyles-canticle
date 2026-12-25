"""Stands for the computer of the game in the tests of `Desktop`: it answers the scripts that `Desktop` sends.

It needs no shell, so the tests run on Windows too. Its first word is a folder, its second what to do.
"""

import re
import sys
import time
from pathlib import Path
from typing import cast


def files(folder: Path, script: str) -> int:
    path = folder / Path(cast("list[str]", re.findall(r"user/([\w./-]+)", script))[0]).name
    if script.startswith("mkdir"):
        _ = path.write_bytes(sys.stdin.buffer.read())
    elif script.startswith("rm"):
        path.unlink()
    elif "ls -1" in script:
        _ = sys.stdout.buffer.write(b"one.aoe2record\ntwo words.aoe2record\n")
    elif (folder / "busy").exists():
        busy = int((folder / "busy").read_text()) - 1
        _ = (folder / "busy").write_text(str(busy)) if busy else (folder / "busy").unlink()
        return 1
    elif path.exists():
        _ = sys.stdout.buffer.write(path.read_bytes())
    else:
        return 3
    return 0


def answer(folder: Path, script: str) -> int:
    out, program = sys.stdout.buffer, (folder / "program").read_bytes()
    with (folder / "scripts.txt").open("a", encoding="utf-8") as file:
        _ = file.write(script + "\n")
    if "user/" in script:
        return files(folder, script)
    if "getactivewindow" in script and (folder / "another window").exists():
        return 4
    if "xdotool type" in script and (folder / "keyboard elsewhere").exists():
        focused = script.find("windowfocus") != -1 and script.find("windowfocus") < script.find("xdotool type")
        _ = (folder / ("typed here" if focused else "typed elsewhere")).write_text(script)
    if "import" in script:
        if (folder / "no window").exists():
            return 3
        _ = out.write((folder / "picture").read_bytes())
    elif "grep" in script:
        _ = out.write(b"%d\n" % program.find(bytes.fromhex("bd04effe")))
    elif "head -c 16" in script:
        start = int(cast("list[str]", re.findall(r"tail -c \+(\d+)", script))[0]) - 1
        _ = out.write(program[start : start + 16])
    elif "slow" in script:
        time.sleep(20)
    elif "refuse" in script:
        print("no such key", file=sys.stderr)
        return 1
    return 0


def status(folder: Path) -> None:
    first, *others = (folder / "status").read_text().split()
    if others:
        _ = (folder / "status").write_text(" ".join(others))
    print(first)


if __name__ == "__main__":
    place = Path(sys.argv[1])
    if sys.argv[2] == "status":
        status(place)
    elif sys.argv[2] == "fail":
        sys.exit("it is night")
    elif sys.argv[2] != "run":
        _ = (place / sys.argv[2]).write_text("done")
    else:
        sys.exit(answer(place, sys.argv[3]))
