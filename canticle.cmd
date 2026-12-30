@echo off
rem Double-click: opens the menu that installs, removes and clears.
rem It names the package, so that uv installs only what playing needs, not what development needs.
rem Words go through, for example: canticle.cmd install egypt
rem One block, which cmd reads as a whole: an update can replace this file while it runs.
(
    pushd "%~dp0"
    where uv >nul 2>nul
    if errorlevel 1 (
        echo The program uv is missing. Install it from https://docs.astral.sh/uv/ and then start this file again.
    ) else (
        uv run --package canticle canticle %*
    )
    popd
    pause
    exit /b
)
