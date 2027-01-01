"""One part of a card: the number first, then the word for it, then who gets it."""

from dataclasses import dataclass, replace

TEAM = " (you and your allies)"


@dataclass(frozen=True)
class Part:
    """Read as "change what: who, note, ages"."""

    change: str
    what: str
    who: str = ""
    note: str = ""
    ages: str = ""
    team: bool = False  # Marked by itself, where the rest of the card is one's own.

    def text(self) -> str:
        head = " ".join(each for each in (self.change, self.what) if each)
        said = ", ".join(each for each in (f"{head}: {self.who}" if self.who else head, self.note, self.ages) if each)
        return said[0].upper() + said[1:] + (TEAM if self.team else "")


def join(words: list[str]) -> str:
    return words[0] if len(words) == 1 else f"{', '.join(words[:-1])} and {words[-1]}" if words else ""


def merged(parts: list[Part]) -> list[Part]:
    """Say each number once: first for all that it changes, then for all who get it."""
    return _by_who(_at_once(_by_what(_armour(_arrows(parts)))))


def _at_once(parts: list[Part]) -> list[Part]:
    """Say of what is free and instant both in one, as in "no research cost and instant research"."""
    instant = {replace(each, change="no"): each for each in parts if each.what == "instant research"}
    found: list[Part] = []
    joined: list[Part] = []
    for each in parts:
        other = instant.get(replace(each, what="instant research"))
        if other and each.change == "no" and each.what.endswith("research cost"):
            found.append(replace(each, what=f"{each.what} and instant research"))
            joined.append(other)
        else:
            found.append(each)
    return [each for each in found if each not in joined]


def _arrows(parts: list[Part]) -> list[Part]:
    """Leave out "when full" where the same arrows fly at any time."""
    always = {
        (each.change, each.who, each.ages, each.team)
        for each in parts
        if each.what.startswith(("arrow", "projectile")) and not each.what.endswith("when full")
    }
    return [
        each
        for each in parts
        if not (each.what.endswith("when full") and (each.change, each.who, each.ages, each.team) in always)
    ]


def _armour(parts: list[Part]) -> list[Part]:
    """Write melee and pierce armour as "+1/+2", unless the slash already stands for the ages."""
    pierce = {(each.who, each.ages, each.team): each for each in parts if each.what == "pierce armour"}
    found: list[Part] = []
    paired: list[Part] = []
    for each in parts:
        other = pierce.get((each.who, each.ages, each.team))
        if each.what == "melee armour" and other and "/" not in each.change + other.change:
            found.append(replace(each, change=f"{each.change}/{other.change}", what="armour"))
            paired.append(other)
        else:
            found.append(each)
    return [each for each in found if each not in paired]


def _by_what(parts: list[Part]) -> list[Part]:
    found: dict[Part, list[str]] = {}
    for each in parts:
        found.setdefault(replace(each, what=""), []).append(each.what)
    return [replace(key, what=_whats(whats)) for key, whats in found.items()]


# Words that stand once before or after all that a number changes, as in "food and gold cost".
_SHARED = (
    ("", " research cost"),
    ("bonus damage taken from ", " attacks"),
    ("", " cost"),
    ("", " armour"),
    ("", " from trade gold"),
    ("starting ", ""),
)


def _whats(whats: list[str]) -> str:
    if len(whats) == 1:
        return whats[0]
    for before, after in _SHARED:
        if all(each.startswith(before) and f" {each}".endswith(after) for each in whats):
            own = [f" {each}".removesuffix(after).strip().removeprefix(before) for each in whats]
            return f"{before}{join([each for each in own if each])}{after}".strip()
    return join(whats)


def _by_who(parts: list[Part]) -> list[Part]:
    """Join two single names. Longer lists stay apart, as a reader could not tell them from one."""
    found: list[Part] = []
    for each in parts:
        for place, before in enumerate(found):
            same = replace(before, who="") == replace(each, who="")
            if same and all(name and not _is_list(name) for name in (before.who, each.who)):
                found[place] = replace(before, who=f"{before.who} and {each.who}")
                break
        else:
            found.append(each)
    return found


def _is_list(who: str) -> bool:
    return " and " in who or ", " in who or " except " in who
