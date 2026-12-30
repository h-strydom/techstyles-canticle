import pytest

from canticle.names import UnknownNameError, matched, matched_all

TITLES = ["Reign of the Hittites", "Ascent of Egypt", "The Rise of Rome", "Enemies of Rome", "Yamato"]


@pytest.mark.parametrize(
    "word",
    ["hittites", "Reign of the Hittites", "reign-of-the-hittites", "REIGN_OF_THE_HITTITES", "ofthehit"],
)
def test_forgives_how_a_name_is_typed(word: str) -> None:
    assert matched(word, TITLES) == "Reign of the Hittites"


def test_a_title_without_quotes_is_one_name() -> None:
    assert matched_all(["reign", "of", "the", "hittites"], TITLES) == ["Reign of the Hittites"]
    assert matched_all(["egypt", "yamato", "egypt"], TITLES) == ["Ascent of Egypt", "Yamato"]


@pytest.mark.parametrize(
    ("word", "named"),
    [("hitites", ["Hittites"]), ("egipt", ["Egypt"]), ("rome", ["The Rise of Rome", "Enemies of Rome"])],
)
def test_an_unknown_name_says_what_is_near(word: str, named: list[str]) -> None:
    with pytest.raises(UnknownNameError) as refused:
        _ = matched(word, TITLES)
    assert all(each in str(refused.value) for each in named)


@pytest.mark.parametrize("word", ["", "of", "zzzzzz"])
def test_what_fits_nothing_or_much_is_refused(word: str) -> None:
    with pytest.raises(UnknownNameError):
        _ = matched(word, TITLES)
