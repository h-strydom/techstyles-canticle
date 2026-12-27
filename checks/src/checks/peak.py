"""A pytest plugin of the check `tests`: leaves beside the coverage how much memory its process took at most."""

import os
import re
from pathlib import Path

STATUS = Path("/proc/self/status")  # Only Linux has it.
PEAK = "peak"


def pytest_unconfigure() -> None:
    """Write the peak in bytes, when this system says it."""
    found = (
        re.search(r"^VmHWM:\s*(\d+) kB", STATUS.read_text(encoding="utf-8"), re.MULTILINE) if STATUS.is_file() else None
    )
    if found:
        _ = Path(os.environ["COVERAGE_FILE"]).with_name(PEAK).write_text(str(int(found[1]) * 1024), encoding="utf-8")
