import zlib
from collections.abc import Callable
from pathlib import Path

import pytest

from scenarios.library import blank, saved, stored_in


@pytest.fixture(scope="session")
def base(tmp_path_factory: pytest.TempPathFactory) -> Path:
    """A small scenario without triggers. The library makes it, so nothing of the game is in it."""
    scenario = blank()
    scenario.map_manager.map_size = 10
    path = tmp_path_factory.mktemp("base") / "base.aoe2scenario"
    saved(scenario, path)
    return path


def _with_other_bytes(source: Path, target: Path, old: bytes, new: bytes, after: bytes = b"") -> Path:
    whole = source.read_bytes()
    start = stored_in(source).sections["FileHeader"].byte_length
    content = zlib.decompress(whole[start:], -zlib.MAX_WBITS)
    assert not old or content.count(old) == 1
    packer = zlib.compressobj(wbits=-zlib.MAX_WBITS)
    changed = content.replace(old, new) if old else content + new
    _ = target.write_bytes(whole[:start] + packer.compress(changed) + packer.flush() + after)
    return target


@pytest.fixture(scope="session")
def with_other_bytes() -> Callable[..., Path]:
    """Saves a copy as another program could write it.

    `new` stands for `old` in the packed part, or at its end without an `old`. `after` stands behind the packed part.
    """
    return _with_other_bytes
