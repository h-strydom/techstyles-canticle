"""Clearing and putting back, which `userfolder` does with its own list and question."""

from collections.abc import Sequence

from canticle.options import TYPED, Options
from userfolder.command import main
from userfolder.kinds import Kind

STOPPED = f"A clear that was stopped in the middle is undone with: {TYPED} put-back"


def clear(words: Sequence[str], options: Options) -> int:
    """Run it with kinds and flags as they were typed, also as `data-mods` or `Scenarios`."""
    known = {*Kind, "all"}
    said = [word if word.startswith("--") else word.casefold().replace("-", "") for word in words]
    if unknown := [word for word in said if not (word.startswith("--") or word in known)]:
        print(f"Unknown kind: {', '.join(unknown)}. There are: {', '.join(Kind)} and all.")
        return 2
    try:
        return main([*said, *options.words()])
    except KeyboardInterrupt:
        print(STOPPED)
        raise


def put_back(folder: str, options: Options) -> int:
    return main(["--put-back", *([folder] if folder else []), *options.words()])
