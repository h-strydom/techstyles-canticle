"""`python -m ror_missions`, as `uv run ror-missions`: `canticle` starts it in a process of its own."""

import sys

from ror_missions.command import run

try:
    sys.exit(run())
except KeyboardInterrupt:  # What was half done is put back by now, and a traceback would tell the player nothing.
    sys.exit(130)
