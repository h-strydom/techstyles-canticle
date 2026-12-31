"""Finds what a typed name means: a whole title, a part of it, with or without blanks, hyphens and capitals."""

from collections.abc import Sequence
from difflib import get_close_matches

SHORTEST = 3  # A shorter piece fits by chance.


class UnknownNameError(Exception):
    """No single title fits. The message says what to type."""


def _plain(text: str) -> str:
    return "".join(letter for letter in text.casefold() if letter.isalnum())


def _nearest(word: str, titles: Sequence[str]) -> str | None:
    known = {_plain(part): title for title in titles for part in (title, *title.split()) if len(part) > SHORTEST}
    close = get_close_matches(_plain(word), known, n=1)
    return known[close[0]] if close else None


def matched(word: str, titles: Sequence[str]) -> str:
    """Return the one title that the word means.

    Raises:
        UnknownNameError: none or several fit.
    """
    plain = _plain(word)
    exact = [title for title in titles if _plain(title) == plain]
    fitting = exact or [title for title in titles if len(plain) >= SHORTEST and plain in _plain(title)]
    if len(fitting) == 1:
        return fitting[0]
    if fitting:
        raise UnknownNameError(f"'{word}' fits several: {', '.join(fitting)}.")
    if near := _nearest(word, titles):
        raise UnknownNameError(f"There is no '{word}'. Did you mean '{near}'?")
    raise UnknownNameError(f"There is no '{word}'. There are: {', '.join(titles)}.")


def matched_all(words: Sequence[str], titles: Sequence[str]) -> list[str]:
    """Return the titles of the words. A title typed without quotes is several words, and counts as one."""
    if len(words) > 1:
        whole = _plain("".join(words))
        if found := [title for title in titles if _plain(title) == whole]:
            return found
    return list(dict.fromkeys(matched(word, titles) for word in words))
