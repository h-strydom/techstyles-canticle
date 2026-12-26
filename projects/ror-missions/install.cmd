@echo off
rem Double-click: builds the finished campaigns and installs them in Age of Empires II DE.
rem Options go through, for example: install.cmd --remove
pushd "%~dp0..\.."
where uv >nul 2>nul
if errorlevel 1 goto no_uv
uv run --package ror-missions ror-missions install %*
set "result=%errorlevel%"
goto done
:no_uv
echo The program uv is missing. Install it from https://docs.astral.sh/uv/ and then start this file again.
set "result=1"
:done
popd
pause
exit /b %result%
