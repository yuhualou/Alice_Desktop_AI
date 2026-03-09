@echo off
chcp 65001 >nul

cd /d "%~dp0"

echo django--start
start .\.venv\Scripts\python.exe manage.py runserver

echo aris_view--start
start .\.venv\Scripts\python.exe aris_view.py

echo aris_talk--start
start .\.venv\Scripts\python.exe aris_talk.py