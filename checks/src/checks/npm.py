"""`uv run python -m checks.npm`: npm with the Node that uv brought, without the scripts of packages."""

import subprocess
import sys

from checks import node

if __name__ == "__main__":
    sys.exit(subprocess.run([str(node.NODE), str(node.NPM), *sys.argv[1:], "--ignore-scripts"], check=False).returncode)
