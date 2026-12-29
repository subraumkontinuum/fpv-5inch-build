@echo off
rem Double-click: starts Liftoff, the ground station with the vJoy bridge, and the page. Needs Python 3 and the vJoy driver.
rem First time on a PC: run "Setup Liftoff AI.bat" once (it also writes Liftoff's telemetry file and checks vJoy).
title Liftoff AI - keep this window open
cd /d "%~dp0"
if not exist live_telemetry.py goto unzip
set "PY="
python -c "import sys; sys.exit(sys.version_info[0] != 3)" >nul 2>nul && set "PY=python"
if not defined PY py -3 -c "import sys" >nul 2>nul && set "PY=py -3"
if not defined PY goto nopython
%PY% -c "import importlib.util as u, sys; sys.exit(any(u.find_spec(m) is None for m in ('serial', 'pygame', 'pyvjoy')))" || %PY% -m pip install --disable-pip-version-check pyserial pygame pyvjoy
start "" "steam://rungameid/410340"
start "" cmd /c "timeout /t 3 >nul & start http://localhost:8080"
%PY% live_telemetry.py --liftoff --vjoy
goto end
:unzip
echo live_telemetry.py is missing. Unzip the whole ZIP first, then start this file from the unzipped folder.
goto end
:nopython
echo Python 3 is missing: install it from python.org, tick "Add python.exe to PATH", then start this file again.
:end
pause
