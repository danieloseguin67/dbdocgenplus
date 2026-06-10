"""
Database Documentation Generator
Generates comprehensive documentation from database schemas
Supports PostgreSQL, Informix, Oracle, SQL Server, and Sybase
"""

import os
import sys
import tkinter as tk
from tkinter import filedialog, ttk, messagebox
from pathlib import Path
from db_parser import DatabaseParser
from db_doc_generator import DatabaseDocGenerator
from db_html_generator import HTMLGenerator


class DBDocGenApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Database Documentation Generator")
        self.root.geometry("750x850")
        self.root.resizable(True, True)
        
        # Database connection variables
        self.db_type = tk.StringVar(value="postgresql")
        self.db_host = tk.StringVar(value="localhost")
        self.db_port = tk.StringVar()
        self.db_name = tk.StringVar()
        self.db_username = tk.StringVar()
        self.db_password = tk.StringVar()
        self.db_schema = tk.StringVar()
        self.use_windows_auth = tk.BooleanVar(value=False)
        self.sqlserver_driver = tk.StringVar(value="17")  # Default to driver 17
        
        # Dataverse-specific connection variables
        self.dataverse_env_url = tk.StringVar()  # e.g., https://yourorg.crm.dynamics.com
        self.dataverse_client_id = tk.StringVar()
        self.dataverse_client_secret = tk.StringVar()
        self.dataverse_tenant_id = tk.StringVar()
        self.dataverse_table_limit = tk.StringVar(value="0")  # 0 means process all tables
        
        # Output options
        self.output_path = tk.StringVar()
        self.export_html = tk.BooleanVar(value=True)
        self.export_pdf = tk.BooleanVar(value=False)
        
        # Documentation options
        self.include_tables = tk.BooleanVar(value=True)
        self.include_views = tk.BooleanVar(value=True)
        self.include_indexes = tk.BooleanVar(value=True)
        self.include_constraints = tk.BooleanVar(value=True)
        self.include_relationships = tk.BooleanVar(value=True)
        self.include_er_diagram = tk.BooleanVar(value=True)
        
        self.setup_ui()
        self.update_default_port()
    
    def setup_ui(self):
        """Setup the user interface"""
        # Main frame with scrollbar
        canvas = tk.Canvas(self.root)
        scrollbar = ttk.Scrollbar(self.root, orient="vertical", command=canvas.yview)
        scrollable_frame = ttk.Frame(canvas)
        
        scrollable_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )
        
        canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)
        
        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        
        # Title
        title_label = ttk.Label(
            scrollable_frame,
            text="Database Documentation Generator",
            font=("Arial", 16, "bold")
        )
        title_label.grid(row=0, column=0, columnspan=3, pady=10)
        
        # Database Type Selection
        db_type_frame = ttk.LabelFrame(scrollable_frame, text="Database Type", padding=10)
        db_type_frame.grid(row=1, column=0, columnspan=3, padx=10, pady=5, sticky="ew")
        
        db_types = [
            ("PostgreSQL", "postgresql"),
            ("SQL Server", "sqlserver"),
            ("Oracle", "oracle"),
            ("Informix", "informix"),
            ("Sybase", "sybase"),
            ("Dataverse", "dataverse")
        ]
        
        for i, (text, value) in enumerate(db_types):
            row = i // 3  # 3 items per row
            col = i % 3
            ttk.Radiobutton(
                db_type_frame,
                text=text,
                variable=self.db_type,
                value=value,
                command=self.update_db_type_fields
            ).grid(row=row, column=col, padx=10, pady=5)
        
        # Connection Details
        conn_frame = ttk.LabelFrame(scrollable_frame, text="Connection Details", padding=10)
        conn_frame.grid(row=2, column=0, columnspan=3, padx=10, pady=5, sticky="ew")
        
        # Dataverse Environment URL (visible only for Dataverse)
        self.dataverse_url_label = ttk.Label(conn_frame, text="Environment URL:")
        self.dataverse_url_entry = ttk.Entry(conn_frame, textvariable=self.dataverse_env_url, width=40)
        
        # Host
        self.host_label = ttk.Label(conn_frame, text="Host:")
        self.host_label.grid(row=0, column=0, sticky="w", pady=5)
        self.host_entry = ttk.Entry(conn_frame, textvariable=self.db_host, width=40)
        self.host_entry.grid(row=0, column=1, columnspan=2, sticky="ew", pady=5, padx=5)
        
        # Port
        self.port_label = ttk.Label(conn_frame, text="Port:")
        self.port_label.grid(row=1, column=0, sticky="w", pady=5)
        self.port_entry = ttk.Entry(conn_frame, textvariable=self.db_port, width=40)
        self.port_entry.grid(row=1, column=1, columnspan=2, sticky="ew", pady=5, padx=5)
        
        # Database Name
        self.database_label = ttk.Label(conn_frame, text="Database:")
        self.database_label.grid(row=2, column=0, sticky="w", pady=5)
        self.database_entry = ttk.Entry(conn_frame, textvariable=self.db_name, width=40)
        self.database_entry.grid(row=2, column=1, columnspan=2, sticky="ew", pady=5, padx=5)
        
        # Schema (optional, mainly for PostgreSQL and Oracle)
        self.schema_label = ttk.Label(conn_frame, text="Schema (optional):")
        self.schema_label.grid(row=3, column=0, sticky="w", pady=5)
        self.schema_entry = ttk.Entry(conn_frame, textvariable=self.db_schema, width=40)
        self.schema_entry.grid(row=3, column=1, columnspan=2, sticky="ew", pady=5, padx=5)
        
        # Username (or Client ID for Dataverse)
        self.username_label = ttk.Label(conn_frame, text="Username:")
        self.username_label.grid(row=4, column=0, sticky="w", pady=5)
        self.username_entry = ttk.Entry(conn_frame, textvariable=self.db_username, width=40)
        self.username_entry.grid(row=4, column=1, columnspan=2, sticky="ew", pady=5, padx=5)
        
        # Dataverse Client ID
        self.dataverse_client_id_label = ttk.Label(conn_frame, text="Client ID:")
        self.dataverse_client_id_entry = ttk.Entry(conn_frame, textvariable=self.dataverse_client_id, width=40)
        
        # Password (or Client Secret for Dataverse)
        self.password_label = ttk.Label(conn_frame, text="Password:")
        self.password_label.grid(row=5, column=0, sticky="w", pady=5)
        self.password_entry = ttk.Entry(conn_frame, textvariable=self.db_password, width=40, show="*")
        self.password_entry.grid(row=5, column=1, columnspan=2, sticky="ew", pady=5, padx=5)
        
        # Dataverse Client Secret
        self.dataverse_client_secret_label = ttk.Label(conn_frame, text="Client Secret:")
        self.dataverse_client_secret_entry = ttk.Entry(conn_frame, textvariable=self.dataverse_client_secret, width=40, show="*")
        
        # Dataverse Tenant ID
        self.dataverse_tenant_id_label = ttk.Label(conn_frame, text="Tenant ID:")
        self.dataverse_tenant_id_entry = ttk.Entry(conn_frame, textvariable=self.dataverse_tenant_id, width=40)
        
        # Windows Authentication (SQL Server only)
        ttk.Checkbutton(
            conn_frame,
            text="Use Windows Authentication (SQL Server only)",
            variable=self.use_windows_auth,
            command=self.toggle_windows_auth
        ).grid(row=6, column=0, columnspan=3, sticky="w", pady=5)
        
        # SQL Server Driver Version (SQL Server only)
        self.driver_frame = ttk.Frame(conn_frame)
        self.driver_frame.grid(row=7, column=0, columnspan=3, sticky="w", pady=5)
        ttk.Label(self.driver_frame, text="SQL Server Driver (SQL Server only):").pack(side="left", padx=5)
        ttk.Radiobutton(self.driver_frame, text="Driver 13", variable=self.sqlserver_driver, value="13").pack(side="left", padx=5)
        ttk.Radiobutton(self.driver_frame, text="Driver 17", variable=self.sqlserver_driver, value="17").pack(side="left", padx=5)
        ttk.Radiobutton(self.driver_frame, text="Driver 18", variable=self.sqlserver_driver, value="18").pack(side="left", padx=5)
        
        # Test Connection Button
        ttk.Button(
            conn_frame,
            text="Test Connection",
            command=self.test_connection
        ).grid(row=8, column=0, columnspan=3, pady=10)
        
        # Documentation Options
        doc_options_frame = ttk.LabelFrame(scrollable_frame, text="Documentation Options", padding=10)
        doc_options_frame.grid(row=3, column=0, columnspan=3, padx=10, pady=5, sticky="ew")
        
        ttk.Checkbutton(
            doc_options_frame,
            text="Include Tables",
            variable=self.include_tables
        ).grid(row=0, column=0, sticky="w", pady=2)
        
        ttk.Checkbutton(
            doc_options_frame,
            text="Include Views",
            variable=self.include_views
        ).grid(row=1, column=0, sticky="w", pady=2)
        
        ttk.Checkbutton(
            doc_options_frame,
            text="Include Indexes",
            variable=self.include_indexes
        ).grid(row=2, column=0, sticky="w", pady=2)
        
        ttk.Checkbutton(
            doc_options_frame,
            text="Include Constraints",
            variable=self.include_constraints
        ).grid(row=0, column=1, sticky="w", pady=2, padx=20)
        
        ttk.Checkbutton(
            doc_options_frame,
            text="Include Relationships",
            variable=self.include_relationships
        ).grid(row=1, column=1, sticky="w", pady=2, padx=20)
        
        ttk.Checkbutton(
            doc_options_frame,
            text="Include ER Diagram",
            variable=self.include_er_diagram
        ).grid(row=2, column=1, sticky="w", pady=2, padx=20)
        
        # Dataverse Table Limit
        dataverse_limit_frame = ttk.Frame(doc_options_frame)
        dataverse_limit_frame.grid(row=3, column=0, columnspan=2, sticky="w", pady=5)
        ttk.Label(dataverse_limit_frame, text="Dataverse Table Limit (0 = All):").pack(side="left", padx=5)
        ttk.Entry(dataverse_limit_frame, textvariable=self.dataverse_table_limit, width=10).pack(side="left", padx=5)
        ttk.Label(dataverse_limit_frame, text="(Demo: set to 50 for quick testing)", font=("Arial", 8, "italic")).pack(side="left", padx=5)
        
        # Output Configuration
        output_frame = ttk.LabelFrame(scrollable_frame, text="Output Configuration", padding=10)
        output_frame.grid(row=4, column=0, columnspan=3, padx=10, pady=5, sticky="ew")
        
        ttk.Label(output_frame, text="Output Folder:").grid(row=0, column=0, sticky="w", pady=5)
        ttk.Entry(output_frame, textvariable=self.output_path, width=30).grid(
            row=0, column=1, sticky="ew", pady=5, padx=5
        )
        ttk.Button(
            output_frame,
            text="Browse",
            command=self.browse_output
        ).grid(row=0, column=2, pady=5)
        
        # Export format options
        export_frame = ttk.Frame(output_frame)
        export_frame.grid(row=1, column=0, columnspan=3, pady=5)
        
        ttk.Checkbutton(
            export_frame,
            text="Export as HTML",
            variable=self.export_html
        ).grid(row=0, column=0, padx=10)
        
        self.pdf_checkbox = ttk.Checkbutton(
            export_frame,
            text="Export as PDF",
            variable=self.export_pdf
        )
        self.pdf_checkbox.grid(row=0, column=1, padx=10)
        
        # Check PDF support and show status
        pdf_supported, pdf_message, pdf_method = HTMLGenerator.check_pdf_support()
        if not pdf_supported:
            self.pdf_warning_label = ttk.Label(
                export_frame,
                text=f"⚠ {pdf_message}",
                foreground="orange",
                font=("Arial", 8)
            )
            self.pdf_warning_label.grid(row=1, column=0, columnspan=2, pady=(5, 0))
        else:
            # Show which method is available
            method_text = "wkhtmltopdf" if pdf_method == "pdfkit" else "WeasyPrint"
            self.pdf_info_label = ttk.Label(
                export_frame,
                text=f"✓ {pdf_message}",
                foreground="green",
                font=("Arial", 8)
            )
            self.pdf_info_label.grid(row=1, column=0, columnspan=2, pady=(5, 0))
        
        # Buttons Frame
        buttons_frame = ttk.Frame(scrollable_frame)
        buttons_frame.grid(row=5, column=0, columnspan=3, pady=20)
        
        # Generate Button
        generate_btn = ttk.Button(
            buttons_frame,
            text="Generate Documentation",
            command=self.generate_documentation,
            style="Accent.TButton",
            width=25
        )
        generate_btn.grid(row=0, column=0, padx=10)
        
        # Custom SQL Query Button
        custom_sql_btn = ttk.Button(
            buttons_frame,
            text="Custom SQL Query",
            command=self.open_custom_query_window,
            width=20
        )
        custom_sql_btn.grid(row=0, column=1, padx=10)
        
        # About Button
        about_btn = ttk.Button(
            buttons_frame,
            text="About",
            command=self.show_about,
            width=15
        )
        about_btn.grid(row=0, column=2, padx=10)
        
        # Exit Button
        exit_btn = ttk.Button(
            buttons_frame,
            text="Exit",
            command=self.root.quit,
            width=15
        )
        exit_btn.grid(row=0, column=3, padx=10)
        
        # Status Label
        self.status_label = ttk.Label(
            scrollable_frame,
            text="Ready to generate documentation",
            font=("Arial", 9, "italic")
        )
        self.status_label.grid(row=6, column=0, columnspan=3, pady=5)
        
        # Configure grid weights
        scrollable_frame.columnconfigure(1, weight=1)
        conn_frame.columnconfigure(1, weight=1)
        output_frame.columnconfigure(1, weight=1)
    
    def update_default_port(self):
        """Update default port based on selected database type"""
        default_ports = {
            "postgresql": "5432",
            "sqlserver": "1433",
            "oracle": "1521",
            "informix": "9088",
            "sybase": "5002",
            "dataverse": "443"
        }
        self.db_port.set(default_ports.get(self.db_type.get(), ""))
    
    def update_db_type_fields(self):
        """Show/hide connection fields based on database type"""
        self.update_default_port()
        db_type = self.db_type.get()
        
        # Hide all Dataverse-specific fields first
        self.dataverse_url_label.grid_remove()
        self.dataverse_url_entry.grid_remove()
        self.dataverse_client_id_label.grid_remove()
        self.dataverse_client_id_entry.grid_remove()
        self.dataverse_client_secret_label.grid_remove()
        self.dataverse_client_secret_entry.grid_remove()
        self.dataverse_tenant_id_label.grid_remove()
        self.dataverse_tenant_id_entry.grid_remove()
        
        if db_type == "dataverse":
            # Hide traditional database fields
            self.host_label.grid_remove()
            self.host_entry.grid_remove()
            self.port_label.grid_remove()
            self.port_entry.grid_remove()
            self.database_label.grid_remove()
            self.database_entry.grid_remove()
            self.schema_label.grid_remove()
            self.schema_entry.grid_remove()
            self.username_label.grid_remove()
            self.username_entry.grid_remove()
            self.password_label.grid_remove()
            self.password_entry.grid_remove()
            
            # Show Dataverse-specific fields
            self.dataverse_url_label.grid(row=0, column=0, sticky="w", pady=5)
            self.dataverse_url_entry.grid(row=0, column=1, columnspan=2, sticky="ew", pady=5, padx=5)
            self.dataverse_client_id_label.grid(row=1, column=0, sticky="w", pady=5)
            self.dataverse_client_id_entry.grid(row=1, column=1, columnspan=2, sticky="ew", pady=5, padx=5)
            self.dataverse_client_secret_label.grid(row=2, column=0, sticky="w", pady=5)
            self.dataverse_client_secret_entry.grid(row=2, column=1, columnspan=2, sticky="ew", pady=5, padx=5)
            self.dataverse_tenant_id_label.grid(row=3, column=0, sticky="w", pady=5)
            self.dataverse_tenant_id_entry.grid(row=3, column=1, columnspan=2, sticky="ew", pady=5, padx=5)
        else:
            # Show traditional database fields
            self.host_label.grid(row=0, column=0, sticky="w", pady=5)
            self.host_entry.grid(row=0, column=1, columnspan=2, sticky="ew", pady=5, padx=5)
            self.port_label.grid(row=1, column=0, sticky="w", pady=5)
            self.port_entry.grid(row=1, column=1, columnspan=2, sticky="ew", pady=5, padx=5)
            self.database_label.grid(row=2, column=0, sticky="w", pady=5)
            self.database_entry.grid(row=2, column=1, columnspan=2, sticky="ew", pady=5, padx=5)
            self.schema_label.grid(row=3, column=0, sticky="w", pady=5)
            self.schema_entry.grid(row=3, column=1, columnspan=2, sticky="ew", pady=5, padx=5)
            self.username_label.grid(row=4, column=0, sticky="w", pady=5)
            self.username_entry.grid(row=4, column=1, columnspan=2, sticky="ew", pady=5, padx=5)
            self.password_label.grid(row=5, column=0, sticky="w", pady=5)
            self.password_entry.grid(row=5, column=1, columnspan=2, sticky="ew", pady=5, padx=5)

        # Only show the SQL Server driver selector for SQL Server
        if db_type == "sqlserver":
            self.driver_frame.grid()
        else:
            self.driver_frame.grid_remove()
    
    def browse_output(self):
        """Browse for output folder"""
        folder = filedialog.askdirectory(title="Select Output Folder")
        if folder:
            self.output_path.set(folder)
    
    def toggle_windows_auth(self):
        """Toggle Windows Authentication mode"""
        # When Windows Auth is enabled for SQL Server, disable username/password fields
        # (This is just UI feedback - the actual implementation is in db_parser)
        pass
    
    def test_connection(self):
        """Test database connection"""
        if not self.validate_inputs(test_only=True):
            return
        
        # Display connection info before testing
        conn_info = f"Testing connection to:\n"
        conn_info += f"  Database Type: {self.db_type.get()}\n"
        
        if self.db_type.get() == "dataverse":
            conn_info += f"  Environment URL: {self.dataverse_env_url.get()}\n"
            conn_info += f"  Client ID: {self.dataverse_client_id.get()}\n"
            conn_info += f"  Tenant ID: {self.dataverse_tenant_id.get()}\n"
        else:
            conn_info += f"  Server: {self.db_host.get()}\n"
            conn_info += f"  Port: {self.db_port.get()}\n"
            conn_info += f"  Database: {self.db_name.get()}\n"
            if self.db_schema.get():
                conn_info += f"  Schema: {self.db_schema.get()}\n"
            if self.use_windows_auth.get():
                conn_info += f"  Authentication: Windows Authentication\n"
            else:
                conn_info += f"  Username: {self.db_username.get()}\n"
        
        print("\n" + "="*60)
        print(conn_info)
        print("="*60)
        
        self.status_label.config(text="Testing connection...", foreground="blue")
        self.root.update()
        
        try:
            if self.db_type.get() == "dataverse":
                parser = DatabaseParser(
                    db_type="dataverse",
                    host=self.dataverse_env_url.get(),
                    port=443,
                    database="dataverse",
                    username=self.dataverse_client_id.get(),
                    password=self.dataverse_client_secret.get(),
                    schema=self.dataverse_tenant_id.get(),
                    dataverse_table_limit=int(self.dataverse_table_limit.get() or 0)
                )
            else:
                parser = DatabaseParser(
                    db_type=self.db_type.get(),
                    host=self.db_host.get(),
                    port=int(self.db_port.get()),
                    database=self.db_name.get(),
                    username=self.db_username.get() if not self.use_windows_auth.get() else None,
                    password=self.db_password.get() if not self.use_windows_auth.get() else None,
                    schema=self.db_schema.get() if self.db_schema.get() else None,
                    use_windows_auth=self.use_windows_auth.get() if self.db_type.get() == "sqlserver" else False,
                    sqlserver_driver=self.sqlserver_driver.get()
                )
            
            success, error_msg = parser.test_connection()
            if success:
                messagebox.showinfo(
                    "Connection Successful",
                    "Successfully connected to the database!"
                )
                self.status_label.config(text="Connection successful!", foreground="green")
            else:
                error_details = error_msg if error_msg else "Unknown error"
                
                # Add helpful hints for common errors
                if self.db_type.get() == "sqlserver":
                    if "18456" in error_details or "Login failed" in error_details:
                        error_details += "\n\n💡 Troubleshooting tips:"
                        error_details += "\n  1. Verify username and password are correct"
                        error_details += "\n  2. Ensure SQL Server Authentication is enabled"
                        error_details += "\n  3. Try checking 'Use Windows Authentication'"
                        error_details += "\n  4. Verify the database exists and user has access"
                    elif "driver" in error_details.lower():
                        available = parser.get_available_drivers()
                        if available:
                            error_details += f"\n\nAvailable drivers:\n" + "\n".join(f"  - {d}" for d in available)
                        else:
                            error_details += "\n\nNo SQL Server ODBC drivers found.\nPlease install ODBC Driver 17 or 18 for SQL Server."
                
                if self.db_type.get() == "sybase":
                    if "4002" in error_details or "Login failed" in error_details:
                        error_details += "\n\nSybase Troubleshooting tips:"
                        error_details += "\n  1. Verify the username and password are correct"
                        error_details += "\n  2. For a fresh install, the 'sa' password was set during the installer wizard"
                        error_details += "\n  3. Host: try entering 'SYBASEHOST' (uses sql.ini) or the actual hostname"
                        error_details += "\n  4. Leave Database field empty to connect to the default database"
                    elif "30010" in error_details or "30012" in error_details or "30133" in error_details:
                        error_details += "\n\nSybase Network tips:"
                        error_details += "\n  1. Host 'SYBASEHOST' uses sql.ini — ensure SYBASE env var points to C:\\SAP"
                        error_details += "\n  2. Or use the actual machine hostname (e.g., 'devai') with the correct port"
                        error_details += "\n  3. Verify the Sybase service is running: SYBSQL_SYBASEHOST"

                messagebox.showerror(
                    "Connection Failed",
                    f"Failed to connect to the database.\n\n{error_details}"
                )
                self.status_label.config(text="Connection failed!", foreground="red")
        except Exception as e:
            messagebox.showerror("Error", f"Connection error: {str(e)}")
            self.status_label.config(text="Connection error!", foreground="red")
    
    def validate_inputs(self, test_only=False):
        """Validate user inputs"""
        if self.db_type.get() == "dataverse":
            # Validate Dataverse-specific fields
            if not self.dataverse_env_url.get():
                messagebox.showerror("Validation Error", "Please enter Dataverse Environment URL\n(e.g., https://yourorg.crm.dynamics.com)")
                return False
            
            if not self.dataverse_client_id.get():
                messagebox.showerror("Validation Error", "Please enter Client ID (Application ID)")
                return False
            
            if not self.dataverse_client_secret.get():
                messagebox.showerror("Validation Error", "Please enter Client Secret")
                return False
            
            if not self.dataverse_tenant_id.get():
                messagebox.showerror("Validation Error", "Please enter Tenant ID (Directory ID)")
                return False
        else:
            # Validate traditional database fields
            if not self.db_host.get():
                messagebox.showerror("Validation Error", "Please enter database host")
                return False
            
            if not self.db_port.get():
                messagebox.showerror("Validation Error", "Please enter database port")
                return False
            
            try:
                int(self.db_port.get())
            except ValueError:
                messagebox.showerror("Validation Error", "Port must be a number")
                return False
            
            if not self.db_name.get():
                messagebox.showerror("Validation Error", "Please enter database name")
                return False
            
            # Skip username/password validation if using Windows Authentication
            if not self.use_windows_auth.get():
                if not self.db_username.get():
                    messagebox.showerror("Validation Error", "Please enter username")
                    return False
                
                if not self.db_password.get():
                    messagebox.showerror("Validation Error", "Please enter password")
                    return False
        
        if test_only:
            return True
        
        if not self.output_path.get():
            messagebox.showerror("Validation Error", "Please select output folder")
            return False
        
        if not self.export_html.get() and not self.export_pdf.get():
            messagebox.showerror("Validation Error", "Please select at least one export format")
            return False
        
        return True
    
    def generate_documentation(self):
        """Generate database documentation"""
        if not self.validate_inputs():
            return
        
        self.status_label.config(text="Generating documentation...", foreground="blue")
        self.root.update()
        
        try:
            # Parse database schema
            if self.db_type.get() == "dataverse":
                parser = DatabaseParser(
                    db_type="dataverse",
                    host=self.dataverse_env_url.get(),
                    port=443,
                    database="dataverse",
                    username=self.dataverse_client_id.get(),
                    password=self.dataverse_client_secret.get(),
                    schema=self.dataverse_tenant_id.get(),
                    dataverse_table_limit=int(self.dataverse_table_limit.get() or 0)
                )
            else:
                parser = DatabaseParser(
                    db_type=self.db_type.get(),
                    host=self.db_host.get(),
                    port=int(self.db_port.get()),
                    database=self.db_name.get(),
                    username=self.db_username.get() if not self.use_windows_auth.get() else None,
                    password=self.db_password.get() if not self.use_windows_auth.get() else None,
                    schema=self.db_schema.get() if self.db_schema.get() else None,
                    use_windows_auth=self.use_windows_auth.get() if self.db_type.get() == "sqlserver" else False,
                    sqlserver_driver=self.sqlserver_driver.get()
                )
            
            self.status_label.config(text="Connecting to database...", foreground="blue")
            self.root.update()
            
            schema_data = parser.parse_schema(
                include_tables=self.include_tables.get(),
                include_views=self.include_views.get(),
                include_indexes=self.include_indexes.get(),
                include_constraints=self.include_constraints.get(),
                include_relationships=self.include_relationships.get()
            )
            
            # Generate markdown documentation
            self.status_label.config(text="Generating markdown documentation...", foreground="blue")
            self.root.update()
            
            # Prepare output directory
            output_dir = Path(self.output_path.get())
            output_dir.mkdir(parents=True, exist_ok=True)
            
            doc_generator = DatabaseDocGenerator(schema_data)
            markdown_content = doc_generator.generate_documentation(
                include_er_diagram=self.include_er_diagram.get(),
                output_dir=str(output_dir)
            )
            
            # Save markdown file
            if self.db_type.get() == "dataverse":
                db_name_safe = self.dataverse_env_url.get().split("//")[-1].split(".")[0] if "//" in self.dataverse_env_url.get() else "dataverse"
            else:
                db_name_safe = self.db_name.get().replace(" ", "_")
            markdown_file = output_dir / f"{db_name_safe}_documentation.md"
            
            with open(markdown_file, 'w', encoding='utf-8') as f:
                f.write(markdown_content)
            
            # Generate HTML/PDF if requested
            html_file_path = None
            pdf_file_path = None
            
            if self.export_html.get() or self.export_pdf.get():
                self.status_label.config(text="Generating HTML/PDF...", foreground="blue")
                self.root.update()
                
                html_generator = HTMLGenerator(markdown_file)
                
                if self.export_html.get():
                    html_file_path = html_generator.generate_html()
                    self.status_label.config(text=f"HTML generated: {html_file_path}", foreground="green")
                
                if self.export_pdf.get():
                    try:
                        pdf_file_path = html_generator.generate_pdf()
                        self.status_label.config(text=f"PDF generated: {pdf_file_path}", foreground="green")
                    except (ImportError, RuntimeError) as ie:
                        messagebox.showwarning(
                            "PDF Generation Failed",
                            f"{str(ie)}\n\nMarkdown and HTML files have been generated successfully.\n\n"
                            "TIP: You can open the HTML file in any browser and use 'Print to PDF'."
                        )
                        self.status_label.config(text="PDF generation skipped - see error for details", foreground="orange")
            
            # Open the generated file in default browser
            import webbrowser
            if html_file_path:
                webbrowser.open(f"file:///{html_file_path.replace(chr(92), '/')}")
            elif pdf_file_path:
                webbrowser.open(f"file:///{pdf_file_path.replace(chr(92), '/')}")
            else:
                # Open markdown file if no HTML/PDF
                webbrowser.open(f"file:///{str(markdown_file).replace(chr(92), '/')}")
            
            messagebox.showinfo(
                "Success",
                f"Documentation generated successfully!\n\nOutput folder: {output_dir}\n\nOpening in browser..."
            )
            self.status_label.config(text="Documentation generated successfully!", foreground="green")
            
        except ImportError as ie:
            messagebox.showerror(
                "Missing Dependency",
                f"{str(ie)}\n\nTo install, run:\npip install weasyprint"
            )
            self.status_label.config(text="Generation failed - missing dependency!", foreground="red")
        except Exception as e:
            messagebox.showerror("Error", f"Failed to generate documentation:\\n{str(e)}")
            self.status_label.config(text="Generation failed!", foreground="red")
    
    def _display_query_results(self, results_text, column_names, rows_list, status_label):
        """Display query results in a formatted table"""
        results_text.delete("1.0", tk.END)
        
        # Format results as table - calculate column widths based on data
        preview_rows = rows_list[:100]
        col_widths = []
        for i, col_name in enumerate(column_names):
            # Start with column name length
            max_width = len(str(col_name))
            # Check data in preview rows
            for row in preview_rows:
                if i < len(row):
                    val_len = len(str(row[i])) if row[i] is not None else 4  # "NULL"
                    max_width = max(max_width, val_len)
            # Set minimum width of 10, maximum of 50 for readability
            col_widths.append(min(max(max_width, 10), 50))
        
        # Header
        header = " | ".join(str(col).ljust(col_widths[i]) for i, col in enumerate(column_names))
        results_text.insert(tk.END, header + "\n")
        results_text.insert(tk.END, "-" * len(header) + "\n")
        
        # Rows
        for row in preview_rows:
            row_parts = []
            for i, val in enumerate(row):
                if i < len(col_widths):
                    if val is not None:
                        # Truncate long values and add ellipsis
                        val_str = str(val)
                        if len(val_str) > 50:
                            val_str = val_str[:47] + "..."
                        row_parts.append(val_str.ljust(col_widths[i]))
                    else:
                        row_parts.append("NULL".ljust(col_widths[i]))
            row_str = " | ".join(row_parts)
            results_text.insert(tk.END, row_str + "\n")
        
        if len(rows_list) > 100:
            results_text.insert(tk.END, f"\n... and {len(rows_list) - 100} more rows (showing first 100)\n")
        
        results_text.insert(tk.END, f"\nTotal rows: {len(rows_list)}\n")
        results_text.insert(tk.END, f"Columns: {len(column_names)}\n")
    
    def show_about(self):
        """Show About dialog with version and developer information"""
        # Create About window
        about_window = tk.Toplevel(self.root)
        about_window.title("About DbDocGen")
        about_window.geometry("500x450")
        about_window.resizable(False, False)
        
        # Center the window
        about_window.transient(self.root)
        about_window.grab_set()
        
        # Main frame
        main_frame = ttk.Frame(about_window, padding=20)
        main_frame.pack(fill="both", expand=True)
        
        # Application icon/title
        app_title = ttk.Label(
            main_frame,
            text="DbDocGen",
            font=("Arial", 24, "bold"),
            foreground="#2c3e50"
        )
        app_title.pack(pady=(10, 5))
        
        # Version
        version_label = ttk.Label(
            main_frame,
            text="Version 1.01",
            font=("Arial", 12),
            foreground="#7f8c8d"
        )
        version_label.pack(pady=5)
        
        # Separator
        separator1 = ttk.Separator(main_frame, orient="horizontal")
        separator1.pack(fill="x", pady=15)
        
        # Description
        description = ttk.Label(
            main_frame,
            text="Database Documentation Generator",
            font=("Arial", 11, "bold"),
            foreground="#34495e"
        )
        description.pack(pady=5)
        
        info_text = ttk.Label(
            main_frame,
            text="A comprehensive tool for generating professional\ndocumentation from database schemas",
            font=("Arial", 10),
            foreground="#7f8c8d",
            justify="center"
        )
        info_text.pack(pady=5)
        
        # Separator
        separator2 = ttk.Separator(main_frame, orient="horizontal")
        separator2.pack(fill="x", pady=15)
        
        # Developer information
        dev_label = ttk.Label(
            main_frame,
            text="Developed by:",
            font=("Arial", 10, "bold"),
            foreground="#34495e"
        )
        dev_label.pack(pady=(5, 2))
        
        developer = ttk.Label(
            main_frame,
            text="Daniel Seguin and Copilot",
            font=("Arial", 11),
            foreground="#2c3e50"
        )
        developer.pack(pady=2)
        
        company = ttk.Label(
            main_frame,
            text="SeguinDev Consulting Services",
            font=("Arial", 10),
            foreground="#7f8c8d"
        )
        company.pack(pady=2)
        
        # Date
        date_label = ttk.Label(
            main_frame,
            text="December 6th, 2025",
            font=("Arial", 9, "italic"),
            foreground="#95a5a6"
        )
        date_label.pack(pady=5)
        
        # Separator
        separator3 = ttk.Separator(main_frame, orient="horizontal")
        separator3.pack(fill="x", pady=15)
        
        # Close button
        close_btn = ttk.Button(
            main_frame,
            text="Close",
            command=about_window.destroy,
            width=15,
            style="Accent.TButton"
        )
        close_btn.pack(pady=10)
        
        # Center window on screen
        about_window.update_idletasks()
        x = (about_window.winfo_screenwidth() // 2) - (about_window.winfo_width() // 2)
        y = (about_window.winfo_screenheight() // 2) - (about_window.winfo_height() // 2)
        about_window.geometry(f"+{x}+{y}")
    
    def open_custom_query_window(self):
        """Open a new window for custom SQL queries"""
        # Validate connection parameters first
        if not self.validate_inputs(test_only=True):
            return
        
        # Create new window
        query_window = tk.Toplevel(self.root)
        query_window.title("Custom SQL Query")
        query_window.geometry("1000x750")
        query_window.resizable(True, True)
        
        # Title
        title_label = ttk.Label(
            query_window,
            text="Execute Custom SQL Query",
            font=("Arial", 14, "bold")
        )
        title_label.pack(pady=10)
        
        # SQL Query Frame
        query_frame = ttk.LabelFrame(query_window, text="SQL Query", padding=10)
        query_frame.pack(padx=10, pady=5, fill="both", expand=True)
        
        # SQL Text Area
        sql_text = tk.Text(query_frame, height=12, width=100, wrap=tk.WORD, font=("Consolas", 10))
        sql_text.pack(padx=5, pady=5, fill="both", expand=True)
        
        # Scrollbar for SQL text
        sql_scrollbar = ttk.Scrollbar(sql_text, command=sql_text.yview)
        sql_scrollbar.pack(side="right", fill="y")
        sql_text.config(yscrollcommand=sql_scrollbar.set)
        
        # Sample query placeholder
        sample_query = "-- Enter your SQL query here\\n-- Example:\\n-- SELECT * FROM table_name WHERE condition;"
        sql_text.insert("1.0", sample_query)
        
        # Output Format Frame
        format_frame = ttk.LabelFrame(query_window, text="Export Format (Optional)", padding=10)
        format_frame.pack(padx=10, pady=5, fill="x")
        
        export_csv = tk.BooleanVar(value=False)
        export_excel = tk.BooleanVar(value=False)
        
        ttk.Checkbutton(format_frame, text="Export as CSV", variable=export_csv).pack(side="left", padx=10)
        ttk.Checkbutton(format_frame, text="Export as Excel", variable=export_excel).pack(side="left", padx=10)
        
        ttk.Label(format_frame, text="(Leave unchecked to view results only)", font=("Arial", 8, "italic")).pack(side="left", padx=20)
        
        # Output File Frame
        output_file_frame = ttk.LabelFrame(query_window, text="Output File (Optional)", padding=10)
        output_file_frame.pack(padx=10, pady=5, fill="x")
        
        output_file_var = tk.StringVar()
        
        ttk.Label(output_file_frame, text="Output File:").pack(side="left", padx=5)
        ttk.Entry(output_file_frame, textvariable=output_file_var, width=50).pack(side="left", padx=5, fill="x", expand=True)
        
        def browse_output_file():
            file_types = []
            if export_csv.get():
                file_types.append(("CSV files", "*.csv"))
            if export_excel.get():
                file_types.append(("Excel files", "*.xlsx"))
            if not file_types:
                file_types = [("CSV files", "*.csv"), ("Excel files", "*.xlsx")]
            file_types.append(("All files", "*.*"))
            
            filename = filedialog.asksaveasfilename(
                title="Save Query Results",
                filetypes=file_types,
                defaultextension=".csv"
            )
            if filename:
                output_file_var.set(filename)
        
        ttk.Button(output_file_frame, text="Browse", command=browse_output_file).pack(side="left", padx=5)
        
        # Results Frame
        results_frame = ttk.LabelFrame(query_window, text="Query Results Preview", padding=10)
        results_frame.pack(padx=10, pady=5, fill="both", expand=True)
        
        # Results Text Area
        results_text = tk.Text(results_frame, height=20, width=100, wrap=tk.NONE, font=("Consolas", 9))
        results_text.pack(side="left", fill="both", expand=True)
        
        # Scrollbars for results
        results_v_scrollbar = ttk.Scrollbar(results_frame, orient="vertical", command=results_text.yview)
        results_v_scrollbar.pack(side="right", fill="y")
        results_h_scrollbar = ttk.Scrollbar(results_frame, orient="horizontal", command=results_text.xview)
        results_h_scrollbar.pack(side="bottom", fill="x")
        results_text.config(yscrollcommand=results_v_scrollbar.set, xscrollcommand=results_h_scrollbar.set)
        
        # Status Label
        status_label = ttk.Label(query_window, text="Ready to execute query", font=("Arial", 9, "italic"))
        status_label.pack(pady=5)
        
        def execute_query():
            """Execute the SQL query"""
            sql_query = sql_text.get("1.0", tk.END).strip()
            
            if not sql_query or sql_query == sample_query.strip():
                messagebox.showerror("Error", "Please enter a valid SQL query")
                return
            
            # Check if export is requested
            export_requested = export_csv.get() or export_excel.get()
            
            if export_requested and not output_file_var.get():
                messagebox.showerror("Error", "Please specify output file path for export")
                return
            
            status_label.config(text="Executing query...", foreground="blue")
            query_window.update()
            
            try:
                # Create database parser
                if self.db_type.get() == "dataverse":
                    parser = DatabaseParser(
                        db_type="dataverse",
                        host=self.dataverse_env_url.get(),
                        port=443,
                        database="dataverse",
                        username=self.dataverse_client_id.get(),
                        password=self.dataverse_client_secret.get(),
                        schema=self.dataverse_tenant_id.get(),
                        dataverse_table_limit=int(self.dataverse_table_limit.get() or 0)
                    )
                else:
                    parser = DatabaseParser(
                        db_type=self.db_type.get(),
                        host=self.db_host.get(),
                        port=int(self.db_port.get()),
                        database=self.db_name.get(),
                        username=self.db_username.get() if not self.use_windows_auth.get() else None,
                        password=self.db_password.get() if not self.use_windows_auth.get() else None,
                        schema=self.db_schema.get() if self.db_schema.get() else None,
                        use_windows_auth=self.use_windows_auth.get() if self.db_type.get() == "sqlserver" else False,
                        sqlserver_driver=self.sqlserver_driver.get()
                    )
                
                # Execute query
                column_names, rows = parser.execute_custom_query(sql_query)
                
                if not column_names:
                    status_label.config(text="Query executed successfully (no results to display)", foreground="green")
                    results_text.delete("1.0", tk.END)
                    results_text.insert("1.0", "Query executed successfully. No results returned (possibly INSERT/UPDATE/DELETE).")
                    parser.disconnect()
                    return
                
                # Convert rows to list immediately to ensure data is available
                rows_list = list(rows)
                
                if not rows_list:
                    status_label.config(text="Query returned no rows", foreground="orange")
                    results_text.delete("1.0", tk.END)
                    results_text.insert("1.0", "Query executed successfully but returned 0 rows.")
                    parser.disconnect()
                    return
                
                # Display results preview first (before export)
                self._display_query_results(results_text, column_names, rows_list, status_label)
                
                # Export to file if requested
                if export_requested:
                    status_label.config(text="Exporting results...", foreground="blue")
                    query_window.update()
                    output_path = Path(output_file_var.get())
                
                    if export_csv.get():
                        import csv
                        csv_file = output_path.with_suffix('.csv')
                        with open(csv_file, 'w', newline='', encoding='utf-8') as f:
                            writer = csv.writer(f)
                            writer.writerow(column_names)
                            writer.writerows(rows_list)
                        status_label.config(text=f"Results exported to: {csv_file}", foreground="green")
                    
                    if export_excel.get():
                        try:
                            import pandas as pd
                            # Convert rows to list of lists to ensure proper format
                            rows_data = [list(row) for row in rows_list]
                            df = pd.DataFrame(rows_data, columns=column_names)
                            excel_file = output_path.with_suffix('.xlsx')
                            df.to_excel(excel_file, index=False, engine='openpyxl')
                            status_label.config(text=f"Results exported to: {excel_file}", foreground="green")
                        except ImportError:
                            messagebox.showwarning(
                                "Excel Export Failed",
                                "pandas and openpyxl are required for Excel export.\\n\\n"
                                "Install with: pip install pandas openpyxl\\n\\n"
                                "CSV export was successful."
                            )
                            status_label.config(text="CSV exported successfully, Excel export skipped", foreground="orange")
                        except Exception as e:
                            messagebox.showerror(
                                "Excel Export Error",
                                f"Failed to export to Excel:\\n\\n{str(e)}\\n\\nCSV export was successful."
                            )
                            status_label.config(text="CSV exported, Excel export failed", foreground="orange")
                    
                    # Show success message
                    export_msg = "Query executed successfully!\n\n"
                    export_msg += f"Rows returned: {len(rows_list)}\n"
                    if export_csv.get():
                        export_msg += f"CSV file: {output_path.with_suffix('.csv')}\n"
                    if export_excel.get():
                        export_msg += f"Excel file: {output_path.with_suffix('.xlsx')}\n"
                    
                    messagebox.showinfo("Success", export_msg)
                else:
                    # No export, just show success with row count
                    status_label.config(text=f"Query executed successfully! {len(rows_list)} rows returned", foreground="green")
                    messagebox.showinfo("Success", f"Query executed successfully!\n\nRows returned: {len(rows_list)}")
                
                parser.disconnect()
                
            except Exception as e:
                messagebox.showerror("Query Error", f"Failed to execute query:\\n\\n{str(e)}")
                status_label.config(text="Query execution failed!", foreground="red")
        
        def copy_results_to_clipboard():
            """Copy results to clipboard"""
            try:
                results_content = results_text.get("1.0", tk.END)
                if results_content.strip():
                    query_window.clipboard_clear()
                    query_window.clipboard_append(results_content)
                    messagebox.showinfo("Success", "Results copied to clipboard!")
                else:
                    messagebox.showwarning("Warning", "No results to copy. Execute a query first.")
            except Exception as e:
                messagebox.showerror("Error", f"Failed to copy to clipboard:\n\n{str(e)}")
        
        # Buttons Frame
        buttons_frame = ttk.Frame(query_window)
        buttons_frame.pack(pady=10)
        
        ttk.Button(buttons_frame, text="Execute & View Results", command=execute_query, width=25, style="Accent.TButton").pack(side="left", padx=5)
        ttk.Button(buttons_frame, text="Copy Results", command=copy_results_to_clipboard, width=15).pack(side="left", padx=5)
        ttk.Button(buttons_frame, text="Close", command=query_window.destroy, width=15).pack(side="left", padx=5)
        
        # Info label
        info_label = ttk.Label(
            query_window,
            text="Tip: Results are displayed immediately. Export options are optional. Use 'Copy Results' to copy data to clipboard.",
            font=("Arial", 8, "italic"),
            foreground="gray"
        )
        info_label.pack(pady=(0, 5))


def main():
    """Main entry point"""
    root = tk.Tk()
    app = DBDocGenApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
