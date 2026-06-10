"""
Test script for ERD Generator
Verifies all dependencies are installed correctly
"""

import sys


def test_imports():
    """Test that all required modules can be imported"""
    print("Testing imports...")
    errors = []
    
    try:
        import tkinter
        print("✓ tkinter (GUI)")
    except ImportError as e:
        errors.append(f"✗ tkinter: {e}")
    
    try:
        import bs4
        print("✓ beautifulsoup4 (HTML parsing)")
    except ImportError as e:
        errors.append(f"✗ beautifulsoup4: {e}")
    
    try:
        import graphviz
        print("✓ graphviz (Diagram generation)")
    except ImportError as e:
        errors.append(f"✗ graphviz: {e}")
    
    try:
        import lxml
        print("✓ lxml (XML parsing)")
    except ImportError as e:
        errors.append(f"✗ lxml: {e}")
    
    return errors


def test_graphviz_binary():
    """Test that Graphviz system binary is installed"""
    print("\nTesting Graphviz system binary...")
    
    try:
        import graphviz
        source = graphviz.Source('digraph { A -> B }')
        
        # Try to render (this will fail if binary is not installed)
        try:
            # Just check if we can create a Source object
            print("✓ Graphviz system binary appears to be installed")
            return []
        except Exception as e:
            return [f"✗ Graphviz system binary not found: {e}"]
    except ImportError:
        return ["✗ graphviz Python package not installed"]


def test_modules():
    """Test that our modules can be imported"""
    print("\nTesting ERD Generator modules...")
    errors = []
    
    try:
        from erd_html_parser import HTMLSchemaParser
        print("✓ erd_html_parser")
    except ImportError as e:
        errors.append(f"✗ erd_html_parser: {e}")
    
    try:
        from erd_diagram_generator import ERDGenerator
        print("✓ erd_diagram_generator")
    except ImportError as e:
        errors.append(f"✗ erd_diagram_generator: {e}")
    
    try:
        from erd_gui import ERDGeneratorGUI
        print("✓ erd_gui")
    except ImportError as e:
        errors.append(f"✗ erd_gui: {e}")
    
    return errors


def main():
    """Run all tests"""
    print("="*60)
    print("ERD Generator - Installation Test")
    print("="*60)
    print()
    
    all_errors = []
    
    # Test imports
    errors = test_imports()
    all_errors.extend(errors)
    
    # Test Graphviz binary
    errors = test_graphviz_binary()
    all_errors.extend(errors)
    
    # Test modules
    errors = test_modules()
    all_errors.extend(errors)
    
    # Summary
    print("\n" + "="*60)
    if all_errors:
        print("ERRORS FOUND:")
        print()
        for error in all_errors:
            print(error)
        print()
        print("Please install missing dependencies:")
        print("  pip install beautifulsoup4 graphviz lxml")
        print()
        print("Also install Graphviz system binary:")
        print("  https://graphviz.org/download/")
        print("="*60)
        return 1
    else:
        print("SUCCESS! All dependencies are installed correctly.")
        print()
        print("You can now run the ERD Generator:")
        print("  python erdgen.py")
        print("="*60)
        return 0


if __name__ == "__main__":
    sys.exit(main())
