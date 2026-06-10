# Database Documentation Generator - Installation Guide

## Quick Install

For basic functionality:
```bash
pip install markdown weasyprint
```

Then install database drivers based on your needs (see below).

## Step-by-Step Installation

### 1. Install Core Dependencies

```bash
pip install markdown weasyprint
```

### 2. Install Database Drivers

Choose and install the driver(s) for your database type:

#### PostgreSQL
```bash
pip install psycopg2-binary
```

#### SQL Server
```bash
pip install pyodbc
```

**Additional Requirements:**
- Windows: Install [Microsoft ODBC Driver 17 for SQL Server](https://docs.microsoft.com/en-us/sql/connect/odbc/download-odbc-driver-for-sql-server)
- Linux: 
  ```bash
  curl https://packages.microsoft.com/keys/microsoft.asc | sudo apt-key add -
  curl https://packages.microsoft.com/config/ubuntu/20.04/prod.list | sudo tee /etc/apt/sources.list.d/mssql-release.list
  sudo apt-get update
  sudo ACCEPT_EULA=Y apt-get install -y msodbcsql17
  sudo apt-get install -y unixodbc-dev
  ```

#### Oracle
```bash
pip install cx_Oracle
```

**Additional Requirements:**
1. Download and install [Oracle Instant Client](https://www.oracle.com/database/technologies/instant-client.html)
2. Set environment variables (Windows):
   ```
   PATH = C:\oracle\instantclient_19_18
   ```
3. Or (Linux):
   ```bash
   export LD_LIBRARY_PATH=/opt/oracle/instantclient_19_18:$LD_LIBRARY_PATH
   ```

#### Informix
```bash
pip install pyodbc
```

**Additional Requirements:**
1. Install [IBM Informix Client SDK](https://www.ibm.com/products/informix)
2. Configure ODBC driver in your system

## Installing Everything

To install all dependencies at once (not recommended unless you need all databases):

```bash
pip install markdown weasyprint psycopg2-binary pyodbc cx_Oracle
```

## Verify Installation

Run this command to verify your installation:

```bash
python -c "import markdown, db_parser, db_doc_generator, db_html_generator; print('All modules loaded successfully!')"
```

## Troubleshooting

### WeasyPrint Installation Issues

WeasyPrint requires system libraries:

**Windows:**
- Usually works out of the box with pip install
- If issues occur, install GTK+ for Windows

**Linux (Ubuntu/Debian):**
```bash
sudo apt-get install python3-dev python3-pip python3-cffi libcairo2 libpango-1.0-0 libpangocairo-1.0-0 libgdk-pixbuf2.0-0 libffi-dev shared-mime-info
pip install weasyprint
```

**macOS:**
```bash
brew install cairo pango gdk-pixbuf libffi
pip install weasyprint
```

### Database Driver Issues

#### psycopg2 compilation errors
Use the binary version:
```bash
pip uninstall psycopg2
pip install psycopg2-binary
```

#### pyodbc on Linux
Install unixODBC first:
```bash
sudo apt-get install unixodbc unixodbc-dev
pip install pyodbc
```

#### cx_Oracle instant client not found
Make sure Oracle Instant Client is in your PATH or set:
```bash
# Windows
set PATH=C:\oracle\instantclient_19_18;%PATH%

# Linux/macOS
export LD_LIBRARY_PATH=/path/to/instantclient:$LD_LIBRARY_PATH
```

## Test Database Connections

### PostgreSQL
```bash
psql -h localhost -p 5432 -U username -d database
```

### SQL Server
```bash
sqlcmd -S localhost,1433 -U username -P password -d database
```

### Oracle
```bash
sqlplus username/password@localhost:1521/servicename
```

### Informix
```bash
dbaccess database@servername
```

## Virtual Environment (Recommended)

Use a virtual environment to avoid conflicts:

```bash
# Create virtual environment
python -m venv dbdocgen-env

# Activate (Windows)
dbdocgen-env\Scripts\activate

# Activate (Linux/macOS)
source dbdocgen-env/bin/activate

# Install dependencies
pip install markdown weasyprint psycopg2-binary pyodbc
```

## Docker Alternative

If you have installation issues, consider using Docker:

```dockerfile
FROM python:3.9-slim

# Install system dependencies
RUN apt-get update && apt-get install -y \
    python3-dev \
    libcairo2 \
    libpango-1.0-0 \
    libpangocairo-1.0-0 \
    libgdk-pixbuf2.0-0 \
    libffi-dev \
    shared-mime-info \
    && rm -rf /var/lib/apt/lists/*

# Install Python packages
RUN pip install markdown weasyprint psycopg2-binary pyodbc

# Copy application files
COPY . /app
WORKDIR /app

# Run application
CMD ["python", "dbdocgen.py"]
```

## Minimal Installation

If you only need markdown output (no HTML/PDF):

```bash
# Core only
pip install psycopg2-binary  # or your database driver

# Skip: markdown, weasyprint
```

Then modify the code to skip HTML/PDF generation.

## Next Steps

After installation:
1. Test your database connection manually
2. Run `python dbdocgen.py` to launch the GUI
3. Or use `python db_example.py` for programmatic usage

## Support

If you encounter issues:
1. Check Python version: `python --version` (need 3.7+)
2. Check pip version: `pip --version`
3. Update pip: `python -m pip install --upgrade pip`
4. Try installing dependencies one at a time
5. Check error messages for missing system libraries
