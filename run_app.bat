@echo off
title Trata AI

cd /d "%~dp0"

REM Create a virtual environment the first time only
if not exist ".venv\Scripts\activate.bat" (
    echo Creating virtual environment...
    python -m venv .venv
    if errorlevel 1 (
        echo.
        echo ERROR: Python was not found. Install Python 3 from https://www.python.org/downloads/
        echo Tick "Add python.exe to PATH" during installation.
        pause
        exit /b 1
    )
)

call ".venv\Scripts\activate.bat"

REM Install dependencies (quick if already installed)
python -m pip install --quiet --upgrade pip
python -m pip install --quiet -r requirements.txt
if errorlevel 1 (
    echo.
    echo ERROR: Could not install dependencies. Check your internet connection.
    pause
    exit /b 1
)

REM Create .env from the example if it doesn't exist yet
if not exist ".env" (
    copy ".env.example" ".env" >nul
    echo.
    echo A .env file was created. Open it in Notepad, replace your_api_key_here
    echo with your AMD Token Lab API key, save it, then run this file again.
    pause
    exit /b 0
)

echo.
echo Starting Trata AI AI. Your browser should open automatically.
echo Press Ctrl+C in this window to stop the app.
echo.
streamlit run app.py

pause