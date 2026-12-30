@echo off
rem Double-click: moves scenarios, campaigns, data mods and campaign banks out of the game. It asks first.
rem Words go through, for example: clear.cmd scenarios banks    or    clear.cmd --put-back
pushd "%~dp0..\.."
where uv >nul 2>nul
if errorlevel 1 goto no_uv
uv run --package userfolder userfolder %*
set "result=%errorlevel%"
goto done
:no_uv
echo The program uv is missing. Install it from https://docs.astral.sh/uv/ and then start this file again.
set "result=1"
:done
popd
pause
exit /b %result%
