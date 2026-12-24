@echo off
cd /d "%~dp0"
rem Opens Edge and plays the three E2E scenarios.
set E2E_HEADED=1
.venv\Scripts\python.exe manage.py test e2e -v 2 --noinput
pause
