"""Packs Crucible into one file with PyInstaller, and tries it. Run it on the system that the file is for:

`uv run --package crucible --group build crucible-pack`
"""

import hashlib
import os
import subprocess
import sys
import time
from collections.abc import Callable, Sequence
from importlib.resources import files
from pathlib import Path

import logbook
from crucible import packed_proofs, release
from crucible.civs import load as civs
from crucible.melee import items, pool
from crucible.screen import start

NAME = "Crucible"
# What is read as a file at run time, or imported by a name in a string.
BROUGHT = (
    "--collect-data=crucible",
    # Only its data and modules. All of it would also pack two programs that check XS, one of them a foreign .exe.
    "--collect-data=AoE2ScenarioParser.versions",
    "--collect-data=AoE2ScenarioParser.datasets",
    "--collect-submodules=AoE2ScenarioParser",
)

Run = Callable[[Sequence[str]], int]


def _run(command: Sequence[str]) -> int:
    return subprocess.run(command, check=False).returncode


def _list_proofs(folder: Path, repository: Path) -> str:
    """Write the list of proofs that the packed program reads. Give what stops the packing, or nothing."""
    try:
        found = packed_proofs.checked(items.with_items(civs.load(), items.load()), pool.load(), repository)
    except packed_proofs.LapsedProofError as problem:
        return str(problem)
    packed_proofs.write(folder / "build" / packed_proofs.FILE_NAME, found)
    print(f"Proofs: {len(found)} matches that are named in result files.")
    return ""


def command(folder: Path) -> list[str]:
    """Return the call of PyInstaller. It writes only into `dist` and `build` in this folder."""
    version = folder / "build" / release.FILE_NAME
    version.parent.mkdir(parents=True, exist_ok=True)
    _ = version.write_text(logbook.version(folder), encoding="utf-8")  # the packed program has no git to ask
    letters = folder.parents[1] / "borrowed" / "tex-gyre-pagella"
    # The screens hold the letters, so the program carries their licence (BOR-2).
    licences = (
        f"--add-data={letters / each}{os.pathsep}licences/tex-gyre-pagella" for each in ("LICENSE.txt", "lppl.txt")
    )
    return [
        *(sys.executable, "-m", "PyInstaller", "--onefile", "--windowed", "--noconfirm", "--clean", "--noupx"),
        f"--name={NAME}",
        f"--distpath={folder / 'dist'}",
        f"--workpath={folder / 'build'}",
        f"--specpath={folder / 'build'}",
        *BROUGHT,
        *licences,
        f"--add-data={folder / 'build' / packed_proofs.FILE_NAME}{os.pathsep}crucible",
        f"--add-data={version}{os.pathsep}crucible",
        str(files("crucible") / "__main__.py"),
    ]


def main(run: Run = _run, folder: Path | None = None) -> int:
    """Pack, run the self-test of the packed file twice, and print what it took."""
    folder = folder or Path.cwd() / "projects" / "crucible"
    if not folder.is_dir():
        print("Run this in the top folder of Canticle.")
        return 2
    if problem := _list_proofs(folder, start.results_folder()):
        print(problem)
        return 1
    if run(["uv", "run", "pages"]):
        print("The screens could not be built.")
        return 1
    if run(command(folder)):
        print("PyInstaller failed. Its last lines above say why.")
        return 1
    packed = folder / "dist" / (f"{NAME}.exe" if sys.platform == "win32" else NAME)
    for turn in ("first", "second"):
        began = time.monotonic()
        if run([str(packed), "--self-test"]):
            print(f"The packed file failed its self-test at the {turn} start.")
            return 1
        print(f"Self-test, {turn} start: {time.monotonic() - began:.1f} s")
    print(f"{packed}: {packed.stat().st_size / 1_000_000:.1f} MB")
    print(f"SHA-256: {hashlib.sha256(packed.read_bytes()).hexdigest()}")
    return 0
