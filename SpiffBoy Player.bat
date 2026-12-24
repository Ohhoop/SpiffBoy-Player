@echo off
cd /d "%~dp0"
python play.py %1
if errorlevel 1 pause
