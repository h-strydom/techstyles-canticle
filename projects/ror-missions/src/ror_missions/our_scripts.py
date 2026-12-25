"""The AI scripts of our own. No script of another game or person is here."""

from importlib.resources import files


def script(name: str) -> str:
    return files("ror_missions").joinpath("scripts", f"{name}.per").read_text(encoding="utf-8")
