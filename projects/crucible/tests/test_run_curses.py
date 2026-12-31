"""The page shows each curse as strong as the script of the battle gives it, and says whom it falls on."""

from pathlib import Path

import pytest
from melee_battles import PRICES
from run_rules import RULES, due, only

from crucible.civs.load import load
from crucible.melee.battle_of import battle_of
from crucible.melee.model import Kind
from crucible.melee.yours import Yours
from crucible.run import progress
from crucible.run.themes import Theme
from crucible.screen import modifier_words
from crucible.screen.melee import Melee
from crucible.screen.run import RunTable
from crucible.screen.run_values import RunModifier
from crucible.session import Session


@pytest.mark.parametrize("theme", RULES.themes, ids=[each.id for each in RULES.themes])
def test_what_is_shown_is_what_the_script_gives_in_all_five_battles(tmp_path: Path, theme: Theme) -> None:
    rules = only(theme.id)
    chosen = rules.themes[0]
    ids = {*chosen.holds, *(each.id for battle in chosen.curses for each in battle)}
    ids |= {each.id for each in chosen.boss.curses}
    modifiers = [each for each in rules.pool.modifiers if each.id in ids]
    catalogue = load()
    for seed in (1, 2, 3):
        melee = Melee(Session(None), rules.pool, PRICES, tmp_path / f"{seed}.json", sample=True)
        melee.keep(progress.open_run(due(), rules, seed))
        page = RunTable(melee, rules, sample=True).page()
        run = melee.kept().run
        assert run
        assert page.theme
        for place, shown in enumerate(page.battles):
            enemies = battle_of(run.battles[place], rules.pool, 1, Yours()).players[1:]
            column = {each.name: each for each in shown.curses}
            always: dict[str, RunModifier] = {each.name: each for each in page.theme.always}
            used: set[str] = set()
            for number, enemy in enumerate(enemies):
                boss = number == 0 and place == len(page.battles) - 1
                for modifier in modifiers:
                    level = min(enemy.effects.count(each) for each in modifier.effects)
                    if modifier.kind is Kind.GLOBAL:
                        level = min(level, 1)
                    names = [f"Boss: {modifier.name}"] * boss + [modifier.name]
                    name = next((each for each in names if each in column), modifier.name)
                    told = column.get(name) or always.get(name)
                    if not level:
                        assert told is None, (place, number, name)
                        continue
                    assert told, (place, number, name)
                    used.add(name)
                    words = modifier_words.said(catalogue, modifier.effects, level)
                    assert told.text.startswith(f"{words}: "), (place, number, name, told.text)
                    if told.text.endswith(": Enemies"):
                        assert all(min(each.effects.count(e) for e in modifier.effects) == level for each in enemies)
            assert set(column) <= used, (place, set(column) - used)
