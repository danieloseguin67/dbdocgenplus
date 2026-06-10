"""
Database Documentation Generator - Example Usage
This script demonstrates how to use the database documentation generator programmatically
"""

from db_parser import DatabaseParser
from db_doc_generator import DatabaseDocGenerator
from db_html_generator import HTMLGenerator
from pathlib import Path


def example_postgresql():
    """Example: Generate documentation for PostgreSQL database"""
    print("PostgreSQL Example")
    print("-" * 50)
    
    # Configure database connection
    parser = DatabaseParser(
        db_type="postgresql",
        host="localhost",
        port=5432,
        database="mydb",
        username="postgres",
        password="password",
        schema="public"  # Optional
    )
    
    # Test connection
    print("Testing connection...")
    if not parser.test_connection():
        print("Failed to connect to database!")
        return
    print("Connection successful!")
    
    # Parse schema
    print("Parsing database schema...")
    schema_data = parser.parse_schema(
        include_tables=True,
        include_views=True,
        include_indexes=True,
        include_constraints=True,
        include_relationships=True
    )
    
    print(f"Found {len(schema_data['tables'])} tables")
    print(f"Found {len(schema_data['views'])} views")
    print(f"Found {len(schema_data['relationships'])} relationships")
    
    # Generate markdown documentation
    print("Generating markdown documentation...")
    doc_generator = DatabaseDocGenerator(schema_data)
    markdown_content = doc_generator.generate_documentation(include_er_diagram=True)
    
    # Save markdown
    output_dir = Path("output")
    output_dir.mkdir(exist_ok=True)
    
    markdown_file = output_dir / "mydb_documentation.md"
    with open(markdown_file, 'w', encoding='utf-8') as f:
        f.write(markdown_content)
    print(f"Markdown saved: {markdown_file}")
    
    # Generate HTML
    print("Generating HTML...")
    html_generator = HTMLGenerator(markdown_file)
    html_file = html_generator.generate_html()
    print(f"HTML saved: {html_file}")
    
    # Generate PDF (optional)
    try:
        print("Generating PDF...")
        pdf_file = html_generator.generate_pdf()
        print(f"PDF saved: {pdf_file}")
    except Exception as e:
        print(f"PDF generation skipped: {e}")
    
    print("\nDocumentation generated successfully!")


def example_sqlserver():
    """Example: Generate documentation for SQL Server database"""
    print("SQL Server Example")
    print("-" * 50)
    
    parser = DatabaseParser(
        db_type="sqlserver",
        host="localhost",
        port=1433,
        database="AdventureWorks",
        username="sa",
        password="YourPassword123",
        schema="dbo"  # Optional
    )
    
    # Test and generate (same as PostgreSQL example)
    # ... rest of the code is similar


def example_oracle():
    """Example: Generate documentation for Oracle database"""
    print("Oracle Example")
    print("-" * 50)
    
    parser = DatabaseParser(
        db_type="oracle",
        host="localhost",
        port=1521,
        database="ORCL",  # Service name
        username="system",
        password="oracle",
        schema="HR"  # Optional
    )
    
    # Test and generate (same as PostgreSQL example)
    # ... rest of the code is similar


def example_informix():
    """Example: Generate documentation for Informix database"""
    print("Informix Example")
    print("-" * 50)
    
    parser = DatabaseParser(
        db_type="informix",
        host="localhost",
        port=9088,
        database="stores_demo",
        username="informix",
        password="informix"
    )
    
    # Test and generate (same as PostgreSQL example)
    # ... rest of the code is similar


if __name__ == "__main__":
    print("Database Documentation Generator - Examples")
    print("=" * 50)
    print()
    print("This script contains examples for:")
    print("1. PostgreSQL")
    print("2. SQL Server")
    print("3. Oracle")
    print("4. Informix")
    print()
    print("Edit the connection details in each example function")
    print("and uncomment the example you want to run.")
    print()
    
    # Uncomment the example you want to run:
    # example_postgresql()
    # example_sqlserver()
    # example_oracle()
    # example_informix()
    
    print("Please edit this file and uncomment an example to run.")
