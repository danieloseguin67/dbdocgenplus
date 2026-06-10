# ERD Generator - Usage Examples

This document provides practical examples of using the ERD Generator.

## Example 1: Basic Usage - Generate PNG Diagram

### Step-by-step

1. **Generate Database Documentation**
   ```bash
   cd DbDocGen
   python dbdocgen.py
   ```
   - Connect to your database
   - Generate HTML documentation
   - Output: `MyDatabase.html`

2. **Launch ERD Generator**
   ```bash
   cd ../ERDGenerator
   python erdgen.py
   ```

3. **Generate ERD**
   - Click "Browse..." for Input File
   - Select `MyDatabase.html`
   - Select format: **PNG**
   - Click "Browse..." for Output Location
   - Save as: `MyDatabase_ERD.png`
   - Click "Generate ERD"

### Result
- Professional ERD diagram in PNG format
- Shows all tables with columns
- Displays primary and foreign keys
- Visualizes relationships between tables

## Example 2: Generate Editable Draw.io Diagram

### Use Case
You need to customize the ERD diagram in Draw.io.

### Steps

1. **Select Input File**
   - Input: `CustomerDB.html`

2. **Choose Format**
   - Format: **DRAWIO**

3. **Generate**
   - Output: `CustomerDB_ERD.drawio`

4. **Open in Draw.io**
   - Go to https://app.diagrams.net/
   - File → Open → Select `CustomerDB_ERD.drawio`
   - Customize colors, layout, add notes
   - Export as PNG, SVG, or PDF

### Advantages
- Fully editable diagram
- Add custom annotations
- Adjust layout manually
- Professional customization

## Example 3: High-Quality PDF for Documentation

### Use Case
Include ERD in technical documentation or presentation.

### Steps

1. **Select Input File**
   - Input: `InventoryDB.html`

2. **Choose Format**
   - Format: **PDF**

3. **Generate**
   - Output: `InventoryDB_ERD.pdf`

### Benefits
- High print quality
- Vector-based (scales perfectly)
- Easy to embed in documents
- Professional appearance

## Example 4: Scalable SVG for Web

### Use Case
Embed ERD diagram in web documentation or wiki.

### Steps

1. **Select Input File**
   - Input: `WebAppDB.html`

2. **Choose Format**
   - Format: **SVG**

3. **Generate**
   - Output: `WebAppDB_ERD.svg`

### Usage in HTML
```html
<img src="WebAppDB_ERD.svg" alt="Database ERD" style="max-width: 100%;">
```

### Benefits
- Scalable to any size
- Small file size
- Crisp at any zoom level
- Works in all modern browsers

## Example 5: Import to Lucidchart

### Use Case
Need to collaborate on diagram design with team using Lucidchart.

### Steps

1. **Generate SVG**
   - Input: `ProjectDB.html`
   - Format: **Lucidchart**
   - Output: `ProjectDB_ERD.svg`

2. **Import to Lucidchart**
   - Open Lucidchart
   - File → Import → Choose file
   - Select `ProjectDB_ERD.svg`
   - Edit and collaborate

### Team Benefits
- Cloud-based collaboration
- Real-time editing
- Comments and feedback
- Version history

## Example 6: Microsoft Visio Integration

### Use Case
Corporate standard is Microsoft Visio for diagrams.

### Steps

1. **Generate SVG**
   - Input: `EnterpriseDB.html`
   - Format: **Microsoft Visio**
   - Output: `EnterpriseDB_ERD.svg`

2. **Import to Visio**
   - Open Microsoft Visio
   - Insert → Pictures
   - Select `EnterpriseDB_ERD.svg`
   - Convert to Visio shapes (optional)

### Benefits
- Compatible with corporate tools
- Professional formatting
- Advanced layout options
- Integration with Office suite

## Example 7: Automated Workflow

### Use Case
Automate ERD generation as part of CI/CD pipeline.

### Python Script

```python
#!/usr/bin/env python
"""
Automated ERD generation script
"""

from erd_html_parser import HTMLSchemaParser
from erd_diagram_generator import ERDGenerator
import sys
import os

def generate_erd(html_file, output_dir):
    """Generate ERD from HTML file"""
    try:
        print(f"Processing: {html_file}")
        
        # Parse HTML
        parser = HTMLSchemaParser(html_file)
        schema_data = parser.parse()
        
        # Get base filename
        base_name = os.path.splitext(os.path.basename(html_file))[0]
        
        # Generate multiple formats
        formats = ['png', 'svg', 'pdf']
        generator = ERDGenerator(schema_data)
        
        for fmt in formats:
            output_file = os.path.join(output_dir, f"{base_name}_ERD.{fmt}")
            print(f"  Generating {fmt.upper()}...")
            generator.generate(output_file, format=fmt)
            print(f"  ✓ {output_file}")
        
        print(f"✓ Complete: {html_file}")
        return True
        
    except Exception as e:
        print(f"✗ Error: {e}")
        return False

def main():
    """Main function"""
    if len(sys.argv) < 3:
        print("Usage: python auto_erd.py <html_file> <output_dir>")
        sys.exit(1)
    
    html_file = sys.argv[1]
    output_dir = sys.argv[2]
    
    if not os.path.exists(html_file):
        print(f"Error: File not found: {html_file}")
        sys.exit(1)
    
    os.makedirs(output_dir, exist_ok=True)
    
    success = generate_erd(html_file, output_dir)
    sys.exit(0 if success else 1)

if __name__ == "__main__":
    main()
```

### Usage
```bash
python auto_erd.py database_doc.html ./output
```

### CI/CD Integration

#### GitLab CI
```yaml
generate_erd:
  stage: docs
  script:
    - pip install beautifulsoup4 graphviz lxml
    - python auto_erd.py docs/database.html docs/diagrams
  artifacts:
    paths:
      - docs/diagrams/
```

#### GitHub Actions
```yaml
- name: Generate ERD
  run: |
    pip install beautifulsoup4 graphviz lxml
    python auto_erd.py docs/database.html docs/diagrams
    
- name: Upload ERDs
  uses: actions/upload-artifact@v2
  with:
    name: erd-diagrams
    path: docs/diagrams/
```

## Example 8: Batch Processing Multiple Databases

### Script

```python
#!/usr/bin/env python
"""
Batch process multiple database HTML files
"""

from erd_html_parser import HTMLSchemaParser
from erd_diagram_generator import ERDGenerator
import os
import glob

def batch_generate(input_dir, output_dir, format='png'):
    """Generate ERDs for all HTML files in directory"""
    
    # Find all HTML files
    html_files = glob.glob(os.path.join(input_dir, "*.html"))
    
    print(f"Found {len(html_files)} HTML files")
    
    successful = 0
    failed = 0
    
    for html_file in html_files:
        try:
            print(f"\nProcessing: {os.path.basename(html_file)}")
            
            # Parse
            parser = HTMLSchemaParser(html_file)
            schema_data = parser.parse()
            
            # Generate
            base_name = os.path.splitext(os.path.basename(html_file))[0]
            output_file = os.path.join(output_dir, f"{base_name}_ERD.{format}")
            
            generator = ERDGenerator(schema_data)
            generator.generate(output_file, format=format)
            
            print(f"  ✓ Generated: {output_file}")
            successful += 1
            
        except Exception as e:
            print(f"  ✗ Error: {e}")
            failed += 1
    
    print(f"\n{'='*60}")
    print(f"Summary: {successful} successful, {failed} failed")
    print(f"{'='*60}")

if __name__ == "__main__":
    batch_generate("./docs", "./diagrams", format='png')
```

### Usage
```bash
python batch_erd.py
```

## Tips and Best Practices

### 1. Large Databases
For databases with many tables (>30):
- Use **SVG** or **PDF** format for better scalability
- Consider generating separate ERDs for related table groups
- Use the Draw.io format for manual layout adjustment

### 2. Documentation Standards
- Use **PDF** for formal documentation
- Use **PNG** for wikis and quick reference
- Use **SVG** for web-based documentation

### 3. Collaboration
- Use **Draw.io** for team editing
- Use **Lucidchart** for cloud collaboration
- Use **Visio** for enterprise environments

### 4. Version Control
- Store generated ERDs in version control
- Regenerate after schema changes
- Include in documentation builds

### 5. File Organization
```
project/
├── docs/
│   ├── database/
│   │   ├── schema.html          # Database documentation
│   │   └── erd/
│   │       ├── schema_erd.png   # PNG for quick view
│   │       ├── schema_erd.svg   # SVG for web
│   │       ├── schema_erd.pdf   # PDF for printing
│   │       └── schema_erd.drawio # Source for editing
```

## Troubleshooting Common Issues

### Issue: Diagram too crowded
**Solution**: 
- Use Draw.io format and adjust layout manually
- Generate separate ERDs for table groups
- Increase diagram size in Graphviz settings

### Issue: Missing relationships
**Solution**:
- Verify foreign keys in database documentation
- Check that relationships table is present in HTML
- Ensure HTML was generated correctly by dbdocgen.py

### Issue: Text too small
**Solution**:
- Use SVG or PDF format for better scaling
- Open in image editor and export at higher DPI
- Use Draw.io to adjust text size

## Additional Resources

- **Graphviz Documentation**: https://graphviz.org/documentation/
- **Draw.io**: https://app.diagrams.net/
- **Lucidchart**: https://www.lucidchart.com/
- **Microsoft Visio**: https://www.microsoft.com/microsoft-365/visio

## Support

For questions or issues:
1. Check this examples document
2. Review README.md
3. Check QUICKSTART.md
4. Verify installation with `test_installation.py`

Happy diagramming! 📊
