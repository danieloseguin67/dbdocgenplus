"""
Documentation Generator
Generates HTML documentation from parsed PowerBuilder objects
"""

import os
import re
from pathlib import Path
from datetime import datetime
from typing import Dict, List
from pb_parser import PowerBuilderObject, Window, Menu, UserObject, DataWindow


class DocumentationGenerator:
    """Generates HTML documentation"""
    
    def __init__(self, pb_objects: Dict[str, List[PowerBuilderObject]], 
                 output_path: str, doc_level: str = "high", 
                 doc_options: Dict[str, bool] = None):
        self.pb_objects = pb_objects
        self.output_path = Path(output_path)
        self.doc_level = doc_level
        self.generation_time = datetime.now()
        
        # Default options if none provided
        if doc_options is None:
            doc_options = {
                'include_windows': True,
                'include_menus': True,
                'include_user_objects': True,
                'include_datawindows': True,
                'show_hierarchy': True,
                'export_html': True,
                'export_pdf': False
            }
        self.options = doc_options
    
    def generate(self) -> Dict[str, str]:
        """Generate the documentation in requested formats"""
        output_files = {}
        
        # Generate HTML
        html_content = self._generate_html()
        
        # Write HTML if requested
        if self.options.get('export_html', True):
            output_file = self.output_path / "pb_documentation.html"
            with open(output_file, 'w', encoding='utf-8') as f:
                f.write(html_content)
            
            # Create CSS file
            self._create_css_file()
            
            output_files['html'] = str(output_file)
        
        # Generate PDF if requested
        if self.options.get('export_pdf', False):
            try:
                pdf_file = self._generate_pdf(html_content)
                output_files['pdf'] = pdf_file
            except ImportError:
                output_files['pdf_error'] = "WeasyPrint library not installed. Install with: pip install weasyprint"
            except Exception as e:
                output_files['pdf_error'] = f"Error generating PDF: {str(e)}"
        
        return output_files
    
    def _generate_pdf(self, html_content: str) -> str:
        """Generate PDF from HTML content"""
        try:
            from weasyprint import HTML, CSS
        except ImportError:
            raise ImportError("WeasyPrint library is required for PDF generation. Install with: pip install weasyprint")
        
        # Create CSS file first (needed for PDF)
        css_file = self.output_path / "documentation.css"
        if not css_file.exists():
            self._create_css_file()
        
        # Modify HTML for better PDF rendering
        pdf_html = html_content.replace('position: sticky;', 'position: relative;')
        pdf_html = pdf_html.replace('position: fixed;', 'position: absolute;')
        
        # Write temporary HTML file
        temp_html_file = self.output_path / "temp_pdf.html"
        with open(temp_html_file, 'w', encoding='utf-8') as f:
            f.write(pdf_html)
        
        # Generate PDF
        output_pdf = self.output_path / "pb_documentation.pdf"
        
        try:
            HTML(filename=str(temp_html_file)).write_pdf(
                str(output_pdf),
                stylesheets=[str(css_file)]
            )
        finally:
            # Clean up temporary file
            if temp_html_file.exists():
                temp_html_file.unlink()
        
        return str(output_pdf)
    
    def _generate_html(self) -> str:
        """Generate the complete HTML document"""
        html = f"""<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>PowerBuilder Application Documentation</title>
    <link rel="stylesheet" href="documentation.css">
</head>
<body>
    <header>
        <h1>PowerBuilder Application Documentation</h1>
        <p class="subtitle">Generated on {self.generation_time.strftime('%Y-%m-%d %H:%M:%S')}</p>
        <p class="doc-level">Documentation Level: <strong>{self.doc_level.upper()}</strong></p>
        <div class="search-container">
            <input type="text" id="searchInput" placeholder="🔍 Search objects, tables, or content..." autocomplete="off">
            <div id="searchResults" class="search-results"></div>
            <span class="search-info" id="searchInfo"></span>
        </div>
    </header>
    
    <div class="layout-container">
        <nav class="toc-sidebar">
            <h2>Table of Contents</h2>
            <div class="toc-content">
                {self._generate_toc()}
            </div>
        </nav>
        
        <main class="main-content">
            {self._generate_summary()}
            {self._generate_architecture_diagram() if self.options.get('show_architecture', True) else ''}
            {self._generate_hierarchy_section() if self.options.get('show_hierarchy', True) else ''}
            {self._generate_windows_section() if self.options.get('include_windows', True) else ''}
            {self._generate_menus_section() if self.options.get('include_menus', True) else ''}
            {self._generate_user_objects_section() if self.options.get('include_user_objects', True) else ''}
            {self._generate_datawindows_section() if self.options.get('include_datawindows', True) else ''}
            
            <footer>
                <p>Generated by PowerBuilder Documentation Generator</p>
                <p style="margin-top: 10px; font-size: 0.9em; opacity: 0.8;">
                    Documentation Level: {self.doc_level.upper()} | 
                    Generated: {self.generation_time.strftime('%Y-%m-%d %H:%M:%S')}
                </p>
            </footer>
        </main>
    </div>
    
    <a href="#" class="back-to-top" title="Back to Top">↑</a>
    
    <script>
        // Add smooth scrolling
        document.querySelectorAll('a[href^="#"]').forEach(anchor => {{
            anchor.addEventListener('click', function (e) {{
                e.preventDefault();
                const target = document.querySelector(this.getAttribute('href'));
                if (target) {{
                    target.scrollIntoView({{ behavior: 'smooth' }});
                }}
            }});
        }});
        
        // Add collapsible functionality for TOC (like Microsoft Word)
        document.querySelectorAll('.toc-toggle').forEach(button => {{
            button.addEventListener('click', function(e) {{
                e.preventDefault();
                e.stopPropagation();
                const targetId = this.getAttribute('data-target');
                const targetList = document.getElementById(targetId);
                
                if (targetList) {{
                    if (targetList.classList.contains('toc-collapsed')) {{
                        // Expand
                        targetList.classList.remove('toc-collapsed');
                        targetList.classList.add('toc-expanded');
                        this.innerHTML = this.innerHTML.replace('▶', '▼');
                    }} else {{
                        // Collapse
                        targetList.classList.remove('toc-expanded');
                        targetList.classList.add('toc-collapsed');
                        this.innerHTML = this.innerHTML.replace('▼', '▶');
                    }}
                }}
            }});
        }});
        
        // Allow clicking on TOC links within collapsed sections
        document.querySelectorAll('.toc-sub a').forEach(link => {{
            link.addEventListener('click', function(e) {{
                e.stopPropagation();
            }});
        }});
        
        // Show back to top button on scroll
        const backToTop = document.querySelector('.back-to-top');
        const mainContent = document.querySelector('.main-content');
        
        // Listen to scroll on both window and main content
        function checkScroll() {{
            const scrollPos = window.pageYOffset || document.documentElement.scrollTop || (mainContent ? mainContent.scrollTop : 0);
            if (scrollPos > 300) {{
                backToTop.style.display = 'flex';
            }} else {{
                backToTop.style.display = 'none';
            }}
        }}
        
        window.addEventListener('scroll', checkScroll);
        if (mainContent) {{
            mainContent.addEventListener('scroll', checkScroll);
        }}
        
        // Back to top click handler
        backToTop.addEventListener('click', function(e) {{
            e.preventDefault();
            window.scrollTo({{ top: 0, behavior: 'smooth' }});
            if (mainContent) {{
                mainContent.scrollTo({{ top: 0, behavior: 'smooth' }});
            }}
        }});
        
        // Initially hide back to top
        backToTop.style.display = 'none';
        
        // Toggle architecture diagram items
        function toggleArchItems(group) {{
            const items = document.querySelectorAll(`.arch-hidden[data-group="${{group}}"]`);
            const button = document.querySelector(`.arch-toggle-btn[data-group="${{group}}"]`);
            
            items.forEach(item => {{
                if (item.style.display === 'none' || item.style.display === '') {{
                    item.style.display = 'block';
                }} else {{
                    item.style.display = 'none';
                }}
            }});
            
            if (button) {{
                const isShowing = items[0] && items[0].style.display === 'block';
                const icon = button.querySelector('.arch-icon');
                if (isShowing) {{
                    button.innerHTML = icon.outerHTML + 'Show less';
                }} else {{
                    const match = button.textContent.match(/\\d+/);
                    const count = match ? match[0] : items.length;
                    button.innerHTML = icon.outerHTML + `Show +${{count}} more`;
                }}
            }}
        }}
        
        // Search functionality
        const searchInput = document.getElementById('searchInput');
        const searchResults = document.getElementById('searchResults');
        const searchInfo = document.getElementById('searchInfo');
        let searchableItems = [];
        
        // Build searchable index
        function buildSearchIndex() {{
            const objectCards = document.querySelectorAll('.object-card');
            objectCards.forEach(card => {{
                const name = card.querySelector('.object-name')?.textContent || '';
                const allText = card.textContent || '';
                const id = card.id;
                searchableItems.push({{
                    name: name,
                    content: allText,
                    id: id,
                    element: card
                }});
            }});
        }}
        
        buildSearchIndex();
        
        // Search handler
        searchInput.addEventListener('input', function(e) {{
            const query = e.target.value.toLowerCase().trim();
            
            // Clear previous highlights
            document.querySelectorAll('.search-highlight').forEach(el => {{
                el.classList.remove('search-highlight');
            }});
            
            if (query.length < 2) {{
                searchResults.style.display = 'none';
                searchInfo.textContent = '';
                return;
            }}
            
            // Search through items
            const matches = searchableItems.filter(item => 
                item.name.toLowerCase().includes(query) || 
                item.content.toLowerCase().includes(query)
            );
            
            // Display results
            if (matches.length > 0) {{
                searchResults.innerHTML = '';
                matches.slice(0, 10).forEach(match => {{
                    const resultItem = document.createElement('div');
                    resultItem.className = 'search-result-item';
                    resultItem.innerHTML = `<strong>${{match.name}}</strong>`;
                    resultItem.onclick = () => {{
                        const element = document.getElementById(match.id);
                        if (element) {{
                            element.scrollIntoView({{ behavior: 'smooth', block: 'center' }});
                            element.classList.add('search-highlight');
                            searchResults.style.display = 'none';
                            setTimeout(() => {{
                                element.classList.remove('search-highlight');
                            }}, 3000);
                        }}
                    }};
                    searchResults.appendChild(resultItem);
                }});
                searchResults.style.display = 'block';
                searchInfo.textContent = `Found ${{matches.length}} result(s)`;
            }} else {{
                searchResults.innerHTML = '<div class="search-result-item">No results found</div>';
                searchResults.style.display = 'block';
                searchInfo.textContent = 'No matches';
            }}
        }});
        
        // Close search results when clicking outside
        document.addEventListener('click', function(e) {{
            if (!e.target.closest('.search-container')) {{
                searchResults.style.display = 'none';
            }}
        }});
        
        // ESC key to clear search
        searchInput.addEventListener('keydown', function(e) {{
            if (e.key === 'Escape') {{
                searchInput.value = '';
                searchResults.style.display = 'none';
                searchInfo.textContent = '';
            }}
        }});
    </script>
</body>
</html>"""
        return html
    
    def _generate_toc(self) -> str:
        """Generate enhanced table of contents with expandable sections"""
        toc_html = '<ul class="toc-main">\n<li><a href="#summary">Summary</a></li>\n'
        
        if self.options.get('show_architecture', True):
            toc_html += '<li><a href="#architecture">Architecture Diagram</a></li>\n'
        
        if self.options.get('show_hierarchy', True):
            toc_html += '<li><a href="#hierarchy">Object Hierarchy</a></li>\n'
        
        if self.options.get('include_windows', True) and self.pb_objects['windows']:
            toc_html += f'<li>\n<button class="toc-toggle" data-target="toc-windows">▶ Windows ({len(self.pb_objects["windows"])})</button>\n'
            toc_html += '<ul class="toc-sub toc-collapsed" id="toc-windows">\n'
            for window in sorted(self.pb_objects['windows'], key=lambda x: x.name):
                toc_html += f'<li><a href="#window-{self._sanitize_id(window.name)}">{self._escape_html(window.name)}</a></li>\n'
            toc_html += '</ul></li>\n'
        
        if self.options.get('include_menus', True) and self.pb_objects['menus']:
            toc_html += f'<li>\n<button class="toc-toggle" data-target="toc-menus">▶ Menus ({len(self.pb_objects["menus"])})</button>\n'
            toc_html += '<ul class="toc-sub toc-collapsed" id="toc-menus">\n'
            for menu in sorted(self.pb_objects['menus'], key=lambda x: x.name):
                toc_html += f'<li><a href="#menu-{self._sanitize_id(menu.name)}">{self._escape_html(menu.name)}</a></li>\n'
            toc_html += '</ul></li>\n'
        
        if self.options.get('include_user_objects', True) and self.pb_objects['user_objects']:
            toc_html += f'<li>\n<button class="toc-toggle" data-target="toc-user-objects">▶ User Objects ({len(self.pb_objects["user_objects"])})</button>\n'
            toc_html += '<ul class="toc-sub toc-collapsed" id="toc-user-objects">\n'
            for uo in sorted(self.pb_objects['user_objects'], key=lambda x: x.name):
                toc_html += f'<li><a href="#uo-{self._sanitize_id(uo.name)}">{self._escape_html(uo.name)}</a></li>\n'
            toc_html += '</ul></li>\n'
        
        if self.options.get('include_datawindows', True) and self.pb_objects['datawindows']:
            toc_html += f'<li>\n<button class="toc-toggle" data-target="toc-datawindows">▶ DataWindows ({len(self.pb_objects["datawindows"])})</button>\n'
            toc_html += '<ul class="toc-sub toc-collapsed" id="toc-datawindows">\n'
            for dw in sorted(self.pb_objects['datawindows'], key=lambda x: x.name):
                toc_html += f'<li><a href="#dw-{self._sanitize_id(dw.name)}">{self._escape_html(dw.name)}</a></li>\n'
            toc_html += '</ul></li>\n'
        
        toc_html += '</ul>'
        return toc_html
    
    def _generate_summary(self) -> str:
        """Generate summary section"""
        total_objects = (len(self.pb_objects['windows']) + 
                        len(self.pb_objects['menus']) + 
                        len(self.pb_objects['user_objects']) + 
                        len(self.pb_objects['datawindows']))
        
        return f"""
        <section id="summary" class="section">
            <h2>Summary</h2>
            <div class="summary-grid">
                <div class="summary-card">
                    <h3>{len(self.pb_objects['windows'])}</h3>
                    <p>Windows</p>
                </div>
                <div class="summary-card">
                    <h3>{len(self.pb_objects['menus'])}</h3>
                    <p>Menus</p>
                </div>
                <div class="summary-card">
                    <h3>{len(self.pb_objects['user_objects'])}</h3>
                    <p>User Objects</p>
                </div>
                <div class="summary-card">
                    <h3>{len(self.pb_objects['datawindows'])}</h3>
                    <p>DataWindows</p>
                </div>
            </div>
            <p class="total-count">Total Objects: <strong>{total_objects}</strong></p>
        </section>
        """
    
    def _generate_architecture_diagram(self) -> str:
        """Generate high-level architecture diagram showing flow between components"""
        html = '<section id="architecture" class="section">\n'
        html += '<h2>Application Architecture</h2>\n'
        html += '<p class="arch-intro">This diagram shows the relationships between windows, user objects, datawindows, and database tables.</p>\n'
        html += '<div class="architecture-diagram">\n'
        
        # Analyze relationships
        window_to_datawindows = {}
        window_to_user_objects = {}
        datawindow_to_tables = {}
        all_tables = set()
        
        # Map datawindows to tables
        for dw in self.pb_objects['datawindows']:
            if dw.tables:
                datawindow_to_tables[dw.name] = dw.tables
                all_tables.update(dw.tables)
        
        # Create architecture layers
        html += '<div class="arch-layer">\n'
        html += '<h3 class="arch-layer-title">Application Layer</h3>\n'
        html += '<div class="arch-items">\n'
        html += f'<div class="arch-box arch-app"><span class="arch-icon">🏢</span>PowerBuilder Application<br/><small>({len(self.pb_objects["windows"])} Windows, {len(self.pb_objects["menus"])} Menus)</small></div>\n'
        html += '</div>\n</div>\n'
        
        # Windows Layer
        if self.pb_objects['windows']:
            html += '<div class="arch-layer">\n'
            html += '<h3 class="arch-layer-title">Window Layer</h3>\n'
            html += '<div class="arch-items" id="arch-windows">\n'
            sorted_windows = sorted(self.pb_objects['windows'], key=lambda x: x.name)
            for window in sorted_windows[:8]:  # Limit to first 8
                html += f'<div class="arch-box arch-window"><span class="arch-icon">🪟</span>{self._escape_html(window.name)}</div>\n'
            if len(self.pb_objects['windows']) > 8:
                for window in sorted_windows[8:]:
                    html += f'<div class="arch-box arch-window arch-hidden" data-group="windows"><span class="arch-icon">🪟</span>{self._escape_html(window.name)}</div>\n'
                html += f'<button class="arch-toggle-btn arch-window" onclick="toggleArchItems(\'windows\')" data-group="windows"><span class="arch-icon">⋯</span>Show +{len(self.pb_objects["windows"]) - 8} more</button>\n'
            html += '</div>\n</div>\n'
        
        # User Objects Layer
        if self.pb_objects['user_objects']:
            html += '<div class="arch-layer">\n'
            html += '<h3 class="arch-layer-title">User Object Layer</h3>\n'
            html += '<div class="arch-items" id="arch-user-objects">\n'
            sorted_uos = sorted(self.pb_objects['user_objects'], key=lambda x: x.name)
            for uo in sorted_uos[:8]:
                html += f'<div class="arch-box arch-uo"><span class="arch-icon">🔧</span>{self._escape_html(uo.name)}</div>\n'
            if len(self.pb_objects['user_objects']) > 8:
                for uo in sorted_uos[8:]:
                    html += f'<div class="arch-box arch-uo arch-hidden" data-group="user-objects"><span class="arch-icon">🔧</span>{self._escape_html(uo.name)}</div>\n'
                html += f'<button class="arch-toggle-btn arch-uo" onclick="toggleArchItems(\'user-objects\')" data-group="user-objects"><span class="arch-icon">⋯</span>Show +{len(self.pb_objects["user_objects"]) - 8} more</button>\n'
            html += '</div>\n</div>\n'
        
        # DataWindow Layer
        if self.pb_objects['datawindows']:
            html += '<div class="arch-layer">\n'
            html += '<h3 class="arch-layer-title">DataWindow Layer</h3>\n'
            html += '<div class="arch-items" id="arch-datawindows">\n'
            sorted_dws = sorted(self.pb_objects['datawindows'], key=lambda x: x.name)
            for dw in sorted_dws[:8]:
                html += f'<div class="arch-box arch-dw"><span class="arch-icon">📊</span>{self._escape_html(dw.name)}</div>\n'
            if len(self.pb_objects['datawindows']) > 8:
                for dw in sorted_dws[8:]:
                    html += f'<div class="arch-box arch-dw arch-hidden" data-group="datawindows"><span class="arch-icon">📊</span>{self._escape_html(dw.name)}</div>\n'
                html += f'<button class="arch-toggle-btn arch-dw" onclick="toggleArchItems(\'datawindows\')" data-group="datawindows"><span class="arch-icon">⋯</span>Show +{len(self.pb_objects["datawindows"]) - 8} more</button>\n'
            html += '</div>\n</div>\n'
        
        # Database Layer
        if all_tables:
            html += '<div class="arch-layer">\n'
            html += '<h3 class="arch-layer-title">Database Layer</h3>\n'
            html += '<div class="arch-items" id="arch-tables">\n'
            sorted_tables = sorted(list(all_tables))
            for table in sorted_tables[:10]:  # Limit to first 10
                html += f'<div class="arch-box arch-table"><span class="arch-icon">🗄️</span>{self._escape_html(table)}</div>\n'
            if len(all_tables) > 10:
                for table in sorted_tables[10:]:
                    html += f'<div class="arch-box arch-table arch-hidden" data-group="tables"><span class="arch-icon">🗄️</span>{self._escape_html(table)}</div>\n'
                html += f'<button class="arch-toggle-btn arch-table" onclick="toggleArchItems(\'tables\')" data-group="tables"><span class="arch-icon">⋯</span>Show +{len(all_tables) - 10} more</button>\n'
            html += '</div>\n</div>\n'
        
        html += '</div>\n'
        
        # Add legend
        html += '<div class="arch-legend">\n'
        html += '<h4>Legend</h4>\n'
        html += '<div class="legend-items">\n'
        html += '<span class="legend-item"><span class="legend-icon arch-app">🏢</span> Application</span>\n'
        html += '<span class="legend-item"><span class="legend-icon arch-window">🪟</span> Windows</span>\n'
        html += '<span class="legend-item"><span class="legend-icon arch-uo">🔧</span> User Objects</span>\n'
        html += '<span class="legend-item"><span class="legend-icon arch-dw">📊</span> DataWindows</span>\n'
        html += '<span class="legend-item"><span class="legend-icon arch-table">🗄️</span> Database Tables</span>\n'
        html += '</div>\n</div>\n'
        
        html += '</section>\n'
        return html
    
    def _generate_hierarchy_section(self) -> str:
        """Generate object hierarchy visualization"""
        html = '<section id="hierarchy" class="section">\n<h2>Object Hierarchy</h2>\n'
        html += '<div class="hierarchy-container">\n'
        
        # Windows hierarchy
        if self.options.get('include_windows', True) and self.pb_objects['windows']:
            html += '<div class="hierarchy-box">\n<h3>Windows</h3>\n'
            html += self._build_hierarchy_tree(self.pb_objects['windows'], 'window')
            html += '</div>\n'
        
        # User Objects hierarchy
        if self.options.get('include_user_objects', True) and self.pb_objects['user_objects']:
            html += '<div class="hierarchy-box">\n<h3>User Objects</h3>\n'
            html += self._build_hierarchy_tree(self.pb_objects['user_objects'], 'uo')
            html += '</div>\n'
        
        # DataWindows hierarchy
        if self.options.get('include_datawindows', True) and self.pb_objects['datawindows']:
            html += '<div class="hierarchy-box">\n<h3>DataWindows</h3>\n'
            html += self._build_hierarchy_tree(self.pb_objects['datawindows'], 'dw')
            html += '</div>\n'
        
        # Menus hierarchy
        if self.options.get('include_menus', True) and self.pb_objects['menus']:
            html += '<div class="hierarchy-box">\n<h3>Menus</h3>\n'
            html += self._build_hierarchy_tree(self.pb_objects['menus'], 'menu')
            html += '</div>\n'
        
        html += '</div>\n</section>\n'
        return html
    
    def _build_hierarchy_tree(self, objects: List[PowerBuilderObject], prefix: str) -> str:
        """Build a hierarchical tree of objects with proper tree structure"""
        # Group objects by parent
        parent_map = {}
        root_objects = []
        
        for obj in objects:
            parent = getattr(obj, 'parent', '')
            # Filter out standard PowerBuilder base classes, but not 'menu' as it's valid
            base_classes = ['window', 'userobject', 'nonvisualobject', 'datawindow']
            if parent and parent.lower() not in base_classes:
                if parent not in parent_map:
                    parent_map[parent] = []
                parent_map[parent].append(obj)
            else:
                root_objects.append(obj)
        
        html = '<ul class="hierarchy-tree">\n'
        
        # Recursive function to build tree with children
        def build_tree_node(obj, is_last=False):
            node_html = '<li'
            if is_last:
                node_html += ' class="last-child"'
            node_html += '>\n'
            node_html += f'<span class="tree-node"><span class="tree-icon">📄</span>'
            node_html += f'<a href="#{prefix}-{self._sanitize_id(obj.name)}">{self._escape_html(obj.name)}</a>'
            
            # Add parent info if available
            if hasattr(obj, 'parent') and obj.parent and obj.parent not in ['window', 'userobject', 'nonvisualobject', 'datawindow']:
                node_html += f' <span class="inherits-badge">← {self._escape_html(obj.parent)}</span>'
            
            node_html += '</span>\n'
            
            # Add children if any
            if obj.name in parent_map:
                children = sorted(parent_map[obj.name], key=lambda x: x.name)
                node_html += '<ul class="tree-children">\n'
                for i, child in enumerate(children):
                    is_last_child = (i == len(children) - 1)
                    node_html += build_tree_node(child, is_last_child)
                node_html += '</ul>\n'
            
            node_html += '</li>\n'
            return node_html
        
        # Build tree for root objects
        sorted_roots = sorted(root_objects, key=lambda x: x.name)
        
        # If no root objects found, show all objects as root (common for menus with no inheritance)
        if not sorted_roots and objects:
            sorted_roots = sorted(objects, key=lambda x: x.name)
        
        for i, obj in enumerate(sorted_roots):
            is_last = (i == len(sorted_roots) - 1)
            html += build_tree_node(obj, is_last)
        
        html += '</ul>\n'
        return html
    
    def _sanitize_id(self, text: str) -> str:
        """Sanitize text for use as HTML id"""
        return re.sub(r'[^a-zA-Z0-9_-]', '_', text)
    
    def _generate_windows_section(self) -> str:
        """Generate windows documentation section"""
        if not self.pb_objects['windows']:
            return '<section id="windows" class="section"><h2>Windows</h2><p>No windows found.</p></section>'
        
        html = '<section id="windows" class="section">\n<h2>Windows</h2>\n'
        
        for window in sorted(self.pb_objects['windows'], key=lambda x: x.name):
            html += self._generate_window_detail(window)
        
        html += '</section>\n'
        return html
    
    def _generate_window_detail(self, window: Window) -> str:
        """Generate detail for a single window"""
        html = f"""
        <div class="object-card" id="window-{self._sanitize_id(window.name)}">
            <h3 class="object-name">{window.name}</h3>
            <div class="object-info">
                <p><strong>Type:</strong> Window</p>
                {f'<p><strong>Source PBL:</strong> <span class="pbl-badge">{self._escape_html(window.pbl_name)}</span></p>' if hasattr(window, 'pbl_name') and window.pbl_name else ''}
                <p><strong>Title:</strong> {window.title or 'N/A'}</p>
                {f'<p><strong>Inherits From:</strong> {self._escape_html(window.parent)}</p>' if window.parent else ''}
                <p><strong>Description:</strong> {window.description}</p>
        """
        
        # Add window layout information
        layout_parts = []
        if hasattr(window, 'width') and window.width:
            layout_parts.append(f"Width: {window.width}")
        if hasattr(window, 'height') and window.height:
            layout_parts.append(f"Height: {window.height}")
        if hasattr(window, 'x') and window.x:
            layout_parts.append(f"X: {window.x}")
        if hasattr(window, 'y') and window.y:
            layout_parts.append(f"Y: {window.y}")
        
        if layout_parts:
            layout_info = " | ".join(layout_parts)
            html += f"<p><strong>Window Layout:</strong> {layout_info}</p>\n"
        
        # Add controls
        if window.controls:
            html += f"""
                <div class="detail-section">
                    <h4>Controls ({len(window.controls)})</h4>
                    <ul class="item-list">
            """
            for control in window.controls[:20]:  # Limit to first 20
                html += f"<li>{self._escape_html(control)}</li>\n"
            
            if len(window.controls) > 20:
                html += f"<li><em>... and {len(window.controls) - 20} more</em></li>\n"
            
            html += "</ul>\n</div>\n"
        
        # Add mid-level details
        if self.doc_level in ['mid', 'low']:
            html += self._generate_mid_level_details(window)
        
        # Add low-level details (code snippets)
        if self.doc_level == 'low':
            html += self._generate_low_level_details(window)
        
        html += "</div>\n</div>\n"
        return html
    
    def _generate_menus_section(self) -> str:
        """Generate menus documentation section"""
        if not self.pb_objects['menus']:
            return '<section id="menus" class="section"><h2>Menus</h2><p>No menus found.</p></section>'
        
        html = '<section id="menus" class="section">\n<h2>Menus</h2>\n'
        
        for menu in sorted(self.pb_objects['menus'], key=lambda x: x.name):
            html += self._generate_menu_detail(menu)
        
        html += '</section>\n'
        return html
    
    def _generate_menu_detail(self, menu: Menu) -> str:
        """Generate detail for a single menu"""
        html = f"""
        <div class="object-card" id="menu-{self._sanitize_id(menu.name)}">
            <h3 class="object-name">{menu.name}</h3>
            <div class="object-info">
                <p><strong>Type:</strong> Menu</p>
                {f'<p><strong>Source PBL:</strong> <span class="pbl-badge">{self._escape_html(menu.pbl_name)}</span></p>' if hasattr(menu, 'pbl_name') and menu.pbl_name else ''}
                {f'<p><strong>Inherits From:</strong> {self._escape_html(menu.parent)}</p>' if menu.parent else ''}
                <p><strong>Description:</strong> {menu.description}</p>
        """
        
        # Add menu items
        if menu.items:
            html += f"""
                <div class="detail-section">
                    <h4>Menu Items ({len(menu.items)})</h4>
                    <ul class="item-list">
            """
            for item in menu.items:
                html += f"<li>{self._escape_html(item)}</li>\n"
            
            html += "</ul>\n</div>\n"
        
        # Add mid-level details
        if self.doc_level in ['mid', 'low']:
            html += self._generate_mid_level_details(menu)
        
        # Add low-level details
        if self.doc_level == 'low':
            html += self._generate_low_level_details(menu)
        
        html += "</div>\n</div>\n"
        return html
    
    def _generate_user_objects_section(self) -> str:
        """Generate user objects documentation section"""
        if not self.pb_objects['user_objects']:
            return '<section id="user-objects" class="section"><h2>User Objects</h2><p>No user objects found.</p></section>'
        
        html = '<section id="user-objects" class="section">\n<h2>User Objects</h2>\n'
        
        for uo in sorted(self.pb_objects['user_objects'], key=lambda x: x.name):
            html += self._generate_user_object_detail(uo)
        
        html += '</section>\n'
        return html
    
    def _generate_user_object_detail(self, uo: UserObject) -> str:
        """Generate detail for a single user object"""
        html = f"""
        <div class="object-card" id="uo-{self._sanitize_id(uo.name)}">
            <h3 class="object-name">{uo.name}</h3>
            <div class="object-info">
                <p><strong>Type:</strong> User Object</p>
                {f'<p><strong>Source PBL:</strong> <span class="pbl-badge">{self._escape_html(uo.pbl_name)}</span></p>' if hasattr(uo, 'pbl_name') and uo.pbl_name else ''}
                <p><strong>Subtype:</strong> {uo.uo_type}</p>
                {f'<p><strong>Inherits From:</strong> {self._escape_html(uo.parent)}</p>' if uo.parent else ''}
                <p><strong>Description:</strong> {uo.description}</p>
        """
        
        # Add mid-level details
        if self.doc_level in ['mid', 'low']:
            html += self._generate_mid_level_details(uo)
        
        # Add low-level details
        if self.doc_level == 'low':
            html += self._generate_low_level_details(uo)
        
        html += "</div>\n</div>\n"
        return html
    
    def _generate_datawindows_section(self) -> str:
        """Generate datawindows documentation section"""
        if not self.pb_objects['datawindows']:
            return '<section id="datawindows" class="section"><h2>DataWindows</h2><p>No datawindows found.</p></section>'
        
        html = '<section id="datawindows" class="section">\n<h2>DataWindows</h2>\n'
        
        for dw in sorted(self.pb_objects['datawindows'], key=lambda x: x.name):
            html += self._generate_datawindow_detail(dw)
        
        html += '</section>\n'
        return html
    
    def _generate_datawindow_detail(self, dw: DataWindow) -> str:
        """Generate detail for a single datawindow"""
        html = f"""
        <div class="object-card" id="dw-{self._sanitize_id(dw.name)}">
            <h3 class="object-name">{dw.name}</h3>
            <div class="object-info">
                <p><strong>Type:</strong> DataWindow</p>
                {f'<p><strong>Source PBL:</strong> <span class="pbl-badge">{self._escape_html(dw.pbl_name)}</span></p>' if hasattr(dw, 'pbl_name') and dw.pbl_name else ''}
                <p><strong>DataWindow Type:</strong> {dw.dw_type or 'N/A'}</p>
                <p><strong>Data Source:</strong> {dw.data_source or 'N/A'}</p>
                {f'<p><strong>Inherits From:</strong> {self._escape_html(dw.parent)}</p>' if dw.parent else ''}
                <p><strong>Description:</strong> {dw.description}</p>
        """
        
        # Add DataWindow properties
        if hasattr(dw, 'properties') and dw.properties:
            html += """
                <div class="detail-section">
                    <h4>DataWindow Properties</h4>
                    <ul class="item-list">
            """
            if 'updateable' in dw.properties:
                html += f"<li><strong>Updateable:</strong> {'Yes' if dw.properties['updateable'] else 'No'}</li>\n"
            if 'horizontal_scrollbar' in dw.properties:
                html += f"<li><strong>Horizontal Scrollbar:</strong> {'Yes' if dw.properties['horizontal_scrollbar'] else 'No'}</li>\n"
            if 'vertical_scrollbar' in dw.properties:
                html += f"<li><strong>Vertical Scrollbar:</strong> {'Yes' if dw.properties['vertical_scrollbar'] else 'No'}</li>\n"
            if 'presentation_style' in dw.properties:
                html += f"<li><strong>Presentation Style:</strong> {dw.properties['presentation_style']}</li>\n"
            if 'print_preview' in dw.properties:
                html += f"<li><strong>Print Preview:</strong> {'Yes' if dw.properties['print_preview'] else 'No'}</li>\n"
            if 'timer_interval' in dw.properties:
                html += f"<li><strong>Timer Interval:</strong> {dw.properties['timer_interval']} ms</li>\n"
            html += "</ul>\n</div>\n"
        
        # Add retrieval arguments
        if hasattr(dw, 'retrieval_arguments') and dw.retrieval_arguments:
            html += """
                <div class="detail-section">
                    <h4>Retrieval Arguments</h4>
                    <ul class="item-list">
            """
            for arg in dw.retrieval_arguments:
                html += f"<li><code>{self._escape_html(arg)}</code></li>\n"
            html += "</ul>\n</div>\n"
        
        # Add SQL query
        if hasattr(dw, 'sql_query') and dw.sql_query:
            html += f"""
                <div class="detail-section">
                    <h4>Embedded SQL Query</h4>
                    <div class="code-section">
                        <pre><code>{self._escape_html(dw.sql_query)}</code></pre>
                    </div>
                </div>
            """
        
        # Add detailed table information
        if dw.tables:
            html += f"""
                <div class="detail-section">
                    <h4>Database Tables Used ({len(dw.tables)})</h4>
            """
            
            for table in dw.tables:
                html += f"""
                    <div class="table-detail-card">
                        <h5 class="table-name"><span class='table-badge'>{self._escape_html(table)}</span></h5>
                """
                
                # Check if we have detailed table information
                if hasattr(dw, 'table_details') and table in dw.table_details:
                    details = dw.table_details[table]
                    
                    # Table summary
                    num_columns = len(details.get('columns', []))
                    num_keys = len(details.get('primary_keys', []))
                    html += f"<p class='table-summary'><strong>Columns:</strong> {num_columns} | <strong>Primary Keys:</strong> {num_keys}</p>\n"
                    
                    # Primary keys
                    if details.get('primary_keys'):
                        html += "<p><strong>Primary Key(s):</strong> "
                        html += ", ".join([f"<code>{self._escape_html(pk)}</code>" for pk in details['primary_keys']])
                        html += "</p>\n"
                    
                    # Columns and data types
                    if details.get('columns'):
                        html += """
                            <div class="table-columns">
                                <h6>Columns and Data Types:</h6>
                                <table class="column-table">
                                    <thead>
                                        <tr>
                                            <th>Column Name</th>
                                            <th>Data Type</th>
                                            <th>Key</th>
                                        </tr>
                                    </thead>
                                    <tbody>
                        """
                        
                        for col in details['columns']:
                            col_type = details['column_types'].get(col, 'unknown')
                            is_key = col in details.get('primary_keys', [])
                            key_badge = "🔑" if is_key else ""
                            html += f"""
                                        <tr>
                                            <td><code>{self._escape_html(col)}</code></td>
                                            <td>{self._escape_html(col_type)}</td>
                                            <td>{key_badge}</td>
                                        </tr>
                            """
                        
                        html += """
                                    </tbody>
                                </table>
                            </div>
                        """
                    
                    # Table description
                    if details.get('description'):
                        html += f"<p class='table-description'><em>{self._escape_html(details['description'])}</em></p>\n"
                else:
                    html += "<p><em>No detailed column information available for this table.</em></p>\n"
                
                html += "</div>\n"
            
            html += "</div>\n"
        
        html += "</div>\n</div>\n"
        return html
    
    def _generate_mid_level_details(self, obj: PowerBuilderObject) -> str:
        """Generate mid-level details (events, functions, variables)"""
        html = ""
        
        # Events
        if obj.events:
            html += f"""
            <div class="detail-section">
                <h4>Events ({len(obj.events)})</h4>
                <ul class="item-list">
            """
            for event in obj.events:
                params = f"({', '.join(event.parameters)})" if event.parameters else "()"
                html += f"<li><strong>{self._escape_html(event.name)}</strong>{params}</li>\n"
            html += "</ul>\n</div>\n"
        
        # Functions
        if obj.functions:
            html += f"""
            <div class="detail-section">
                <h4>Functions ({len(obj.functions)})</h4>
                <ul class="item-list">
            """
            for func in obj.functions:
                params = ', '.join(func.parameters) if func.parameters else ''
                html += f"<li><span class='access-{func.access}'>{func.access}</span> <strong>{self._escape_html(func.return_type)} {self._escape_html(func.name)}</strong>({params})</li>\n"
            html += "</ul>\n</div>\n"
        
        # Variables
        if obj.variables:
            html += f"""
            <div class="detail-section">
                <h4>Variables ({len(obj.variables)})</h4>
                <ul class="item-list">
            """
            for var in obj.variables[:30]:  # Limit to first 30
                html += f"<li><span class='access-{var.access}'>{var.access}</span> {self._escape_html(var.type)} <strong>{self._escape_html(var.name)}</strong>"
                if var.initial_value:
                    html += f" = {self._escape_html(var.initial_value)}"
                html += "</li>\n"
            
            if len(obj.variables) > 30:
                html += f"<li><em>... and {len(obj.variables) - 30} more</em></li>\n"
            
            html += "</ul>\n</div>\n"
        
        return html
    
    def _generate_low_level_details(self, obj: PowerBuilderObject) -> str:
        """Generate low-level details (code snippets)"""
        html = ""
        
        # Event code snippets
        if obj.events:
            html += '<div class="detail-section">\n<h4>Event Code Snippets</h4>\n'
            for event in obj.events[:5]:  # Limit to first 5 events
                if event.code and len(event.code.strip()) > 0:
                    html += f"""
                    <div class="code-section">
                        <h5>Event: {self._escape_html(event.name)}</h5>
                        <pre><code>{self._escape_html(event.code[:500])}</code></pre>
                    </div>
                    """
            html += '</div>\n'
        
        # Function code snippets
        if obj.functions:
            html += '<div class="detail-section">\n<h4>Function Code Snippets</h4>\n'
            for func in obj.functions[:5]:  # Limit to first 5 functions
                if func.code and len(func.code.strip()) > 0:
                    html += f"""
                    <div class="code-section">
                        <h5>Function: {self._escape_html(func.name)}</h5>
                        <pre><code>{self._escape_html(func.code[:500])}</code></pre>
                    </div>
                    """
            html += '</div>\n'
        
        return html
    
    def _escape_html(self, text: str) -> str:
        """Escape HTML special characters"""
        if not text:
            return ""
        return (text.replace('&', '&amp;')
                   .replace('<', '&lt;')
                   .replace('>', '&gt;')
                   .replace('"', '&quot;')
                   .replace("'", '&#39;'))
    
    def _create_css_file(self):
        """Create CSS file for styling"""
        css_content = """/* PowerBuilder Documentation Styles */

* {
    margin: 0;
    padding: 0;
    box-sizing: border-box;
}

body {
    font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
    line-height: 1.6;
    color: #333;
    background-color: #f5f5f5;
    scroll-behavior: smooth;
}

header {
    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
    color: white;
    padding: 30px 40px;
    text-align: center;
    position: sticky;
    top: 0;
    z-index: 200;
    box-shadow: 0 2px 10px rgba(0, 0, 0, 0.2);
}

header h1 {
    font-size: 2.2em;
    margin-bottom: 8px;
}

.subtitle {
    font-size: 1em;
    opacity: 0.9;
}

.doc-level {
    margin-top: 10px;
    font-size: 0.9em;
    background-color: rgba(255, 255, 255, 0.2);
    padding: 8px 16px;
    border-radius: 20px;
    display: inline-block;
}

/* Search Container */
.search-container {
    position: relative;
    max-width: 600px;
    margin: 20px auto 0;
}

#searchInput {
    width: 100%;
    padding: 12px 20px;
    font-size: 1em;
    border: 2px solid rgba(255, 255, 255, 0.5);
    border-radius: 25px;
    background: rgba(255, 255, 255, 0.9);
    color: #333;
    outline: none;
    transition: all 0.3s ease;
}

#searchInput:focus {
    border-color: white;
    background: white;
    box-shadow: 0 4px 12px rgba(0, 0, 0, 0.2);
}

#searchInput::placeholder {
    color: #666;
}

.search-results {
    position: absolute;
    top: 100%;
    left: 0;
    right: 0;
    background: white;
    border: 2px solid #667eea;
    border-radius: 12px;
    margin-top: 10px;
    max-height: 400px;
    overflow-y: auto;
    box-shadow: 0 8px 20px rgba(0, 0, 0, 0.15);
    z-index: 1000;
    display: none;
}

.search-result-item {
    padding: 12px 20px;
    cursor: pointer;
    border-bottom: 1px solid #eee;
    transition: background 0.2s ease;
    color: #333;
}

.search-result-item:hover {
    background: linear-gradient(135deg, #f0f4ff 0%, #e8f0fe 100%);
    color: #333;
}

.search-result-item:last-child {
    border-bottom: none;
}

.search-info {
    position: absolute;
    top: 100%;
    right: 0;
    margin-top: 5px;
    font-size: 0.85em;
    color: rgba(255, 255, 255, 0.9);
    font-style: italic;
}

.search-highlight {
    animation: highlight-pulse 2s ease-in-out;
    border: 3px solid #ffd700 !important;
    box-shadow: 0 0 20px rgba(255, 215, 0, 0.6) !important;
}

@keyframes highlight-pulse {
    0%, 100% { box-shadow: 0 0 20px rgba(255, 215, 0, 0.6); }
    50% { box-shadow: 0 0 30px rgba(255, 215, 0, 0.9); }
}

/* Two-column layout: TOC on left, content on right */
.layout-container {
    display: flex;
    min-height: calc(100vh - 160px);
    background-color: white;
}

/* Left sidebar for TOC */
.toc-sidebar {
    width: 320px;
    min-width: 320px;
    background: linear-gradient(to bottom, #f8f9fa, #ffffff);
    border-right: 3px solid #667eea;
    position: sticky;
    top: 140px;
    height: calc(100vh - 140px);
    overflow-y: auto;
    padding: 30px 20px;
    box-shadow: 2px 0 10px rgba(0, 0, 0, 0.05);
}

.toc-sidebar h2 {
    color: #667eea;
    margin-bottom: 20px;
    font-size: 1.4em;
    text-align: center;
    padding-bottom: 15px;
    border-bottom: 2px solid #667eea;
}

.toc-content {
    padding: 10px 0;
}

.toc-sidebar ul {
    list-style: none;
}

.toc-main {
    padding: 0;
}

.toc-sidebar li {
    margin: 8px 0;
    break-inside: avoid;
}

.toc-sidebar a {
    color: #333;
    text-decoration: none;
    font-size: 0.95em;
    transition: all 0.3s;
    display: block;
    padding: 6px 12px;
    border-radius: 6px;
}

.toc-sidebar a:hover {
    color: #667eea;
    background-color: rgba(102, 126, 234, 0.1);
    transform: translateX(5px);
}

.toc-toggle {
    background: none;
    border: none;
    color: #333;
    cursor: pointer;
    font-size: 0.95em;
    font-family: inherit;
    padding: 8px 12px;
    text-align: left;
    width: 100%;
    transition: all 0.2s ease;
    border-radius: 6px;
    font-weight: 500;
    display: flex;
    align-items: center;
}

.toc-toggle:hover {
    background-color: rgba(102, 126, 234, 0.15);
    color: #667eea;
}

.toc-toggle:focus {
    outline: 2px solid #667eea;
    outline-offset: 2px;
}

.toc-toggle:active {
    transform: scale(0.98);
}

.toc-sub {
    margin-left: 20px;
    padding-left: 10px;
    border-left: 2px solid #e0e0e0;
    font-size: 0.85em;
    overflow: hidden;
    transition: all 0.3s ease-in-out;
    opacity: 1;
}

.toc-collapsed {
    max-height: 0 !important;
    margin-top: 0 !important;
    margin-bottom: 0 !important;
    padding-top: 0 !important;
    padding-bottom: 0 !important;
    opacity: 0;
    visibility: hidden;
}

.toc-expanded {
    max-height: 3000px;
    margin-top: 8px;
    margin-bottom: 8px;
    padding-top: 5px;
    padding-bottom: 5px;
    opacity: 1;
    visibility: visible;
}

.toc-sub li {
    margin: 5px 0;
}

.toc-sub a {
    color: #666;
    font-size: 0.9em;
    padding: 5px 10px;
}

/* Main content area */
.main-content {
    flex: 1;
    padding: 40px;
    max-width: 100%;
    overflow-x: hidden;
}

.section {
    margin-bottom: 50px;
}

.section h2 {
    color: #667eea;
    font-size: 2em;
    margin-bottom: 25px;
    padding-bottom: 10px;
    border-bottom: 3px solid #667eea;
}

.summary-grid {
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
    gap: 20px;
    margin: 30px 0;
}

.summary-card {
    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
    color: white;
    padding: 30px;
    border-radius: 10px;
    text-align: center;
    box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);
    transition: transform 0.3s;
}

.summary-card:hover {
    transform: translateY(-5px);
}

.summary-card h3 {
    font-size: 3em;
    margin-bottom: 10px;
}

.summary-card p {
    font-size: 1.2em;
}

.total-count {
    text-align: center;
    font-size: 1.3em;
    margin-top: 20px;
    padding: 15px;
    background-color: #f8f9fa;
    border-radius: 5px;
}

.object-card {
    background-color: #fff;
    border: 1px solid #e0e0e0;
    border-left: 5px solid #667eea;
    border-radius: 5px;
    padding: 25px;
    margin-bottom: 25px;
    box-shadow: 0 2px 4px rgba(0, 0, 0, 0.05);
    transition: box-shadow 0.3s;
}

.object-card:hover {
    box-shadow: 0 4px 8px rgba(0, 0, 0, 0.1);
}

.object-name {
    color: #667eea;
    font-size: 1.5em;
    margin-bottom: 15px;
}

.object-info {
    margin-top: 15px;
}

.object-info p {
    margin: 10px 0;
    font-size: 1em;
}

.detail-section {
    margin-top: 20px;
    padding-top: 20px;
    border-top: 1px solid #e0e0e0;
}

.detail-section h4 {
    color: #764ba2;
    font-size: 1.2em;
    margin-bottom: 15px;
}

.detail-section h5 {
    color: #555;
    font-size: 1em;
    margin-bottom: 10px;
    margin-top: 15px;
}

.item-list {
    list-style: none;
    padding-left: 0;
}

.item-list li {
    padding: 8px 0;
    border-bottom: 1px solid #f0f0f0;
}

.item-list li:last-child {
    border-bottom: none;
}

.access-public {
    background-color: #28a745;
    color: white;
    padding: 2px 8px;
    border-radius: 3px;
    font-size: 0.85em;
    font-weight: bold;
}

.access-private {
    background-color: #dc3545;
    color: white;
    padding: 2px 8px;
    border-radius: 3px;
    font-size: 0.85em;
    font-weight: bold;
}

.access-protected {
    background-color: #ffc107;
    color: white;
    padding: 2px 8px;
    border-radius: 3px;
    font-size: 0.85em;
    font-weight: bold;
}

.code-section {
    margin: 15px 0;
    background-color: #f8f9fa;
    padding: 15px;
    border-radius: 5px;
    border-left: 4px solid #667eea;
}

pre {
    background-color: #2d2d2d;
    color: #f8f8f2;
    padding: 15px;
    border-radius: 5px;
    overflow-x: auto;
    margin-top: 10px;
    font-size: 0.85em;
}

code {
    font-family: 'Consolas', 'Monaco', 'Courier New', Courier, monospace;
    font-size: 0.9em;
    line-height: 1.5;
}

/* Hierarchy Styles */
.hierarchy-container {
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(350px, 1fr));
    gap: 25px;
    margin: 30px 0;
}

.hierarchy-box {
    background-color: #f8f9fa;
    padding: 20px;
    border-radius: 8px;
    border: 1px solid #e0e0e0;
    box-shadow: 0 2px 4px rgba(0, 0, 0, 0.05);
}

.hierarchy-box h3 {
    color: #667eea;
    margin-bottom: 15px;
    padding-bottom: 10px;
    border-bottom: 2px solid #667eea;
}

.hierarchy-tree {
    list-style: none;
    padding-left: 0;
    margin: 0;
}

.hierarchy-tree li {
    position: relative;
    margin: 0;
    padding: 0;
    padding-left: 25px;
}

.hierarchy-tree li::before {
    content: '';
    position: absolute;
    left: 0;
    top: 0;
    width: 18px;
    height: 100%;
    border-left: 2px solid #667eea;
    border-bottom: 2px solid #667eea;
}

.hierarchy-tree li.last-child::before {
    height: 20px;
}

.hierarchy-tree > li::before {
    border-left: none;
}

.tree-node {
    display: inline-flex;
    align-items: center;
    padding: 6px 12px;
    background-color: white;
    border-radius: 6px;
    margin: 4px 0;
    border: 1px solid #e0e0e0;
    box-shadow: 0 1px 3px rgba(0, 0, 0, 0.1);
    transition: all 0.2s ease;
    max-width: 100%;
    word-wrap: break-word;
    flex-wrap: wrap;
}

.tree-node:hover {
    transform: translateX(3px);
    box-shadow: 0 2px 6px rgba(102, 126, 234, 0.3);
    border-color: #667eea;
}

.tree-icon {
    margin-right: 8px;
    font-size: 1.1em;
    flex-shrink: 0;
}

.tree-children {
    list-style: none;
    margin: 8px 0 8px 0;
    padding: 0;
    padding-left: 25px;
}

.tree-children li::before {
    border-left-color: #aaa;
    border-bottom-color: #aaa;
}

.tree-children .tree-node {
    background-color: #f9f9ff;
    font-size: 0.95em;
    margin: 6px 0;
}

.hierarchy-tree a {
    color: #333;
    text-decoration: none;
    font-weight: 500;
    transition: color 0.2s;
    word-break: break-word;
    overflow-wrap: break-word;
}

.hierarchy-tree a:hover {
    color: #667eea;
}

.inherits-badge {
    display: inline-block;
    background: linear-gradient(135deg, #ffeaa7 0%, #fdcb6e 100%);
    color: #2d3436;
    padding: 2px 8px;
    border-radius: 10px;
    font-size: 0.85em;
    font-weight: 500;
    margin-left: 8px;
}

.pbl-badge {
    display: inline-block;
    background: linear-gradient(135deg, #a8edea 0%, #74c0fc 100%);
    color: #1e3a8a;
    padding: 3px 10px;
    border-radius: 12px;
    font-size: 0.9em;
    font-weight: 600;
    font-family: 'Consolas', 'Monaco', monospace;
    border: 1px solid #5a9fd4;
}

/* Table Badge */
.table-badge {
    display: inline-block;
    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
    color: white;
    padding: 5px 12px;
    border-radius: 15px;
    font-size: 0.9em;
    font-weight: 500;
    margin-right: 5px;
}

/* Architecture Diagram Styles */
.architecture-diagram {
    background: linear-gradient(180deg, #f8f9fa 0%, #ffffff 100%);
    border-radius: 12px;
    padding: 30px;
    margin: 20px 0;
    box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);
}

.arch-intro {
    text-align: center;
    color: #666;
    font-size: 1.05em;
    margin-bottom: 30px;
}

.arch-layer {
    margin: 25px 0;
    padding: 20px;
    background: white;
    border-radius: 8px;
    box-shadow: 0 2px 4px rgba(0, 0, 0, 0.05);
}

.arch-layer-title {
    color: #667eea;
    font-size: 1.2em;
    margin-bottom: 15px;
    padding-bottom: 8px;
    border-bottom: 2px solid #667eea;
    text-align: center;
}

.arch-items {
    display: flex;
    flex-wrap: wrap;
    justify-content: center;
    gap: 15px;
    padding: 15px 0;
}

.arch-box {
    padding: 15px 20px;
    border-radius: 8px;
    text-align: center;
    font-weight: 500;
    font-size: 0.9em;
    box-shadow: 0 2px 4px rgba(0, 0, 0, 0.1);
    transition: all 0.3s ease;
    min-width: 150px;
    max-width: 200px;
}

.arch-box:hover {
    transform: translateY(-3px);
    box-shadow: 0 4px 8px rgba(0, 0, 0, 0.15);
}

.arch-icon {
    font-size: 1.5em;
    display: block;
    margin-bottom: 8px;
}

.arch-app {
    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
    color: white;
    font-size: 1.1em;
    padding: 20px 30px;
    min-width: 250px;
}

.arch-window {
    background: linear-gradient(135deg, #a8edea 0%, #74c0fc 100%);
    color: #1e3a8a;
    border: 2px solid #5a9fd4;
}

.arch-uo {
    background: linear-gradient(135deg, #ffeaa7 0%, #fdcb6e 100%);
    color: #2d3436;
    border: 2px solid #f39c12;
}

.arch-dw {
    background: linear-gradient(135deg, #b8e994 0%, #78e08f 100%);
    color: #0f5132;
    border: 2px solid #52c41a;
}

.arch-table {
    background: linear-gradient(135deg, #fbc2eb 0%, #e8a5c7 100%);
    color: #7d1935;
    border: 2px solid #c73866;
}

.arch-hidden {
    display: none;
}

.arch-toggle-btn {
    padding: 15px 20px;
    border-radius: 8px;
    text-align: center;
    font-weight: 500;
    font-size: 0.9em;
    min-width: 150px;
    border: 2px dashed #999;
    background: #f8f9fa;
    color: #555;
    cursor: pointer;
    transition: all 0.3s ease;
}

.arch-toggle-btn:hover {
    background: #e9ecef;
    border-color: #667eea;
    color: #667eea;
    transform: translateY(-2px);
    box-shadow: 0 3px 6px rgba(0, 0, 0, 0.1);
}

.arch-toggle-btn .arch-icon {
    display: inline;
    font-size: 1.2em;
    margin-right: 5px;
}

.arch-legend {
    margin-top: 30px;
    padding: 20px;
    background: #f8f9fa;
    border-radius: 8px;
    text-align: center;
}

.arch-legend h4 {
    color: #333;
    margin-bottom: 15px;
}

.legend-items {
    display: flex;
    flex-wrap: wrap;
    justify-content: center;
    gap: 20px;
}

.legend-item {
    display: flex;
    align-items: center;
    gap: 8px;
    font-size: 0.95em;
}

.legend-icon {
    display: inline-block;
    padding: 8px 12px;
    border-radius: 5px;
    font-size: 1.2em;
}

/* Table Detail Card */
.table-detail-card {
    background-color: #f9f9ff;
    border: 1px solid #e0e0e0;
    border-left: 4px solid #764ba2;
    border-radius: 6px;
    padding: 20px;
    margin: 15px 0;
    box-shadow: 0 1px 3px rgba(0, 0, 0, 0.1);
}

.table-name {
    color: #764ba2;
    font-size: 1.2em;
    margin-bottom: 10px;
}

.table-summary {
    color: #555;
    font-size: 0.95em;
    margin: 10px 0;
    padding: 8px;
    background-color: rgba(102, 126, 234, 0.05);
    border-radius: 4px;
}

.table-columns {
    margin-top: 15px;
}

.table-columns h6 {
    color: #764ba2;
    font-size: 1em;
    margin-bottom: 10px;
}

.column-table {
    width: 100%;
    border-collapse: collapse;
    margin-top: 10px;
    background-color: white;
    box-shadow: 0 1px 3px rgba(0, 0, 0, 0.1);
}

.column-table thead {
    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
    color: white;
}

.column-table th {
    padding: 12px;
    text-align: left;
    font-weight: 600;
    font-size: 0.9em;
}

.column-table td {
    padding: 10px 12px;
    border-bottom: 1px solid #e0e0e0;
}

.column-table tbody tr:hover {
    background-color: rgba(102, 126, 234, 0.05);
}

.column-table tbody tr:last-child td {
    border-bottom: none;
}

.column-table code {
    background-color: #f4f4f4;
    padding: 2px 6px;
    border-radius: 3px;
    font-size: 0.9em;
}

.table-description {
    margin-top: 12px;
    padding: 10px;
    background-color: rgba(118, 75, 162, 0.05);
    border-left: 3px solid #764ba2;
    font-size: 0.95em;
    color: #555;
}

footer {
    background: linear-gradient(135deg, #333 0%, #555 100%);
    color: white;
    text-align: center;
    padding: 25px;
    margin-top: 50px;
}

/* Back to Top Button */
.back-to-top {
    position: fixed;
    bottom: 30px;
    right: 30px;
    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
    color: white;
    width: 50px;
    height: 50px;
    border-radius: 50%;
    display: flex;
    align-items: center;
    justify-content: center;
    text-decoration: none;
    box-shadow: 0 4px 12px rgba(0, 0, 0, 0.2);
    transition: transform 0.3s, box-shadow 0.3s;
    font-size: 1.5em;
    z-index: 1000;
}

.back-to-top:hover {
    transform: translateY(-5px);
    box-shadow: 0 6px 16px rgba(0, 0, 0, 0.3);
}

/* Responsive Design */
@media (max-width: 1200px) {
    .toc-sidebar {
        width: 280px;
        min-width: 280px;
    }
    
    .hierarchy-container {
        grid-template-columns: 1fr;
    }
}

@media (max-width: 992px) {
    .layout-container {
        flex-direction: column;
    }
    
    .toc-sidebar {
        width: 100%;
        min-width: auto;
        position: relative;
        top: 0;
        height: auto;
        max-height: 400px;
        border-right: none;
        border-bottom: 3px solid #667eea;
    }
    
    .main-content {
        padding: 30px;
    }
}

@media (max-width: 768px) {
    header {
        padding: 20px;
    }
    
    header h1 {
        font-size: 1.8em;
    }
    
    .main-content {
        padding: 20px;
    }
    
    .toc-sidebar {
        padding: 20px;
    }
    
    .summary-grid {
        grid-template-columns: 1fr;
    }
    
    .back-to-top {
        width: 45px;
        height: 45px;
        bottom: 20px;
        right: 20px;
    }
    
    .column-table {
        font-size: 0.85em;
    }
    
    .column-table th,
    .column-table td {
        padding: 8px;
    }
}

/* Print Styles */
@media print {
    body {
        background-color: white;
    }
    
    .layout-container {
        flex-direction: column;
    }
    
    .toc-sidebar {
        position: relative;
        page-break-after: always;
        height: auto;
        max-height: none;
        width: 100%;
    }
    
    .object-card {
        page-break-inside: avoid;
    }
    
    .table-detail-card {
        page-break-inside: avoid;
    }
    
    .back-to-top {
        display: none;
    }
    
    header {
        background: #667eea;
        position: relative;
        print-color-adjust: exact;
        -webkit-print-color-adjust: exact;
    }
}
"""
        
        css_file = self.output_path / "documentation.css"
        with open(css_file, 'w', encoding='utf-8') as f:
            f.write(css_content)
