@echo off
rem Double-click: opens the menu that installs, removes and clears.
rem Words go through, for example: canticle.cmd install egypt
pushd "%~dp0"
where uv >nul 2>nul
if errorlevel 1 goto no_uv
uv run canticle %*
set "result=%errorlevel%"
goto done
:no_uv
echo The program uv is missing. Install it from https://docs.astral.sh/uv/ and then start this file again.
set "result=1"
:done
popd
pause
exit /b %result%
