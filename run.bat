@echo off
setlocal
echo Starting AI Emotion Intelligence Platform...
set PYTHON_CMD=
where py >nul 2>nul && set PYTHON_CMD=py
if "%PYTHON_CMD%"=="" where python >nul 2>nul && set PYTHON_CMD=python
if "%PYTHON_CMD%"=="" (
  echo Python was not found. Install Python 3.10+ from https://www.python.org/downloads/
  exit /b 1
)
if not exist ".venv" (
  %PYTHON_CMD% -m venv .venv
)
call .venv\Scripts\activate.bat
python -m pip install --upgrade pip
if "%FULL_AI%"=="1" (
  python -m pip install -r requirements.txt
) else (
  python -m pip install -r requirements-lite.txt
)
python app.py
