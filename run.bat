@echo off
cd /d "%~dp0"
echo Utilisez install.ps1 pour la premiere installation.
echo Python 3.12 recommande (pas 3.14).
powershell -ExecutionPolicy Bypass -File "%~dp0install.ps1"
if errorlevel 1 exit /b 1
call venv\Scripts\activate.bat
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
