@echo off
cd /d "%~dp0"
py -3.11 desktop.py
if errorlevel 1 pause
