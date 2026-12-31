@echo off
rem Double-click: starts Crucible from this copy, always the version that is here.
rem It brings all that development needs, since the screens are built first: about 500 MB, once.
rem One block, which cmd reads as a whole: an update can replace this file while it runs.
(
    pushd "%~dp0"
    where uv >nul 2>nul
    if errorlevel 1 (
        echo The program uv is missing. Install it from https://docs.astral.sh/uv/ and then start this file again.
        pause
    ) else (
        uv run crucible %*
        if errorlevel 1 pause
    )
    popd
    exit /b
)
