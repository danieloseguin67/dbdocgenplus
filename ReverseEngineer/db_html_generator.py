"""
Database HTML Documentation Generator
Generates professional HTML documentation from markdown with Mermaid support
"""

import os
import markdown
from pathlib import Path


class HTMLGenerator:
    """Generator for HTML and PDF documentation"""
    
    def __init__(self, markdown_file):
        """
        Initialize HTML generator
        
        Args:
            markdown_file: Path to markdown file
        """
        self.markdown_file = Path(markdown_file)
        self.output_dir = self.markdown_file.parent
    
    @staticmethod
    def check_pdf_support():
        """
        Check if PDF generation is supported on this system
        
        Returns:
            tuple: (bool: is_supported, str: message, str: method)
        """
        # First try pdfkit (wkhtmltopdf) - easier on Windows
        try:
            import pdfkit
            # Check if wkhtmltopdf is installed
            try:
                # Try to find wkhtmltopdf in common locations
                wkhtmltopdf_paths = [
                    r'C:\Program Files\wkhtmltopdf\bin\wkhtmltopdf.exe',
                    r'C:\Program Files (x86)\wkhtmltopdf\bin\wkhtmltopdf.exe',
                ]
                
                found = False
                for path in wkhtmltopdf_paths:
                    if os.path.exists(path):
                        found = True
                        break
                
                if found:
                    return (True, "PDF generation available (wkhtmltopdf)", "pdfkit")
                
                # Try default configuration
                try:
                    config = pdfkit.configuration()
                    return (True, "PDF generation available (wkhtmltopdf)", "pdfkit")
                except:
                    return (False, "pdfkit installed but wkhtmltopdf not found. Install from wkhtmltopdf.org", "none")
            except:
                return (False, "pdfkit installed but wkhtmltopdf not found. Install from wkhtmltopdf.org", "none")
        except ImportError:
            pass
        
        # Try WeasyPrint as fallback
        try:
            from weasyprint import HTML
            # Try to initialize WeasyPrint to check for GTK libraries
            try:
                # This will fail if GTK libraries are missing
                from weasyprint.text.ffi import ffi, pango, gobject_ref
                return (True, "PDF generation available (WeasyPrint)", "weasyprint")
            except OSError as e:
                if 'libpango' in str(e) or 'library' in str(e).lower():
                    return (False, "GTK libraries not installed. Use browser 'Print to PDF' instead.", "none")
                return (False, f"PDF generation unavailable: {str(e)}", "none")
            except Exception:
                # If we can't determine, assume it might work
                return (True, "PDF generation may be available (WeasyPrint)", "weasyprint")
        except ImportError:
            pass
        
        return (False, "No PDF library installed. Install pdfkit or weasyprint", "none")
    
    def generate_html(self):
        """Generate HTML from markdown"""
        # Read markdown content
        with open(self.markdown_file, 'r', encoding='utf-8') as f:
            markdown_content = f.read()
        
        # Generate HTML
        html_content = self._generate_html_content(markdown_content)
        
        # Save HTML file
        html_file = self.output_dir / f"{self.markdown_file.stem}.html"
        with open(html_file, 'w', encoding='utf-8') as f:
            f.write(html_content)
        
        return str(html_file)
    
    def generate_pdf(self):
        """Generate PDF from HTML using available method (pdfkit or weasyprint)"""
        # First generate HTML
        html_file = self.generate_html()
        pdf_file = self.output_dir / f"{self.markdown_file.stem}.pdf"
        
        # Try pdfkit first (easier on Windows)
        try:
            import pdfkit
            try:
                # Try to find wkhtmltopdf in common locations
                config = None
                wkhtmltopdf_paths = [
                    r'C:\Program Files\wkhtmltopdf\bin\wkhtmltopdf.exe',
                    r'C:\Program Files (x86)\wkhtmltopdf\bin\wkhtmltopdf.exe',
                ]
                
                for path in wkhtmltopdf_paths:
                    if os.path.exists(path):
                        config = pdfkit.configuration(wkhtmltopdf=path)
                        break
                
                # Configure pdfkit options for better output
                options = {
                    'enable-local-file-access': None,
                    'encoding': 'UTF-8',
                    'page-size': 'A4',
                    'margin-top': '20mm',
                    'margin-right': '20mm',
                    'margin-bottom': '20mm',
                    'margin-left': '20mm',
                    'enable-javascript': None,
                    'javascript-delay': 2000,  # Wait for Mermaid diagrams
                    'no-stop-slow-scripts': None
                }
                
                pdfkit.from_file(str(html_file), str(pdf_file), options=options, configuration=config)
                return str(pdf_file)
            except OSError as e:
                if 'No wkhtmltopdf' in str(e) or 'wkhtmltopdf' in str(e).lower():
                    raise RuntimeError(
                        "PDF generation failed: wkhtmltopdf is not installed.\n\n"
                        "EASY INSTALLATION:\n"
                        "1. Download wkhtmltopdf from: https://wkhtmltopdf.org/downloads.html\n"
                        "2. Run the installer (much easier than GTK libraries!)\n"
                        "3. Restart the application\n\n"
                        "OR install via Python: pip install pdfkit\n\n"
                        "ALTERNATIVE (No installation needed):\n"
                        "1. Open the generated HTML file in your browser\n"
                        "2. Press Ctrl+P (Print)\n"
                        "3. Select 'Save as PDF'\n\n"
                        "The HTML file has been generated successfully."
                    )
                raise
        except ImportError:
            pass  # Try WeasyPrint next
        
        # Try WeasyPrint as fallback
        try:
            from weasyprint import HTML
            try:
                HTML(filename=html_file).write_pdf(pdf_file)
                return str(pdf_file)
            except OSError as e:
                if 'libpango' in str(e) or 'library' in str(e).lower():
                    raise RuntimeError(
                        "PDF generation failed: GTK libraries are not properly installed.\n\n"
                        f"Error: {str(e)}\n\n"
                        "RECOMMENDED: Use wkhtmltopdf instead (easier to install):\n"
                        "1. Install: pip install pdfkit\n"
                        "2. Download wkhtmltopdf from: https://wkhtmltopdf.org/downloads.html\n"
                        "3. Run the installer\n\n"
                        "OR for WeasyPrint:\n"
                        "Download GTK3 from: https://github.com/tschoonj/GTK-for-Windows-Runtime-Environment-Installer/releases\n\n"
                        "EASIEST ALTERNATIVE:\n"
                        "1. Open the generated HTML file in your browser\n"
                        "2. Press Ctrl+P (Print)\n"
                        "3. Select 'Save as PDF'\n\n"
                        "The HTML file has been generated successfully."
                    )
                raise
        except ImportError:
            raise ImportError(
                "No PDF generation library installed.\n\n"
                "RECOMMENDED (Easy on Windows):\n"
                "1. Install: pip install pdfkit\n"
                "2. Download wkhtmltopdf from: https://wkhtmltopdf.org/downloads.html\n\n"
                "OR install WeasyPrint (requires GTK libraries):\n"
                "pip install weasyprint\n\n"
                "EASIEST ALTERNATIVE (No installation needed):\n"
                "Open the HTML file in your browser and use 'Print to PDF'"
            )
    
    def _generate_html_content(self, markdown_content):
        """Generate complete HTML document from markdown"""
        # Convert markdown to HTML with proper TOC configuration
        # Use attr_list to allow explicit IDs if needed
        md = markdown.Markdown(extensions=[
            'tables',
            'fenced_code',
            'codehilite',
            'toc',
            'attr_list'
        ], extension_configs={
            'toc': {
                'permalink': False,
                'toc_depth': '1-6',
                'baselevel': 1,
                'slugify': lambda value, separator: value.lower().replace(' ', separator),
                'separator': '-'
            }
        })
        body_html = md.convert(markdown_content)
        
        # Debug: print TOC structure and heading IDs
        import re
        heading_ids = re.findall(r'<h\d id="([^"]+)"', body_html)
        print(f"DEBUG: Found {len(heading_ids)} heading IDs")
        if heading_ids[:20]:
            print(f"DEBUG: First 20 heading IDs: {heading_ids[:20]}")
        
        # Generate complete HTML with styling
        html = f"""<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Database Documentation</title>
    <style>
        {self._get_css_styles()}
    </style>
    <!-- Mermaid for ER diagrams -->
    <script src="https://cdn.jsdelivr.net/npm/mermaid@10/dist/mermaid.min.js"></script>
    <script>
        mermaid.initialize({{ 
            startOnLoad: true,
            theme: 'default',
            securityLevel: 'loose'
        }});
        
        // Smooth scrolling and proper anchor positioning
        document.addEventListener('DOMContentLoaded', function() {{
            const contentDiv = document.querySelector('.content');
            console.log('Content div found:', !!contentDiv);
            
            // Handle all anchor links
            const allAnchors = document.querySelectorAll('a[href^="#"]');
            console.log('Total anchor links found:', allAnchors.length);
            
            allAnchors.forEach(anchor => {{
                anchor.addEventListener('click', function (e) {{
                    e.preventDefault();
                    const href = this.getAttribute('href');
                    const targetId = href.substring(1);
                    console.log('Clicked anchor with href:', href, 'Target ID:', targetId);
                    
                    // Try multiple methods to find the element
                    let targetElement = document.getElementById(targetId);
                    
                    // If getElementById fails, try querySelector
                    if (!targetElement) {{
                        targetElement = document.querySelector('[id="' + targetId + '"]');
                        if (targetElement) {{
                            console.log('Found via querySelector instead of getElementById');
                        }}
                    }}
                    
                    // If still not found, try finding by heading text match
                    if (!targetElement) {{
                        const headings = contentDiv.querySelectorAll('h1, h2, h3, h4, h5, h6');
                        for (let heading of headings) {{
                            const headingId = heading.getAttribute('id');
                            if (headingId === targetId) {{
                                targetElement = heading;
                                console.log('Found by iterating headings');
                                break;
                            }}
                        }}
                    }}
                    
                    console.log('Target element found:', !!targetElement);
                    
                    if (targetElement && contentDiv) {{
                        // Calculate position relative to content div
                        const targetPosition = targetElement.offsetTop - contentDiv.offsetTop;
                        console.log('Target position:', targetPosition, 'Element offsetTop:', targetElement.offsetTop, 'Content offsetTop:', contentDiv.offsetTop);
                        
                        // Scroll the content div
                        contentDiv.scrollTo({{
                            top: targetPosition - 80,  // 80px offset from top
                            behavior: 'smooth'
                        }});
                        
                        // Update URL hash without jumping
                        history.pushState(null, null, '#' + targetId);
                    }} else {{
                        console.error('Target element or content div not found. Target ID:', targetId, 'Element exists:', !!targetElement, 'Content div exists:', !!contentDiv);
                    }}
                }});
            }});
            
            // Handle initial hash on page load
            if (window.location.hash) {{
                setTimeout(() => {{
                    const targetElement = document.querySelector(window.location.hash);
                    if (targetElement && contentDiv) {{
                        const targetPosition = targetElement.offsetTop - contentDiv.offsetTop;
                        contentDiv.scrollTo({{
                            top: targetPosition - 80,
                            behavior: 'smooth'
                        }});
                    }}
                }}, 200);
            }}
        }});
    </script>
</head>
<body>
    <div class="container">
        <div class="sidebar">
            <!-- Search Box -->
            <div class="search-container">
                <input type="text" id="searchInput" placeholder="🔍 Search documentation..." />
                <div id="searchResults" class="search-results"></div>
                <div id="searchInfo" class="search-info"></div>
            </div>
            
            <div class="toc">
                <h2>Table of Contents</h2>
                {md.toc}
            </div>
        </div>
        <div class="content">
            {body_html}
        </div>
    </div>
    
    <script>
        // Search functionality
        let searchIndex = [];
        let currentSearchIndex = 0;
        let highlightedElements = [];
        
        // Build search index on page load
        document.addEventListener('DOMContentLoaded', function() {{
            buildSearchIndex();
            setupSearchHandlers();
        }});
        
        function buildSearchIndex() {{
            const content = document.querySelector('.content');
            const elements = content.querySelectorAll('h1, h2, h3, h4, h5, h6, p, td, li, code');
            
            elements.forEach((element, index) => {{
                const text = element.textContent.trim();
                if (text) {{
                    searchIndex.push({{
                        element: element,
                        text: text.toLowerCase(),
                        originalText: text
                    }});
                }}
            }});
        }}
        
        function setupSearchHandlers() {{
            const searchInput = document.getElementById('searchInput');
            
            // Search on input
            searchInput.addEventListener('input', debounce(performSearch, 300));
            
            // Ctrl+F to focus search
            document.addEventListener('keydown', function(e) {{
                if (e.ctrlKey && e.key === 'f') {{
                    e.preventDefault();
                    searchInput.focus();
                    searchInput.select();
                }}
                
                // ESC to clear search
                if (e.key === 'Escape' && document.activeElement === searchInput) {{
                    clearSearch();
                }}
                
                // Enter for next match
                if (e.key === 'Enter' && document.activeElement === searchInput) {{
                    e.preventDefault();
                    if (e.shiftKey) {{
                        navigateSearch(-1);
                    }} else {{
                        navigateSearch(1);
                    }}
                }}
                
                // F3 for next, Shift+F3 for previous
                if (e.key === 'F3') {{
                    e.preventDefault();
                    navigateSearch(e.shiftKey ? -1 : 1);
                }}
            }});
        }}
        
        function debounce(func, wait) {{
            let timeout;
            return function executedFunction(...args) {{
                const later = () => {{
                    clearTimeout(timeout);
                    func(...args);
                }};
                clearTimeout(timeout);
                timeout = setTimeout(later, wait);
            }};
        }}
        
        function performSearch() {{
            const searchTerm = document.getElementById('searchInput').value.trim().toLowerCase();
            const resultsDiv = document.getElementById('searchResults');
            const infoDiv = document.getElementById('searchInfo');
            
            // Clear previous highlights
            clearHighlights();
            resultsDiv.innerHTML = '';
            infoDiv.innerHTML = '';
            
            if (!searchTerm) {{
                return;
            }}
            
            // Find matches
            const matches = searchIndex.filter(item => item.text.includes(searchTerm));
            
            if (matches.length === 0) {{
                infoDiv.innerHTML = '<span style="color: #e74c3c;">No matches found</span>';
                return;
            }}
            
            // Highlight matches
            highlightedElements = matches;
            currentSearchIndex = 0;
            
            matches.forEach((match, index) => {{
                highlightText(match.element, searchTerm, index === 0);
            }});
            
            // Show match count and navigation
            infoDiv.innerHTML = `
                <div class="search-nav">
                    <span>${{matches.length}} match${{matches.length !== 1 ? 'es' : ''}}</span>
                    <button onclick="navigateSearch(-1)" title="Previous (Shift+Enter or Shift+F3)">↑</button>
                    <span id="currentMatch">1</span> / ${{matches.length}}
                    <button onclick="navigateSearch(1)" title="Next (Enter or F3)">↓</button>
                </div>
            `;
            
            // Scroll to first match
            scrollToMatch(0);
        }}
        
        function highlightText(element, searchTerm, isCurrent) {{
            const text = element.textContent;
            const lowerText = text.toLowerCase();
            const index = lowerText.indexOf(searchTerm.toLowerCase());
            
            if (index !== -1) {{
                const before = text.substring(0, index);
                const match = text.substring(index, index + searchTerm.length);
                const after = text.substring(index + searchTerm.length);
                
                const highlightClass = isCurrent ? 'highlight-current' : 'highlight';
                element.innerHTML = before + `<mark class="${{highlightClass}}">${{match}}</mark>` + highlightAfterText(after, searchTerm);
            }}
        }}
        
        function highlightAfterText(text, searchTerm) {{
            const lowerText = text.toLowerCase();
            const index = lowerText.indexOf(searchTerm.toLowerCase());
            
            if (index === -1) return text;
            
            const before = text.substring(0, index);
            const match = text.substring(index, index + searchTerm.length);
            const after = text.substring(index + searchTerm.length);
            
            return before + `<mark class="highlight">${{match}}</mark>` + highlightAfterText(after, searchTerm);
        }}
        
        function navigateSearch(direction) {{
            if (highlightedElements.length === 0) return;
            
            currentSearchIndex += direction;
            
            if (currentSearchIndex < 0) {{
                currentSearchIndex = highlightedElements.length - 1;
            }} else if (currentSearchIndex >= highlightedElements.length) {{
                currentSearchIndex = 0;
            }}
            
            scrollToMatch(currentSearchIndex);
            updateCurrentMatchDisplay();
        }}
        
        function scrollToMatch(index) {{
            if (highlightedElements.length === 0) return;
            
            const element = highlightedElements[index].element;
            const contentDiv = document.querySelector('.content');
            
            // Remove current highlight from all
            const allMarks = document.querySelectorAll('mark.highlight-current');
            allMarks.forEach(mark => {{
                mark.className = 'highlight';
            }});
            
            // Add current highlight
            const currentMark = element.querySelector('mark');
            if (currentMark) {{
                currentMark.className = 'highlight-current';
            }}
            
            // Scroll to element
            const targetPosition = element.offsetTop - contentDiv.offsetTop;
            contentDiv.scrollTo({{
                top: targetPosition - 100,
                behavior: 'smooth'
            }});
        }}
        
        function updateCurrentMatchDisplay() {{
            const display = document.getElementById('currentMatch');
            if (display) {{
                display.textContent = currentSearchIndex + 1;
            }}
        }}
        
        function clearHighlights() {{
            highlightedElements.forEach(item => {{
                item.element.innerHTML = item.element.textContent;
            }});
            highlightedElements = [];
            currentSearchIndex = 0;
        }}
        
        function clearSearch() {{
            document.getElementById('searchInput').value = '';
            clearHighlights();
            document.getElementById('searchResults').innerHTML = '';
            document.getElementById('searchInfo').innerHTML = '';
        }}
    </script>
</body>
</html>"""
        
        return html
    
    def _get_css_styles(self):
        """Get CSS styles for HTML document"""
        return """
* {
    margin: 0;
    padding: 0;
    box-sizing: border-box;
}

html {
    scroll-behavior: smooth;
}

body {
    font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
    line-height: 1.6;
    color: #333;
    background-color: #f5f5f5;
}

.container {
    display: flex;
    min-height: 100vh;
}

/* Sidebar styles */
.sidebar {
    width: 300px;
    background-color: #2c3e50;
    color: #ecf0f1;
    padding: 20px;
    position: fixed;
    height: 100vh;
    overflow-y: auto;
    left: 0;
    top: 0;
}

/* Search container styles */
.search-container {
    margin-bottom: 20px;
    padding-bottom: 20px;
    border-bottom: 2px solid #34495e;
}

#searchInput {
    width: 100%;
    padding: 10px;
    border: none;
    border-radius: 5px;
    font-size: 14px;
    background-color: #34495e;
    color: #ecf0f1;
    outline: none;
}

#searchInput::placeholder {
    color: #95a5a6;
}

#searchInput:focus {
    background-color: #415468;
    box-shadow: 0 0 0 2px #3498db;
}

.search-results {
    margin-top: 10px;
    max-height: 200px;
    overflow-y: auto;
}

.search-info {
    margin-top: 10px;
    color: #ecf0f1;
    font-size: 13px;
}

.search-nav {
    display: flex;
    align-items: center;
    gap: 8px;
    justify-content: space-between;
}

.search-nav button {
    background-color: #3498db;
    color: white;
    border: none;
    border-radius: 3px;
    padding: 4px 8px;
    cursor: pointer;
    font-size: 14px;
    transition: background-color 0.3s;
}

.search-nav button:hover {
    background-color: #2980b9;
}

.search-nav button:active {
    background-color: #21618c;
}

/* Highlight styles */
mark.highlight {
    background-color: #f39c12;
    color: #000;
    padding: 2px 4px;
    border-radius: 2px;
}

mark.highlight-current {
    background-color: #e74c3c;
    color: #fff;
    padding: 2px 4px;
    border-radius: 2px;
    font-weight: bold;
}

.toc {
    position: sticky;
    top: 20px;
}

.toc h2 {
    color: #3498db;
    margin-bottom: 20px;
    font-size: 1.5em;
    border-bottom: 2px solid #3498db;
    padding-bottom: 10px;
}

.toc ul {
    list-style: none;
}

.toc ul ul {
    margin-left: 15px;
}

.toc li {
    margin: 5px 0;
}

.toc a {
    color: #ecf0f1;
    text-decoration: none;
    display: block;
    padding: 5px 10px;
    border-radius: 4px;
    transition: background-color 0.3s;
}

.toc a:hover {
    background-color: #34495e;
}

/* Content styles */
.content {
    flex: 1;
    margin-left: 300px;
    padding: 40px;
    background-color: #fff;
    overflow-y: auto;
    height: 100vh;
}

h1, h2, h3, h4, h5, h6 {
    scroll-margin-top: 80px;
}

h1 {
    color: #2c3e50;
    margin-bottom: 20px;
    padding-bottom: 10px;
    border-bottom: 3px solid #3498db;
    font-size: 2.5em;
}

h2 {
    color: #34495e;
    margin-top: 40px;
    margin-bottom: 20px;
    padding-bottom: 10px;
    border-bottom: 2px solid #e0e0e0;
    font-size: 2em;
}

h3 {
    color: #2c3e50;
    margin-top: 30px;
    margin-bottom: 15px;
    font-size: 1.5em;
}

h4 {
    color: #34495e;
    margin-top: 20px;
    margin-bottom: 10px;
    font-size: 1.2em;
}

p {
    margin-bottom: 15px;
}

/* Table styles */
table {
    width: 100%;
    border-collapse: collapse;
    margin: 20px 0;
    background-color: #fff;
    box-shadow: 0 2px 4px rgba(0,0,0,0.1);
}

th {
    background-color: #3498db;
    color: white;
    padding: 12px;
    text-align: left;
    font-weight: 600;
}

td {
    padding: 10px 12px;
    border-bottom: 1px solid #e0e0e0;
}

tr:hover {
    background-color: #f8f9fa;
}

tr:last-child td {
    border-bottom: none;
}

/* Code styles */
code {
    background-color: #f4f4f4;
    padding: 2px 6px;
    border-radius: 3px;
    font-family: 'Courier New', monospace;
    font-size: 0.9em;
    color: #e74c3c;
}

pre {
    background-color: #2c3e50;
    color: #ecf0f1;
    padding: 15px;
    border-radius: 5px;
    overflow-x: auto;
    margin: 20px 0;
}

pre code {
    background-color: transparent;
    color: #ecf0f1;
    padding: 0;
}

/* Mermaid diagram styles */
.mermaid {
    background-color: #fff;
    padding: 20px;
    border-radius: 5px;
    margin: 20px 0;
    text-align: center;
}

/* List styles */
ul, ol {
    margin-left: 30px;
    margin-bottom: 15px;
}

li {
    margin-bottom: 8px;
}

/* Horizontal rule */
hr {
    border: none;
    border-top: 2px solid #e0e0e0;
    margin: 30px 0;
}

/* Links */
a {
    color: #3498db;
    text-decoration: none;
}

a:hover {
    text-decoration: underline;
}

/* Strong and emphasis */
strong {
    color: #2c3e50;
    font-weight: 600;
}

em {
    font-style: italic;
}

/* Blockquote */
blockquote {
    border-left: 4px solid #3498db;
    padding-left: 20px;
    margin: 20px 0;
    color: #555;
    font-style: italic;
}

/* Print styles */
@media print {
    .sidebar {
        display: none;
    }
    
    .content {
        margin-left: 0;
    }
    
    body {
        background-color: white;
    }
}

/* Responsive design */
@media (max-width: 768px) {
    .container {
        flex-direction: column;
    }
    
    .sidebar {
        position: relative;
        width: 100%;
        height: auto;
    }
    
    .content {
        margin-left: 0;
        padding: 20px;
    }
}

/* Badge styles for PK/FK indicators */
.badge {
    display: inline-block;
    padding: 2px 8px;
    border-radius: 3px;
    font-size: 0.85em;
    font-weight: 600;
    margin-right: 5px;
}

.badge-pk {
    background-color: #f39c12;
    color: white;
}

.badge-fk {
    background-color: #3498db;
    color: white;
}

/* Statistics section */
.stats {
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
    gap: 20px;
    margin: 30px 0;
}

.stat-card {
    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
    color: white;
    padding: 20px;
    border-radius: 8px;
    box-shadow: 0 4px 6px rgba(0,0,0,0.1);
}

.stat-card h3 {
    color: white;
    margin: 0;
    font-size: 1.1em;
}

.stat-card p {
    font-size: 2em;
    font-weight: bold;
    margin: 10px 0 0 0;
}
"""
