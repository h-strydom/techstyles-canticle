"""Splits the long intros into slides, and times them by the narrator's voice."""

import json
from collections.abc import Iterator
from importlib.resources import files
from typing import cast

import pytest

from ror_missions.cursor import UnreadableError
from ror_missions.kept import KEPT, all_missions, load
from ror_missions.layout import short_name
from ror_missions.mod import STAYS, Campaign, intros
from ror_missions.original_files import kept_texts
from ror_missions.pages import LIMIT, Page, lines_of, narrated, pages, shares, turns
from ror_missions.voices import seconds

type _Intro = tuple[str, str, float]  # The mission, its text, and the length of the voice.


def _intros() -> Iterator[_Intro]:
    texts = kept_texts(KEPT)
    for mission in all_missions(KEPT):
        number = load(mission).messages[0]
        yield short_name(mission), texts[number], seconds(KEPT / "voices" / f"{number}.mp3")


def _plain(text: str) -> str:
    return " ".join(text.split())


def _split(mission: str, text: str) -> list[Page]:
    return pages(text, narrated(mission))


def test_every_slide_fits_and_holds_the_whole_text_once_and_in_order() -> None:
    found = list(_intros())
    assert len(found) == 61
    for mission, text, _ in found:
        made = _split(mission, text)
        assert max(len(page.text) for page in made) <= LIMIT, mission
        assert _plain(" ".join(page.text for page in made)) == _plain(text), mission
        for page in made:
            assert page.text in text, mission  # Not one line break is changed within a slide.


def test_a_short_text_stays_on_one_slide() -> None:
    assert pages("A title\n\nA story.", frozenset({1})) == [Page("A title\n\nA story.", 2)]


def test_a_slide_ends_at_a_paragraph_where_it_can() -> None:
    first, second = "One two. " * 50, "Three four. " * 40
    made = pages(f"{first.strip()}\n\n{second.strip()}", frozenset())
    assert [page.text for page in made] == [first.strip(), second.strip()]


def test_a_long_paragraph_is_split_between_sentences() -> None:
    text = " ".join(f'Number {number} said "no."' for number in range(100))
    made = pages(text, frozenset({0}))
    assert len(made) > 1
    assert all(page.text.startswith("Number ") and page.text.endswith('"no."') for page in made)


def test_a_heading_stays_with_what_it_heads() -> None:
    text = f"{'a. ' * 250}\n\nHUNTING\n{'b. ' * 100}"
    made = pages(text.strip(), frozenset())
    assert made[1].text.startswith("HUNTING\n")


def test_refuses_a_sentence_that_no_slide_holds() -> None:
    with pytest.raises(UnreadableError, match="sentence"):
        _ = pages("a " * LIMIT, frozenset())


def test_the_times_add_up_to_the_length_of_the_voice() -> None:
    made = [Page("a", 30), Page("b", 10), Page("c", 0)]
    assert shares(made, 41.0) == [31, 10, 0]
    for mission, text, length in _intros():
        split = _split(mission, text)
        assert sum(shares(split, length)) == round(length), mission
        assert split[0].words, mission  # The voice starts on a slide that shows what it says.


def test_the_voice_reads_lines_that_every_mission_has() -> None:
    for mission, text, length in _intros():
        read = narrated(mission)
        assert read, mission
        assert max(read) < len(lines_of(text)), mission
        words = sum(len(lines_of(text)[line].split()) for line in read)
        assert 1.8 < words / length < 3.5, mission  # The pace of somebody who reads aloud.


def test_a_campaign_turns_a_slide_only_when_it_can_be_read_and_the_voice_is_there() -> None:
    texts, turned = kept_texts(KEPT), 0
    for mission in all_missions(KEPT):
        campaign = Campaign(mission.campaign, (mission,), ())
        (shown,) = cast("list[dict[str, object]]", intros(campaign, texts, KEPT)["Scenarios"])
        slides = _slides(shown["IntroSequence"])
        number = load(mission).messages[0]
        made = _split(short_name(mission), texts[number])
        assert [slide["String"] for slide in slides] == [page.text for page in made]
        last = max(place for place, page in enumerate(made) if page.words)
        length = seconds(KEPT / "voices" / f"{number}.mp3")
        times = [cast("int", slide["Duration"]) for slide in slides]
        assert times[last:] == [STAYS] * (len(made) - last), mission
        for place in range(last):
            letters = len(made[place].text)
            assert times[place] >= letters / 30 + letters / 20, mission  # It appears, and then it is read.
            assert sum(times[: place + 1]) >= sum(shares(made, length)[: place + 1]), mission  # Never before the voice.
        assert [slide["Duration"] for slide in _slides(shown["OutroSequence"])] == [STAYS]
        turned += bool(last)
    assert turned


def test_a_slide_waits_for_the_voice_where_that_takes_longer() -> None:
    made = [Page("a" * 60, 90), Page("b", 10)]
    assert turns(made, 100.0) == [90]
    assert turns(made, 10.0) == [9]
    assert turns([Page("a" * 60, 5), Page("b" * 60, 5), Page("c", 90)], 100.0) == [5, 5]


def _slides(sequence: object) -> list[dict[str, object]]:
    data = cast("dict[str, list[dict[str, dict[str, list[dict[str, object]]]]]]", sequence)
    return data["SequenceItems"][0]["Data"]["Slides"]


def test_the_names_of_narrated_are_those_of_the_missions() -> None:
    content = files("ror_missions").joinpath("narrated.json").read_text(encoding="utf-8")
    assert set(cast("dict[str, list[int]]", json.loads(content))) == {short_name(each) for each in all_missions(KEPT)}
