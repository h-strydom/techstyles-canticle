"""Goes from any screen that we know to a match with the settings of the plan.

It looks before each click, and clicks only on the screen that it expects. Multiplayer, mods and the shop have no place
in screens.json, so it cannot open them.
"""

from dataclasses import dataclass
from pathlib import Path

from PIL import Image

from matches.game import Game, GameGoneError, NoWindowError
from matches.pictures import LAYOUT, References, is_black
from matches.plan import Batch

MAP_NAME = "canticle-match"
_SCREEN_SECONDS = 20
_BLACK_SECONDS = 120
_STEPS = 8
_CLICKS = 4  # on one page, before the game counts as frozen
_LOOKS = 10  # at a screen without a name

# What leads from each screen to the page with the settings.
_WAY = {
    "menu": "single-player",
    "single-player": "skirmish",
    "location": "location-cancel",
    "civilization": "civilization-cancel",
    "ended": "leave-map",
    "statistics": "statistics-leave",
}


class UnknownScreenError(Exception):
    """The screen is not the expected one. A person has to look at the picture."""

    def __init__(self, text: str, picture: Path) -> None:
        super().__init__(f"{text} Picture: {picture}")


@dataclass
class Eyes:
    """Looks at the game, and keeps a picture of what it does not know."""

    game: Game
    references: References
    pictures: Path

    def keep(self, name: str, picture: Image.Image) -> Path:
        """Store a picture outside git."""
        self.pictures.mkdir(parents=True, exist_ok=True)
        path = self.pictures / f"{name}.png"
        picture.save(path)
        return path

    def unknown(self, text: str, picture: Image.Image) -> UnknownScreenError:
        """Keep the picture, and make the error that names it."""
        number = len(list(self.pictures.glob("unknown-*.png"))) + 1
        return UnknownScreenError(text, self.keep(f"unknown-{number:03}", picture))

    def wait_for(self, *names: str, seconds: float = _SCREEN_SECONDS) -> str:
        """Wait until one of these screens is there, twice in a row, so that it stands still.

        Raises:
            GameGoneError: The window is black, or there is none.
            UnknownScreenError: Another screen stays.
        """
        until = self.game.seconds() + seconds
        before = None
        while True:
            picture = self.game.picture()
            now = self.references.screen(picture)
            if now in names and now == before:
                return now
            before = now
            if self.game.seconds() > until:
                if is_black(picture):
                    raise GameGoneError("The window of the game is black.")
                raise self.unknown(
                    f"Expected {' or '.join(names)}, and found {now or 'a screen without a name'}.", picture
                )
            self.game.wait(0.5)

    def wait_for_game(self, seconds: float = 480) -> None:
        """Wait until a game that is starting shows a screen that we know. Pictures of the makers may come before it.

        Raises:
            GameGoneError: There is still no window, or it stays black. The game sometimes hangs like that.
            UnknownScreenError: Something else stays on the screen.
        """
        until = self.game.seconds() + seconds
        drawn = self.game.seconds()
        while True:
            try:
                picture = self.game.picture()
                if self.references.screen(picture):
                    return
                if not is_black(picture):
                    drawn = self.game.seconds()
                elif self.game.seconds() - drawn > _BLACK_SECONDS:
                    raise GameGoneError("The game started, and its window stays black.")
                if self.game.seconds() > until:
                    raise self.unknown("The game does not come to its menu.", picture)
            except NoWindowError:
                drawn = self.game.seconds()
                if self.game.seconds() > until:
                    raise
            self.game.wait(3)

    def look(self, screen: str) -> Image.Image:
        """Take a picture, and see that this screen is there. Nothing is clicked or typed without it.

        Raises:
            GameGoneError: The window is black, or there is none.
            UnknownScreenError: Another screen is there.
        """
        looks = _LOOKS
        while (now := self.references.screen(picture := self.game.picture())) != screen:
            looks -= 1
            if now or is_black(picture) or not looks:
                break
            self.game.wait(0.5)  # Something can cover it for a moment, such as the sparks on the last page.
        else:
            return picture
        if is_black(picture):
            raise GameGoneError("The window of the game is black.")
        raise self.unknown(f"Expected {screen}, and found {now or 'a screen without a name'}.", picture)

    def press(self, button: str, screen: str) -> None:
        """Click on a button from screens.json, when its screen is there."""
        x, y = LAYOUT["buttons"][button]
        _ = self.look(screen)
        self.game.click(x, y)

    def write(self, text: str, screen: str) -> None:
        """Type a text, when the screen for it is there."""
        _ = self.look(screen)
        self.game.write(text)


@dataclass
class Lobby:
    """The page with the settings of a match."""

    eyes: Eyes

    def open(self) -> None:
        """Go to the page, from any screen that has a known way.

        Raises:
            GameGoneError: A page does not go away. The game froze like that once.
            UnknownScreenError: The way leads somewhere else.
        """
        seen: list[str] = []
        for _ in range(_STEPS):
            screen = self.eyes.wait_for("lobby", *_WAY)
            if screen == "lobby":
                return
            seen.append(screen)
            if seen[-_CLICKS:] == [screen] * _CLICKS:
                raise GameGoneError(f"The page {screen} stays after each click.")
            self.eyes.press(_WAY[screen], screen)
            self.eyes.game.wait(1.5)
        raise self.eyes.unknown("The way to the settings does not end.", self.eyes.game.picture())

    def _choose(self, field: str, text: str) -> None:
        game, references = self.eyes.game, self.eyes.references
        if references.says(self.eyes.look("lobby"), field, text):
            return
        self.eyes.press(field, "lobby")
        game.wait(1)
        picture = self.eyes.look("lobby")
        place = references.line_in_list(picture, field, text)
        if place is None:
            raise self.eyes.unknown(f'The list {field} has no line "{text}".', picture)
        game.click(*place)
        game.wait(1)
        picture = self.eyes.look("lobby")
        if not references.says(picture, field, text):
            raise self.eyes.unknown(f'{field} does not show "{text}" after the click.', picture)

    def _choose_map(self) -> None:
        game = self.eyes.game
        if self.eyes.references.shows(self.eyes.look("lobby"), "our-map"):
            return
        self.eyes.press("location", "lobby")
        _ = self.eyes.wait_for("location")
        self.eyes.press("location-search", "location")
        self.eyes.write(MAP_NAME, "location")
        game.wait(1)
        self.eyes.press("location-first", "location")
        game.wait(0.5)
        self.eyes.press("location-apply", "location")
        _ = self.eyes.wait_for("lobby")

    def _choose_civilization(self, place: int, name: str) -> None:
        """Choose without looking at the result. The file of the script names the civilisation, and that is checked."""
        self.eyes.press(f"civilization-{place}", "lobby")
        _ = self.eyes.wait_for("civilization")
        self.eyes.press("civilization-search", "civilization")
        self.eyes.write(name, "civilization")
        self.eyes.game.wait(1)
        self.eyes.press("civilization-first", "civilization")
        self.eyes.game.wait(0.5)
        self.eyes.press("civilization-confirm", "civilization")
        _ = self.eyes.wait_for("lobby")

    def set(self, batch: Batch) -> None:
        """Set everything that the plan says, and check that the rest is as it was learned.

        Raises:
            UnknownScreenError: Something is not as expected. Nothing was started.
        """
        self._choose_map()
        self._choose("difficulty", batch.difficulty)
        for place, player in enumerate(batch.players, start=1):
            self._choose(f"ai-{place}", player.ai)
            self._choose_civilization(place, player.civilization)
        picture = self.eyes.look("lobby")
        for name, about in LAYOUT["screens"].items():
            if about.get("part_of") == "lobby" and not self.eyes.references.shows(picture, name):
                raise self.eyes.unknown(f"The settings are not the standard ones, see {name}.", picture)

    def start(self) -> None:
        """Start the match."""
        self.eyes.press("start", "lobby")
