@echo off
rem Double-click: records how the Liftoff quad flies (vJoy bridge like "Liftoff AI.bat", AI off). A voice says what to fly, about 3 minutes.
rem Result: liftoff-recording-<date>.zip in this folder. Close "Liftoff AI" first.
title Record Liftoff - keep this window open
cd /d "%~dp0"
if not exist record_liftoff.py goto unzip
set "PY="
python -c "import sys; sys.exit(sys.version_info[0] != 3)" >nul 2>nul && set "PY=python"
if not defined PY py -3 -c "import sys" >nul 2>nul && set "PY=py -3"
if not defined PY goto nopython
start "" "steam://rungameid/410340"
%PY% record_liftoff.py
exit /b
:unzip
echo record_liftoff.py is missing. Unzip the whole ZIP first, then start this file from the unzipped folder.
goto end
:nopython
echo Python 3 is missing: install it from python.org, tick "Add python.exe to PATH", then start this file again.
:end
pause
