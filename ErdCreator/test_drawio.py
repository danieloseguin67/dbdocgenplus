"""
Test Draw.io generation with color schemes
"""
from erd_html_parser import HTMLSchemaParser
from erd_diagram_generator import ERDGenerator

# Parse the HTML file
html_file = r'B:/developer/daniel/condoman/documentation/AdventureWorks2012_documentation.html'
print(f"Parsing: {html_file}")

parser = HTMLSchemaParser(html_file)
schema = parser.parse()

print(f"Found {len(schema.get('tables', []))} tables")
print(f"Found {len(schema.get('relationships', []))} relationships")

if schema.get('tables'):
    print("\nTables:")
    for table in schema['tables'][:5]:  # Show first 5
        print(f"  - {table['name']} ({len(table.get('columns', []))} columns)")

# Test different color schemes
color_schemes = ['Blue', 'Green', 'Purple', 'Orange']
print("\nGenerating Draw.io diagrams with different color schemes...")

gen = ERDGenerator(schema)
for color in color_schemes:
    output = gen.generate(f'AdventureWorks2012_ERD_{color}.drawio', 'drawio', color)
    print(f"  ✓ {color}: {output}")

print(f"\n✓ SUCCESS! Generated {len(color_schemes)} diagrams")
print("\nYou can open these files in Draw.io (https://app.diagrams.net/)")
