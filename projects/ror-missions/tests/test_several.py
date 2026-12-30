"""Several campaigns at once, and the version that each mod says it was installed in."""

from pathlib import Path

import pytest
from made_mods import EGYPT, HITTITES, run

from ror_missions import install
from ror_missions.installed import installed_version


def test_installs_and_removes_several_named_campaigns(profile: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(install, "version", lambda: "812")
    named = ("--only", "egypt", "--only", "hittites")
    assert run(profile, *named) == 0
    local = profile / "mods" / "local"
    assert [installed_version(local / title) for title in (EGYPT, HITTITES)] == ["812", "812"]
    assert run(profile, "--remove", *named) == 0
    assert not (local / EGYPT).exists()
    assert not (local / HITTITES).exists()
    assert not installed_version(local / EGYPT)
