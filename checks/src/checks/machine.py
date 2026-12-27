"""What this computer can run at the same time."""

import ctypes
import os
import re
import sys
from pathlib import Path

from checks.settings import TEST_MEMORY, TEST_PROCESS_MEMORY

MEMORY_LIST = Path("/proc/meminfo")


def _free_memory() -> int | None:
    """Give the bytes that programs can still get, or None when this system does not say."""
    if sys.platform == "win32":
        # MEMORYSTATUSEX: eight numbers of 8 bytes. The first holds its own size, the third the free memory.
        status = (ctypes.c_ulonglong * 8)(64)
        return status[2] if ctypes.windll.kernel32.GlobalMemoryStatusEx(status) else None
    if not MEMORY_LIST.is_file():
        return None
    found = re.search(r"^MemAvailable:\s*(\d+) kB", MEMORY_LIST.read_text(encoding="utf-8"), re.MULTILINE)
    return int(found[1]) * 1024 if found else None


def process_limit() -> int:
    """Say how many test processes may run at once: one for each core, as far as the memory for them goes."""
    free = _free_memory()
    memory = TEST_MEMORY if free is None else min(free, TEST_MEMORY)
    return max(1, min(os.process_cpu_count() or 1, memory // TEST_PROCESS_MEMORY))
