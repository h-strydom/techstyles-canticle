"""One page on which the owner reads every piece. It stands alone: no script, picture or other file."""

import json
from dataclasses import dataclass
from html import escape
from typing import cast

from crucible.civs.load import DATA, Catalogue
from crucible.civs.model import VERSIONS, Piece
from crucible.civs.parts import TEAM
from crucible.civs.words import Words

_SLOTS = {"unit": "unique unit", "bonus": "bonus", "team": "team bonus", "technology": "unique technology"}
_STYLE = """
body{margin:0;background:#2a2016;color:#2a1d0e;line-height:1.4;
font-family:"Palatino Linotype","Book Antiqua",Palatino,Georgia,serif}
main{max-width:78em;margin:0 auto;background:#f1e4c3;padding:1.5em 2em 3em}
h1,h2,h3{color:#7a1e14;font-variant:small-caps;margin:1.4em 0 .4em}
h1{margin-top:0}
a{color:#1f5f9a}
table{width:100%;border-collapse:collapse;background:#fbf3df;table-layout:fixed}
th,td{border:1px solid #b8862b;padding:.35em .6em;text-align:left;vertical-align:top;overflow-wrap:anywhere}
th:first-child,td:first-child{width:16%}
thead th:nth-child(2){color:#55534e}
thead th:nth-child(3){color:#2a7a1a}
thead th:nth-child(4){color:#8a5000}
small,.none{color:#55401f}
.new{font-variant:normal;font-size:.55em;border:1px solid #7a1e14;border-radius:.3em;padding:.1em .5em;
vertical-align:middle}
li{margin:.3em 0}
"""


@dataclass(frozen=True)
class Question:
    """Something that the owner is asked, with what we would do."""

    ask: str
    suggest: str


@dataclass(frozen=True)
class Notes:
    """What stands below the tables."""

    questions: tuple[Question, ...]
    left_out: dict[str, list[str]]


class _Notes(dict[str, object]):
    pass


def notes() -> Notes:
    """Read the questions and the list of what no piece says."""
    raw = cast("_Notes", json.loads((DATA / "page_notes.json").read_text(encoding="utf-8")))
    return Notes(
        questions=tuple(Question(*each) for each in cast("list[list[str]]", raw["questions"])),
        left_out=cast("dict[str, list[str]]", raw["left_out"]),
    )


def _row(words: Words, piece: Piece) -> str:
    name = piece.technology or piece.id.replace("_", " ").capitalize()
    kind = _SLOTS[piece.slot] + (f", {piece.age.capitalize()} Age" if piece.age else "")
    cells = [f"<th>{escape(name)}<br><small>{escape(kind)}</small></th>"]
    for version in VERSIONS:
        if version not in piece.versions:
            cells.append('<td class="none">none</td>')
            continue
        # The row already says whose the piece is, so the card need not.
        said = words.card(piece, version).split(" Age). ")[-1]
        said = said.replace(TEAM, "") if piece.slot == "team" else said
        cells.append(f"<td>{escape(said)}</td>")
    return f"<tr>{''.join(cells)}</tr>"


def _table(words: Words, civ: str, pieces: list[Piece]) -> str:
    mark = ' <span class="new">new, proposed</span>' if pieces[0].proposed else ""
    head = "".join(f"<th>{each}</th>" for each in ("Piece", "Normal", "Improved", "Perfect"))
    rows = "\n".join(_row(words, each) for each in pieces)
    return f'<h2 id="{civ.lower()}">{civ}{mark}</h2>\n<table><thead><tr>{head}</tr></thead>\n{rows}\n</table>'


def page(catalogue: Catalogue) -> str:
    """Give the whole page as HTML."""
    words = Words(catalogue)
    civs: dict[str, list[Piece]] = {}
    for piece in sorted(catalogue.pieces.values(), key=lambda each: each.civ):
        civs.setdefault(piece.civ, []).append(piece)
    proposed = sum(pieces[0].proposed for pieces in civs.values())
    jumps = ", ".join(
        f'<a href="#{civ.lower()}">{civ}</a>' + (" (new)" if pieces[0].proposed else "") for civ, pieces in civs.items()
    )
    below = notes()
    asked = "\n".join(
        f"<li>{escape(each.ask)}<br><small>Suggestion: {escape(each.suggest)}</small></li>" for each in below.questions
    )
    missing = "\n".join(
        f"<li><b>{escape(civ)}</b>: {escape('; '.join(each))}.</li>" for civ, each in below.left_out.items()
    )
    tables = "\n".join(_table(words, civ, pieces) for civ, pieces in civs.items())
    return f"""<!DOCTYPE html>
<html lang="en">
<meta charset="utf-8">
<title>Crucible: the pieces of all {len(civs)} civilizations</title>
<style>{_STYLE}</style>
<main>
<h1>Crucible: the pieces of all {len(civs)} civilizations</h1>
<p>Each row is one piece that another civilization can get, in up to three versions.
The {proposed} civilizations marked <b>new, proposed</b> are for you to look through: nothing of them counts yet.
Nothing on this page was seen working in the game.</p>
<p>{jumps}</p>
<p><a href="#questions">The questions</a> and <a href="#left-out">what is not on this page</a> stand at the end.</p>
{tables}
<h2 id="questions">Questions</h2>
<ol>
{asked}
</ol>
<h2 id="left-out">What is not on this page</h2>
<p>Effects that only one piece has, and that we cannot say yet.</p>
<ul>
{missing}
</ul>
</main>
"""
