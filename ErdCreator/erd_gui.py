"""
ERD Generator - GUI Application
Graphical interface for generating ERD diagrams from database documentation HTML files
"""

import tkinter as tk
from tkinter import ttk, filedialog, messagebox, scrolledtext
import os
from pathlib import Path
import threading
import traceback

from erd_html_parser import HTMLSchemaParser
from erd_diagram_generator import ERDGenerator


class ERDGeneratorGUI:
    """GUI application for ERD generation"""
    
    VERSION = "1.0.0"
    AUTHOR = "Database Documentation Tools"
    DESCRIPTION = "Generate Entity Relationship Diagrams from database documentation HTML files"
    
    def __init__(self, root):
        """Initialize the GUI"""
        self.root = root
        self.root.title("ERD Generator")
        self.root.geometry("700x550")
        self.root.resizable(True, True)
        
        # Variables
        self.input_file = tk.StringVar()
        self.output_format = tk.StringVar(value="PNG")
        self.output_file = tk.StringVar()
        self.color_scheme = tk.StringVar(value="Blue")
        self.selected_tables = None  # Will store list of selected table names
        
        # Create UI
        self._create_menu()
        self._create_widgets()
        
        # Center window
        self._center_window()
    
    def _create_menu(self):
        """Create menu bar"""
        menubar = tk.Menu(self.root)
        self.root.config(menu=menubar)
        
        # File menu
        file_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="File", menu=file_menu)
        file_menu.add_command(label="Select Input File...", command=self.browse_input)
        file_menu.add_command(label="Select Output Location...", command=self.browse_output)
        file_menu.add_separator()
        file_menu.add_command(label="Exit", command=self.exit_app)
        
        # Help menu
        help_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="Help", menu=help_menu)
        help_menu.add_command(label="About", command=self.show_about)
    
    def _create_widgets(self):
        """Create GUI widgets"""
        # Main frame with padding
        main_frame = ttk.Frame(self.root, padding="10")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # Configure grid weights
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)
        main_frame.columnconfigure(1, weight=1)
        
        # Title
        title_label = ttk.Label(main_frame, text="ERD Generator", font=('Arial', 16, 'bold'))
        title_label.grid(row=0, column=0, columnspan=3, pady=(0, 10))
        
        subtitle_label = ttk.Label(main_frame, text="Generate ERD diagrams from database documentation", 
                                   font=('Arial', 9))
        subtitle_label.grid(row=1, column=0, columnspan=3, pady=(0, 20))
        
        # Input file selection
        row = 2
        ttk.Label(main_frame, text="Input HTML File:", font=('Arial', 10, 'bold')).grid(
            row=row, column=0, sticky=tk.W, pady=5
        )
        
        row += 1
        input_entry = ttk.Entry(main_frame, textvariable=self.input_file, width=50)
        input_entry.grid(row=row, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=5)
        
        browse_btn = ttk.Button(main_frame, text="Browse...", command=self.browse_input)
        browse_btn.grid(row=row, column=2, padx=(5, 0), pady=5)
        
        # Output format selection
        row += 1
        ttk.Label(main_frame, text="Output Format:", font=('Arial', 10, 'bold')).grid(
            row=row, column=0, sticky=tk.W, pady=(15, 5)
        )
        
        row += 1
        format_frame = ttk.Frame(main_frame)
        format_frame.grid(row=row, column=0, columnspan=3, sticky=(tk.W, tk.E), pady=5)
        
        formats = ["PNG", "SVG", "PDF", "DRAWIO", "Lucidchart", "Microsoft Visio"]
        self.format_combo = ttk.Combobox(format_frame, textvariable=self.output_format, 
                                    values=formats, state='readonly', width=20)
        self.format_combo.grid(row=0, column=0, sticky=tk.W)
        self.format_combo.current(0)
        self.format_combo.bind('<<ComboboxSelected>>', self.on_format_changed)
        
        # Format description
        format_desc = ttk.Label(format_frame, text="Select the desired output format for the ERD diagram",
                               font=('Arial', 8), foreground='gray')
        format_desc.grid(row=0, column=1, padx=(10, 0), sticky=tk.W)
        
        # Color scheme selection (initially hidden)
        row += 1
        self.color_scheme_label = ttk.Label(main_frame, text="Color Scheme:", font=('Arial', 10, 'bold'))
        self.color_scheme_label.grid(row=row, column=0, sticky=tk.W, pady=(15, 5))
        self.color_scheme_label.grid_remove()  # Hide initially
        
        row += 1
        color_frame = ttk.Frame(main_frame)
        color_frame.grid(row=row, column=0, columnspan=3, sticky=(tk.W, tk.E), pady=5)
        self.color_frame = color_frame
        color_frame.grid_remove()  # Hide initially
        
        color_schemes = ["Blue", "Green", "Orange", "Purple", "Red", "Teal", "Gray", "Pastel Blue", "Pastel Green", "Dark"]
        self.color_combo = ttk.Combobox(color_frame, textvariable=self.color_scheme,
                                        values=color_schemes, state='readonly', width=20)
        self.color_combo.grid(row=0, column=0, sticky=tk.W)
        self.color_combo.current(0)
        
        # Color scheme description
        color_desc = ttk.Label(color_frame, text="Choose a color scheme for table headers",
                               font=('Arial', 8), foreground='gray')
        color_desc.grid(row=0, column=1, padx=(10, 0), sticky=tk.W)
        
        # Output file selection
        row += 1
        ttk.Label(main_frame, text="Output Location:", font=('Arial', 10, 'bold')).grid(
            row=row, column=0, sticky=tk.W, pady=(15, 5)
        )
        
        row += 1
        output_entry = ttk.Entry(main_frame, textvariable=self.output_file, width=50)
        output_entry.grid(row=row, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=5)
        
        output_browse_btn = ttk.Button(main_frame, text="Browse...", command=self.browse_output)
        output_browse_btn.grid(row=row, column=2, padx=(5, 0), pady=5)
        
        # Progress/Status area
        row += 1
        ttk.Label(main_frame, text="Status:", font=('Arial', 10, 'bold')).grid(
            row=row, column=0, sticky=tk.W, pady=(15, 5)
        )
        
        row += 1
        self.status_text = scrolledtext.ScrolledText(main_frame, height=8, width=60, 
                                                     state='disabled', wrap=tk.WORD)
        self.status_text.grid(row=row, column=0, columnspan=3, sticky=(tk.W, tk.E, tk.N, tk.S), pady=5)
        main_frame.rowconfigure(row, weight=1)
        
        # Buttons frame
        row += 1
        button_frame = ttk.Frame(main_frame)
        button_frame.grid(row=row, column=0, columnspan=3, pady=(15, 0))
        
        self.generate_btn = ttk.Button(button_frame, text="Generate ERD", 
                                       command=self.generate_erd, width=20)
        self.generate_btn.pack(side=tk.LEFT, padx=5)
        
        clear_btn = ttk.Button(button_frame, text="Clear Log", 
                              command=self.clear_log, width=15)
        clear_btn.pack(side=tk.LEFT, padx=5)
        
        exit_btn = ttk.Button(button_frame, text="Exit", 
                             command=self.exit_app, width=15)
        exit_btn.pack(side=tk.LEFT, padx=5)
        
        # Initial status message
        self.log_message("Welcome to ERD Generator!")
        self.log_message("Please select an input HTML file to begin.")
    
    def _center_window(self):
        """Center the window on the screen"""
        self.root.update_idletasks()
        width = self.root.winfo_width()
        height = self.root.winfo_height()
        x = (self.root.winfo_screenwidth() // 2) - (width // 2)
        y = (self.root.winfo_screenheight() // 2) - (height // 2)
        self.root.geometry(f'{width}x{height}+{x}+{y}')
    
    def on_format_changed(self, event=None):
        """Handle format selection change"""
        format_lower = self.output_format.get().lower()
        
        # Show/hide color scheme selector for DRAWIO format
        if format_lower == 'drawio':
            self.color_scheme_label.grid()
            self.color_frame.grid()
        else:
            self.color_scheme_label.grid_remove()
            self.color_frame.grid_remove()
    
    def browse_input(self):
        """Browse for input HTML file"""
        filename = filedialog.askopenfilename(
            title="Select Database Documentation HTML File",
            filetypes=[
                ("HTML files", "*.html"),
                ("All files", "*.*")
            ]
        )
        
        if filename:
            self.input_file.set(filename)
            self.log_message(f"Selected input file: {os.path.basename(filename)}")
            
            # Parse HTML and show table selection
            try:
                self.log_message("Parsing HTML file...")
                parser = HTMLSchemaParser(filename)
                schema_data = parser.parse()
                
                num_tables = len(schema_data.get('tables', []))
                self.log_message(f"Found {num_tables} tables")
                
                if num_tables == 0:
                    messagebox.showwarning(
                        "Warning", 
                        "No tables found in the HTML file. Please check the file format."
                    )
                    self.log_message("ERROR: No tables found in HTML file")
                    self.input_file.set("")
                    return
                
                # Show table selection dialog
                self.log_message("Please select tables for the ERD...")
                selected_tables = self._show_table_selection_dialog(schema_data.get('tables', []))
                
                if selected_tables is None:
                    self.log_message("Table selection cancelled")
                    self.input_file.set("")
                    return
                
                if len(selected_tables) == 0:
                    messagebox.showwarning(
                        "Warning", 
                        "No tables selected. Please select at least one table."
                    )
                    self.log_message("ERROR: No tables selected")
                    self.input_file.set("")
                    return
                
                # Store selected tables
                self.selected_tables = selected_tables
                self.log_message(f"Selected {len(selected_tables)} tables: {', '.join(selected_tables[:5])}{('...' if len(selected_tables) > 5 else '')}")
                
            except Exception as e:
                messagebox.showerror("Error", f"Error parsing HTML file: {str(e)}")
                self.log_message(f"ERROR: {str(e)}")
                self.input_file.set("")
                return
            
            # Auto-suggest output filename (always update when input file changes)
            input_path = Path(filename)
            output_dir = input_path.parent
            output_name = f"{input_path.stem}_erd"
            self.output_file.set(str(output_dir / output_name))
    
    def browse_output(self):
        """Browse for output file location"""
        format_lower = self.output_format.get().lower()
        
        # Determine file extension
        if format_lower == 'png':
            ext = '.png'
            filetypes = [("PNG files", "*.png")]
        elif format_lower == 'svg':
            ext = '.svg'
            filetypes = [("SVG files", "*.svg")]
        elif format_lower == 'pdf':
            ext = '.pdf'
            filetypes = [("PDF files", "*.pdf")]
        elif format_lower == 'drawio':
            ext = '.drawio'
            filetypes = [("Draw.io files", "*.drawio")]
        else:  # lucidchart or visio
            ext = '.svg'
            filetypes = [("SVG files", "*.svg")]
        
        filetypes.append(("All files", "*.*"))
        
        filename = filedialog.asksaveasfilename(
            title="Save ERD Diagram As",
            defaultextension=ext,
            filetypes=filetypes
        )
        
        if filename:
            self.output_file.set(filename)
            self.log_message(f"Output location: {os.path.basename(filename)}")
    
    def log_message(self, message):
        """Add message to status log"""
        self.status_text.configure(state='normal')
        self.status_text.insert(tk.END, f"{message}\n")
        self.status_text.see(tk.END)
        self.status_text.configure(state='disabled')
        self.root.update_idletasks()
    
    def clear_log(self):
        """Clear the status log"""
        self.status_text.configure(state='normal')
        self.status_text.delete(1.0, tk.END)
        self.status_text.configure(state='disabled')
    
    def generate_erd(self):
        """Generate ERD diagram"""
        # Validate inputs
        if not self.input_file.get():
            messagebox.showerror("Error", "Please select an input HTML file.")
            return
        
        if not os.path.exists(self.input_file.get()):
            messagebox.showerror("Error", "Input file does not exist.")
            return
        
        if not self.output_file.get():
            messagebox.showerror("Error", "Please specify an output location.")
            return
        
        # Disable generate button during processing
        self.generate_btn.configure(state='disabled')
        
        # Run generation in a separate thread to keep UI responsive
        thread = threading.Thread(target=self._generate_erd_thread)
        thread.daemon = True
        thread.start()
    
    def _generate_erd_thread(self):
        """Thread function for ERD generation"""
        try:
            self.log_message("\n" + "="*50)
            self.log_message("Starting ERD generation...")
            
            # Parse HTML file
            self.log_message("Parsing HTML file...")
            parser = HTMLSchemaParser(self.input_file.get())
            schema_data = parser.parse()
            
            num_tables = len(schema_data.get('tables', []))
            num_relationships = len(schema_data.get('relationships', []))
            
            self.log_message(f"Found {num_tables} tables and {num_relationships} relationships")
            
            if num_tables == 0:
                self.root.after(0, lambda: messagebox.showwarning(
                    "Warning", 
                    "No tables found in the HTML file. Please check the file format."
                ))
                self.log_message("ERROR: No tables found in HTML file")
                return
            
            # Use pre-selected tables
            if self.selected_tables:
                self.log_message(f"Using {len(self.selected_tables)} pre-selected tables")
                schema_data = self._filter_schema_data(schema_data, self.selected_tables)
            else:
                # Fallback: use all tables if no selection was made
                self.log_message("No table selection found, using all tables")
                self.selected_tables = [t['name'] for t in schema_data.get('tables', [])]
            
            # Generate ERD
            self.log_message(f"Generating {self.output_format.get()} diagram...")
            
            # Add color scheme info for Draw.io
            if self.output_format.get().upper() == 'DRAWIO':
                self.log_message(f"Using color scheme: {self.color_scheme.get()}")
            
            generator = ERDGenerator(schema_data)
            
            # Pass color scheme for Draw.io format
            kwargs = {'format': self.output_format.get().lower()}
            if self.output_format.get().lower() == 'drawio':
                kwargs['color_scheme'] = self.color_scheme.get()
            
            output_file = generator.generate(
                self.output_file.get(),
                **kwargs
            )
            
            self.log_message(f"SUCCESS! Diagram saved to: {output_file}")
            self.log_message("="*50)
            
            # Show success message
            self.root.after(0, lambda: messagebox.showinfo(
                "Success", 
                f"ERD diagram generated successfully!\n\nOutput: {output_file}"
            ))
            
            # Ask if user wants to open the file
            if self.output_format.get().upper() in ['PNG', 'SVG', 'PDF']:
                result = messagebox.askyesno(
                    "Open File?",
                    "Would you like to open the generated diagram?"
                )
                if result:
                    try:
                        os.startfile(output_file)
                    except Exception as e:
                        self.log_message(f"Could not open file: {str(e)}")
            
        except Exception as e:
            error_msg = f"Error: {str(e)}"
            self.log_message(f"\nERROR: {error_msg}")
            self.log_message("\nStack trace:")
            self.log_message(traceback.format_exc())
            
            self.root.after(0, lambda: messagebox.showerror("Error", error_msg))
        
        finally:
            # Re-enable generate button
            self.root.after(0, lambda: self.generate_btn.configure(state='normal'))
    
    def show_about(self):
        """Show about dialog"""
        about_text = f"""ERD Generator

Version: {self.VERSION}
Author: {self.AUTHOR}

{self.DESCRIPTION}

This tool generates Entity Relationship Diagrams from database 
documentation HTML files created by dbdocgen.py.

Supported output formats:
• PNG - Portable Network Graphics (raster)
• SVG - Scalable Vector Graphics (vector)
• PDF - Portable Document Format
• Draw.io - XML format for Draw.io
• Lucidchart - SVG format for import
• Microsoft Visio - SVG format for import

Requirements:
• Python 3.7+
• beautifulsoup4
• graphviz (Python package and system binary)

For more information, visit:
https://github.com/yourusername/erdgenerator
"""
        
        # Create about dialog
        about_window = tk.Toplevel(self.root)
        about_window.title("About ERD Generator")
        about_window.geometry("500x450")
        about_window.resizable(False, False)
        
        # Center the about window
        about_window.transient(self.root)
        about_window.grab_set()
        
        # Content
        frame = ttk.Frame(about_window, padding="20")
        frame.pack(fill=tk.BOTH, expand=True)
        
        text_widget = scrolledtext.ScrolledText(frame, wrap=tk.WORD, width=60, height=20)
        text_widget.pack(fill=tk.BOTH, expand=True)
        text_widget.insert(1.0, about_text)
        text_widget.configure(state='disabled')
        
        # OK button
        ok_btn = ttk.Button(about_window, text="OK", command=about_window.destroy, width=10)
        ok_btn.pack(pady=10)
        
        # Center about window
        about_window.update_idletasks()
        x = (about_window.winfo_screenwidth() // 2) - (about_window.winfo_width() // 2)
        y = (about_window.winfo_screenheight() // 2) - (about_window.winfo_height() // 2)
        about_window.geometry(f'+{x}+{y}')
    
    def _show_table_selection_dialog(self, tables):
        """Show dialog for table selection"""
        selected_tables = []
        dialog_result = {'cancelled': False}
        
        def on_ok():
            # Get selected tables
            for i, var in enumerate(table_vars):
                if var.get():
                    selected_tables.append(tables[i]['name'])
            dialog.destroy()
        
        def on_cancel():
            dialog_result['cancelled'] = True
            dialog.destroy()
        
        def on_select_all():
            for var in table_vars:
                var.set(True)
        
        def on_deselect_all():
            for var in table_vars:
                var.set(False)
        
        # Create dialog
        dialog = tk.Toplevel(self.root)
        dialog.title("Select Tables for ERD")
        dialog.geometry("500x600")
        dialog.transient(self.root)
        dialog.grab_set()
        
        # Main frame
        main_frame = ttk.Frame(dialog, padding="10")
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        # Title
        title_label = ttk.Label(main_frame, text="Select Tables to Include in ERD", 
                               font=('Arial', 12, 'bold'))
        title_label.pack(pady=(0, 10))
        
        info_label = ttk.Label(main_frame, 
                              text=f"Found {len(tables)} tables. Select which tables to include:",
                              font=('Arial', 9))
        info_label.pack(pady=(0, 10))
        
        # Button frame for select/deselect all
        btn_frame = ttk.Frame(main_frame)
        btn_frame.pack(fill=tk.X, pady=(0, 10))
        
        select_all_btn = ttk.Button(btn_frame, text="Select All", command=on_select_all)
        select_all_btn.pack(side=tk.LEFT, padx=5)
        
        deselect_all_btn = ttk.Button(btn_frame, text="Deselect All", command=on_deselect_all)
        deselect_all_btn.pack(side=tk.LEFT, padx=5)
        
        # Scrollable frame for checkboxes
        canvas = tk.Canvas(main_frame, highlightthickness=0)
        scrollbar = ttk.Scrollbar(main_frame, orient="vertical", command=canvas.yview)
        scrollable_frame = ttk.Frame(canvas)
        
        scrollable_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )
        
        canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)
        
        # Create checkboxes for each table
        table_vars = []
        for table in tables:
            var = tk.BooleanVar(value=True)  # Default to all selected
            table_vars.append(var)
            
            cb = ttk.Checkbutton(scrollable_frame, text=table['name'], variable=var)
            cb.pack(anchor=tk.W, padx=10, pady=2)
        
        canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        # Button frame
        bottom_frame = ttk.Frame(main_frame)
        bottom_frame.pack(fill=tk.X, pady=(10, 0))
        
        ok_btn = ttk.Button(bottom_frame, text="OK", command=on_ok, width=15)
        ok_btn.pack(side=tk.LEFT, padx=5)
        
        cancel_btn = ttk.Button(bottom_frame, text="Cancel", command=on_cancel, width=15)
        cancel_btn.pack(side=tk.LEFT, padx=5)
        
        # Center dialog
        dialog.update_idletasks()
        x = (dialog.winfo_screenwidth() // 2) - (dialog.winfo_width() // 2)
        y = (dialog.winfo_screenheight() // 2) - (dialog.winfo_height() // 2)
        dialog.geometry(f'+{x}+{y}')
        
        # Wait for dialog to close
        self.root.wait_window(dialog)
        
        if dialog_result['cancelled']:
            return None
        
        return selected_tables
    
    def _filter_schema_data(self, schema_data, selected_table_names):
        """Filter schema data to only include selected tables and their relationships"""
        selected_set = set(selected_table_names)
        
        # Filter tables
        filtered_tables = [t for t in schema_data.get('tables', []) if t['name'] in selected_set]
        
        # Filter relationships - only keep relationships where both tables are selected
        filtered_relationships = [
            r for r in schema_data.get('relationships', [])
            if r['from_table'] in selected_set and r['to_table'] in selected_set
        ]
        
        return {
            'tables': filtered_tables,
            'relationships': filtered_relationships
        }
    
    def exit_app(self):
        """Exit the application"""
        if messagebox.askokcancel("Exit", "Are you sure you want to exit?"):
            self.root.quit()


def main():
    """Main entry point"""
    root = tk.Tk()
    app = ERDGeneratorGUI(root)
    root.mainloop()


if __name__ == "__main__":
    main()
