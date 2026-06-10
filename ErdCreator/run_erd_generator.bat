@echo off
REM ERD Generator - Quick Launch Script
REM Checks dependencies and launches the application

echo ========================================
echo ERD Generator - Quick Launch
echo ========================================
echo.

REM Check if Python is installed
python --version >nul 2>&1
if errorlevel 1 (
    echo ERROR: Python is not installed or not in PATH
    echo Please install Python 3.7 or higher from python.org
    echo.
    pause
    exit /b 1
)

echo Checking Python installation...
python --version

REM Check dependencies
echo.
echo Checking dependencies...
python -c "import tkinter" 2>nul
if errorlevel 1 (
    echo WARNING: tkinter not available
    echo This is unusual as tkinter comes with Python
)

python -c "import bs4" 2>nul
if errorlevel 1 (
    echo ERROR: beautifulsoup4 not installed
    echo Installing dependencies...
    pip install beautifulsoup4 graphviz lxml
)

python -c "import graphviz" 2>nul
if errorlevel 1 (
    echo ERROR: graphviz Python package not installed
    echo Installing dependencies...
    pip install beautifulsoup4 graphviz lxml
)

python -c "import lxml" 2>nul
if errorlevel 1 (
    echo ERROR: lxml not installed
    echo Installing dependencies...
    pip install beautifulsoup4 graphviz lxml
)

echo.
echo ========================================
echo Launching ERD Generator...
echo ========================================
echo.

REM Launch the application
python erdgen.py

if errorlevel 1 (
    echo.
    echo ========================================
    echo Application exited with errors
    echo ========================================
    echo.
    pause
)
