# Database Documentation Generator - Quick Reference

## Quick Start Commands

### Install Core Dependencies
```bash
pip install markdown weasyprint
```

### Install Database Drivers (Choose What You Need)
```bash
# PostgreSQL
pip install psycopg2-binary

# SQL Server
pip install pyodbc

# Oracle
pip install cx_Oracle

# Informix (uses pyodbc)
pip install pyodbc
```

### Run the GUI
```bash
python dbdocgen.py
```

## Database Connection Strings

### PostgreSQL
- Host: `localhost`
- Port: `5432`
- Database: Your database name
- Schema: `public` (or your schema name)
- Username: Your username
- Password: Your password

### SQL Server
- Host: `localhost` or `server\instance`
- Port: `1433`
- Database: Your database name
- Schema: `dbo` (or your schema name)
- Username: Your username
- Password: Your password

### Oracle
- Host: `localhost`
- Port: `1521`
- Database: Service name (e.g., `ORCL`, `XE`)
- Schema: Schema/owner name (optional)
- Username: Your username
- Password: Your password

### Informix
- Host: `localhost`
- Port: `9088`
- Database: Your database name
- Schema: Not required
- Username: Your username
- Password: Your password

## Common Commands

### Test Connection Before Generating
Always click "Test Connection" button in GUI before generating documentation.

### Generate Documentation Options
- ✅ Include Tables (recommended)
- ✅ Include Views
- ✅ Include Indexes
- ✅ Include Constraints
- ✅ Include Relationships
- ✅ Include ER Diagram

### Output Formats
- **HTML**: Interactive, with navigation
- **PDF**: Printable, for sharing

## File Outputs

After running, you'll get:
```
output_folder/
├── database_name_documentation.md    # Markdown source
├── database_name_documentation.html  # HTML version (if selected)
└── database_name_documentation.pdf   # PDF version (if selected)
```

## Programmatic Usage

```python
from db_parser import DatabaseParser
from db_doc_generator import DatabaseDocGenerator
from db_html_generator import HTMLGenerator

# 1. Connect and parse
parser = DatabaseParser(
    db_type="postgresql",
    host="localhost",
    port=5432,
    database="mydb",
    username="user",
    password="pass"
)

schema_data = parser.parse_schema()

# 2. Generate markdown
doc_gen = DatabaseDocGenerator(schema_data)
markdown = doc_gen.generate_documentation(include_er_diagram=True)

# 3. Save and convert
with open("docs.md", "w", encoding="utf-8") as f:
    f.write(markdown)

html_gen = HTMLGenerator("docs.md")
html_gen.generate_html()
html_gen.generate_pdf()
```

## Troubleshooting Quick Fixes

### "Cannot connect to database"
- Verify database is running
- Check host and port
- Verify username/password
- Test with native client first

### "Import could not be resolved"
- Install the database driver: `pip install <driver>`
- See DB_INSTALL.md for details

### "PDF generation failed"
- WeasyPrint not installed: `pip install weasyprint`
- System libraries missing (Linux): See DB_INSTALL.md

### "No tables found"
- Check schema name (case-sensitive in some databases)
- Verify user has permissions
- Try leaving schema blank

## Performance Tips

- Large databases (500+ tables): Takes 2-5 minutes
- Exclude views if not needed (faster)
- Exclude indexes if not needed (faster)
- PDF generation is slower than HTML

## Security Best Practices

- Use read-only database accounts
- Don't store passwords in scripts
- Documentation contains schema only, no data
- Review output before sharing externally

## What Gets Documented

### Tables
- Column names and types
- Primary keys (🔑)
- Foreign keys (🔗)
- Indexes
- Constraints (CHECK, UNIQUE)
- Nullable columns

### Views
- Column names and types
- SQL definition

### Relationships
- Foreign key mappings
- From/To table connections
- ER diagram visualization

## Quick Command Reference

```bash
# Full installation (all databases)
pip install markdown weasyprint psycopg2-binary pyodbc cx_Oracle

# PostgreSQL only
pip install markdown weasyprint psycopg2-binary

# SQL Server only
pip install markdown weasyprint pyodbc

# Run GUI
python dbdocgen.py

# Run example
python db_example.py

# Test Python imports
python -c "import db_parser, db_doc_generator, db_html_generator"
```

## Example Workflow

1. **Install dependencies**
   ```bash
   pip install markdown weasyprint psycopg2-binary
   ```

2. **Run application**
   ```bash
   python dbdocgen.py
   ```

3. **In GUI:**
   - Select database type
   - Enter connection details
   - Click "Test Connection"
   - Choose output folder
   - Select HTML and/or PDF
   - Click "Generate Documentation"

4. **Review output:**
   - Open HTML file in browser
   - Navigate using sidebar
   - Share PDF with team

## Need Help?

- 📖 Full documentation: [DB_README.md](DB_README.md)
- 📦 Installation guide: [DB_INSTALL.md](DB_INSTALL.md)
- 💻 Example code: [db_example.py](db_example.py)
- 🔧 Main README: [README.md](README.md)

## Common Use Cases

### 1. New Team Member Onboarding
Generate fresh documentation for your database schema to help new developers understand the data model.

### 2. Database Migration Planning
Document current schema before migrating to new platform.

### 3. Compliance Documentation
Generate data dictionary for audits and compliance reviews.

### 4. Architecture Review
Create ER diagrams for architecture discussions.

### 5. Legacy System Documentation
Reverse engineer undocumented database schemas.
