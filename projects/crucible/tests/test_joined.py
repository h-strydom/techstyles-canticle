"""What exists only with the Crown Shop and the achievements together, asked through the real table.

The game is made up: it is a report file, written as the script of a won battle would write it.
"""

import secrets
from collections import Counter
from collections.abc import Mapping
from dataclasses import replace
from itertools import product
from pathlib import Path
from typing import cast, final

import pytest
from melee_battles import POOL_FILE
from mixing_proofs import proven
from report_files import written
from run_rules import RULES, due
from test_session import player_folder

from crucible import window
from crucible.achievements import held
from crucible.melee import field_map, pool, save_file
from crucible.melee.pool import Pool
from crucible.melee.save import Save
from crucible.mixing.model import Mixing
from crucible.mixing.stock import Stock
from crucible.run import crown, progress
from crucible.run.rules import Rules
from crucible.screen import start
from crucible.session import SCENARIO

_CODES = {"moderate": 2, "hard": 1, "hardest": 0, "extreme": -1}  # what the script calls them
_BONUS = "britons/shepherds"
_UPGRADES = {"all_in": 1, "swaps": 3, "twice_blessed": 1, "lost_arts": 1, "grand_design": 3}


@final
class Game:
    """The real table with a player's folder, and a game that says of each battle that it was won."""

    def __init__(
        self, folder: Path, monkeypatch: pytest.MonkeyPatch, seed: int, bought: Mapping[str, int], **held: object
    ) -> None:
        stock = proven(folder)
        offered = pool.load(POOL_FILE)

        def rules(*_given: object, **_named: object) -> Rules:
            return replace(RULES, stock=stock)

        def shown(*_given: object) -> Stock:
            return stock

        def seen(*_given: object) -> Pool:
            return replace(offered, test=False)

        def dealt(_most: int) -> int:
            return seed - 1

        monkeypatch.setattr(start, "stock", shown)
        monkeypatch.setattr("crucible.screen.start.pool.offered", seen)
        monkeypatch.setattr(start, "Rules", rules)
        monkeypatch.setattr(secrets, "randbelow", dealt)
        self.profile = player_folder(folder / "player")
        self.saves = saves = folder / "saves"
        _ = start.desk(self.profile.folder, saves).new_game()
        self.path = next(saves.rglob("*.json"))
        save_file.write(replace(self.save(), upgrades=dict(bought), runs=1, **held), self.path)
        self.table = window.Table(start.desk(self.profile.folder, saves))
        _ = self.table.open(self.path.stem)

    def save(self) -> Save:
        found = save_file.read(self.path).save
        assert found
        return found

    def win(self, played: str) -> None:
        """Take the next battle of the run into the game, win it on `played`, and take a boon if one waits."""
        said = self.table.run_play()
        assert said["state"] == "waiting", said
        run = self.save().run
        assert run
        enemies = len(run.battles[run.stage].enemies)
        players = [(1, 1, 0, -1), *((number + 2, 2, 1, -1) for number in range(enemies))]
        report = written(run.mark, 600, 1, players, difficulty=_CODES[played])
        _ = self.profile.report(SCENARIO).write_bytes(report)
        said = self.table.run_match()
        assert said["state"] == "won", said
        _ = self.table.run_seen()
        if (run := self.save().run) and run.cards:
            page = self.table.run_page()
            _ = self.table.run_pick(cast("int", page["offer_number"]), 0)


def _maps(save: Save) -> int:
    assert save.run
    return max(Counter(field_map.spec(each).archetype for each in save.run.battles).values())


def _three_of_a_map_by_a_swap() -> tuple[int, int]:
    """Find a run that has no map three times as dealt, and the battle whose swap makes it so."""
    for seed, place in product(range(1, 400), range(5)):
        opened = progress.open_run(replace(due(), upgrades={"swaps": 3}), RULES, seed)
        if _maps(opened) < 3 and _maps(crown.swap(opened, RULES, place)) >= 3:
            return seed, place
    raise AssertionError("No swap gives a map three times.")


def test_a_swapped_map_and_all_in_and_a_doubled_bonus_win_achievements(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    seed, place = _three_of_a_map_by_a_swap()
    game = Game(tmp_path, monkeypatch, seed, _UPGRADES)
    _ = game.table.twice(_BONUS)
    _ = game.table.run_page()
    _ = game.table.run_crown("swaps", str(place))
    _ = game.table.run_difficulty(3)  # hard
    _ = game.table.run_crown("all_in", "0")

    game.win("hardest")  # All In asks one step more than was chosen
    for _times in range(4):
        game.win("hard")

    save = game.save()
    first = save.run_battles[0]
    assert (first.played_on, first.rolled.difficulty) == ("hardest", "hard")
    assert any(each.base == _BONUS for each in first.taken.swaps)
    assert {"home_ground", "first_crown", "iron_crown"} <= {each.id for each in held.due(save)}


@pytest.mark.parametrize(("art", "unedited"), [("", True), ("Paladin", False)])
def test_a_lost_art_is_an_edit_of_the_civilization(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, art: str, *, unedited: bool
) -> None:
    game = Game(tmp_path, monkeypatch, 1, _UPGRADES)
    if art:
        _ = game.table.lost_art(art)
    _ = game.table.run_page()
    _ = game.table.run_difficulty(5)  # extreme

    for _times in range(5):
        game.win("extreme")

    assert ("true_colours" in {each.id for each in held.due(game.save())}) is unedited


def test_a_swap_of_an_achievement_comes_on_top_of_what_was_bought(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    others = Mixing(civ="Britons", main="Britons", unlocked=("Franks", "Goths", "Celts", "Mongols", "Vikings"))
    game = Game(tmp_path, monkeypatch, 1, {"civ_bonuses": 1}, accepted=("patchwork",), mixing=others)

    assert _bonuses_swapped(game) == 2  # the bought civ bonus and the earned one


def _bonuses_swapped(game: Game) -> int:
    """Swap every civ bonus that the table lets you swap, and count them."""
    swapped = 0
    for place in [each for each in _listed(game.table.your_civs(), "places") if each["kind"] == "bonus"]:
        options = _listed(game.table.options(cast("str", place["key"])), "options")
        if fits := [each for each in options if not (each["lock"] or each["own"] or each["current"])]:
            fits.sort(key=lambda each: cast("int", each["cost"]))  # the room has to take both
            _ = game.table.swap(cast("str", place["key"]), cast("str", fits[0]["key"]))
            swapped += 1
    return swapped


def _listed(answer: Mapping[str, object], name: str) -> list[dict[str, object]]:
    return cast("list[dict[str, object]]", answer[name])


@pytest.mark.parametrize("branch", ["crown_shop", "achievements"])
def test_a_save_of_each_branch_opens_in_the_joined_program(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, branch: str
) -> None:
    game = Game(tmp_path, monkeypatch, 1, {})
    before = (Path(__file__).parent / "data" / f"save_{branch}.json").read_text(encoding="utf-8")
    _ = game.path.write_text(before, encoding="utf-8")
    game.table = window.Table(start.desk(game.profile.folder, game.saves))
    assert game.table.open(game.path.stem)["opened"]

    for door in (game.table.screen, game.table.your_civs, game.table.run_page, game.table.feats, game.table.crown_shop):
        _ = door()

    save = game.save()
    assert save.run
    if branch == "crown_shop":
        assert (save.refunded, save.run.all_in, save.upgrades["second_thoughts"]) == (2, -1, 2)
        assert save.mixing.of("Britons").lost == "Paladin"
    else:
        assert save.accepted == ()  # what it had taken by itself is asked again
        assert (save.run.extra_boons, save.run_battles[0].played_on) == (1, "extreme")


def test_a_second_team_bonus_takes_its_part_of_the_room(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    others = Mixing(civ="Britons", main="Britons", unlocked=("Goths", "Franks", "Celts", "Mongols", "Vikings"))
    game = Game(tmp_path, monkeypatch, 1, {"team_bonus": 2}, mixing=others)
    assert game.table.your_civs()["used"] == 0
    offered = _listed(game.table.options("added:team"), "options")
    fits = next(each for each in offered if each["key"] and not each["lock"])
    assert cast("int", fits["cost"]) > 0

    yours = game.table.swap("added:team", cast("str", fits["key"]))

    (added,) = [each for each in _listed(yours, "places") if each["key"] == "added:team"]
    assert yours["used"] == added["cost"] == fits["cost"]
