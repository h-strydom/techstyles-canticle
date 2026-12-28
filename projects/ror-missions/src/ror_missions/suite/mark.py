"""Reads what `object-data-group-flag` says about a man: the mark that a group of a script leaves on him.

Our scripts tell by it who is in a wave, and who is in none (guards_home.py). A man who was never marked reads -2 by
the public list of the commands. What he reads when the mark was taken off again, or when his group was made anew
without him, was not known. One run on 2026-12-28 said that taken off he reads -2 again, and that left out of a group
which is made anew he keeps its number. The chat says each value.
"""

from ror_missions.our_scripts import in_numbers, script
from ror_missions.suite.cell import Cell, Step, Window
from ror_missions.suite.entry import Entry, ours
from ror_missions.suite.seen import any_of
from scenarios.library import Trigger

CLUBMAN = 281
SQUAD = 5  # The number of the group, which its mark is.
UNMARKED = -2
FIRST_SIGNAL = 200  # Two for each test, and nothing else in the suite sends these.
SIGHT = Window(16, 40)
ADD, REMOVE = "(up-modify-group-flag 1 c: squad)", "(up-modify-group-flag 0 c: squad)"
ANEW = "(up-create-group 0 0 c: squad)"  # After a reset the search is empty, so the group is made anew without him.


def mark_script(name: str, number: int, *, marks: str, then: str, expected: int) -> str:
    """Return the script of one test. `number` counts the tests of this map."""
    said = FIRST_SIGNAL + 2 * number
    text = script("mark").replace("    ; marks\n", f"    {marks}\n" if marks else "")
    text = text.replace("    ; then\n", f"    {then}\n" if then else "")
    words = {
        "man-kind": CLUBMAN,
        "man-name": name,
        "wanted-value": expected,
        "signal-good": said,
        "signal-bad": said + 1,
    }
    for word, value in words.items():
        text = text.replace(word, str(value))
    return in_numbers(text)


def _says(signal: int) -> Step:
    def step(trigger: Trigger) -> None:
        _ = trigger.new_condition.ai_signal(ai_signal=signal)

    return step


def _entry(number: int, name: str, claim: str, does: tuple[str, str], expected: int) -> Entry:
    marks, then = does
    marker = ours(f"Marker {number}")

    def build(cell: Cell) -> None:
        _ = cell.put(marker, CLUBMAN, (5, 5))
        cell.runs(marker, mark_script(name, number, marks=marks, then=then, expected=expected))
        good, other = _says(FIRST_SIGNAL + 2 * number), _says(FIRST_SIGNAL + 2 * number + 1)
        cell.needs("the script read a value", SIGHT, any_of([good, other]))
        cell.must(f"he reads {expected}", SIGHT, good)
        cell.never("he reads another value, see the chat", SIGHT, other)

    return Entry(f"mark: {name}", claim, (10, 10), (marker,), build)


MARK = (
    _entry(0, "never marked", "a man who was never marked reads -2", ("", ""), UNMARKED),
    _entry(1, "marked", "a marked man reads the number of the group", (ADD, ""), SQUAD),
    _entry(2, "taken off", "a man whose mark was taken off reads -2 again", (ADD, REMOVE), UNMARKED),
    _entry(3, "group made anew", "a man left out of his group, made anew, keeps its number", (ADD, ANEW), SQUAD),
)
