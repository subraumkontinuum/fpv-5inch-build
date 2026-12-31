@echo off
rem Double-click: the ground station page without a radio: DJI stream, FPV camera, object detection, video analysis, blackbox, simulator.
rem Needs only Python 3 from python.org, nothing else.
title Ground station - keep this window open
cd /d "%~dp0"
if not exist live_telemetry.py goto unzip
set "PY="
python -c "import sys; sys.exit(sys.version_info[0] != 3)" >nul 2>nul && set "PY=python"
if not defined PY py -3 -c "import sys" >nul 2>nul && set "PY=py -3"
if not defined PY goto nopython
start "" cmd /c "timeout /t 2 >nul & start http://localhost:8080"
%PY% live_telemetry.py --dji
goto end
:unzip
echo live_telemetry.py is missing. Unzip the whole ZIP first, then start this file from the unzipped folder.
goto end
:nopython
echo Python 3 is missing: install it from python.org, tick "Add python.exe to PATH", then start this file again.
:end
pause
