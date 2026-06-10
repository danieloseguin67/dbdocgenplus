@echo off
REM Build script for Database Documentation Generator executable
REM Creates a standalone .exe file using PyInstaller

echo ============================================================
echo Database Documentation Generator - Build Script
echo ============================================================
echo.

REM Check if PyInstaller is installed
python -c "import PyInstaller" 2>NUL
if errorlevel 1 (
    echo PyInstaller not found. Installing...
    pip install pyinstaller
    echo.
)

echo Building executable...
echo.

REM Build the executable
pyinstaller --onefile --windowed --name="DbDocGen" --icon=NONE ^
    --add-data "*.py;." ^
    --hidden-import=tkinter ^
    --hidden-import=tkinter.ttk ^
    --hidden-import=tkinter.filedialog ^
    --hidden-import=tkinter.messagebox ^
    --hidden-import=tkinter.scrolledtext ^
    --hidden-import=psycopg2 ^
    --hidden-import=pyodbc ^
    --hidden-import=cx_Oracle ^
    dbdocgen.py

echo.
echo ============================================================
echo Build Complete!
echo ============================================================
echo.
echo Executable location: dist\DbDocGen.exe
echo.
echo You can now run DbDocGen.exe from the dist folder
echo.
pause
