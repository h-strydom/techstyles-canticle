"""The AI scripts of our own. No script of another game or person is here."""

from importlib.resources import files

WITH_FLEEING = ("workers",)  # The test of the suite uses the part that the missions use.


def script(name: str) -> str:
    text = files("ror_missions").joinpath("scripts", f"{name}.per").read_text(encoding="utf-8")
    return f"{text}\n{script('general/flee')}" if name in WITH_FLEEING else text
