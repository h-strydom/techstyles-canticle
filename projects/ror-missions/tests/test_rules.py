import re
from dataclasses import replace
from pathlib import Path

import pytest
from made_up import Invented, Person, Placed, install, mission_file

from ror_missions.campaigns import Mission
from ror_missions.comfort import switched_on
from ror_missions.command import main
from ror_missions.documents import (
    BY_HAND,
    END,
    INDEX_START,
    RANGES_START,
    TREE_START,
    WONDERS_START,
    DamagedDocumentError,
    campaign_slug,
    facts_are_untouched,
    page,
)
from ror_missions.originals import read
from ror_missions.ranges import outranging
from ror_missions.rules import facts_for_rules

NOWHERE = (0.0, 0.0, 0.0, 0.0)
SETTINGS = r"first attack [^;]+; size [^;]+; target [^;]+; never [^;]+\."
GUIDES = "Wiki excerpt|Full guide|Campaign guide|Hints guide|Forum|FAQ"
MARK = rf"\((shown|seen|assumed|described, ({GUIDES})(( and|,) ({GUIDES}))*)\)"
LINE = re.compile(rf"- \*\*((Goal|Does|Never|You|Difficulty)\*\* {MARK}: .+|Settings\*\* {MARK}: {SETTINGS})$")
GRANARY, MARKET, TEMPLE, BRONZE, IRON, CENTER, WONDER = 0, 4, 7, 12, 13, 14, 15
MACEDONIAN = 16
OURS = Path(__file__).parents[1] / "rules"


def _facts(mission: Invented) -> str:
    return "\n".join(facts_for_rules(Mission("The Raids", 1, "First", mission_file(mission)), "the-raids-1"))


def test_writes_the_facts_of_a_mission(raid: Invented) -> None:
    shown = _facts(raid)
    assert "| **You**, Tribe (1) | blue | Hittite | Stone Age | 50 (ours 200) | 200, 150, 0, 100 |" in shown
    assert "- You: enemy of Ōkuni (2)" in shown
    assert "- (6, 6): War Chest\n- 9 pieces of Medium Wall, (0, 7) to (8, 7)" in shown
    assert "| **You**, Tribe (1) | Stone Age to Bronze Age | nothing |" in shown
    assert "| Ōkuni (2) | Bronze Age to Iron Age | nothing |" in shown
    assert "- the War Chest of Ōkuni (2) at (6, 6) is brought into (1, 2) to (3, 4)\n- Ōkuni (2) is defeated" in shown
    assert "**You also win** when this is true: all enemies are defeated: Ōkuni (2)." in shown
    assert "- Ōkuni (2): the Priest at (1, 2) is destroyed; and 2000 gold at one moment" in shown
    assert "nothing in this mission alone" in shown
    assert "SECRET" not in shown


@pytest.mark.parametrize(
    ("wish", "said"),
    [
        ((0, 0, 0, NOWHERE, 0, 0, -1, 3), "hold the Berry Bush at (4, 4)"),
        ((1, 109, -1, NOWHERE, 2, 0, -1, -1), "own 2 Town Center"),
        ((2, 0, 2, NOWHERE, 0, 0, -1, 77), "object 77, which is not on the map is destroyed"),
        ((3, 83, 2, NOWHERE, 4, 0, -1, -1), "4 Villager of Ōkuni (2) destroyed"),
        (
            (3, 0, 2, NOWHERE, 0, 0, -1, -1),
            "the file asks for the destruction of 0 things of Ōkuni (2), which may mean that nothing is left",
        ),
        ((5, 0, 1, NOWHERE, 0, 0, 5, 1), "the War Chest of Ōkuni (2) at (6, 6) is brought to the Priest at (1, 2)"),
        ((6, 0, -1, NOWHERE, 6, 2, -1, -1), "the Tool Age is reached"),
        ((6, 0, -1, NOWHERE, 13, 5, -1, -1), "hold 5 Discoveries"),
        ((6, 0, -1, NOWHERE, 99, 5, -1, -1), "5 of stock 99 at one moment"),
        ((7, 0, -1, NOWHERE, 0, 0, -1, -1), "explore"),
        ((8, 199, -1, (1, 2, 3, 4), 1, 0, -1, -1), "own 1 Sentry Tower inside (1, 2) to (3, 4)"),
        ((9, 50, 2, NOWHERE, 0, 0, -1, -1), "Ōkuni (2) has no Farm left"),
        ((10, 0, 7, NOWHERE, 0, 0, -1, -1), "player 7 is defeated"),
    ],
)
def test_says_each_goal_in_words(raid: Invented, wish: tuple[int, ...], said: str) -> None:
    raid.people[0].wishes = [wish]  # pyright: ignore[reportAttributeAccessIssue] each case is a whole wish
    assert f"**You win** when this is true:\n\n- {said}\n" in _facts(raid)


def test_calls_a_hero_by_name(raid: Invented) -> None:
    raid.people[1].objects.append((90, 233, 3.0, 3.0))
    raid.people[0].wishes = [(2, 0, 2, NOWHERE, 0, 0, -1, 90)]
    assert "- Hector of Ōkuni (2) at (3, 3) is destroyed" in _facts(raid)


def test_says_a_goal_once_when_the_file_repeats_it(raid: Invented) -> None:
    raid.people[0].wishes = [(10, 0, 2, NOWHERE, 0, 0, -1, -1)] * 2
    assert "- Ōkuni (2) is defeated (the file says it 2 times)" in _facts(raid)


@pytest.mark.parametrize(
    ("mode", "settings", "said"),
    [
        (0, (1, 0, 0, 0, 0, 0, 0), "**You win** when this is true: all enemies are defeated: Ōkuni (2)."),
        (0, (1, 0, 0, 0, 0, 0, 0), "an opponent wins when a Wonder stands for 2000 years."),
        (1, (1, 0, 5, 0, 0, 0, 0), "The file also holds the setting `artifacts 5`, which this mode does not use."),
        (4, (0, 0, 0, 0, 0, 0, 0), "To defeat every enemy does not win by itself."),
        (4, (0, 2, 0, 0, 0, 0, 0), "**You win** when this is true: hold 2 Ruins."),
        (4, (0, 0, 0, 0, 0, 900, 0), "**You win** when this is true: 900 gold."),
        (4, (1, 0, 0, 3, 0, 0, 1), "when this is true:\n\n- hold 3 Discoveries\n\nThe file also sets `conquest`"),
        (4, (1, 0, 0, 3, 0, 0, 1), "The file also sets `conquest`, and asks for all goals."),
        (4, (1, 0, 0, 0, 0, 0, 1), "**You win** when this is true: all enemies are defeated: Ōkuni (2)."),
    ],
)
def test_says_what_the_whole_map_asks(raid: Invented, mode: int, settings: tuple[int, ...], said: str) -> None:
    raid.people[0].wishes = []
    assert said in _facts(replace(raid, mode=mode, settings=settings))


def test_never_calls_a_neutral_player_an_enemy() -> None:
    you = Person("A", human=True, neutral=(2,))
    shown = _facts(Invented([you, Person("B", enemies=(1,))]))
    assert "it gives you no enemy" in shown
    assert "all enemies are defeated" not in shown
    you.enemies = (3,)
    shown = _facts(Invented([you, Person("B"), Person("C")]))
    assert "**You win** when this is true: all enemies are defeated: C (3)." in shown
    assert "Whether B (2), who are neutral to you, must fall as well is not known." in shown


def test_asks_nobody_alone_on_the_map_to_defeat_enemies() -> None:
    shown = _facts(Invented([Person("A", human=True)]))
    assert "defeat every enemy" not in shown
    assert "enemies" not in shown.partition("## 3.")[2]


def test_says_what_goes_with_a_building(raid: Invented) -> None:
    raid.people[0].off = (GRANARY,)
    shown = _facts(raid)
    follows = next(line for line in shown.splitlines() if line.startswith("- **You**, Tribe (1): "))
    assert "Also gone. Buildings: " in follows
    assert "Market" in follows
    assert "All technologies are given" not in shown
    raid.people[0].age = 4
    assert "All technologies are given from the start" in _facts(raid)


def test_says_a_goal_once_when_conquest_comes_to_the_same(raid: Invented) -> None:
    raid.people[0].wishes = [(10, 0, 2, NOWHERE, 0, 0, -1, -1)]
    assert "all enemies are defeated" not in _facts(raid)
    raid.people[0].enemies, raid.people[0].neutral = (), (2,)
    assert "gives you no enemy" not in _facts(raid)
    raid.people.append(Person("C"))
    raid.people[0].neutral, raid.people[0].enemies = (), (2, 3)
    assert "all enemies are defeated: Ōkuni (2), C (3)." in _facts(raid)


def test_names_only_limits_that_change_something(raid: Invented) -> None:
    raid.people[0].off = (WONDER, BRONZE)
    shown = _facts(raid)
    assert "| **You**, Tribe (1) | Stone Age to Tool Age | nothing |" in shown
    assert "Wonder" not in shown
    raid.people[0].off = (GRANARY, MARKET, CENTER, IRON)
    shown = _facts(raid)
    assert "| Granary, Town Center |" in shown
    assert "Market, already out by what is switched off before it." in shown
    raid.people[0].off, raid.people[0].civilization = (TEMPLE,), MACEDONIAN
    assert "Temple, which this people never has." in _facts(raid)


def test_allows_a_wonder_only_where_it_is_of_use(raid: Invented) -> None:
    raid.people[0].off, raid.people[0].wishes = (), [(1, 276, -1, NOWHERE, 1, 0, -1, -1)]
    assert "may be built by: **You**, Tribe (1)." in _facts(raid)
    raid.people[0].wishes = [(3, 276, 2, NOWHERE, 1, 0, -1, -1)]
    assert "may be built by: Ōkuni (2)." in _facts(raid)
    raid.people[0].wishes = [(2, 276, 2, NOWHERE, 0, 0, -1, 5)]
    assert "may be built by" not in _facts(raid)
    assert "may be built by: **You**, Tribe (1), Ōkuni (2)." in _facts(replace(raid, mode=0))
    raid.neutral.append((63, 159, 7.0, 5.0))
    assert "a Wonder stands or all Artifacts are held for 2000 years" in _facts(replace(raid, mode=0))


def test_the_rules_judge_each_mission_that_does_not_count_conquest() -> None:
    signs = ("To defeat every enemy does not win", "gives you no enemy", "Read strictly")
    asked = {_short(path) for path in _documents() if any(sign in path.read_text(encoding="utf-8") for sign in signs)}
    comfort = (OURS / "README.md").read_text(encoding="utf-8").partition("| Does it win? |")[2].partition("\n\n")[0]
    assert set(re.findall(r"\]\((.+?)\.md\)", comfort)) == asked


def test_gives_the_fourth_player_a_colour_that_nobody_has() -> None:
    people = [Person("A", human=True), *(Person(name) for name in "BCD")]
    assert "| D (4) | brown (here purple) |" in _facts(Invented(people))
    people += [Person(name) for name in "EFG"]
    assert "| D (4) | brown (here cyan) |" in _facts(Invented(people))
    assert "| D (4) | brown (here none is free) |" in _facts(Invented([*people, Person("H")]))


def test_finds_mounted_shooters_that_outrange_you() -> None:
    you = Person("A", human=True, objects=[(1, 5, 1, 1)])
    riders = Person("B", enemies=(1,), objects=[(2, 41, 5, 5)])
    town = Person("C", enemies=(1,), civilization=4, age=2, objects=[(3, 87, 5, 5), (4, 83, 5, 5)])
    friend = Person("D", objects=[(5, 41, 5, 5)])

    def found(own: Person) -> list[tuple[str, list[str], list[str]]]:
        original = read(mission_file(Invented([own, riders, town, friend])))
        return [(player.name, here, trains) for player, here, trains in outranging(original, original.players[0])]

    assert found(you) == [("B", ["Chariot Archer"], []), ("C", [], ["Chariot Archer"])]
    assert found(replace(you, objects=[(1, 6, 1, 1)])) == []


def test_the_watch_list_has_each_mission_with_something_to_watch() -> None:
    asked = [_short(path) for path in _documents() if "\n**Watch in" in path.read_text(encoding="utf-8")]
    listed = re.findall(r"\]\((.+?)\.md\)", (OURS / "watch-list.md").read_text(encoding="utf-8"))
    assert sorted(listed) == sorted(asked)


def test_shows_who_sees_whom_differently() -> None:
    you = Person("A", human=True, neutral=(2,), enemies=(3,))
    second = Person("B", enemies=(1, 3), with_allies=True)
    third = Person("C", enemies=(1,), age=4)
    shown = _facts(Invented([you, second, third]))
    assert "- You: enemy of C (3)" in shown
    assert "- **Not the same both ways:** You see B (2) as neutral, and B (2) sees you as enemy" in shown
    assert "- **Not the same both ways:** B (2) sees C (3) as enemy, and C (3) sees B (2) as ally" in shown
    assert "- Win together with their allies: B (2)" in shown
    assert "| C (3) | Iron Age, with all its technologies | nothing |" in shown
    assert "On the map for B (2):\n\n- nothing\n" in shown


def test_groups_what_stands_together() -> None:
    chain: list[Placed] = [(1, 83, 1, 1), (2, 70, 8, 1), (3, 109, 15, 1)]
    far: list[Placed] = [(10 + number, 73, 10.0 * number, 60.0) for number in range(12)]
    shown = _facts(Invented([Person("A", objects=[*chain, *far, (99, 330, 5, 5)])], size=(120, 70)))
    assert "- (15, 1): House, Town Center, Villager" in shown
    assert "- spread out, (90, 60) to (110, 60): 3 Clubman" in shown
    assert "Flag" not in shown


def test_shows_what_waits_for_an_owner(raid: Invented) -> None:
    assert "Gaia" not in _facts(raid)
    raid.neutral += [(60, 83, 7.0, 3.0), (61, 37, 7.0, 4.0), (62, 66, 1.0, 1.0)]
    raid.neutral.append((63, 159, 7.0, 5.0))
    shown = _facts(raid)
    assert "Gaia, meant for you and for no computer player:\n\n- (7, 3): Cavalry, Villager\n" in shown
    assert "Gaia, and owned by whoever captures it:\n\n- (7, 5): Artifact\n\n## 2. " in shown


def test_names_what_return_of_rome_lacks(raid: Invented) -> None:
    raid.neutral.append((50, 10, 2.0, 2.0))
    assert "No counterpart in Return of Rome:\n\n- A Discovery: " in _facts(raid)


@pytest.fixture
def folder(tmp_path: Path) -> Path:
    made = tmp_path / "rules"
    made.mkdir()
    parts = [f"{start}\n{END}\n" for start in (INDEX_START, TREE_START, WONDERS_START, RANGES_START)]
    _ = (made / "README.md").write_text("\n".join(["# Rules\n", *parts, "More\n"]), encoding="utf-8")
    return made


def test_writes_documents_and_keeps_what_people_wrote(
    installation: Path, folder: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    command = ["rules", "--from", str(installation), str(folder)]
    assert main([*command, "--only", "the-raids"]) == 0
    listed = (folder / "README.md").read_text(encoding="utf-8")
    assert "| 1 | [Raid No. 1](the-raids/1-raid-no-1.md) | done | not written |" in listed
    assert "| 1 | Raid No. 1 | no | not written |" in listed
    assert listed.endswith("More\n")
    document = folder / "the-raids" / "1-raid-no-1.md"
    text = document.read_text(encoding="utf-8")
    assert text.endswith(BY_HAND)
    changed = text.replace("Status: not written", "Status: approved\n\nOur own words").replace("ours 200", "ours 99")
    assert facts_are_untouched(text)
    assert not facts_are_untouched(changed)
    _ = document.write_text(changed, encoding="utf-8")
    _ = capsys.readouterr()
    assert main([*command, "--only", "the-raids", "--check"]) == 2
    assert "1-raid-no-1.md differs" in capsys.readouterr().err
    assert document.read_text(encoding="utf-8") == changed
    assert main([*command, "--only", "the-raids"]) == 0
    assert document.read_text(encoding="utf-8") == text.replace("not written", "approved\n\nOur own words")
    assert "| done | approved |" in (folder / "README.md").read_text(encoding="utf-8")
    assert main([*command, "--only", "the-raids", "--check"]) == 0


def test_refuses_what_it_cannot_keep(
    installation: Path, folder: Path, capsys: pytest.CaptureFixture[str], raid: Invented
) -> None:
    command = ["rules", "--from", str(installation), str(folder)]
    assert main([*command, "--only", "nobody"]) == 2
    assert main(command) == 0
    document = folder / "the-raids" / "1-raid-no-1.md"
    whole = document.read_text(encoding="utf-8")
    _ = document.write_text(whole.replace("Status: not written", "Status: fine"), encoding="utf-8")
    assert main(command) == 2
    assert "has no line `Status:`" in capsys.readouterr().err
    _ = document.write_text(whole.replace(END, ""), encoding="utf-8")
    with pytest.raises(DamagedDocumentError, match="lines around its facts"):
        _ = page(Mission("The Raids", 1, "Raid No. 1", mission_file(raid)), folder)
    _ = document.write_text(whole, encoding="utf-8")
    _ = (folder / "README.md").write_text("empty", encoding="utf-8")
    assert main(command) == 2
    assert "lines around its missions" in capsys.readouterr().err


def test_names_folders_after_campaigns(tmp_path: Path) -> None:
    assert campaign_slug("Yamato, Empire of the Rising Sun") == "yamato"
    assert install(tmp_path, {}).is_dir()


def _short(document: Path) -> str:
    return f"{document.parent.name}/{document.stem}"


def _documents() -> list[Path]:
    return sorted(OURS.glob("*/*.md"))


@pytest.mark.parametrize("document", _documents(), ids=_short)
def test_our_documents_have_the_form(document: Path) -> None:
    """The facts are as the command wrote them, and the parts that a build reads can be read."""
    text = document.read_text(encoding="utf-8")
    assert facts_are_untouched(text), "Somebody changed the facts by hand. Run `ror-missions rules`."
    behaviour = text.partition("## 4. Intended behaviour")[2].partition("\n## 5. ")[0]
    assert "\n### Differences from the original\n" in text
    assert "\n## 5. Open doubts and known faults\n" in text
    if "Status: not written" in behaviour:
        return
    facts = text.partition(END)[0]
    rivals = [", ".join(map(str.strip, line.split("|")[1:4])) for line in _players(facts) if "**You**" not in line]
    parts = behaviour.split("\n### ")[1:]
    assert [part.partition("\n")[0] for part in parts] == rivals
    for part in parts:
        lines = [line for line in part.partition("\n**Watch")[0].splitlines()[1:] if line]
        assert all(LINE.match(line) for line in lines), part
        assert sum(line.startswith("- **Settings** (") for line in lines) == 1, part


def test_the_rules_say_where_to_find_each_guide() -> None:
    table = (OURS / "README.md").read_text(encoding="utf-8").partition("| Name in a line |")[2].partition("\n\n")[0]
    assert re.findall(r"^\| ([A-Z][\w ]+) \|", table, re.MULTILINE) == GUIDES.split("|")


def test_the_rules_list_each_mission_where_the_file_does_not_decide() -> None:
    otherwise = "\n### Won and lost otherwise than the file says\n"
    asked = {_short(path) for path in _documents() if otherwise in path.read_text(encoding="utf-8")}
    table = (
        (OURS / "README.md").read_text(encoding="utf-8").partition("| What counts instead |")[2].partition("\n\n")[0]
    )
    assert set(re.findall(r"\]\((.+?)\.md\)", table)) == asked


def _players(facts: str) -> list[str]:
    """Take the rows of the first table, without its head."""
    rows = [line for line in facts.partition("## 2. ")[0].splitlines() if line.startswith("|")]
    return rows[2:]


def test_no_sheet_denies_a_win_by_conquest_that_we_build() -> None:
    """The sheet of The Assassins said that it is not built, and the mission let you win by it."""
    named = {f"{path.parent.name}-{path.name.partition('-')[0]}": path for path in _documents()}
    built = [named[mission] for mission in switched_on().conquest]
    assert [_short(path) for path in built if "is not built" in path.read_text(encoding="utf-8")] == []
