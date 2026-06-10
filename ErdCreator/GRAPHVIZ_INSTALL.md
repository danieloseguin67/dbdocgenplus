# Installing Graphviz on Windows - Quick Guide

## The Error You're Seeing

```
Error generating diagram: failed to execute WindowsPath('dot'), 
make sure the Graphviz executables are on your system's PATH
```

This means the Graphviz system binary is not installed or not accessible.

## Solution: Install Graphviz System Binary

### Option 1: Using Chocolatey (Easiest)

If you have Chocolatey installed:

```cmd
choco install graphviz
```

Then restart your terminal.

### Option 2: Manual Installation (Recommended)

1. **Download Graphviz**
   - Go to: https://graphviz.org/download/
   - Click "Windows" 
   - Download the latest stable release installer (e.g., `stable_windows_10_cmake_Release_x64_graphviz-install-X.X.X-win64.exe`)

2. **Install Graphviz**
   - Run the downloaded installer
   - **IMPORTANT**: During installation, check the option "Add Graphviz to the system PATH for all users" or "Add to PATH"
   - Complete the installation

3. **Verify Installation**
   - Open a **NEW** command prompt (important - PATH changes require new terminal)
   - Run: `dot -V`
   - You should see version information like: `dot - graphviz version X.X.X`

4. **Restart VS Code**
   - Close VS Code completely
   - Reopen it
   - Try running ERD Generator again

### Option 3: Manual PATH Configuration

If the installer didn't add Graphviz to PATH:

1. **Find Graphviz Installation**
   - Default location: `C:\Program Files\Graphviz\bin`
   - Or: `C:\Program Files (x86)\Graphviz\bin`

2. **Add to PATH**
   - Press `Windows + X`, select "System"
   - Click "Advanced system settings"
   - Click "Environment Variables"
   - Under "System variables", find and select "Path"
   - Click "Edit"
   - Click "New"
   - Add: `C:\Program Files\Graphviz\bin` (adjust if installed elsewhere)
   - Click "OK" on all dialogs

3. **Restart Everything**
   - Close all terminals and VS Code
   - Reopen and test: `dot -V`

## Quick Verification

After installation, run this test:

```cmd
cd C:\local\projects\powerbuilder\AppDbDocGen\ERDGenerator
python test_installation.py
```

This will verify all dependencies including Graphviz.

## Still Having Issues?

### Check if Graphviz is installed but not in PATH:

```cmd
where dot
```

If this shows a path, Graphviz is installed but not in PATH. Follow Option 3 above.

### Check Python can find it:

```python
python -c "import graphviz; print(graphviz.version())"
```

### Use the direct path (temporary workaround):

If you can't modify PATH, you can set it temporarily:

```cmd
set PATH=%PATH%;C:\Program Files\Graphviz\bin
python erdgen.py
```

## Alternative: Use winget (Windows 10/11)

```cmd
winget install graphviz
```

Then restart your terminal.

## Summary

**The issue**: Python graphviz package is installed ✓, but the Graphviz system binary is missing ✗

**The fix**: Install Graphviz from https://graphviz.org/download/ and ensure it's in your PATH

**After installation**: 
1. Close and reopen your terminal
2. Close and reopen VS Code
3. Test with: `dot -V`
4. Run ERD Generator again

Need more help? Check the main README.md troubleshooting section!
