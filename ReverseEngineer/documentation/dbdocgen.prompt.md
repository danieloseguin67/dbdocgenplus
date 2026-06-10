
create a python program that will reverse engineer a database schema from an existing database and generate documentation in markdown format. 

The program could connect either to PostgreSQL database, Informix database, Oracle database, or SQL Server database. It will retrieve the schema information (tables, columns, data types, constraints, relationships), and then format this information into a well-structured markdown document to build data dictionary.

Also using mermaid syntax to generate ER diagrams for the database schema.

The program will need to ask user for database connection details (host, port, username, password, database name) and the type of database they are connecting to.

It will also need to ask the output folder where result will be stored (html or pdf).

## Implementation Notes

### Bug Fixes Applied (December 5, 2025)

**Issue 1:** Variable 'output_dir' referenced before assignment in generate_documentation method
**Fix:** Move `output_dir = Path(self.output_path.get())` before calling doc_generator.generate_documentation()
**Location:** dbdocgen.py, generate_documentation method
**Details:** The output_dir variable must be created before passing it to the doc generator's generate_documentation method for ER diagram export

**Issue 2:** Custom SQL Query window too small for practical use
**Fix:** Increased window size from 800x600 to 1000x750, SQL text area to 12 rows x 100 cols, results area to 20 rows x 100 cols, added Consolas font for better code readability
**Location:** dbdocgen.py, open_custom_query_window method
**Details:** Made query frame expandable with window, improved font and sizing for better usability

**Issue 3:** pandas DataFrame shape mismatch when exporting pyodbc query results to Excel
**Fix:** Convert pyodbc Row objects to plain lists before creating DataFrame: `rows_data = [list(row) for row in rows]`
**Location:** dbdocgen.py, execute_query function (inside open_custom_query_window)
**Details:** pyodbc returns Row objects that pandas doesn't handle correctly, converting to lists resolves the shape mismatch error

**Issue 4:** Query results not displayed in preview window after execution
**Fix:** Move results preview display code to after file export, show results in preview along with export confirmation
**Location:** dbdocgen.py, execute_query function (inside open_custom_query_window)
**Details:** Users can now see query results in the preview window after exporting to files, improving workflow and verification

**Issue 5:** Query results not exporting to CSV/Excel and not displaying in preview
**Fix:** Convert cursor results to list immediately: `rows_list = list(rows)` after query execution, use rows_list consistently throughout
**Location:** dbdocgen.py, execute_query function (inside open_custom_query_window)
**Details:** Database cursor results must be converted to list immediately to be reusable for both export and display operations

**Issue 6:** No SQL Server ODBC driver version selector
**Fix:** Added sqlserver_driver parameter (default "17") to DatabaseParser and GUI with radio buttons for Driver 13, 17, or 18
**Location:** dbdocgen.py (GUI controls), db_parser.py (__init__ and connect methods)
**Details:** Users can now select their preferred SQL Server ODBC driver version; system falls back to any available driver if selected version not installed

**Issue 7:** Query results preview not formatted properly, columns misaligned
**Fix:** Calculate column widths based on actual data content (not just column names), set min 10/max 50 chars per column, truncate long values with "..."
**Location:** dbdocgen.py, execute_query function results display section
**Details:** Column widths now calculated from both column names and data content, with reasonable limits for readability

**Issue 8:** Generated documentation not automatically opened in browser
**Fix:** Use webbrowser.open() to automatically open HTML (preferred), PDF, or MD file in default browser after generation
**Location:** dbdocgen.py, generate_documentation method
**Details:** Documentation automatically opens in browser after successful generation, improving user workflow

## Key Implementation Requirements

### SQL Server Connection
- Use ODBC Driver 17 for SQL Server (prefer over SQL Server Native Client RDA which has registry issues)
- Support Windows Authentication (Trusted_Connection=yes)
- Support SQL Server Authentication (UID/PWD)
- Do NOT include port number in connection string for SQL Server
- Include TrustServerCertificate=yes for newer drivers
- Connection string format:
  - Windows Auth: `DRIVER={ODBC Driver 17 for SQL Server};SERVER=localhost;DATABASE=dbname;Trusted_Connection=yes;TrustServerCertificate=yes;`
  - SQL Auth: `DRIVER={ODBC Driver 17 for SQL Server};SERVER=localhost;DATABASE=dbname;UID=username;PWD=password;Encrypt=yes;TrustServerCertificate=yes;`

### Driver Selection Priority
1. First check for MSOLEDBSQL or OLE DB Driver
2. Then ODBC Driver 18, 17, or 13 for SQL Server
3. Skip SQL Server Native Client RDA (has registry issues)
4. Fall back to generic "SQL Server" driver

### ER Diagram Generation
- Use proper Mermaid syntax with table blocks containing all columns
- Format: One table block per table, all columns inside that block
- Replace spaces with underscores in table/column names for valid syntax
- Mark PK (Primary Key) and FK (Foreign Key) columns
- Add relationship lines between tables using foreign key constraints

### Error Handling
- Display detailed connection errors with troubleshooting hints
- For SQL Server login failures (error 18456), suggest:
  - Verify username/password
  - Check SQL Server Authentication is enabled
  - Try Windows Authentication
  - Verify database exists and user has access
- Show available ODBC drivers when driver not found
- Store last_error in parser for detailed error reporting
- Return tuple (success, error_message) from test_connection()

### GUI Features
- Window size: 750x850 pixels (resizable for user adjustment)
- Checkbox for Windows Authentication (SQL Server)
- Display connection parameters in terminal before testing
- Show masked password in connection string output
- Validate inputs (skip username/password validation if Windows Auth is used)
- Real-time status updates during documentation generation
- Generate Documentation and Exit buttons side-by-side at bottom
- All components visible without scrolling (when using recommended window size)

### Files Created
1. dbdocgen.py - Main GUI application
2. db_parser.py - Database schema parser with multi-database support
3. db_doc_generator.py - Markdown documentation generator with ER diagrams
4. db_html_generator.py - HTML/PDF converter with Mermaid support
5. db_example.py - Example usage script
6. DB_README.md - Comprehensive documentation
7. DB_INSTALL.md - Installation guide
8. DB_QUICKSTART.md - Quick reference guide

Next version as of December 5th
1. add feature to export ER diagrams as separate .mmd files for further editing
2. for each table add sample queries section with common SQL queries (SELECT, INSERT, UPDATE, DELETE) 
3. add in the main menu an option to enter custom sql to extract data and save as csv or excel file
