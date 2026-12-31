"""The icons of the map card: one for each thing that rolled, its medal in place of words, the words for the hover."""

from pathlib import Path

import pytest
from melee_battles import LIVE, PRICES, battle

from crucible.maps.archetypes import ALL
from crucible.maps.dials import Dial, filled
from crucible.maps.make import Spec
from crucible.melee import field_map
from crucible.melee.model import Rolled
from crucible.screen.board import Cards
from crucible.screen.map_signs import signs
from crucible.screen.values import MapSign

ART = Path(__file__).parents[3] / "borrowed" / "game-art"


def said(kind: str, **chosen: str) -> dict[str, tuple[str, int]]:
    """Give the words of each sign of a map of this kind, with its picture and medal."""
    return {each.words: (each.art, each.medal) for each in signs(ALL[kind].dials, chosen)}


def test_a_plain_arabia_has_the_five_resources_at_silver_and_nothing_else() -> None:
    assert said("arabia-2") == {
        f"Normal {name}": (art, 2)
        for name, art in (
            ("wood", "wood"),
            ("food", "food"),
            ("gold", "gold"),
            ("stone", "stone"),
            ("Relics", "relics"),
        )
    }


def test_low_normal_and_high_are_bronze_silver_and_gold() -> None:
    found = signs(ALL["arabia-2"].dials, {"wood": "high", "gold": "low", "defence": "castle"})
    assert {(each.words, each.medal) for each in found} >= {("High wood", 3), ("Low gold", 1)}
    assert [each.words for each in found if each.row == "start"] == ["Fortified: a Castle"]


def test_what_a_feature_holds_is_very_low_and_has_no_medal() -> None:
    found = said("pit", centre="gold")
    assert found["Very low gold: most of it is in the pit"] == ("gold", 0)
    assert found["Gold pit"] == ("gold-pile", 0)
    assert found["Normal wood"] == ("wood", 2)


def test_closed_fortified_and_developed_show_only_where_they_rolled() -> None:
    found = said("arabia-2", start="fortified", developed="camps", ponds="ponds", sites="both")
    assert found["Closed: fortified palisade walls"] == ("palisade", 2)
    assert found["Developed: drop-off sites"] == ("drop-off", 1)
    assert {"Ponds", "Monument that can be captured", "Ruins that give small buffs"} <= set(found)
    assert not any(each.startswith("Fortified") for each in found)


def test_an_old_map_shows_only_what_its_dials_roll() -> None:
    assert said("golden-pit", mines="rich", middle="wood") == {
        "Normal food": ("food", 2),
        "High gold": ("gold", 3),
        "High stone": ("stone", 3),
        "Wood in the middle": ("wood", 0),
    }


def test_a_new_value_or_dial_appears_with_the_words_of_the_data() -> None:
    band = Dial("band", {"forest": "Forest divide", "marsh": "Marsh divide"}, "forest")
    weather = Dial("weather", {"clear": "", "fog": "Fog"}, "clear")
    passages = Dial("passages", {"2": "Two passages"}, "2")
    found = signs((band, passages, weather), {"band": "marsh", "weather": "fog"})
    assert [(each.words, each.row, each.medal) for each in found] == [
        ("Marsh divide, two passages", "map", 0),
        ("Fog", "map", 0),
    ]


def test_every_value_of_every_map_has_a_picture_that_is_here() -> None:
    every: set[MapSign] = set()
    for kind in ALL:
        dials = ALL[kind].dials
        for dial in dials:
            for value in dial.choices:
                every |= set(signs(dials, filled(dials, {}) | {dial.name: value}))
    assert {each.art for each in every} <= {
        each.stem for folder in ("rolls", "signs") for each in ART.glob(f"{folder}/*.webp")
    }
    assert len({each.words for each in signs(ALL["pit"].dials, {"sites": "both", "ponds": "ponds"})}) == 9


def test_the_board_carries_the_signs_of_its_map() -> None:
    board = Cards(LIVE, PRICES).board(battle())
    assert board.signs
    assert all(each.words for each in board.signs)


def played_on(monkeypatch: pytest.MonkeyPatch, kind: str, **dials: str) -> None:
    """Let the battles that are shown from now on be on a map of this kind."""

    def spec(found: Rolled) -> Spec:
        return Spec(found.seed, kind, (1, 2), dials)

    monkeypatch.setattr(field_map, "spec", spec)


def test_a_map_with_levels_can_be_shown_on_the_table(monkeypatch: pytest.MonkeyPatch) -> None:
    played_on(monkeypatch, "pit", centre="gold")
    board = Cards(LIVE, PRICES).board(battle())
    assert (board.map, board.map_art) == ("Pit", "golden-pit")
    assert "Gold pit" in {each.words for each in board.signs}
    played_on(monkeypatch, "black-forest-2")
    assert Cards(LIVE, PRICES).board(battle()).map_art == "black-forest"


def test_the_signs_come_row_by_row_in_one_order_and_what_did_not_roll_takes_no_place() -> None:
    found = signs(ALL["pit"].dials, {"developed": "town", "start": "stone", "sites": "both", "ponds": "ponds"})
    assert [(each.row, each.art) for each in found] == [
        ("resources", "wood"),
        ("resources", "food"),
        ("resources", "gold"),
        ("resources", "stone"),
        ("resources", "relics"),
        ("map", "gold-pile"),
        ("map", "shore-fish"),
        ("map", "monument"),
        ("map", "ruins"),
        ("start", "stone-wall"),
        ("start", "town-center"),
    ]


@pytest.mark.parametrize(
    ("kind", "dial", "value", "words", "art"),
    [
        ("divide", "band", "cliffs", "Hills, two passages", "hills"),
        ("divide", "band", "everything", "Passes, two passages", "passes"),
        ("pit", "centre", "everything", "Treasure pit", "treasure"),
    ],
)
def test_a_new_feature_shows_once_with_its_name_and_the_sign_of_the_map(
    kind: str, dial: str, value: str, words: str, art: str
) -> None:
    found = signs(ALL[kind].dials, {dial: value})
    assert [(each.art, each.words) for each in found if each.row == "map"] == [(art, words)]


def test_every_level_map_has_a_picture_for_each_thing_in_its_middle(monkeypatch: pytest.MonkeyPatch) -> None:
    for kind, archetype in ALL.items():
        for dial in (each for each in archetype.dials if each.name == archetype.feature):
            for value in dial.choices:
                played_on(monkeypatch, kind, **{dial.name: value})
                picture = Cards(LIVE, PRICES).board(battle()).map_art
                assert (ART / "maps" / f"{picture}.webp").is_file(), (kind, value, picture)
