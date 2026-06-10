"""
Database Documentation Generator
Generates markdown documentation from database schema information
"""

from datetime import datetime


class DatabaseDocGenerator:
    """Generator for database documentation in markdown format"""
    
    def __init__(self, schema_data):
        """
        Initialize documentation generator
        
        Args:
            schema_data: Dictionary containing parsed schema information
        """
        self.schema_data = schema_data
    
    @staticmethod
    def _slugify(text):
        """Create URL-safe slug from text, matching markdown TOC extension behavior"""
        import re
        # Remove parenthetical parts first
        text = re.sub(r'\s*\([^)]*\)', '', text).strip()
        # Convert to lowercase and replace spaces with hyphens
        return text.lower().replace(' ', '-')
    
    def generate_documentation(self, include_er_diagram=True, output_dir=None):
        """
        Generate complete markdown documentation
        
        Args:
            include_er_diagram: Whether to include Mermaid ER diagram
            output_dir: Output directory for exporting .mmd files (optional)
            
        Returns:
            Complete markdown documentation as string
        """
        sections = []
        
        # Title and metadata
        sections.append(self._generate_header())
        
        # Table of contents
        sections.append(self._generate_toc())
        
        # Database overview
        sections.append(self._generate_overview())
        
        # ER Diagram
        if include_er_diagram and self.schema_data.get("relationships"):
            sections.append(self._generate_er_diagram())
            # Export ER diagram as separate .mmd file
            if output_dir:
                self.export_er_diagram_mmd(output_dir)
        
        # Tables documentation
        if self.schema_data.get("tables"):
            sections.append(self._generate_tables_documentation())
        
        # Views documentation
        if self.schema_data.get("views"):
            sections.append(self._generate_views_documentation())
        
        # Relationships documentation
        if self.schema_data.get("relationships"):
            sections.append(self._generate_relationships_documentation())
        
        return "\n\n".join(sections)
    
    def _generate_header(self):
        """Generate document header"""
        db_name = self.schema_data.get("database_name", "Unknown")
        db_type = self.schema_data.get("database_type", "Unknown")
        schema_name = self.schema_data.get("schema_name", "")
        
        header = f"# Database Documentation: {db_name}\n\n"
        header += f"**Database Type:** {db_type.upper()}\n\n"
        
        if schema_name:
            header += f"**Schema:** {schema_name}\n\n"
        
        header += f"**Generated:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n\n"
        header += "---"
        
        return header
    
    def _generate_toc(self):
        """Generate table of contents"""
        toc = "## Table of Contents\n\n"
        
        toc += "1. [Database Overview](#database-overview)\n"
        
        if self.schema_data.get("relationships"):
            toc += "2. [Entity Relationship Diagram](#entity-relationship-diagram)\n"
        
        if self.schema_data.get("tables"):
            toc += "3. [Tables](#tables)\n"
            for i, table in enumerate(self.schema_data["tables"], 1):
                # Use slugify to create consistent anchor link
                anchor = self._slugify(table['name'])
                toc += f"   {i}. [{table['name']}](#{anchor})\n"
        
        if self.schema_data.get("views"):
            toc += "4. [Views](#views)\n"
            for i, view in enumerate(self.schema_data["views"], 1):
                # Use slugify to create consistent anchor link
                anchor = self._slugify(view['name'])
                toc += f"   {i}. [{view['name']}](#{anchor})\n"
        
        if self.schema_data.get("relationships"):
            toc += "5. [Relationships](#relationships)\n"
        
        return toc
    
    def _generate_overview(self):
        """Generate database overview section"""
        overview = "## Database Overview\n\n"
        
        overview += "### Statistics\n\n"
        
        num_tables = len(self.schema_data.get("tables", []))
        num_views = len(self.schema_data.get("views", []))
        num_relationships = len(self.schema_data.get("relationships", []))
        
        overview += f"- **Total Tables:** {num_tables}\n"
        overview += f"- **Total Views:** {num_views}\n"
        overview += f"- **Total Relationships:** {num_relationships}\n\n"
        
        # List all tables with links
        if self.schema_data.get("tables"):
            overview += "### Tables List\n\n"
            for table in self.schema_data["tables"]:
                num_cols = len(table.get("columns", []))
                # Don't create anchor links - they're not working due to markdown ID generation
                # Just list the tables as plain text for now
                overview += f"- **{table['name']}** ({num_cols} columns)\n"
        
        return overview
    
    def _generate_er_diagram(self):
        """Generate Mermaid ER diagram"""
        diagram = "## Entity Relationship Diagram\n\n"
        diagram += "```mermaid\nerDiagram\n"
        
        # Add tables with their columns
        tables = self.schema_data.get("tables", [])
        for table in tables:
            # Clean table name for Mermaid
            table_name = self._clean_name_for_mermaid(table["name"])
            
            # Start table definition
            diagram += f"    {table_name} {{\n"
            
            # Add columns (limit to show key columns only for readability)
            for col in table.get("columns", [])[:20]:  # Limit to first 20 columns
                col_name_original = col["name"]
                col_name = self._clean_name_for_mermaid(col_name_original)
                col_type = self._clean_type_for_mermaid(col["type"])
                
                # Check if primary key (use original name for comparison)
                if col_name_original in table.get("primary_key", []):
                    diagram += f"        {col_type} {col_name} PK\n"
                # Check if foreign key (use original name for comparison)
                elif any(col_name_original in fk.get("columns", []) for fk in table.get("foreign_keys", [])):
                    diagram += f"        {col_type} {col_name} FK\n"
                else:
                    diagram += f"        {col_type} {col_name}\n"
            
            # End table definition
            diagram += f"    }}\n"
        
        # Add relationships
        relationships = self.schema_data.get("relationships", [])
        for rel in relationships:
            from_table = self._clean_name_for_mermaid(rel["from_table"])
            to_table = self._clean_name_for_mermaid(rel["to_table"])
            
            # Determine relationship type (assuming many-to-one for FK relationships)
            diagram += f"    {from_table} }}o--|| {to_table} : has\n"
        
        diagram += "```"
        return diagram
    
    def _clean_name_for_mermaid(self, name):
        """Clean name for Mermaid syntax - remove special characters"""
        import re
        # Replace spaces and special chars with underscore
        cleaned = re.sub(r'[^a-zA-Z0-9_]', '_', name)
        # Remove consecutive underscores
        cleaned = re.sub(r'_+', '_', cleaned)
        # Remove leading/trailing underscores
        cleaned = cleaned.strip('_')
        return cleaned if cleaned else "col"
    
    def _clean_type_for_mermaid(self, col_type):
        """Clean data type for Mermaid - simplify complex types"""
        import re
        # Extract base type (before parentheses)
        base_type = re.sub(r'\([^)]*\)', '', col_type)
        # Clean up
        base_type = re.sub(r'[^a-zA-Z0-9]', '', base_type)
        return base_type[:20] if base_type else "type"
    
    def _generate_tables_documentation(self):
        """Generate tables documentation section"""
        doc = "## Tables\n\n"
        doc += "Detailed information about each table in the database.\n\n"
        doc += "---"
        
        for table in self.schema_data.get("tables", []):
            doc += "\n\n" + self._generate_table_detail(table)
        
        return doc
    
    def _generate_table_detail(self, table):
        """Generate detailed documentation for a single table"""
        import re
        # Remove parenthetical display names from table heading for proper ID generation
        table_name_for_heading = re.sub(r'\s*\([^)]*\)', '', table['name']).strip()
        expected_anchor = self._slugify(table['name'])
        print(f"DEBUG: Table '{table['name']}' -> heading: '{table_name_for_heading}' -> anchor: '#{expected_anchor}'")
        detail = f"### {table_name_for_heading}\n\n"
        detail += f"**Full Name:** {table['name']}\n\n"
        
        # Columns section
        detail += "#### Columns\n\n"
        detail += "| Column Name | Data Type | Nullable | Default | Description |\n"
        detail += "|-------------|-----------|----------|---------|-------------|\n"
        
        for col in table.get("columns", []):
            try:
                col_name = str(col["name"])
                col_type = str(col["type"])
                nullable = "Yes" if col.get("nullable", True) else "No"
                default = col.get("default", "")
                
                # Add PK/FK indicators
                indicators = []
                
                # Check if column is in primary key - handle both list and dict formats
                pk_list = table.get("primary_key", [])
                if isinstance(pk_list, list):
                    for pk_item in pk_list:
                        if isinstance(pk_item, dict):
                            pk_col = str(pk_item.get("column", ""))
                        else:
                            pk_col = str(pk_item)
                        if col_name == pk_col:
                            indicators.append("🔑 PK")
                            break
                
                # Check if column is a foreign key
                for fk in table.get("foreign_keys", []):
                    fk_cols = fk.get("columns", [])
                    if not isinstance(fk_cols, list):
                        fk_cols = [fk_cols]
                    fk_cols_str = [str(c) for c in fk_cols]
                    if col_name in fk_cols_str:
                        indicators.append(f"🔗 FK → {str(fk['referenced_table'])}")
                
                description = " ".join(indicators) if indicators else ""
                
                detail += f"| {col_name} | {col_type} | {nullable} | {default} | {description} |\n"
            except Exception as e:
                print(f"Error processing column in table {table.get('name', 'unknown')}: {str(e)}")
                print(f"  Column data: {col}")
                import traceback
                traceback.print_exc()
                continue
        
        # Primary Key
        if table.get("primary_key"):
            try:
                pk_list = table.get("primary_key", [])
                pk_cols = []
                for pk_item in pk_list:
                    if isinstance(pk_item, dict):
                        pk_cols.append(str(pk_item.get("column", "")))
                    else:
                        pk_cols.append(str(pk_item))
                if pk_cols:
                    detail += f"\n**Primary Key:** {', '.join(pk_cols)}\n"
            except Exception as e:
                print(f"Error processing primary key in table {table.get('name', 'unknown')}: {str(e)}")
                print(f"  Primary key data: {table.get('primary_key')}")
        
        # Foreign Keys
        if table["foreign_keys"]:
            detail += "\n#### Foreign Keys\n\n"
            detail += "| Constraint Name | Column(s) | Referenced Table | Referenced Column(s) |\n"
            detail += "|----------------|-----------|------------------|---------------------|\n"
            
            for fk in table["foreign_keys"]:
                try:
                    # Ensure columns and referenced_columns are lists of strings
                    fk_columns = fk['columns']
                    if not isinstance(fk_columns, list):
                        fk_columns = [str(fk_columns)]
                    fk_columns = [str(col) for col in fk_columns]
                    
                    fk_ref_columns = fk['referenced_columns']
                    if not isinstance(fk_ref_columns, list):
                        fk_ref_columns = [str(fk_ref_columns)]
                    fk_ref_columns = [str(col) for col in fk_ref_columns]
                    
                    detail += f"| {fk['name']} | {', '.join(fk_columns)} | {fk['referenced_table']} | {', '.join(fk_ref_columns)} |\n"
                except Exception as e:
                    print(f"Error processing foreign key in table {table.get('name', 'unknown')}: {str(e)}")
                    print(f"  Foreign key data: {fk}")
                    continue
        
        # Indexes
        if table.get("indexes"):
            detail += "\n#### Indexes\n\n"
            detail += "| Index Name | Columns | Unique |\n"
            detail += "|------------|---------|--------|\n"
            
            for idx in table["indexes"]:
                unique = "Yes" if idx.get("unique", False) else "No"
                detail += f"| {idx['name']} | {', '.join(idx['columns'])} | {unique} |\n"
        
        # Constraints
        if table.get("constraints"):
            detail += "\n#### Constraints\n\n"
            detail += "| Constraint Name | Type | Definition |\n"
            detail += "|----------------|------|------------|\n"
            
            for constraint in table["constraints"]:
                definition = constraint.get("definition", "")
                if len(definition) > 50:
                    definition = definition[:47] + "..."
                detail += f"| {constraint['name']} | {constraint['type']} | {definition} |\n"
        
        # Sample Queries
        detail += "\n" + self._generate_sample_queries(table)
        
        detail += "\n---"
        
        return detail
    
    def _generate_views_documentation(self):
        """Generate views documentation section"""
        doc = "## Views\n\n"
        doc += "Detailed information about each view in the database.\n\n"
        doc += "---"
        
        for view in self.schema_data.get("views", []):
            doc += "\n\n" + self._generate_view_detail(view)
        
        return doc
    
    def _generate_view_detail(self, view):
        """Generate detailed documentation for a single view"""
        import re
        # Remove parenthetical display names from view heading for proper ID generation
        view_name_for_heading = re.sub(r'\s*\([^)]*\)', '', view['name']).strip()
        detail = f"### {view_name_for_heading}\n\n"
        detail += f"**Full Name:** {view['name']}\n\n"
        
        # Columns section (if available)
        if view.get("columns"):
            detail += "#### Columns\n\n"
            detail += "| Column Name | Data Type | Nullable |\n"
            detail += "|-------------|-----------|----------|\n"
            
            for col in view["columns"]:
                col_name = col["name"]
                col_type = col["type"]
                nullable = "Yes" if col.get("nullable", True) else "No"
                detail += f"| {col_name} | {col_type} | {nullable} |\n"
            
            detail += "\n"
        
        # View definition
        if view.get("definition"):
            detail += "#### Definition\n\n"
            detail += "```sql\n"
            detail += view["definition"]
            detail += "\n```\n"
        
        detail += "\n---"
        
        return detail
    
    def _generate_relationships_documentation(self):
        """Generate relationships documentation section"""
        doc = "## Relationships\n\n"
        doc += "Foreign key relationships between tables.\n\n"
        
        doc += "| From Table | From Columns | To Table | To Columns | Constraint Name |\n"
        doc += "|------------|--------------|----------|------------|----------------|\n"
        
        for rel in self.schema_data.get("relationships", []):
            from_table = rel["from_table"]
            to_table = rel["to_table"]
            from_cols = ", ".join(rel["from_columns"])
            to_cols = ", ".join(rel["to_columns"])
            constraint = rel["constraint_name"]
            
            doc += f"| {from_table} | {from_cols} | {to_table} | {to_cols} | {constraint} |\n"
        
        return doc
    
    def export_er_diagram_mmd(self, output_dir):
        """
        Export ER diagram as separate .mmd file for editing
        
        Args:
            output_dir: Directory to save the .mmd file
        """
        from pathlib import Path
        
        output_path = Path(output_dir)
        output_path.mkdir(parents=True, exist_ok=True)
        
        db_name = self.schema_data.get("database_name", "database")
        db_name_safe = db_name.replace(" ", "_")
        mmd_file = output_path / f"{db_name_safe}_er_diagram.mmd"
        
        # Generate Mermaid diagram content
        diagram_content = "erDiagram\n"
        
        # Add tables with their columns
        tables = self.schema_data.get("tables", [])
        for table in tables:
            # Clean table name for Mermaid
            table_name = self._clean_name_for_mermaid(table["name"])
            
            # Start table definition
            diagram_content += f"    {table_name} {{\n"
            
            # Add columns
            for col in table.get("columns", [])[:20]:  # Limit to first 20 columns
                col_name_original = col["name"]
                col_name = self._clean_name_for_mermaid(col_name_original)
                col_type = self._clean_type_for_mermaid(col["type"])
                
                # Check if primary key
                if col_name_original in table.get("primary_key", []):
                    diagram_content += f"        {col_type} {col_name} PK\n"
                # Check if foreign key
                elif any(col_name_original in fk.get("columns", []) for fk in table.get("foreign_keys", [])):
                    diagram_content += f"        {col_type} {col_name} FK\n"
                else:
                    diagram_content += f"        {col_type} {col_name}\n"
            
            # End table definition
            diagram_content += f"    }}\n"
        
        # Add relationships
        relationships = self.schema_data.get("relationships", [])
        for rel in relationships:
            from_table = self._clean_name_for_mermaid(rel["from_table"])
            to_table = self._clean_name_for_mermaid(rel["to_table"])
            
            # Determine relationship type (assuming many-to-one for FK relationships)
            diagram_content += f"    {from_table} }}o--|| {to_table} : has\n"
        
        # Write to file
        with open(mmd_file, 'w', encoding='utf-8') as f:
            f.write(diagram_content)
        
        return str(mmd_file)
    
    def _generate_sample_queries(self, table):
        """
        Generate sample SQL queries for a table
        
        Args:
            table: Table dictionary containing columns and metadata
            
        Returns:
            Markdown formatted sample queries section
        """
        table_name = table["name"]
        columns = table.get("columns", [])
        primary_key = table.get("primary_key", [])
        
        if not columns:
            return ""
        
        queries = "#### Sample Queries\n\n"
        
        # SELECT query
        col_list = ", ".join([col["name"] for col in columns[:10]])  # First 10 columns
        if len(columns) > 10:
            col_list += ", ..."
        
        queries += "**SELECT - Retrieve all records:**\n\n"
        queries += "```sql\n"
        queries += f"SELECT {col_list}\n"
        queries += f"FROM {table_name};\n"
        queries += "```\n\n"
        
        # SELECT with WHERE clause
        if primary_key and len(primary_key) > 0:
            pk_col = primary_key[0]
            queries += "**SELECT - Retrieve specific record:**\n\n"
            queries += "```sql\n"
            queries += f"SELECT {col_list}\n"
            queries += f"FROM {table_name}\n"
            queries += f"WHERE {pk_col} = <value>;\n"
            queries += "```\n\n"
        
        # INSERT query
        insert_cols = ", ".join([col["name"] for col in columns[:10]])
        insert_vals = ", ".join(["<value>" for _ in columns[:10]])
        if len(columns) > 10:
            insert_cols += ", ..."
            insert_vals += ", ..."
        
        queries += "**INSERT - Add new record:**\n\n"
        queries += "```sql\n"
        queries += f"INSERT INTO {table_name} ({insert_cols})\n"
        queries += f"VALUES ({insert_vals});\n"
        queries += "```\n\n"
        
        # UPDATE query
        if len(columns) >= 2:
            update_col = columns[1]["name"] if len(columns) > 1 else columns[0]["name"]
            queries += "**UPDATE - Modify existing record:**\n\n"
            queries += "```sql\n"
            queries += f"UPDATE {table_name}\n"
            queries += f"SET {update_col} = <new_value>\n"
            if primary_key and len(primary_key) > 0:
                queries += f"WHERE {primary_key[0]} = <value>;\n"
            else:
                queries += "WHERE <condition>;\n"
            queries += "```\n\n"
        
        # DELETE query
        queries += "**DELETE - Remove record:**\n\n"
        queries += "```sql\n"
        queries += f"DELETE FROM {table_name}\n"
        if primary_key and len(primary_key) > 0:
            queries += f"WHERE {primary_key[0]} = <value>;\n"
        else:
            queries += "WHERE <condition>;\n"
        queries += "```\n"
        
        return queries
