"""`python -m ror_missions`, as `uv run ror-missions`: `canticle` starts it in a process of its own."""

import sys

from ror_missions.command import main

try:
    sys.exit(main())
except KeyboardInterrupt:  # What was half done is put back by now, and a traceback would tell the player nothing.
    sys.exit(130)
