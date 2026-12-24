@echo off
cd /d "%~dp0"
.venv\Scripts\python.exe manage.py test tests -v 2 --noinput
pause
