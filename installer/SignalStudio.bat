@echo off
rem Starts Signal Studio (web app) on http://127.0.0.1:8000 and opens the browser.
cd /d "%~dp0"
set "SUMO_HOME=%~dp0python\Lib\site-packages\sumo"
set "PATH=%SUMO_HOME%\bin;%PATH%"
echo Starting Signal Studio. Keep this window open while you use it; close it to stop.
"%~dp0python\python.exe" -m traffic_drl.cli serve
if errorlevel 1 pause
