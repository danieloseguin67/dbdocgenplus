"""
ERD Generator - Diagram Generator
Generates ERD diagrams in multiple formats using Graphviz
"""

import os
from pathlib import Path


class ERDGenerator:
    """Generator for ERD diagrams in multiple formats"""
    
    def __init__(self, schema_data):
        """
        Initialize ERD generator
        
        Args:
            schema_data: Dictionary containing tables and relationships
        """
        self.schema_data = schema_data
    
    def generate(self, output_file, format='png', color_scheme='Blue'):
        """
        Generate ERD diagram in specified format
        
        Args:
            output_file: Output file path
            format: Output format (png, svg, pdf, dot)
            color_scheme: Color scheme for Draw.io format (default: Blue)
            
        Returns:
            Path to generated file
        """
        # For DRAWIO, generate native XML format without Graphviz
        if format.lower() == 'drawio':
            output_path = Path(output_file)
            drawio_file = output_path.with_suffix('.drawio')
            self._create_drawio_xml(drawio_file, color_scheme)
            return str(drawio_file)
        
        # Generate Graphviz DOT content for other formats
        dot_content = self._generate_dot()
        
        # For Lucidchart and Visio, we'll export as SVG with metadata
        if format.lower() in ['lucidchart', 'visio']:
            return self._generate_vector_for_import(dot_content, output_file, format.lower())
        
        # For standard formats, use Graphviz
        try:
            import graphviz
        except ImportError:
            raise ImportError(
                "Graphviz Python package is not installed. Please install it:\n"
                "pip install graphviz\n"
                "Also download and install Graphviz system binary from: https://graphviz.org/download/"
            )
        
        # Create temporary DOT file
        dot_file = Path(output_file).with_suffix('.dot')
        with open(dot_file, 'w', encoding='utf-8') as f:
            f.write(dot_content)
        
        # Generate diagram using Graphviz
        try:
            source = graphviz.Source(dot_content)
            
            # Determine output format
            if format.lower() == 'pdf':
                render_format = 'pdf'
            elif format.lower() == 'svg':
                render_format = 'svg'
            else:  # png or default
                render_format = 'png'
            
            # Render to file
            output_path = Path(output_file)
            source.render(
                filename=output_path.stem,
                directory=output_path.parent,
                format=render_format,
                cleanup=True
            )
            
            # Graphviz adds the extension, so update output_file
            final_file = output_path.parent / f"{output_path.stem}.{render_format}"
            
            # Clean up the DOT file
            if dot_file.exists():
                dot_file.unlink()
            
            return str(final_file)
            
        except graphviz.ExecutableNotFound as e:
            # Clean up DOT file on error
            if dot_file.exists():
                dot_file.unlink()
            raise Exception(
                "Graphviz system binary not found!\n\n"
                "Please install Graphviz:\n"
                "1. Download from: https://graphviz.org/download/\n"
                "2. For Windows: Use the installer and add to PATH\n"
                "3. Restart your terminal/IDE after installation\n\n"
                f"Technical error: {str(e)}"
            )
        except Exception as e:
            # Clean up DOT file on error
            if dot_file.exists():
                dot_file.unlink()
            raise Exception(f"Error generating diagram: {str(e)}")
    
    def _generate_dot(self):
        """Generate Graphviz DOT format content"""
        dot = []
        dot.append('digraph ERD {')
        dot.append('    rankdir=TB;')  # Top to Bottom for better horizontal layout
        dot.append('    ranksep=1.5;')  # Increase vertical spacing between ranks
        dot.append('    nodesep=1.0;')  # Increase horizontal spacing between nodes
        dot.append('    node [shape=plaintext];')
        dot.append('    edge [arrowhead=crow];')
        dot.append('    size="16,12!";')  # Set larger page size
        dot.append('    ratio=fill;')  # Fill the page
        dot.append('')
        
        # Add tables as HTML-like nodes
        for table in self.schema_data.get('tables', []):
            dot.append(self._generate_table_node(table))
            dot.append('')
        
        # Add relationships
        for rel in self.schema_data.get('relationships', []):
            from_table = self._clean_name(rel['from_table'])
            to_table = self._clean_name(rel['to_table'])
            
            # Create label from columns
            from_cols = ', '.join(rel['from_columns'])
            to_cols = ', '.join(rel['to_columns'])
            label = f"{from_cols} → {to_cols}"
            
            dot.append(f'    {from_table} -> {to_table} [label="{label}"];')
        
        dot.append('}')
        return '\n'.join(dot)
    
    def _generate_table_node(self, table):
        """Generate a table node in DOT format with HTML-like label"""
        table_name = self._clean_name(table['name'])
        
        # Start HTML table
        lines = [
            f'    {table_name} [label=<',
            '        <TABLE BORDER="1" CELLBORDER="1" CELLSPACING="0" CELLPADDING="4">',
            f'            <TR><TD BGCOLOR="lightblue" COLSPAN="3"><B>{table["name"]}</B></TD></TR>',
            '            <TR><TD><B>Column</B></TD><TD><B>Type</B></TD><TD><B>Key</B></TD></TR>'
        ]
        
        # Add all columns (no limit for PDF/PNG output)
        for col in table.get('columns', []):
            col_name = self._escape_html(col['name'])
            col_type = self._escape_html(col['type'])
            
            # Determine key indicator
            key_indicator = ''
            if col['name'] in table.get('primary_keys', []):
                key_indicator = 'PK'
            elif any(col['name'] in fk['columns'] for fk in table.get('foreign_keys', [])):
                key_indicator = 'FK'
            
            # Make PK columns bold
            if key_indicator == 'PK':
                lines.append(f'            <TR><TD ALIGN="LEFT"><B>{col_name}</B></TD><TD ALIGN="LEFT">{col_type}</TD><TD>{key_indicator}</TD></TR>')
            else:
                lines.append(f'            <TR><TD ALIGN="LEFT">{col_name}</TD><TD ALIGN="LEFT">{col_type}</TD><TD>{key_indicator}</TD></TR>')
        
        lines.append('        </TABLE>')
        lines.append('    >];')
        
        return '\n'.join(lines)
    
    def _generate_vector_for_import(self, dot_content, output_file, format_type):
        """
        Generate diagram optimized for import into other tools
        
        Args:
            dot_content: DOT format content
            output_file: Output file path
            format_type: 'lucidchart' or 'visio'
        """
        try:
            import graphviz
        except ImportError:
            raise ImportError(
                "Graphviz Python package is not installed. Please install it:\n"
                "pip install graphviz\n"
                "Also download and install Graphviz system binary from: https://graphviz.org/download/"
            )
        
        # Generate as SVG for best compatibility
        source = graphviz.Source(dot_content)
        output_path = Path(output_file)
        
        # Render to SVG
        source.render(
            filename=output_path.stem,
            directory=output_path.parent,
            format='svg',
            cleanup=True
        )
        
        svg_file = output_path.parent / f"{output_path.stem}.svg"
        
        # Return SVG file
        return str(svg_file)
    
    def _create_drawio_xml(self, output_file, color_scheme='Blue'):
        """Create a basic Draw.io XML file with tables"""
        # Define color schemes
        color_schemes = {
            'Blue': {'header': '#4472C4', 'text': 'white'},
            'Green': {'header': '#70AD47', 'text': 'white'},
            'Orange': {'header': '#ED7D31', 'text': 'white'},
            'Purple': {'header': '#7030A0', 'text': 'white'},
            'Red': {'header': '#C00000', 'text': 'white'},
            'Teal': {'header': '#0097A7', 'text': 'white'},
            'Gray': {'header': '#5A5A5A', 'text': 'white'},
            'Pastel Blue': {'header': '#B4C7E7', 'text': 'black'},
            'Pastel Green': {'header': '#C5E0B4', 'text': 'black'},
            'Dark': {'header': '#1F1F1F', 'text': 'white'}
        }
        
        # Get selected color scheme or default to Blue
        colors = color_schemes.get(color_scheme, color_schemes['Blue'])
        header_color = colors['header']
        text_color = colors['text']
        
        xml_lines = [
            '<?xml version="1.0" encoding="UTF-8"?>',
            '<mxfile host="app.diagrams.net" modified="2024-01-01T00:00:00.000Z" agent="ERDGenerator" version="21.0.0">',
            '  <diagram name="ERD" id="erd-diagram">',
            '    <mxGraphModel dx="1422" dy="794" grid="1" gridSize="10" guides="1" tooltips="1" connect="1" arrows="1" fold="1" page="1" pageScale="1" pageWidth="827" pageHeight="1169">',
            '      <root>',
            '        <mxCell id="0"/>',
            '        <mxCell id="1" parent="0"/>',
        ]
        
        # Add tables
        x_pos = 50
        y_pos = 50
        cell_id = 2
        table_cell_ids = {}  # Map table names to their cell IDs
        
        for i, table in enumerate(self.schema_data.get('tables', [])):
            # Create table entity
            table_name = self._escape_xml(table['name'])
            table_cell_ids[table['name']] = cell_id  # Store for relationships
            
            columns_to_show = table.get('columns', [])[:15]  # Show up to 15 columns
            num_cols = len(columns_to_show)
            height = 30 + (num_cols * 26)  # Header + columns with more space
            
            # Table container with color scheme and border
            style = f"swimlane;fontStyle=1;align=center;verticalAlign=top;childLayout=stackLayout;horizontal=1;startSize=30;horizontalStack=0;resizeParent=1;resizeParentMax=0;resizeLast=0;collapsible=1;marginBottom=0;fillColor={header_color};strokeColor={header_color};strokeWidth=2;fontColor={text_color};"
            xml_lines.append(f'        <mxCell id="{cell_id}" value="{table_name}" style="{style}" vertex="1" parent="1">')
            xml_lines.append(f'          <mxGeometry x="{x_pos}" y="{y_pos}" width="250" height="{height}" as="geometry"/>')
            xml_lines.append('        </mxCell>')
            
            table_parent_id = cell_id
            cell_id += 1
            
            # Add columns
            col_y = 30
            for col in columns_to_show:
                col_name = self._escape_xml(col['name'])
                col_type = self._escape_xml(col['type'])
                is_pk = col['name'] in table.get('primary_keys', [])
                
                # Check if it's a foreign key
                is_fk = any(col['name'] in fk.get('columns', []) for fk in table.get('foreign_keys', []))
                
                # Build the label
                if is_pk and is_fk:
                    prefix = 'PK,FK '
                elif is_pk:
                    prefix = 'PK '
                elif is_fk:
                    prefix = 'FK '
                else:
                    prefix = ''
                
                label = f"{prefix}{col_name}: {col_type}"
                
                xml_lines.append(f'        <mxCell id="{cell_id}" value="{label}" style="text;strokeColor={header_color};fillColor=none;align=left;verticalAlign=top;spacingLeft=4;spacingRight=4;overflow=hidden;rotatable=0;points=[[0,0.5],[1,0.5]];portConstraint=eastwest;strokeWidth=1;" vertex="1" parent="{table_parent_id}">')
                xml_lines.append(f'          <mxGeometry y="{col_y}" width="250" height="26" as="geometry"/>')
                xml_lines.append('        </mxCell>')
                cell_id += 1
                col_y += 26
            
            # Update position for next table
            x_pos += 300
            if (i + 1) % 3 == 0:  # 3 tables per row
                x_pos = 50
                y_pos += height + 80
        
        # Add relationships as edges
        for rel in self.schema_data.get('relationships', []):
            from_table = rel.get('from_table')
            to_table = rel.get('to_table')
            
            if from_table in table_cell_ids and to_table in table_cell_ids:
                from_id = table_cell_ids[from_table]
                to_id = table_cell_ids[to_table]
                
                # Create relationship edge
                xml_lines.append(f'        <mxCell id="{cell_id}" value="" style="edgeStyle=entityRelationEdgeStyle;fontSize=12;html=1;endArrow=ERoneToMany;startArrow=ERmandOne;rounded=0;" edge="1" parent="1" source="{to_id}" target="{from_id}">')
                xml_lines.append('          <mxGeometry width="100" height="100" relative="1" as="geometry">')
                xml_lines.append('            <mxPoint x="0" y="0" as="sourcePoint"/>')
                xml_lines.append('            <mxPoint x="100" y="100" as="targetPoint"/>')
                xml_lines.append('          </mxGeometry>')
                xml_lines.append('        </mxCell>')
                cell_id += 1
        
        xml_lines.extend([
            '      </root>',
            '    </mxGraphModel>',
            '  </diagram>',
            '</mxfile>'
        ])
        
        with open(output_file, 'w', encoding='utf-8') as f:
            f.write('\n'.join(xml_lines))
    
    def _escape_xml(self, text):
        """Escape XML special characters"""
        text = str(text)
        text = text.replace('&', '&amp;')
        text = text.replace('<', '&lt;')
        text = text.replace('>', '&gt;')
        text = text.replace('"', '&quot;')
        text = text.replace("'", '&apos;')
        return text
    
    def _clean_name(self, name):
        """Clean name for use as DOT identifier"""
        import re
        # Replace special characters with underscore
        cleaned = re.sub(r'[^a-zA-Z0-9_]', '_', name)
        # Remove consecutive underscores
        cleaned = re.sub(r'_+', '_', cleaned)
        # Remove leading/trailing underscores
        cleaned = cleaned.strip('_')
        return cleaned if cleaned else 'table'
    
    def _escape_html(self, text):
        """Escape HTML special characters for Graphviz HTML-like labels"""
        text = str(text)
        text = text.replace('&', '&amp;')
        text = text.replace('<', '&lt;')
        text = text.replace('>', '&gt;')
        text = text.replace('"', '&quot;')
        return text
