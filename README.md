# DBDocGenPlus

A unified launcher for the **Database Documentation & ERD Generation Suite** — a set of tools that help you reverse-engineer database schemas, generate professional documentation, and create Entity-Relationship diagrams.

---

## Overview

DBDocGenPlus provides a single, clean GUI that gives you one-click access to two powerful tools:

| Tool | Description |
|---|---|
| **Reverse Engineer** (DbDocGen) | Connects to a live database, extracts the full schema, and produces Markdown, HTML, and PDF documentation with an embedded ER diagram |
| **Generate ERD Diagram** (ERDGen) | Parses an existing HTML documentation file and renders a standalone ERD in PNG, SVG, PDF, Draw.io, or Visio format |

---

## Features

- **Dark-themed launcher GUI** built with Tkinter — no browser or web server required
- **Fully standalone Windows executable** — built with PyInstaller, no Python installation needed on the target machine
- **DbDocGen sub-tool**
  - Supports PostgreSQL, Microsoft SQL Server, Oracle, and IBM Informix
  - Extracts tables, views, columns, data types, primary keys, foreign keys, indexes, and constraints
  - Generates a Mermaid ER diagram embedded in the HTML output
  - Exports to Markdown, HTML, and PDF
- **ERDGen sub-tool**
  - Reads the HTML produced by DbDocGen (or any compatible format)
  - Renders publication-quality ERDs with Graphviz
  - Exports to PNG, SVG, PDF, Draw.io, Lucidchart, and Microsoft Visio

---

## Project Structure

```
dbdocgenplus/
├── dbdocgenplus.py          # Launcher GUI entry point
├── build_exe.bat            # PyInstaller build script for all three executables
├── .gitignore
│
├── ReverseEngineer/         # DbDocGen sub-tool
│   ├── dbdocgen.py          # Main GUI application
│   ├── db_doc_generator.py  # Schema extraction engine
│   ├── db_html_generator.py # HTML/PDF output renderer
│   ├── db_parser.py         # SQL parser helpers
│   ├── doc_generator.py     # Markdown generation
│   └── requirements.txt
│
├── ErdCreator/              # ERDGen sub-tool
│   ├── erd_gui.py           # Main GUI application
│   ├── erdgen.py            # ERD generation engine
│   ├── erd_diagram_generator.py
│   ├── erd_html_parser.py   # HTML documentation parser
│   └── requirements.txt
│
└── Samples/                 # Example output files
    ├── mybookstore_documentation.html
    ├── mybookstore_documentation.md
    ├── mybookstore_documentation_erd.drawio
    └── mybookstore_er_diagram.mmd
```

---

## Requirements

### Running from source

- Python 3.7 or higher (Python 3.11 recommended)
- Tkinter (included with standard Python)

**DbDocGen dependencies:**
```bash
pip install markdown pyodbc requests
```
Plus the driver for your target database:
```bash
pip install psycopg2-binary   # PostgreSQL
pip install pyodbc            # SQL Server (requires ODBC Driver)
pip install cx_Oracle         # Oracle
```

**ERDGen dependencies:**
```bash
pip install beautifulsoup4 lxml graphviz
```
You also need the **Graphviz system binary** — see [GRAPHVIZ_INSTALL.md](ErdCreator/GRAPHVIZ_INSTALL.md).

---

## Building the Executables

> **Prerequisites:** PyInstaller and Anaconda (or standard CPython). The build script automatically detects your Python prefix.

Run from the project root:

```bat
build_exe.bat
```

This script:
1. Adds a Windows Defender exclusion for the project folder (prevents mid-build quarantine)
2. Detects the active Python/Anaconda prefix and pins the correct Tcl/Tk DLLs
3. Builds **DBDocGenPlus.exe** (`dist\DBDocGenPlus\`) — the launcher in `--onedir` mode
4. Builds **DbDocGen.exe** — the Reverse Engineer tool as a single-file executable
5. Builds **ERDGen.exe** — the ERD Creator as a single-file executable
6. Copies `DbDocGen.exe` and `ERDGen.exe` into `dist\DBDocGenPlus\`

The final distributable folder is `dist\DBDocGenPlus\`. Copy or zip this folder to deploy to any Windows machine.

> **Note:** The first run may require Administrator privileges so that the Defender exclusion can be added. If the build fails with a missing `.pkg` error, right-click `build_exe.bat` → **Run as administrator** and retry.

---

## Running the Launcher

**From source:**
```bash
python dbdocgenplus.py
```

**From the built executable:**
```
dist\DBDocGenPlus\DBDocGenPlus.exe
```

---

## Sample Output

The `Samples/` folder contains example documentation generated from the `mybookstore` demo database:

- `mybookstore_documentation.html` — Full HTML documentation with embedded ER diagram
- `mybookstore_documentation.md` — Markdown version
- `mybookstore_documentation_erd.drawio` — Draw.io ERD diagram
- `mybookstore_er_diagram.mmd` — Mermaid source for the ER diagram

---

## License

This project is provided as-is for personal and educational use.
