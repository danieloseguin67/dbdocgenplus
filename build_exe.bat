@echo off
REM Build script for DBDocGenPlus Launcher
REM Creates a standalone .exe file using PyInstaller

echo ============================================================
echo DBDocGenPlus Launcher - Build Script
echo ============================================================
echo.

REM Check if PyInstaller is installed
python -c "import PyInstaller" 2>NUL
if errorlevel 1 (
    echo PyInstaller not found. Installing...
    pip install pyinstaller
    echo.
)

REM ── Windows Defender exclusion ───────────────────────────────────────────────
REM Defender quarantines the .pkg file PyInstaller creates, causing a
REM FileNotFoundError mid-build.  Add the project folder as an exclusion.
echo Adding Windows Defender exclusion for build folder...
powershell -Command "Add-MpPreference -ExclusionPath '%~dp0'" 2>NUL
if errorlevel 1 (
    echo WARNING: Could not add Defender exclusion (requires admin^).
    echo          If the build fails with a missing .pkg error, run this
    echo          batch file as Administrator and try again.
    echo.
)

REM Clean previous builds
echo Cleaning previous build artefacts...
if exist "build"            rmdir /s /q "build"
if exist "dist"             rmdir /s /q "dist"
if exist "DBDocGenPlus.spec" del "DBDocGenPlus.spec"
echo.

REM ── Fix Tcl/Tk version mismatch when using Anaconda ─────────────────────────
REM PyInstaller can pick up a different Tcl version from PATH (e.g. 8.6.10).
REM Detect the Anaconda prefix from the active Python and pin the correct libs.
for /f "delims=" %%i in ('python -c "import sys; print(sys.prefix)"') do set CONDA_PREFIX=%%i
set TCL_LIBRARY=%CONDA_PREFIX%\Library\lib\tcl8.6
set TK_LIBRARY=%CONDA_PREFIX%\Library\lib\tk8.6
set TCL_DLL=%CONDA_PREFIX%\Library\bin\tcl86t.dll
set TK_DLL=%CONDA_PREFIX%\Library\bin\tk86t.dll

echo Building executable...
echo.

REM Build the launcher executable.
REM --onedir keeps sub-tool scripts reachable via their relative paths at runtime.
REM The ReverseEngineer and ErdCreator folders are added as data so the launcher
REM can spawn them with the bundled Python scripts next to the exe.
REM
REM --add-binary forces the Anaconda 8.6.12 DLLs to replace any 8.6.10 DLLs
REM that PyInstaller may have collected from a system Tcl installation.
REM
REM Hidden imports cover the runtime dependencies of both sub-tools:
REM   ReverseEngineer: markdown, psycopg2, pyodbc, cx_Oracle, requests
REM   ErdCreator:      beautifulsoup4 (bs4), lxml, graphviz
pyinstaller --onedir --windowed --name="DBDocGenPlus" --icon=NONE ^
    --add-data "ReverseEngineer;ReverseEngineer" ^
    --add-data "ErdCreator;ErdCreator" ^
    --add-binary "%TCL_DLL%;." ^
    --add-binary "%TK_DLL%;." ^
    --hidden-import=tkinter ^
    --hidden-import=tkinter.ttk ^
    --hidden-import=tkinter.filedialog ^
    --hidden-import=tkinter.messagebox ^
    --hidden-import=tkinter.scrolledtext ^
    --hidden-import=markdown ^
    --hidden-import=pyodbc ^
    --hidden-import=requests ^
    --hidden-import=bs4 ^
    --hidden-import=lxml ^
    --hidden-import=lxml.etree ^
    --hidden-import=graphviz ^
    dbdocgenplus.py

if errorlevel 1 (
    echo.
    echo ERROR: Main launcher build failed!
    pause
    exit /b 1
)

REM ── Build ReverseEngineer sub-tool (DbDocGen.exe) ───────────────────────────
echo.
echo Building ReverseEngineer sub-tool (DbDocGen.exe)...
echo.
pushd ReverseEngineer
pyinstaller --onefile --windowed --name="DbDocGen" --icon=NONE ^
    --add-binary "%TCL_DLL%;." ^
    --add-binary "%TK_DLL%;." ^
    --exclude-module matplotlib ^
    --exclude-module IPython ^
    --exclude-module numpy ^
    --exclude-module pandas ^
    --exclude-module scipy ^
    --exclude-module sklearn ^
    --exclude-module torch ^
    --exclude-module torchvision ^
    --exclude-module torchaudio ^
    --exclude-module transformers ^
    --exclude-module boto3 ^
    --exclude-module botocore ^
    --exclude-module jupyter ^
    --exclude-module notebook ^
    --exclude-module jupyterlab ^
    --exclude-module bokeh ^
    --exclude-module plotly ^
    --exclude-module PIL ^
    --exclude-module weasyprint ^
    --exclude-module sphinx ^
    --exclude-module docutils ^
    --exclude-module dask ^
    --exclude-module distributed ^
    --exclude-module numba ^
    --hidden-import=tkinter ^
    --hidden-import=tkinter.ttk ^
    --hidden-import=tkinter.filedialog ^
    --hidden-import=tkinter.messagebox ^
    --hidden-import=tkinter.scrolledtext ^
    --hidden-import=markdown ^
    --hidden-import=pyodbc ^
    --hidden-import=requests ^
    dbdocgen.py
if errorlevel 1 (
    popd
    echo.
    echo ERROR: DbDocGen build failed!
    pause
    exit /b 1
)
popd

REM ── Build ErdCreator sub-tool (ERDGen.exe) ──────────────────────────────────
echo.
echo Building ErdCreator sub-tool (ERDGen.exe)...
echo.
pushd ErdCreator
pyinstaller --onefile --windowed --name="ERDGen" --icon=NONE ^
    --add-binary "%TCL_DLL%;." ^
    --add-binary "%TK_DLL%;." ^
    --exclude-module matplotlib ^
    --exclude-module IPython ^
    --exclude-module numpy ^
    --exclude-module pandas ^
    --exclude-module scipy ^
    --exclude-module sklearn ^
    --exclude-module torch ^
    --exclude-module torchvision ^
    --exclude-module torchaudio ^
    --exclude-module transformers ^
    --exclude-module boto3 ^
    --exclude-module botocore ^
    --exclude-module jupyter ^
    --exclude-module notebook ^
    --exclude-module jupyterlab ^
    --exclude-module bokeh ^
    --exclude-module plotly ^
    --exclude-module sphinx ^
    --exclude-module docutils ^
    --exclude-module dask ^
    --exclude-module distributed ^
    --exclude-module numba ^
    --hidden-import=tkinter ^
    --hidden-import=tkinter.ttk ^
    --hidden-import=tkinter.filedialog ^
    --hidden-import=tkinter.messagebox ^
    --hidden-import=tkinter.scrolledtext ^
    --hidden-import=bs4 ^
    --hidden-import=lxml ^
    --hidden-import=lxml.etree ^
    --hidden-import=graphviz ^
    erd_gui.py
if errorlevel 1 (
    popd
    echo.
    echo ERROR: ERDGen build failed!
    pause
    exit /b 1
)
popd

REM ── Copy sub-tool exes into the main dist folder ────────────────────────────
echo.
echo Copying sub-tool executables into dist\DBDocGenPlus\...
copy /Y "ReverseEngineer\dist\DbDocGen.exe" "dist\DBDocGenPlus\DbDocGen.exe"
copy /Y "ErdCreator\dist\ERDGen.exe"        "dist\DBDocGenPlus\ERDGen.exe"

echo.
echo ============================================================
echo Build Complete!
echo ============================================================
echo.
echo Launcher:  dist\DBDocGenPlus\DBDocGenPlus.exe
echo Sub-tools: dist\DBDocGenPlus\DbDocGen.exe
echo            dist\DBDocGenPlus\ERDGen.exe
echo.
pause
