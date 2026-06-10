# Database Documentation Generator - Quick Start Guide v2.0

## What's New in v2.0

Three powerful new features have been added:

1. 🎨 **ER Diagram Export** - Export diagrams as editable .mmd files
2. 📝 **Sample Queries** - Auto-generated SQL queries for each table
3. 🔍 **Custom SQL Query** - Execute and export query results to CSV/Excel

## Installation

### Basic Installation

```bash
pip install markdown weasyprint psycopg2-binary pyodbc
```

### Full Installation (with Excel support)

```bash
pip install markdown weasyprint psycopg2-binary pyodbc pandas openpyxl
```

## Quick Start - Basic Documentation

### Step 1: Launch Application

```bash
cd DbDocGen
python dbdocgen.py
```

### Step 2: Configure Connection

1. Select database type (PostgreSQL, SQL Server, Oracle, Informix)
2. Enter connection details:
   - Host: `localhost`
   - Port: Auto-filled (5432 for PostgreSQL)
   - Database: Your database name
   - Username: Your username
   - Password: Your password

### Step 3: Test Connection

Click **"Test Connection"** button to verify connectivity.

### Step 4: Generate Documentation

1. Select documentation options (all enabled by default)
2. Browse and select output folder
3. Check "Export as HTML" (and optionally "Export as PDF")
4. Click **"Generate Documentation"**

### Step 5: Review Output

Generated files in output folder:
- `{database}_documentation.md` - Markdown source
- `{database}_documentation.html` - Interactive HTML
- `{database}_er_diagram.mmd` - **NEW!** Mermaid diagram file
- `{database}_documentation.pdf` - PDF (if selected)

## New Feature 1: ER Diagram Export

### What You Get

A standalone `.mmd` file containing your database ER diagram in Mermaid format.

### How to Use

**Option 1: Mermaid Live Editor**

1. Open https://mermaid.live/
2. Open the `.mmd` file in a text editor
3. Copy contents and paste into Mermaid Live
4. Edit and customize the diagram
5. Export as PNG, SVG, or PDF

**Option 2: GitHub/GitLab**

1. Add the `.mmd` file to your repository
2. Rename to `diagram.mmd`
3. GitHub/GitLab will render it automatically

**Option 3: VS Code**

1. Install "Markdown Preview Mermaid Support" extension
2. Open the `.mmd` file
3. View and edit with live preview

### Example .mmd File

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
        decimal total
    }
    customers ||--o{ orders : places
```

## New Feature 2: Sample SQL Queries

### What You Get

Every table in your documentation includes a "Sample Queries" section with ready-to-use SQL statements.

### Where to Find

1. Open generated HTML documentation
2. Navigate to any table
3. Scroll to **"Sample Queries"** section at the bottom

### Included Queries

**SELECT - Retrieve all records**
```sql
SELECT customer_id, name, email, phone, address
FROM customers;
```

**SELECT - Retrieve specific record**
```sql
SELECT customer_id, name, email, phone, address
FROM customers
WHERE customer_id = <value>;
```

**INSERT - Add new record**
```sql
INSERT INTO customers (customer_id, name, email, phone, address)
VALUES (<value>, <value>, <value>, <value>, <value>);
```

**UPDATE - Modify existing record**
```sql
UPDATE customers
SET name = <new_value>
WHERE customer_id = <value>;
```

**DELETE - Remove record**
```sql
DELETE FROM customers
WHERE customer_id = <value>;
```

### How to Use

1. Copy the SQL query from documentation
2. Paste into your SQL client (pgAdmin, SSMS, SQL Developer, etc.)
3. Replace `<value>` placeholders with actual values
4. Execute the query

## New Feature 3: Custom SQL Query Executor

### What It Does

Execute custom SQL queries and export results to CSV or Excel files.

### Step-by-Step Guide

#### Step 1: Open Custom Query Window

In the main application, click **"Custom SQL Query"** button.

#### Step 2: Enter SQL Query

In the text area, enter your SQL query:

```sql
SELECT 
    customer_id,
    name,
    email,
    COUNT(order_id) as total_orders
FROM customers c
LEFT JOIN orders o ON c.customer_id = o.customer_id
GROUP BY c.customer_id, c.name, c.email
HAVING COUNT(order_id) > 5
ORDER BY total_orders DESC;
```

#### Step 3: Select Export Format

Check one or both:
- ☑ Export as CSV
- ☑ Export as Excel

#### Step 4: Choose Output File

1. Click **"Browse"** button
2. Navigate to desired location
3. Enter filename (e.g., `customer_report.csv`)
4. Click **"Save"**

#### Step 5: Execute Query

Click **"Execute Query"** button.

#### Step 6: Review Results

- Results preview shows first 100 rows
- Total row count is displayed
- Files are automatically saved to specified location

### Example Use Cases

**Use Case 1: Export Customer List**

```sql
SELECT customer_id, name, email, phone, city, country
FROM customers
WHERE country = 'USA'
ORDER BY name;
```

**Use Case 2: Sales Report**

```sql
SELECT 
    DATE_TRUNC('month', order_date) as month,
    COUNT(*) as total_orders,
    SUM(total_amount) as revenue
FROM orders
WHERE order_date >= '2024-01-01'
GROUP BY DATE_TRUNC('month', order_date)
ORDER BY month;
```

**Use Case 3: Product Inventory**

```sql
SELECT 
    p.product_id,
    p.product_name,
    p.category,
    i.quantity_on_hand,
    i.quantity_reserved,
    (i.quantity_on_hand - i.quantity_reserved) as available
FROM products p
JOIN inventory i ON p.product_id = i.product_id
WHERE (i.quantity_on_hand - i.quantity_reserved) < p.reorder_level;
```

### Tips and Tricks

**Tip 1: Complex Queries**
- Use CTEs (Common Table Expressions) for readability
- Add comments to document your query
- Test queries in your SQL client first

**Tip 2: Large Result Sets**
- Preview shows first 100 rows only
- All rows are exported to file
- Use LIMIT/TOP for testing with subset

**Tip 3: Data Types**
- CSV preserves all data as text
- Excel maintains data types (dates, numbers)
- NULL values are handled appropriately

**Tip 4: Excel Export Issues**
If Excel export fails:
```bash
pip install pandas openpyxl
```

## Complete Workflow Example

### Scenario: Document and Analyze Sales Database

**Step 1: Generate Documentation**
```bash
python dbdocgen.py
```
- Connect to `sales_db`
- Generate HTML documentation
- Output folder: `C:\docs\sales_db`

**Step 2: Review Documentation**
- Open `sales_db_documentation.html`
- Review table structures
- Note the sample queries for each table
- Check the ER diagram

**Step 3: Edit ER Diagram**
- Open `sales_db_er_diagram.mmd`
- Paste into https://mermaid.live/
- Adjust layout and styling
- Export as PNG for presentations

**Step 4: Extract Sales Data**
- Click "Custom SQL Query"
- Enter sales analysis query
- Export to Excel
- Share with team

**Step 5: Use Sample Queries**
- Copy INSERT query from documentation
- Use it to create test data scripts
- Share queries with development team

## Troubleshooting

### Issue: ER Diagram .mmd File Not Created

**Solution:** Make sure "Include ER Diagram" is checked in documentation options.

### Issue: Excel Export Fails

**Solution:** Install required packages:
```bash
pip install pandas openpyxl
```

### Issue: Sample Queries Missing

**Solution:** Regenerate documentation with v2.0. Old documentation won't have sample queries.

### Issue: Custom Query Window Won't Open

**Solution:** Test database connection first. Connection must be valid before executing custom queries.

### Issue: Query Execution Timeout

**Solution:** 
- Simplify your query
- Add WHERE clauses to limit results
- Use indexes on filter columns
- Consider running query directly in database client for very long-running queries

## Best Practices

### Documentation

1. ✅ Generate documentation regularly (weekly/monthly)
2. ✅ Store in version control
3. ✅ Include in onboarding materials
4. ✅ Share HTML files with team via SharePoint/Wiki

### ER Diagrams

1. ✅ Customize diagrams for specific audiences
2. ✅ Export as images for presentations
3. ✅ Keep .mmd files in version control
4. ✅ Update when schema changes

### Sample Queries

1. ✅ Use as templates for application code
2. ✅ Share with QA team for testing
3. ✅ Include in API documentation
4. ✅ Train new team members with real examples

### Custom Queries

1. ✅ Save frequently-used queries in text files
2. ✅ Test queries before executing
3. ✅ Use meaningful filenames for exports
4. ✅ Document complex queries with comments

## Advanced Tips

### Combining Features

**Create Complete Database Package:**
1. Generate full documentation with ER diagram
2. Export ER diagram to PNG using Mermaid Live
3. Execute common queries and export to Excel
4. Package all files together
5. Share with stakeholders

### Automation

**Schedule Regular Documentation:**
```bash
# Create Python script
python generate_docs_scheduled.py
```

```python
from db_parser import DatabaseParser
from db_doc_generator import DatabaseDocGenerator
from db_html_generator import HTMLGenerator
import datetime

# Configure connection
parser = DatabaseParser(
    db_type="postgresql",
    host="localhost",
    port=5432,
    database="mydb",
    username="user",
    password="password"
)

# Generate docs
schema_data = parser.parse_schema()
doc_gen = DatabaseDocGenerator(schema_data)
markdown = doc_gen.generate_documentation(output_dir="./output")

# Save with timestamp
timestamp = datetime.datetime.now().strftime("%Y%m%d")
with open(f"docs_{timestamp}.md", "w") as f:
    f.write(markdown)
```

### Integration with CI/CD

**Add to build pipeline:**
```yaml
# .gitlab-ci.yml or similar
generate-docs:
  script:
    - pip install -r requirements.txt
    - python dbdocgen.py --automated
  artifacts:
    paths:
      - docs/
```

## Next Steps

1. 📖 Read the full [DB_README.md](DB_README.md) for detailed information
2. 🚀 Try generating documentation for a test database
3. 🎨 Experiment with ER diagram customization
4. 🔍 Create useful custom queries for your workflow
5. 📊 Share results with your team

## Support

For issues or questions:
1. Check [DB_README.md](DB_README.md) troubleshooting section
2. Verify all dependencies are installed
3. Test database connection separately
4. Review error messages carefully

## Version

Database Documentation Generator v2.0 (December 2025)

---

**Happy Documenting! 📚**
