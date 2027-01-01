@echo off
cd /d "%~dp0"
where py >nul 2>nul && (py -3 server.py) || (python server.py)
if errorlevel 1 echo Install Python 3 from python.org (tick "Add to PATH"), then run again.
pause
