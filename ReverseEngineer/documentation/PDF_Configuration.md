# PDF Generation Setup Guide

This guide helps you set up PDF generation for the Database Documentation Generator.

## wkhtmltopdf (RECOMMENDED for Windows)

### Step 1: Install Python Package

```bash
pip install pdfkit
```

### Step 2: Install wkhtmltopdf Binary

1. Go to: <https://wkhtmltopdf.org/downloads.html>
2. Download the Windows installer (e.g., `wkhtmltox-0.12.6-1.msvc2015-win64.exe`)
3. Run the installer
4. The default installation path is: `C:\Program Files\wkhtmltopdf`
5. The installer automatically adds it to your PATH

### Step 3: Verify Installation

Open a new command prompt and run:

```bash
wkhtmltopdf --version
```

You should see version information. If you get an error, restart your computer and try again.

### Step 4: Test in Application

1. Run `python dbdocgen.py`
2. You should see "✓ PDF generation available (wkhtmltopdf)" below the PDF checkbox
3. Generate documentation with "Export as PDF" checked

## ALternative to installing wkhtmlTOpdf

If you don't want to install any PDF libraries:

1. Check only "Export as HTML" (not PDF)
2. Generate documentation
3. Open the HTML file in any web browser (Chrome, Edge, Firefox)
4. Press `Ctrl+P` to print
5. Select "Save as PDF" or "Microsoft Print to PDF"
6. Save the PDF

This method:
- Requires no installation
- Works on any operating system
- Produces high-quality PDFs
- Preserves all styling and diagrams

## Troubleshooting

### wkhtmltopdf not found

**Error**: `OSError: No wkhtmltopdf executable found`

**Solutions**:
1. Verify installation: `wkhtmltopdf --version` in command prompt
2. Restart your computer after installation
3. Manually specify path in environment variables
![alt text](image.png)
Add new variable to your PATH variable

4. Reinstall wkhtmltopdf

### JavaScript/Mermaid diagrams not rendering
wkhtmltopdf has better JavaScript support than WeasyPrint. If diagrams aren't showing:
1. Use wkhtmltopdf (Option 1) instead of WeasyPrint
2. Use the HTML file directly in a browser
3. Increase JavaScript delay in code (already set to 2000ms)

### Both methods fail
Use the "No Installation Method" above - it always works and produces excellent results!
