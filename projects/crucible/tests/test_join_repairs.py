"""What the review of the joined branches found."""

import json
from dataclasses import replace
from math import prod
from pathlib import Path

import pytest
from melee_battles import PRICES, battle
from run_rules import RULES, due, opened
from test_wild_boons import held_of
from test_wild_seen import FOUND

from crucible.civs.load import load
from crucible.civs.model import Effect
from crucible.civs.official import ATTRIBUTES
from crucible.feats.pay import standing
from crucible.give.later import elites
from crucible.give.model import Change, Command
from crucible.melee import items, save_file
from crucible.melee import pool as pools
from crucible.melee import progress as melee
from crucible.melee.battle_of import battle_of
from crucible.melee.fought import Taken
from crucible.melee.model import Chosen, Enemy, Kind, Side
from crucible.melee.pool import Modifier
from crucible.melee.save import Save
from crucible.melee.seen.plan import Given
from crucible.melee.seen.script import script
from crucible.melee.yours import yours
from crucible.mixing.model import Mix, Mixing, Swap
from crucible.mixing.stock import unproven
from crucible.report import Tally
from crucible.report_numbers import KILLER
from crucible.run import progress
from crucible.run.rules import Rules
from crucible.scenario_gifts import gifts_of
from crucible.screen.melee import Melee
from crucible.screen.result import feats_said
from crucible.screen.run import RunTable
from crucible.session import Session

CATALOGUE = load()
SWAPPED = Mixing(
    civ="Britons",
    main="Britons",
    mixes=(Mix("Britons", (Swap("britons/longbowman", "franks/throwing_axeman"),)),),
    unlocked=("Franks",),
)


def _table(tmp_path: Path, save: Save, *, runs: bool = True, rules: Rules = RULES) -> tuple[Melee, RunTable]:
    table = Melee(Session(None), rules.pool, PRICES, tmp_path / "save.json", sample=True, runs=runs)
    table.keep(save)
    return table, RunTable(table, rules, sample=True)


def _factor(commands: list[Command], thing: str) -> float:
    wanted = {CATALOGUE.things[thing][0]}
    works = str(ATTRIBUTES["work_rate"])
    return prod(c.value for c in commands if isinstance(c, Change) and c.what == works and c.target in wanted)


def _boon_battle(*boons: str, mixing: Mixing | None = None) -> list[Command]:
    rolled = replace(battle(side=Side.ALONE), enemies=(Enemy("Franks", ()),), boons=held_of(*boons))
    found = battle_of(rolled, pools.load(), 5, yours(mixing or Mixing(), unproven(CATALOGUE)))
    return list(gifts_of(CATALOGUE, found)[1])


def test_peoples_guard_also_takes_the_elite_of_a_swapped_unit() -> None:
    research = elites()["Throwing Axeman"]

    found = [c for c in _boon_battle("peoples_guard", mixing=SWAPPED) if isinstance(c, Change) and c.target == research]

    assert any(c.effect == "cDisableTech" for c in found)
    assert not any(c.what == "cAttrSetState" and c.value == 1 for c in found)


def test_the_card_of_peoples_guard_is_about_the_unit_that_stands_there(tmp_path: Path) -> None:
    rules = replace(RULES, stock=unproven(CATALOGUE))
    save = opened()
    assert save.run
    run = replace(save.run, picks=(Chosen("peoples_guard", "People's Guard", 1, 30),))
    _, table = _table(tmp_path, replace(save, run=run, mixing=SWAPPED), rules=rules)

    said = table.page().held[0].gives

    assert "food" in said  # what the Throwing Axeman costs beside gold
    assert "wood" not in said  # the Longbowman's, who is not there


def test_merchant_prince_gives_the_whole_of_what_it_says() -> None:
    assert _factor(_boon_battle("merchant_prince"), "Trade Cart") == pytest.approx(3)


def test_the_match_that_shows_modifiers_is_written_through_the_caps() -> None:
    fast = Effect("times", stat="work_rate", on=("@trade_units",), value=3.0)
    pool = replace(pools.load(), modifiers=(Modifier("fast", "Fast", Kind.BOON, 1, effects=(fast,)),))
    found = replace(FOUND, given=(Given(1, "fast", 1, "x"),))

    text = script(CATALOGUE, pool, found, dict.fromkeys(range(1, len(found.civs) + 1), (10, 10)))

    cart, works = CATALOGUE.things["Trade Cart"][0], ATTRIBUTES["work_rate"]
    assert f"cMulAttribute, {cart}, {works}, 1.5" in text


def test_the_item_that_is_sure_is_drawn_as_such_also_after_a_king_was_killed() -> None:
    offered = items.all_of(items.load())
    open_one = next(each for each in offered if not each.unique)
    owned = {each.id: each.versions[-1] for each in offered if each is not open_one}
    rolled = replace(battle(side=Side.ALONE), enemies=(Enemy("Franks", ()), Enemy("Goths", ())))
    killed = Tally({KILLER: 1}, {})
    for seed in range(1, 9):  # an ordinary draw picks any item, so one battle could hit it by luck
        save = Save(playing=replace(rolled, seed=seed), playing_as=Taken(king_draws=1), mark=7)
        save = replace(save, dry=PRICES.item_certain_after, owned=owned)
        result = melee.Result(7, won=True, defeated=(True, True), players=(Tally({}, {}), killed, Tally({}, {})))

        _, rewards = melee.settle(save, result, PRICES, offered)

        assert open_one.id in [each.item.id for each in rewards if each.by is None and each.item]


def _begun() -> Save:
    return progress.play(opened(), RULES)


def test_a_run_that_has_begun_stays_in_sight_when_no_new_one_could_be_filled(tmp_path: Path) -> None:
    table, _ = _table(tmp_path, _begun(), runs=False)

    wins = table.screen().wins

    assert wins
    assert wins.crucible


def test_nothing_speaks_of_a_run_that_was_not_begun_when_none_could_be_filled(tmp_path: Path) -> None:
    table, _ = _table(tmp_path, opened(), runs=False)

    assert table.screen().wins is None


@pytest.mark.parametrize(("save", "version"), [(due(), 4), (opened(), 5)], ids=["no open run", "an open run"])
def test_only_a_save_with_an_open_run_is_closed_to_older_builds(tmp_path: Path, save: Save, version: int) -> None:
    path = tmp_path / "save.json"

    save_file.write(save, path)

    assert json.loads(path.read_text(encoding="utf-8"))["version"] == version
    assert save_file.parse(path.read_bytes()) == save


def test_a_feat_of_runs_waits_from_the_start_of_the_run_and_its_end_is_told(tmp_path: Path) -> None:
    table, run = _table(tmp_path, due())
    _ = run.page()
    _ = run.play()
    assert "runner" in {each.feat.id for each in standing(table.kept()) if each.due}

    end = run.pretend("won")

    assert not any("Runner" in line for line in end.lines)  # it was reached before this battle
    save = table.kept()
    assert any("Crowned" in line for line in feats_said(save, replace(save, runs_finished=1)))


def test_an_item_is_promised_only_while_one_can_still_come(tmp_path: Path) -> None:
    _, run = _table(tmp_path, due())
    assert run.page().brings_item
    full = {each.id: each.versions[-1] for each in RULES.items}

    _, run = _table(tmp_path, replace(due(), owned=full))

    assert not run.page().brings_item


@pytest.mark.parametrize("gone", ["lapsed", "removed"])
def test_a_worn_item_that_is_not_offered_any_more_is_left_out_of_the_run(gone: str) -> None:
    item = next(each for each in RULES.items if not each.unique)
    name = item.id if gone == "lapsed" else "no_such_item"
    save = _begun()
    assert save.run
    save = replace(save, run=replace(save.run, worn=((name, item.versions[0]),)))
    rules = replace(RULES, items=tuple(each for each in RULES.items if each is not item))

    _, mine, changes = progress.as_played(save, rules)

    assert not mine.effects
    assert bool(changes.left_out) == (gone == "lapsed")  # one that is not in the list has no name to say
