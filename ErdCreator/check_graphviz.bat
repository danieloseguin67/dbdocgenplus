@echo off
echo Checking Graphviz installation...
echo.

where dot >nul 2>&1
if %errorlevel% equ 0 (
    echo [SUCCESS] Graphviz is installed and in PATH!
    echo.
    echo Version info:
    dot -V
    echo.
    echo You can now run the ERD Generator!
    echo Run: python erdgen.py
) else (
    echo [ERROR] Graphviz NOT found in PATH!
    echo.
    echo Please install Graphviz:
    echo 1. Download from: https://graphviz.org/download/
    echo 2. Run the installer
    echo 3. Make sure to check "Add to PATH" during installation
    echo 4. Restart your terminal after installation
    echo 5. Run this script again to verify
)

echo.
pause
