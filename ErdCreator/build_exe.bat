@echo off
echo Building ERD Generator executable...
echo.

REM Check if PyInstaller is installed
python -c "import PyInstaller" 2>nul
if errorlevel 1 (
    echo PyInstaller not found. Installing...
    pip install pyinstaller
)

REM Clean previous builds
if exist "build" rmdir /s /q "build"
if exist "dist" rmdir /s /q "dist"
if exist "ERDGen.spec" del "ERDGen.spec"

echo.
echo Creating executable with PyInstaller...
pyinstaller --name=ERDGen ^
    --onefile ^
    --windowed ^
    --icon=NONE ^
    --add-data="*.py;." ^
    --hidden-import=tkinter ^
    --hidden-import=tkinter.ttk ^
    --hidden-import=tkinter.filedialog ^
    --hidden-import=tkinter.messagebox ^
    --hidden-import=tkinter.scrolledtext ^
    --hidden-import=bs4 ^
    --hidden-import=beautifulsoup4 ^
    --hidden-import=lxml ^
    --hidden-import=lxml.etree ^
    --hidden-import=graphviz ^
    erdgen.py

if errorlevel 1 (
    echo.
    echo ERROR: Build failed!
    pause
    exit /b 1
)

echo.
echo Build complete! Executable is in the dist folder.
echo.
pause
