from dataclasses import dataclass

# What a player types: it installs only what a player needs. `uv run canticle` brings the whole workspace.
TYPED = "uv run --package canticle canticle"


@dataclass(frozen=True)
class Options:
    """What holds for every word."""

    dry_run: bool = False
    game: str = ""
    profile: str = ""

    def words(self, *, game: bool = False) -> list[str]:
        """Return them as the commands behind this one take them."""
        said = ["--dry-run"] if self.dry_run else []
        said += ["--game", self.game] if game and self.game else []
        return said + (["--profile", self.profile] if self.profile else [])
