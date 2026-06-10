# Database Documentation Generator

A comprehensive Python tool for reverse engineering database schemas and generating professional documentation in Markdown, HTML, and PDF formats.

## Supported Databases

- **PostgreSQL** - Full support for schemas, tables, views, and relationships
- **Microsoft SQL Server** - Complete schema documentation with indexes and constraints
- **Oracle** - Enterprise database documentation with all metadata
- **IBM Informix** - Informix database schema extraction and documentation

## Features

- 🔍 **Complete Schema Extraction** - Tables, views, columns, data types, constraints
- 🔗 **Relationship Mapping** - Foreign keys and table relationships
- 📊 **ER Diagrams** - Automatic Entity-Relationship diagrams using Mermaid
- 📝 **Data Dictionary** - Comprehensive data dictionary with all metadata
- 📄 **Multiple Formats** - Export to Markdown, HTML, and PDF
- 🎨 **Professional Styling** - Beautiful, responsive HTML documentation
- 🖥️ **GUI Interface** - User-friendly graphical interface

## Installation

### Prerequisites

- Python 3.7 or higher
- Database drivers (install based on your needs)

### Install Database Drivers

#### PostgreSQL
```bash
pip install psycopg2
```

#### SQL Server
```bash
pip install pyodbc
```
Note: Also requires [Microsoft ODBC Driver 17 for SQL Server](https://docs.microsoft.com/en-us/sql/connect/odbc/download-odbc-driver-for-sql-server)

#### Oracle
```bash
pip install cx_Oracle
```
Note: Also requires [Oracle Instant Client](https://www.oracle.com/database/technologies/instant-client.html)

#### Informix
```bash
pip install pyodbc
```
Note: Also requires [IBM Informix ODBC Driver](https://www.ibm.com/products/informix)

### Install Documentation Dependencies

```bash
pip install markdown
```

### Optional: PDF Generation

**Option 1: wkhtmltopdf (RECOMMENDED for Windows)**

```bash
pip install pdfkit
```

Then download and install wkhtmltopdf from: <https://wkhtmltopdf.org/downloads.html>

**Option 2: WeasyPrint (requires GTK libraries)**

```bash
pip install weasyprint
```

Note: WeasyPrint requires GTK3 runtime libraries on Windows (see PDF Generation Issues below)

## Quick Start

### Using the GUI (Recommended)

1. Run the application:
```bash
python dbdocgen.py
```

2. Select your database type (PostgreSQL, SQL Server, Oracle, or Informix)

3. Enter connection details:
   - Host
   - Port (auto-filled based on database type)
   - Database name
   - Schema (optional, for PostgreSQL and Oracle)
   - Username
   - Password

4. Click "Test Connection" to verify connectivity

5. Choose documentation options:
   - Include Tables
   - Include Views
   - Include Indexes
   - Include Constraints
   - Include Relationships
   - Include ER Diagram

6. Select output folder and export formats (HTML/PDF)

7. Click "Generate Documentation"

### Command Line Usage

You can also use the components programmatically:

```python
from db_parser import DatabaseParser
from db_doc_generator import DatabaseDocGenerator
from db_html_generator import HTMLGenerator

# Connect to database
parser = DatabaseParser(
    db_type="postgresql",
    host="localhost",
    port=5432,
    database="mydb",
    username="user",
    password="password",
    schema="public"
)

# Parse schema
schema_data = parser.parse_schema(
    include_tables=True,
    include_views=True,
    include_indexes=True,
    include_constraints=True,
    include_relationships=True
)

# Generate markdown documentation
doc_generator = DatabaseDocGenerator(schema_data)
markdown_content = doc_generator.generate_documentation(include_er_diagram=True)

# Save markdown
with open("database_docs.md", "w", encoding="utf-8") as f:
    f.write(markdown_content)

# Generate HTML/PDF
html_generator = HTMLGenerator("database_docs.md")
html_file = html_generator.generate_html()
pdf_file = html_generator.generate_pdf()
```

## Configuration

### Default Ports

The application uses these default ports:
- PostgreSQL: 5432
- SQL Server: 1433
- Oracle: 1521
- Informix: 9088

### Schema Specification

- **PostgreSQL**: Defaults to `public` schema if not specified
- **SQL Server**: Defaults to `dbo` schema if not specified
- **Oracle**: Specify owner/schema name (optional, uses current user if not specified)
- **Informix**: Schema not required

## Output

The tool generates comprehensive documentation including:

### Database Overview
- Total tables count
- Total views count
- Total relationships count
- Complete tables list

### Entity-Relationship Diagram
- Visual representation using Mermaid syntax
- Shows all tables and their relationships
- Indicates primary keys (PK) and foreign keys (FK)

### Data Dictionary

For each table:
- **Columns**: Name, data type, nullable, default value
- **Primary Keys**: Identified with 🔑 icon
- **Foreign Keys**: Identified with 🔗 icon, shows referenced table
- **Indexes**: Name, columns, uniqueness
- **Constraints**: Check constraints, unique constraints

For each view:
- **Columns**: Name, data type, nullable
- **Definition**: Complete SQL definition

### Relationships
- Complete list of foreign key relationships
- From/To table and column mappings
- Constraint names

## Examples

### PostgreSQL Example
```bash
# Database: northwind
# Schema: public
# Output: HTML + PDF
```

Generated files:
- `northwind_documentation.md` - Markdown source
- `northwind_documentation.html` - Interactive HTML
- `northwind_documentation.pdf` - Printable PDF

### SQL Server Example
```bash
# Database: AdventureWorks
# Schema: dbo
# Output: HTML
```

### Oracle Example
```bash
# Database: ORCL
# Schema: HR
# Output: HTML + PDF
```

## Troubleshooting

### Connection Issues

**PostgreSQL**: Ensure pg_hba.conf allows connections from your host
```bash
# Test connection manually
psql -h localhost -p 5432 -U username -d database
```

**SQL Server**: Verify TCP/IP is enabled in SQL Server Configuration Manager
```bash
# Test with sqlcmd
sqlcmd -S localhost,1433 -U username -P password -d database
```

**Oracle**: Check TNS configuration and ensure listener is running
```bash
# Test with sqlplus
sqlplus username/password@localhost:1521/servicename
```

**Informix**: Verify server is accessible and protocol is correct
```bash
# Check connectivity
dbaccess database@servername
```

### Missing Dependencies

If you get import errors:
```bash
# Install all dependencies
pip install psycopg2 pyodbc cx_Oracle markdown weasyprint
```

### PDF Generation Issues

WeasyPrint requires GTK libraries which can be problematic on Windows.

**Windows**:

- WeasyPrint needs GTK3 runtime libraries
- Download GTK3 installer from: <https://github.com/tschoonj/GTK-for-Windows-Runtime-Environment-Installer/releases>
- After installation, you may need to restart your computer

**Alternative (Recommended for Windows)**:

1. Generate HTML documentation (much easier, no special libraries needed)
2. Open the HTML file in any web browser (Chrome, Edge, Firefox)
3. Press `Ctrl+P` (Print)
4. Select "Save as PDF" or "Microsoft Print to PDF"
5. This creates a perfect PDF without any installation hassles!

**Linux**:
```bash
sudo apt-get install python3-dev python3-pip python3-cffi libcairo2 libpango-1.0-0 libpangocairo-1.0-0 libgdk-pixbuf2.0-0 libffi-dev shared-mime-info
```

**macOS**:
```bash
brew install cairo pango gdk-pixbuf libffi
```

## File Structure

```
PbDocGen/
├── dbdocgen.py              # Main application with GUI
├── db_parser.py             # Database schema parser
├── db_doc_generator.py      # Markdown documentation generator
├── db_html_generator.py     # HTML/PDF generator
├── DB_README.md             # This file
└── requirements.txt         # Python dependencies
```

## Features in Detail

### Schema Extraction
- Reads metadata from system catalogs
- Extracts complete table definitions
- Captures all constraints and indexes
- Retrieves view definitions
- Maps foreign key relationships

### ER Diagram Generation
- Uses Mermaid.js for rendering
- Shows table relationships visually
- Indicates cardinality (many-to-one)
- Highlights primary and foreign keys

### Documentation Formats

**Markdown**: 
- Plain text format
- Easy to edit and version control
- Compatible with GitHub, GitLab, etc.

**HTML**:
- Interactive navigation
- Expandable table of contents
- Responsive design
- Print-friendly
- Professional styling

**PDF**:
- Printable format
- Preserves formatting
- Includes all diagrams
- Table of contents with page numbers

## Best Practices

1. **Test Connection First**: Always use "Test Connection" before generating docs
2. **Schema Selection**: Specify schema for multi-schema databases
3. **Large Databases**: Consider excluding views/indexes for very large databases
4. **Output Organization**: Use descriptive output folder names
5. **Version Control**: Store markdown files in version control
6. **Regular Updates**: Regenerate documentation when schema changes

## Performance Notes

- Large databases (1000+ tables) may take several minutes
- View definitions can be slow to retrieve in some databases
- PDF generation is slower than HTML
- Consider selective documentation for huge schemas

## Security Notes

- Database credentials are not stored
- Connection details are only used during generation
- No data is extracted, only schema metadata
- Output files contain schema structure only

## Contributing

This tool is part of the PbDocGen project. To contribute:
1. Test with your database system
2. Report issues with specific database/schema
3. Suggest improvements
4. Share example outputs

## License

Part of the PbDocGen documentation generator suite.

## Support

For issues or questions:
1. Check troubleshooting section
2. Verify database driver installation
3. Test database connectivity manually
4. Review error messages carefully

## Version History

- **v1.0** - Initial release
  - PostgreSQL, SQL Server, Oracle, Informix support
  - Markdown, HTML, PDF output
  - ER diagram generation
  - GUI interface

- **v2.0** - New Features (December 2025)
  - ER diagram export as separate .mmd files for editing
  - Sample SQL queries for each table (SELECT, INSERT, UPDATE, DELETE)
  - Custom SQL query executor with CSV/Excel export

## New Features (v2.0)

### 1. ER Diagram Export as .mmd Files

The ER diagrams are now automatically exported as separate Mermaid (.mmd) files that can be edited in external tools.

**Benefits:**
- Edit diagrams in Mermaid Live Editor (https://mermaid.live/)
- Customize diagram appearance and layout
- Share diagrams independently from documentation
- Version control diagram files separately

**Output:**
- File: `{database_name}_er_diagram.mmd`
- Location: Same folder as main documentation
- Format: Pure Mermaid syntax, ready to use

**Example:**
```mermaid
erDiagram
    customers {
        int customer_id PK
        varchar name
        varchar email
    }
    orders {
        int order_id PK
        int customer_id FK
        date order_date
    }
    customers ||--o{ orders : places
```

### 2. Sample SQL Queries for Each Table

Every table in the documentation now includes a "Sample Queries" section with common SQL operations.

**Included Queries:**
- **SELECT** - Retrieve all records
- **SELECT with WHERE** - Retrieve specific record (using primary key)
- **INSERT** - Add new record
- **UPDATE** - Modify existing record
- **DELETE** - Remove record

**Features:**
- Uses actual table and column names from your schema
- Highlights primary keys in WHERE clauses
- Provides placeholders for values (`<value>`)
- Shows first 10 columns for readability
- Adapts to your database's structure

**Example:**
```sql
-- SELECT - Retrieve all records
SELECT customer_id, name, email, phone, address
FROM customers;

-- SELECT - Retrieve specific record
SELECT customer_id, name, email, phone, address
FROM customers
WHERE customer_id = <value>;

-- INSERT - Add new record
INSERT INTO customers (customer_id, name, email, phone, address)
VALUES (<value>, <value>, <value>, <value>, <value>);

-- UPDATE - Modify existing record
UPDATE customers
SET name = <new_value>
WHERE customer_id = <value>;

-- DELETE - Remove record
DELETE FROM customers
WHERE customer_id = <value>;
```

### 3. Custom SQL Query Executor

A new "Custom SQL Query" button opens a dedicated window for executing custom SQL queries and exporting results.

**How to Use:**
1. Click "Custom SQL Query" button in main window
2. Enter your SQL query in the text area
3. Select export format (CSV and/or Excel)
4. Browse for output file location
5. Click "Execute Query"
6. View preview of results
7. Results are automatically exported to selected file

**Features:**
- ✅ Execute any SELECT query
- ✅ Export to CSV format
- ✅ Export to Excel (.xlsx) format
- ✅ Preview first 100 rows in results window
- ✅ Shows total row count
- ✅ Handles NULL values appropriately
- ✅ Uses same database connection as documentation

**Supported Operations:**
- SELECT queries with any complexity
- JOINs across multiple tables
- WHERE, GROUP BY, ORDER BY clauses
- Aggregate functions (COUNT, SUM, AVG, etc.)
- Subqueries and CTEs

**Export Formats:**

**CSV Export:**
- Standard comma-separated values
- UTF-8 encoding
- Includes column headers
- Compatible with Excel, Google Sheets, etc.

**Excel Export:**
- Native .xlsx format
- Formatted with headers
- Preserves data types
- Requires `pandas` and `openpyxl` packages

**Installation for Excel Support:**
```bash
pip install pandas openpyxl
```

**Example Use Cases:**
- Extract data for reporting
- Export filtered datasets
- Create data samples for testing
- Generate CSV files for ETL processes
- Extract reference data for applications
- Create Excel reports from database queries

**Example Query:**
```sql
-- Complex query with JOIN
SELECT 
    c.customer_id,
    c.name,
    COUNT(o.order_id) as total_orders,
    SUM(o.total_amount) as total_spent
FROM customers c
LEFT JOIN orders o ON c.customer_id = o.customer_id
WHERE c.status = 'active'
GROUP BY c.customer_id, c.name
ORDER BY total_spent DESC;
```

**Error Handling:**
- Connection validation before query execution
- SQL syntax error reporting
- Permission error detection
- Detailed error messages with troubleshooting hints

**Security Notes:**
- Only SELECT queries recommended for safety
- Uses read-only connection (when possible)
- No query modification or sanitization
- User responsible for query validation

## Updated Installation

To use all v2.0 features, install these additional packages:

```bash
# Core dependencies (already required)
pip install markdown weasyprint

# New for v2.0 - Excel export support
pip install pandas openpyxl

# Database drivers (choose based on your database)
pip install psycopg2-binary  # PostgreSQL
pip install pyodbc           # SQL Server, Informix
pip install cx_Oracle        # Oracle
```

## Updated Quick Start

### Using Custom SQL Query Feature

1. Launch the application:
```bash
python dbdocgen.py
```

2. Configure database connection and test it

3. Click "Custom SQL Query" button

4. Enter your SQL query:
```sql
SELECT * FROM customers WHERE status = 'active';
```

5. Select export format (CSV and/or Excel)

6. Browse and select output file path

7. Click "Execute Query"

8. Review results preview

9. Open exported file in Excel or your favorite tool

### Using ER Diagram .mmd Files

After generating documentation:

1. Locate the `{database_name}_er_diagram.mmd` file in output folder

2. Open in Mermaid Live Editor:
   - Go to https://mermaid.live/
   - Paste the .mmd file content
   - Edit and customize as needed
   - Export as PNG, SVG, or PDF

3. Or use in documentation platforms:
   - GitHub (renders .mmd files automatically)
   - GitLab (supports Mermaid in markdown)
   - Notion (import Mermaid diagrams)
   - Confluence (with Mermaid plugin)

### Viewing Sample Queries

Sample queries appear automatically in the generated documentation:

1. Generate documentation as usual
2. Open HTML file
3. Navigate to any table section
4. Scroll to "Sample Queries" section
5. Copy and paste queries into your SQL client
6. Replace `<value>` placeholders with actual values

## Related Tools

- **pbdocgen.py** - PowerBuilder documentation generator
- **dotnetdocgen.py** - .NET documentation generator
- **coboldocgen.py** - COBOL documentation generator
