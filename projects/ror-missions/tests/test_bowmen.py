"""Every wave brings soldiers who shoot: whoever sends soldiers over land trains them, and a wave takes them along."""

import pytest
from mission_reading import rules

from ror_missions.army_defaults import with_army
from ror_missions.bowmen import BESIDE, SHOOT
from ror_missions.kept import KEPT, all_missions, load
from ror_missions.layout import short_name
from ror_missions.opponents import script_for
from ror_missions.settings import Settings, all_settings, rome_id

MISSIONS = {short_name(mission): mission for mission in all_missions(KEPT)}
NOT_YET = "He is in the Stone Age for good, and nobody there can train a soldier who shoots."
# Opponent and why his waves get nobody new who shoots.
WITHOUT: dict[str, str] = {"glory-of-greece-1.3": NOT_YET}


def _his(mission: str, number: int) -> Settings:
    return with_army(all_settings()[mission][str(number)], load(MISSIONS[mission]).players[number - 1])


def _sends_by_land(settings: Settings) -> bool:
    attack = settings.get("attack", {})
    return bool(attack and not attack.get("how")) or "landing" in settings


SENDERS = [
    (mission, int(number))
    for mission, players in all_settings().items()
    for number, his in players.items()
    if _sends_by_land(his) and any(kind not in BESIDE for kind in his.get("trains", {}))
]


@pytest.mark.parametrize(("mission", "number"), SENDERS)
def test_who_sends_soldiers_over_land_trains_some_who_shoot(mission: str, number: int) -> None:
    trains = _his(mission, number).get("trains", {})
    shooting = [kind for kind in trains if kind in SHOOT]
    if f"{mission}.{number}" in WITHOUT:
        assert not shooting, "He trains some after all: take him off the list."
        return
    assert shooting
    others = sum(count for kind, count in trains.items() if kind not in SHOOT | BESIDE)
    # Where all go after a thing at once, one is enough, in place of one other: the waves keep their minute and size.
    follows = "follows" in _his(mission, number).get("attack", {})
    assert sum(trains[kind] for kind in shooting) >= (1 if follows else (others + 1) // 2)
    text = script_for(load(MISSIONS[mission]), mission, number)
    assert any(f"(train {rome_id(kind)})" in text for kind in shooting)


@pytest.mark.parametrize(("mission", "number"), [each for each in SENDERS if f"{each[0]}.{each[1]}" not in WITHOUT])
def test_a_wave_waits_for_one_who_shoots_and_takes_him(mission: str, number: int) -> None:
    text = script_for(load(MISSIONS[mission]), mission, number)
    attack = _his(mission, number).get("attack", {})
    if attack and not attack.get("how") and "follows" not in attack:
        (leaves,) = {rule.partition("=>")[0] for rule in rules(text) if "(up-create-group 0 0 c: wave)" in rule}
        assert "(up-compare-goal gl-bows > 0)" in leaves
    if "landing" in all_settings()[mission][str(number)]:
        assert any("landing-shooters" in rule for rule in rules(text) if "gl-picking 1" in rule)
