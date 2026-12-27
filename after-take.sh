#!/bin/sh
# `git take` runs this with git's own sh, also on Windows (decision 0020). The update is done by then, so this never
# fails, and it needs no program besides sh and uv.
case $0 in */*) cd "${0%/*}" || exit 0 ;; esac
if ! command -v uv >/dev/null 2>&1; then
    echo "Not installed: uv was not found. Install it from https://docs.astral.sh/uv/, open a new terminal, run git take again."
else
    # uv is quiet, also while it downloads for the first time.
    echo "Installing the campaigns. The first time, this downloads for a few minutes."
    if ! uv run --quiet --package ror-missions ror-missions install --after-take; then
        echo "Not installed: the lines above say why. When that is put right, run git take again."
    fi
fi
exit 0
