"""
PowerBIGen - Database Query and Power BI Export Tool

A Tkinter-based GUI application that connects to various databases,
executes ad-hoc SQL queries, displays the results, and exports them
in multiple formats (text, CSV, Excel, JSON, XML, HTML, PDF, Markdown).

It can also generate Power BI-ready datasets and simple metadata files
that describe the intended report layout, to streamline building Power BI
reports from the exported query results.

Supported database types (subject to required drivers being installed):
- PostgreSQL
- MySQL
- SQLite
- Oracle
- SQL Server
- Informix
- Dataverse (Microsoft Dataverse / Dynamics 365)

The program is intended to live in the DbDocGen/PowerBIGen folder as
powerbigen.py.
"""

import os
import sys
import json
import csv
import sqlite3
from pathlib import Path

import tkinter as tk
from tkinter import ttk, filedialog, messagebox

# Ensure we can import shared DbDocGen modules when running from PowerBIGen
_THIS_DIR = Path(__file__).resolve().parent
_PARENT_DIR = _THIS_DIR.parent  # DbDocGen
if str(_PARENT_DIR) not in sys.path:
    sys.path.insert(0, str(_PARENT_DIR))

# Reuse the existing DatabaseParser for databases already supported
try:
    from db_parser import DatabaseParser
except ImportError:
    DatabaseParser = None  # Will be checked at runtime

try:
    import requests  # Used for Salesforce connectivity
except ImportError:  # pragma: no cover - handled at runtime
    requests = None


class PowerBIGenApp:
    """Main application class for PowerBIGen.

    This class manages the connection settings, query execution,
    result display, and export / Power BI helper features.
    """

    def __init__(self, root: tk.Tk) -> None:
        self.root = root
        self.root.title("PowerBIGen - Database Query & Power BI Helper")
        self.root.geometry("1100x800")
        self.root.resizable(True, True)

        # ---- Connection configuration ----
        self.db_type = tk.StringVar(value="postgresql")
        self.db_host = tk.StringVar(value="localhost")
        self.db_port = tk.StringVar()
        self.db_name = tk.StringVar()
        self.db_username = tk.StringVar()
        self.db_password = tk.StringVar()
        self.db_schema = tk.StringVar()
        self.use_windows_auth = tk.BooleanVar(value=False)
        self.sqlserver_driver = tk.StringVar(value="17")

        # SQLite specific
        self.sqlite_path = tk.StringVar()

        # Dataverse specific
        self.dataverse_env_url = tk.StringVar()
        self.dataverse_client_id = tk.StringVar()
        self.dataverse_client_secret = tk.StringVar()
        self.dataverse_tenant_id = tk.StringVar()

        # Salesforce specific
        self.sf_login_url = tk.StringVar(value="https://login.salesforce.com")
        self.sf_client_id = tk.StringVar()
        self.sf_client_secret = tk.StringVar()
        self.sf_username = tk.StringVar()
        # Password + security token concatenated
        self.sf_password_token = tk.StringVar()

        # Output configuration
        self.output_folder = tk.StringVar()

        # Export options
        self.export_gui = tk.BooleanVar(value=True)
        self.export_text = tk.BooleanVar(value=False)
        self.export_csv = tk.BooleanVar(value=False)
        self.export_excel = tk.BooleanVar(value=False)
        self.export_json = tk.BooleanVar(value=False)
        self.export_xml = tk.BooleanVar(value=False)
        self.export_html = tk.BooleanVar(value=False)
        self.export_pdf = tk.BooleanVar(value=False)
        self.export_markdown = tk.BooleanVar(value=False)

        # Power BI helper option
        self.enable_powerbi_export = tk.BooleanVar(value=True)

        # State: last query results (column_names, rows)
        self.last_columns = []
        self.last_rows = []

        # Table selection state (for query builder)
        self.tables_listbox = None
        self._table_display_to_name = {}

        # Table filter and selection model
        self.tables_filter_text = tk.StringVar()
        self._all_table_items = []  # List of (display, name) tuples
        self._selected_table_names = set()

        # Table loading source and metadata
        self.table_load_mode = tk.StringVar(value="database")  # "database" or "json"
        self.tables_json_path = tk.StringVar()
        self.include_columns_with_tables = tk.BooleanVar(value=False)
        self._table_columns = {}  # Mapping: table_name -> list of column names

        # Tables chosen for PowerShell export
        self.ps_tables_listbox = None

        # UI elements that need later access
        self.query_text = None
        self.results_tree = None
        self.results_scroll_y = None
        self.results_scroll_x = None
        self.status_label = None
        self.powerbi_button = None

        self._setup_ui()
        self._update_default_port()

    # ------------------------------------------------------------------
    # UI construction
    # ------------------------------------------------------------------
    def _setup_ui(self) -> None:
        """Build the main user interface."""
        # Main vertical layout inside a scrollable canvas
        container = ttk.Frame(self.root)
        container.pack(fill="both", expand=True)

        canvas = tk.Canvas(container, highlightthickness=0)
        v_scroll = ttk.Scrollbar(container, orient="vertical", command=canvas.yview)
        canvas.configure(yscrollcommand=v_scroll.set)

        v_scroll.pack(side="right", fill="y")
        canvas.pack(side="left", fill="both", expand=True)

        main_frame = ttk.Frame(canvas, padding=10)
        canvas.create_window((0, 0), window=main_frame, anchor="nw")

        def _on_frame_configure(event):
            canvas.configure(scrollregion=canvas.bbox("all"))

        main_frame.bind("<Configure>", _on_frame_configure)

        # --- Connection frame ---
        conn_frame = ttk.LabelFrame(main_frame, text="Connection", padding=10)
        conn_frame.pack(fill="x", expand=False, pady=(0, 10))

        # Database type selection
        db_types = [
            ("PostgreSQL", "postgresql"),
            ("MySQL", "mysql"),
            ("SQLite", "sqlite"),
            ("Oracle", "oracle"),
            ("SQL Server", "sqlserver"),
            ("Informix", "informix"),
            ("Dataverse", "dataverse"),
            ("Salesforce", "salesforce"),
        ]

        db_type_frame = ttk.Frame(conn_frame)
        db_type_frame.grid(row=0, column=0, columnspan=4, sticky="w", pady=(0, 5))

        for i, (label, value) in enumerate(db_types):
            ttk.Radiobutton(
                db_type_frame,
                text=label,
                value=value,
                variable=self.db_type,
                command=self._on_db_type_changed,
            ).grid(row=0, column=i, padx=5, pady=2, sticky="w")

        # Host / port / database / schema / username / password
        self._host_label = ttk.Label(conn_frame, text="Host:")
        self._host_entry = ttk.Entry(conn_frame, textvariable=self.db_host, width=30)
        self._port_label = ttk.Label(conn_frame, text="Port:")
        self._port_entry = ttk.Entry(conn_frame, textvariable=self.db_port, width=10)
        self._db_label = ttk.Label(conn_frame, text="Database:")
        self._db_entry = ttk.Entry(conn_frame, textvariable=self.db_name, width=25)
        self._schema_label = ttk.Label(conn_frame, text="Schema (optional):")
        self._schema_entry = ttk.Entry(conn_frame, textvariable=self.db_schema, width=25)
        self._user_label = ttk.Label(conn_frame, text="Username:")
        self._user_entry = ttk.Entry(conn_frame, textvariable=self.db_username, width=25)
        self._pwd_label = ttk.Label(conn_frame, text="Password:")
        self._pwd_entry = ttk.Entry(conn_frame, textvariable=self.db_password, show="*", width=25)

        # SQLite path widgets
        self._sqlite_label = ttk.Label(conn_frame, text="SQLite File:")
        self._sqlite_entry = ttk.Entry(conn_frame, textvariable=self.sqlite_path, width=50)
        self._sqlite_browse = ttk.Button(conn_frame, text="Browse", command=self._browse_sqlite)

        # Dataverse-specific widgets
        self._dv_url_label = ttk.Label(conn_frame, text="Environment URL:")
        self._dv_url_entry = ttk.Entry(conn_frame, textvariable=self.dataverse_env_url, width=40)
        self._dv_client_label = ttk.Label(conn_frame, text="Client ID:")
        self._dv_client_entry = ttk.Entry(conn_frame, textvariable=self.dataverse_client_id, width=40)
        self._dv_secret_label = ttk.Label(conn_frame, text="Client Secret:")
        self._dv_secret_entry = ttk.Entry(conn_frame, textvariable=self.dataverse_client_secret, show="*", width=40)
        self._dv_tenant_label = ttk.Label(conn_frame, text="Tenant ID:")
        self._dv_tenant_entry = ttk.Entry(conn_frame, textvariable=self.dataverse_tenant_id, width=40)

        # Salesforce-specific widgets
        self._sf_login_label = ttk.Label(conn_frame, text="Login URL:")
        self._sf_login_entry = ttk.Entry(conn_frame, textvariable=self.sf_login_url, width=40)
        self._sf_client_label = ttk.Label(conn_frame, text="Client ID:")
        self._sf_client_entry = ttk.Entry(conn_frame, textvariable=self.sf_client_id, width=40)
        self._sf_secret_label = ttk.Label(conn_frame, text="Client Secret:")
        self._sf_secret_entry = ttk.Entry(conn_frame, textvariable=self.sf_client_secret, show="*", width=40)
        self._sf_user_label = ttk.Label(conn_frame, text="Username:")
        self._sf_user_entry = ttk.Entry(conn_frame, textvariable=self.sf_username, width=40)
        self._sf_pwd_token_label = ttk.Label(conn_frame, text="Password + Token:")
        self._sf_pwd_token_entry = ttk.Entry(conn_frame, textvariable=self.sf_password_token, show="*", width=40)

        # Lay out common fields (positions reused when DB type changes)
        row = 1
        self._host_label.grid(row=row, column=0, sticky="w", padx=5, pady=2)
        self._host_entry.grid(row=row, column=1, sticky="w", padx=5, pady=2)
        self._port_label.grid(row=row, column=2, sticky="w", padx=5, pady=2)
        self._port_entry.grid(row=row, column=3, sticky="w", padx=5, pady=2)

        row += 1
        self._db_label.grid(row=row, column=0, sticky="w", padx=5, pady=2)
        self._db_entry.grid(row=row, column=1, sticky="w", padx=5, pady=2)
        self._schema_label.grid(row=row, column=2, sticky="w", padx=5, pady=2)
        self._schema_entry.grid(row=row, column=3, sticky="w", padx=5, pady=2)

        row += 1
        self._user_label.grid(row=row, column=0, sticky="w", padx=5, pady=2)
        self._user_entry.grid(row=row, column=1, sticky="w", padx=5, pady=2)
        self._pwd_label.grid(row=row, column=2, sticky="w", padx=5, pady=2)
        self._pwd_entry.grid(row=row, column=3, sticky="w", padx=5, pady=2)

        # Windows auth for SQL Server
        self._win_auth_check = ttk.Checkbutton(
            conn_frame,
            text="Use Windows Authentication (SQL Server)",
            variable=self.use_windows_auth,
            command=self._on_windows_auth_toggled,
        )
        row += 1
        self._win_auth_check.grid(row=row, column=0, columnspan=2, sticky="w", padx=5, pady=2)

        # SQL Server driver choice
        self._driver_frame = ttk.Frame(conn_frame)
        row += 1
        self._driver_frame.grid(row=row, column=0, columnspan=4, sticky="w", padx=5, pady=2)
        ttk.Label(self._driver_frame, text="SQL Server Driver:").pack(side="left", padx=(0, 5))
        for label, val in [("13", "13"), ("17", "17"), ("18", "18")]:
            ttk.Radiobutton(self._driver_frame, text=f"Driver {label}", variable=self.sqlserver_driver, value=val).pack(
                side="left", padx=5
            )

        # Test connection button
        row += 1
        ttk.Button(conn_frame, text="Test Connection", command=self._test_connection).grid(
            row=row, column=0, columnspan=4, pady=(8, 0)
        )

        # --- Output / export options ---
        export_frame = ttk.LabelFrame(main_frame, text="Output & Export Options", padding=10)
        export_frame.pack(fill="x", expand=False, pady=(0, 10))

        ttk.Label(export_frame, text="Output Folder:").grid(row=0, column=0, sticky="w", padx=5, pady=2)
        ttk.Entry(export_frame, textvariable=self.output_folder, width=60).grid(
            row=0, column=1, sticky="w", padx=5, pady=2
        )
        ttk.Button(export_frame, text="Browse", command=self._browse_output_folder).grid(
            row=0, column=2, sticky="w", padx=5, pady=2
        )

        # Export format checkboxes
        row = 1
        ttk.Checkbutton(export_frame, text="Display in GUI", variable=self.export_gui).grid(
            row=row, column=0, sticky="w", padx=5, pady=2
        )
        ttk.Checkbutton(export_frame, text="Text", variable=self.export_text).grid(
            row=row, column=1, sticky="w", padx=5, pady=2
        )
        ttk.Checkbutton(export_frame, text="CSV", variable=self.export_csv).grid(
            row=row, column=2, sticky="w", padx=5, pady=2
        )
        ttk.Checkbutton(export_frame, text="Excel", variable=self.export_excel).grid(
            row=row, column=3, sticky="w", padx=5, pady=2
        )

        row += 1
        ttk.Checkbutton(export_frame, text="JSON", variable=self.export_json).grid(
            row=row, column=0, sticky="w", padx=5, pady=2
        )
        ttk.Checkbutton(export_frame, text="XML", variable=self.export_xml).grid(
            row=row, column=1, sticky="w", padx=5, pady=2
        )
        ttk.Checkbutton(export_frame, text="HTML", variable=self.export_html).grid(
            row=row, column=2, sticky="w", padx=5, pady=2
        )
        ttk.Checkbutton(export_frame, text="PDF", variable=self.export_pdf).grid(
            row=row, column=3, sticky="w", padx=5, pady=2
        )

        row += 1
        ttk.Checkbutton(export_frame, text="Markdown", variable=self.export_markdown).grid(
            row=row, column=0, sticky="w", padx=5, pady=2
        )
        ttk.Checkbutton(export_frame, text="Enable Power BI export helpers", variable=self.enable_powerbi_export).grid(
            row=row, column=1, columnspan=3, sticky="w", padx=5, pady=2
        )

        # --- Tables frame (optional query builder helper) ---
        tables_frame = ttk.LabelFrame(main_frame, text="Tables (optional)", padding=10)
        tables_frame.pack(fill="both", expand=False, pady=(0, 10))

        # Source options: load from database or JSON file
        ttk.Label(tables_frame, text="Load tables from:").grid(row=0, column=0, sticky="w", padx=5, pady=(0, 5))
        ttk.Radiobutton(
            tables_frame,
            text="Database",
            value="database",
            variable=self.table_load_mode,
            command=self._on_table_load_mode_changed,
        ).grid(row=0, column=1, sticky="w", padx=5, pady=(0, 5))
        ttk.Radiobutton(
            tables_frame,
            text="JSON file",
            value="json",
            variable=self.table_load_mode,
            command=self._on_table_load_mode_changed,
        ).grid(row=0, column=2, sticky="w", padx=5, pady=(0, 5))

        ttk.Label(tables_frame, text="Tables JSON:").grid(row=1, column=0, sticky="w", padx=5, pady=(0, 5))
        self._tables_json_entry = ttk.Entry(tables_frame, textvariable=self.tables_json_path, width=40)
        self._tables_json_entry.grid(row=1, column=1, sticky="we", padx=5, pady=(0, 5))
        self._tables_json_browse = ttk.Button(tables_frame, text="Browse", command=self._browse_tables_json_file)
        self._tables_json_browse.grid(row=1, column=2, sticky="w", padx=5, pady=(0, 5))

        ttk.Button(tables_frame, text="Load Tables", command=self._on_load_tables).grid(
            row=2, column=0, sticky="w", padx=5, pady=(0, 5)
        )
        ttk.Label(
            tables_frame,
            text="Select one or more tables to help build a basic SELECT statement.",
            font=("Arial", 8, "italic"),
        ).grid(row=2, column=1, columnspan=2, sticky="w", padx=5, pady=(0, 5))

        # Filter controls for narrowing the table list
        ttk.Label(tables_frame, text="Filter:").grid(row=3, column=0, sticky="w", padx=5, pady=(0, 5))
        filter_entry = ttk.Entry(tables_frame, textvariable=self.tables_filter_text)
        filter_entry.grid(row=3, column=1, sticky="we", padx=5, pady=(0, 5))
        filter_entry.bind("<KeyRelease>", self._on_tables_filter_changed)
        ttk.Button(tables_frame, text="Apply Filter", command=self._apply_table_filter).grid(
            row=3, column=2, sticky="e", padx=5, pady=(0, 5)
        )

        ttk.Checkbutton(
            tables_frame,
            text="Include column names (for JSON)",
            variable=self.include_columns_with_tables,
        ).grid(row=3, column=3, sticky="w", padx=5, pady=(0, 5))

        self.tables_listbox = tk.Listbox(
            tables_frame,
            selectmode=tk.BROWSE,
            height=6,
            exportselection=False,
        )
        self.tables_listbox.grid(row=4, column=0, columnspan=3, sticky="nsew", padx=(5, 0), pady=5)
        self.tables_listbox.bind("<ButtonRelease-1>", self._on_tables_listbox_click)

        tables_scroll_y = ttk.Scrollbar(tables_frame, orient="vertical", command=self.tables_listbox.yview)
        tables_scroll_y.grid(row=4, column=3, sticky="ns", padx=(0, 5), pady=5)
        self.tables_listbox.configure(yscrollcommand=tables_scroll_y.set)

        tables_buttons = ttk.Frame(tables_frame)
        tables_buttons.grid(row=5, column=0, columnspan=4, sticky="w", padx=5, pady=(5, 0))

        ttk.Button(
            tables_buttons,
            text="Build SELECT from Selected Tables",
            command=self._on_build_query_from_tables,
        ).pack(side="left", padx=(0, 5))

        ttk.Button(
            tables_buttons,
            text="Add Selected to Export List",
            command=self._on_add_tables_to_export,
        ).pack(side="left", padx=(0, 5))

        ttk.Button(
            tables_buttons,
            text="Save Tables to JSON",
            command=self._on_save_tables_to_json,
        ).pack(side="left", padx=(0, 5))

        tables_frame.columnconfigure(0, weight=1)
        tables_frame.rowconfigure(4, weight=1)

        # --- Query and PowerShell tables frame (side by side) ---
        query_ps_frame = ttk.Frame(main_frame)
        query_ps_frame.pack(fill="both", expand=False, pady=(0, 10))

        # SQL Query on the left
        query_frame = ttk.LabelFrame(query_ps_frame, text="SQL Query", padding=10)
        query_frame.pack(side="left", fill="both", expand=True)

        self.query_text = tk.Text(query_frame, height=8, wrap=tk.WORD, font=("Consolas", 10))
        self.query_text.pack(side="left", fill="both", expand=True)

        query_scroll = ttk.Scrollbar(query_frame, orient="vertical", command=self.query_text.yview)
        query_scroll.pack(side="right", fill="y")
        self.query_text.configure(yscrollcommand=query_scroll.set)

        sample_sql = (
            "-- Enter your SQL query here\n"
            "-- Example: SELECT * FROM my_table LIMIT 100;\n"
        )
        self.query_text.insert("1.0", sample_sql)

        # Tables selected for PowerShell export on the right
        ps_tables_frame = ttk.LabelFrame(query_ps_frame, text="Tables for PowerShell CSV Export", padding=10)
        ps_tables_frame.pack(side="left", fill="y", expand=False, padx=(10, 0))

        self.ps_tables_listbox = tk.Listbox(
            ps_tables_frame,
            selectmode=tk.EXTENDED,
            height=10,
            exportselection=False,
        )
        self.ps_tables_listbox.pack(side="left", fill="both", expand=True, padx=(5, 0), pady=5)

        ps_tables_scroll = ttk.Scrollbar(ps_tables_frame, orient="vertical", command=self.ps_tables_listbox.yview)
        ps_tables_scroll.pack(side="right", fill="y", padx=(0, 5), pady=5)
        self.ps_tables_listbox.configure(yscrollcommand=ps_tables_scroll.set)

        # --- Buttons for execution and Power BI ---
        buttons_frame = ttk.Frame(main_frame)
        buttons_frame.pack(fill="x", expand=False, pady=(0, 10))

        ttk.Button(buttons_frame, text="Execute Query", command=self._on_execute_query).pack(
            side="left", padx=5
        )

        self.powerbi_button = ttk.Button(
            buttons_frame,
            text="Create Power BI Dataset",
            command=self._on_create_powerbi_dataset,
            state="disabled",
        )
        self.powerbi_button.pack(side="left", padx=5)

        ttk.Button(
            buttons_frame,
            text="Create PowerShell Script",
            command=self._on_create_powershell_script,
        ).pack(side="left", padx=5)

        ttk.Button(buttons_frame, text="Exit", command=self.root.quit).pack(side="right", padx=5)

        # --- Results frame (Treeview) ---
        results_frame = ttk.LabelFrame(main_frame, text="Results", padding=10)
        results_frame.pack(fill="both", expand=True)

        self.results_tree = ttk.Treeview(results_frame, show="headings")
        self.results_tree.pack(side="left", fill="both", expand=True)

        self.results_scroll_y = ttk.Scrollbar(results_frame, orient="vertical", command=self.results_tree.yview)
        self.results_scroll_y.pack(side="right", fill="y")
        self.results_scroll_x = ttk.Scrollbar(results_frame, orient="horizontal", command=self.results_tree.xview)
        self.results_scroll_x.pack(side="bottom", fill="x")

        self.results_tree.configure(yscrollcommand=self.results_scroll_y.set, xscrollcommand=self.results_scroll_x.set)

        # --- Status bar ---
        self.status_label = ttk.Label(main_frame, text="Ready", relief="sunken", anchor="w")
        self.status_label.pack(fill="x", side="bottom", pady=(5, 0))

        # Initialize visibility according to default DB type
        self._on_db_type_changed()
        # Initialize table load mode–dependent controls
        self._on_table_load_mode_changed()

    # ------------------------------------------------------------------
    # Connection helpers
    # ------------------------------------------------------------------
    def _update_default_port(self) -> None:
        """Set a sensible default port for the selected database type."""
        defaults = {
            "postgresql": "5432",
            "mysql": "3306",
            "sqlite": "",  # not used
            "oracle": "1521",
            "sqlserver": "1433",
            "informix": "9088",
            "dataverse": "443",
        }
        self.db_port.set(defaults.get(self.db_type.get(), ""))

    def _on_db_type_changed(self) -> None:
        """Adjust visible connection fields when DB type changes."""
        db_type = self.db_type.get()
        self._update_default_port()

        # First hide everything that is conditional
        for widget in [
            self._sqlite_label,
            self._sqlite_entry,
            self._sqlite_browse,
            self._dv_url_label,
            self._dv_url_entry,
            self._dv_client_label,
            self._dv_client_entry,
            self._dv_secret_label,
            self._dv_secret_entry,
            self._dv_tenant_label,
            self._dv_tenant_entry,
            self._sf_login_label,
            self._sf_login_entry,
            self._sf_client_label,
            self._sf_client_entry,
            self._sf_secret_label,
            self._sf_secret_entry,
            self._sf_user_label,
            self._sf_user_entry,
            self._sf_pwd_token_label,
            self._sf_pwd_token_entry,
        ]:
            widget.grid_remove()

        # Show or hide SQL Server specific controls (including layout)
        if db_type == "sqlserver":
            # Ensure controls are visible and enabled
            self._win_auth_check.grid()
            self._win_auth_check.state(["!disabled"])
            self._driver_frame.grid()
        else:
            # Hide SQL Server–only controls for other database types
            self._win_auth_check.grid_remove()
            self._driver_frame.grid_remove()

        # Traditional DB controls vs SQLite / Dataverse
        if db_type == "sqlite":
            # Hide traditional controls
            for widget in [
                self._host_label,
                self._host_entry,
                self._port_label,
                self._port_entry,
                self._db_label,
                self._db_entry,
                self._schema_label,
                self._schema_entry,
                self._user_label,
                self._user_entry,
                self._pwd_label,
                self._pwd_entry,
            ]:
                widget.grid_remove()

            # Show SQLite controls
            self._sqlite_label.grid(row=1, column=0, sticky="w", padx=5, pady=2)
            self._sqlite_entry.grid(row=1, column=1, columnspan=2, sticky="we", padx=5, pady=2)
            self._sqlite_browse.grid(row=1, column=3, sticky="w", padx=5, pady=2)

        elif db_type == "dataverse":
            # Hide traditional controls
            for widget in [
                self._host_label,
                self._host_entry,
                self._port_label,
                self._port_entry,
                self._db_label,
                self._db_entry,
                self._schema_label,
                self._schema_entry,
                self._user_label,
                self._user_entry,
                self._pwd_label,
                self._pwd_entry,
            ]:
                widget.grid_remove()

            # Show Dataverse controls (Environment URL, Client ID, Client Secret, Tenant ID)
            row = 1
            self._dv_url_label.grid(row=row, column=0, sticky="w", padx=5, pady=2)
            self._dv_url_entry.grid(row=row, column=1, columnspan=3, sticky="we", padx=5, pady=2)
            row += 1
            self._dv_client_label.grid(row=row, column=0, sticky="w", padx=5, pady=2)
            self._dv_client_entry.grid(row=row, column=1, columnspan=3, sticky="we", padx=5, pady=2)
            row += 1
            self._dv_secret_label.grid(row=row, column=0, sticky="w", padx=5, pady=2)
            self._dv_secret_entry.grid(row=row, column=1, columnspan=3, sticky="we", padx=5, pady=2)
            row += 1
            self._dv_tenant_label.grid(row=row, column=0, sticky="w", padx=5, pady=2)
            self._dv_tenant_entry.grid(row=row, column=1, columnspan=3, sticky="we", padx=5, pady=2)

        elif db_type == "salesforce":
            # Hide traditional controls
            for widget in [
                self._host_label,
                self._host_entry,
                self._port_label,
                self._port_entry,
                self._db_label,
                self._db_entry,
                self._schema_label,
                self._schema_entry,
                self._user_label,
                self._user_entry,
                self._pwd_label,
                self._pwd_entry,
            ]:
                widget.grid_remove()

            row = 1
            self._sf_login_label.grid(row=row, column=0, sticky="w", padx=5, pady=2)
            self._sf_login_entry.grid(row=row, column=1, columnspan=3, sticky="we", padx=5, pady=2)
            row += 1
            self._sf_client_label.grid(row=row, column=0, sticky="w", padx=5, pady=2)
            self._sf_client_entry.grid(row=row, column=1, columnspan=3, sticky="we", padx=5, pady=2)
            row += 1
            self._sf_secret_label.grid(row=row, column=0, sticky="w", padx=5, pady=2)
            self._sf_secret_entry.grid(row=row, column=1, columnspan=3, sticky="we", padx=5, pady=2)
            row += 1
            self._sf_user_label.grid(row=row, column=0, sticky="w", padx=5, pady=2)
            self._sf_user_entry.grid(row=row, column=1, columnspan=3, sticky="we", padx=5, pady=2)
            row += 1
            self._sf_pwd_token_label.grid(row=row, column=0, sticky="w", padx=5, pady=2)
            self._sf_pwd_token_entry.grid(row=row, column=1, columnspan=3, sticky="we", padx=5, pady=2)

        else:
            # Show traditional controls
            row = 1
            self._host_label.grid(row=row, column=0, sticky="w", padx=5, pady=2)
            self._host_entry.grid(row=row, column=1, sticky="w", padx=5, pady=2)
            self._port_label.grid(row=row, column=2, sticky="w", padx=5, pady=2)
            self._port_entry.grid(row=row, column=3, sticky="w", padx=5, pady=2)

            row += 1
            self._db_label.grid(row=row, column=0, sticky="w", padx=5, pady=2)
            self._db_entry.grid(row=row, column=1, sticky="w", padx=5, pady=2)
            self._schema_label.grid(row=row, column=2, sticky="w", padx=5, pady=2)
            self._schema_entry.grid(row=row, column=3, sticky="w", padx=5, pady=2)

            row += 1
            self._user_label.grid(row=row, column=0, sticky="w", padx=5, pady=2)
            self._user_entry.grid(row=row, column=1, sticky="w", padx=5, pady=2)
            self._pwd_label.grid(row=row, column=2, sticky="w", padx=5, pady=2)
            self._pwd_entry.grid(row=row, column=3, sticky="w", padx=5, pady=2)

    def _on_windows_auth_toggled(self) -> None:
        """Disable username/password fields when Windows auth is used."""
        if self.use_windows_auth.get():
            self._user_entry.configure(state="disabled")
            self._pwd_entry.configure(state="disabled")
        else:
            self._user_entry.configure(state="normal")
            self._pwd_entry.configure(state="normal")

    def _browse_sqlite(self) -> None:
        """Let the user pick a SQLite database file."""
        filename = filedialog.askopenfilename(
            title="Select SQLite Database",
            filetypes=[("SQLite files", "*.db *.sqlite *.sqlite3"), ("All files", "*.*")],
        )
        if filename:
            self.sqlite_path.set(filename)

    def _browse_output_folder(self) -> None:
        """Select the folder where export files will be written."""
        folder = filedialog.askdirectory(title="Select Output Folder")
        if folder:
            self.output_folder.set(folder)

    def _browse_tables_json_file(self) -> None:
        """Let the user pick a JSON file containing table metadata."""
        filename = filedialog.askopenfilename(
            title="Select Tables JSON File",
            filetypes=[("JSON files", "*.json"), ("All files", "*.*")],
        )
        if filename:
            self.tables_json_path.set(filename)

    # ------------------------------------------------------------------
    # Validation and connection testing
    # ------------------------------------------------------------------
    def _validate_connection_inputs(self, test_only: bool = False) -> bool:
        """Validate the connection and output settings.

        If test_only is True, only validate connection details.
        """
        db_type = self.db_type.get()

        if db_type == "sqlite":
            if not self.sqlite_path.get():
                messagebox.showerror("Validation Error", "Please select a SQLite database file.")
                return False
        elif db_type == "dataverse":
            if not self.dataverse_env_url.get().strip():
                messagebox.showerror("Validation Error", "Please enter Dataverse Environment URL.")
                return False
            if not self.dataverse_client_id.get().strip():
                messagebox.showerror("Validation Error", "Please enter Dataverse Client ID.")
                return False
            if not self.dataverse_client_secret.get().strip():
                messagebox.showerror("Validation Error", "Please enter Dataverse Client Secret.")
                return False
            if not self.dataverse_tenant_id.get().strip():
                messagebox.showerror("Validation Error", "Please enter Dataverse Tenant ID.")
                return False
        elif db_type == "salesforce":
            if not self.sf_login_url.get().strip():
                messagebox.showerror("Validation Error", "Please enter Salesforce Login URL.")
                return False
            if not self.sf_client_id.get().strip():
                messagebox.showerror("Validation Error", "Please enter Salesforce Client ID.")
                return False
            if not self.sf_client_secret.get().strip():
                messagebox.showerror("Validation Error", "Please enter Salesforce Client Secret.")
                return False
            if not self.sf_username.get().strip():
                messagebox.showerror("Validation Error", "Please enter Salesforce Username.")
                return False
            if not self.sf_password_token.get().strip():
                messagebox.showerror("Validation Error", "Please enter Salesforce Password + Security Token.")
                return False
        else:
            if not self.db_host.get().strip():
                messagebox.showerror("Validation Error", "Please enter database host.")
                return False
            if not self.db_port.get().strip():
                messagebox.showerror("Validation Error", "Please enter database port.")
                return False
            try:
                int(self.db_port.get())
            except ValueError:
                messagebox.showerror("Validation Error", "Port must be a number.")
                return False
            if not self.db_name.get().strip():
                messagebox.showerror("Validation Error", "Please enter database name.")
                return False
            if not self.use_windows_auth.get():
                if not self.db_username.get().strip():
                    messagebox.showerror("Validation Error", "Please enter username.")
                    return False
                if not self.db_password.get().strip():
                    messagebox.showerror("Validation Error", "Please enter password.")
                    return False

        if test_only:
            return True

        # Require output folder if any export beyond GUI is selected
        if (
            self.export_text.get()
            or self.export_csv.get()
            or self.export_excel.get()
            or self.export_json.get()
            or self.export_xml.get()
            or self.export_html.get()
            or self.export_pdf.get()
            or self.export_markdown.get()
            or self.enable_powerbi_export.get()
        ) and not self.output_folder.get().strip():
            messagebox.showerror("Validation Error", "Please select an output folder.")
            return False

        return True

    def _build_parser_for_supported_types(self):
        """Build a DatabaseParser instance for supported server databases.

        Returns None if DatabaseParser is unavailable or the DB type is not
        one of the types it supports.
        """
        if DatabaseParser is None:
            return None

        db_type = self.db_type.get()
        if db_type not in {"postgresql", "sqlserver", "oracle", "informix", "dataverse"}:
            return None

        if db_type == "dataverse":
            return DatabaseParser(
                db_type="dataverse",
                host=self.dataverse_env_url.get().strip(),
                port=443,
                database="dataverse",
                username=self.dataverse_client_id.get().strip(),
                password=self.dataverse_client_secret.get().strip(),
                schema=self.dataverse_tenant_id.get().strip(),
                dataverse_table_limit=0,
            )

        return DatabaseParser(
            db_type=db_type,
            host=self.db_host.get().strip(),
            port=int(self.db_port.get()),
            database=self.db_name.get().strip(),
            username=self.db_username.get().strip() if not self.use_windows_auth.get() else None,
            password=self.db_password.get().strip() if not self.use_windows_auth.get() else None,
            schema=self.db_schema.get().strip() or None,
            use_windows_auth=self.use_windows_auth.get() if db_type == "sqlserver" else False,
            sqlserver_driver=self.sqlserver_driver.get(),
        )

    def _load_table_names_with_parser(self, include_columns: bool = False):
        """Load table names (and optionally column names) using DatabaseParser.

        Returns a list of (display_name, query_name) tuples.
        When include_columns is True, self._table_columns is populated with
        table_name -> [column_name, ...] for tables where metadata is
        available.
        """
        parser = self._build_parser_for_supported_types()
        if not parser:
            raise RuntimeError("DatabaseParser is not available for this database type.")

        schema_data = parser.parse_schema(
            include_tables=True,
            include_views=False,
            include_indexes=False,
            include_constraints=False,
            include_relationships=False,
        )

        tables = schema_data.get("tables", []) or []
        items = []

        # Reset column metadata; repopulate when requested
        if include_columns:
            self._table_columns = {}

        if self.db_type.get() == "dataverse":
            for t in tables:
                logical_name = t.get("logical_name") or t.get("name") or ""
                display = t.get("name") or logical_name
                if logical_name:
                    items.append((str(display), str(logical_name)))
                    if include_columns:
                        cols = []
                        for c in t.get("columns", []) or []:
                            name = c.get("name")
                            if name:
                                cols.append(str(name))
                        self._table_columns[str(logical_name)] = cols
        else:
            for t in tables:
                name = t.get("name")
                if name:
                    items.append((str(name), str(name)))
                    if include_columns:
                        cols = []
                        for c in t.get("columns", []) or []:
                            cname = c.get("name")
                            if cname:
                                cols.append(str(cname))
                        self._table_columns[str(name)] = cols

        return items

    def _test_connection(self) -> None:
        """Test that the database settings can be used to connect."""
        if not self._validate_connection_inputs(test_only=True):
            return

        db_type = self.db_type.get()
        self._set_status(f"Testing connection to {db_type}...", "blue")
        self.root.update()

        try:
            if db_type == "salesforce":
                if requests is None:
                    raise ImportError(
                        "The 'requests' package is required for Salesforce support. "
                        "Install with: pip install requests"
                    )

                login_url = self.sf_login_url.get().strip().rstrip("/") or "https://login.salesforce.com"
                token_url = f"{login_url}/services/oauth2/token"

                body = {
                    "grant_type": "password",
                    "client_id": self.sf_client_id.get().strip(),
                    "client_secret": self.sf_client_secret.get().strip(),
                    "username": self.sf_username.get().strip(),
                    "password": self.sf_password_token.get().strip(),
                }

                resp = requests.post(token_url, data=body)
                if resp.ok and "access_token" in resp.json():
                    messagebox.showinfo("Connection Successful", "Successfully authenticated to Salesforce.")
                    self._set_status("Salesforce connection successful.", "green")
                else:
                    try:
                        err_json = resp.json()
                        err_msg = err_json.get("error_description") or str(err_json)
                    except Exception:
                        err_msg = resp.text
                    messagebox.showerror("Connection Failed", f"Salesforce authentication failed:\n\n{err_msg}")
                    self._set_status("Salesforce connection failed.", "red")
                return

            if db_type in {"postgresql", "sqlserver", "oracle", "informix", "dataverse"} and DatabaseParser:
                parser = self._build_parser_for_supported_types()
                if not parser:
                    raise RuntimeError("DatabaseParser is not available.")
                ok, err = parser.test_connection()
                if ok:
                    messagebox.showinfo("Connection Successful", "Successfully connected to the database.")
                    self._set_status("Connection successful.", "green")
                else:
                    messagebox.showerror("Connection Failed", f"Failed to connect to the database.\n\n{err}")
                    self._set_status("Connection failed.", "red")
                return

            if db_type == "sqlite":
                # Simple sqlite3 connection
                sqlite3.connect(self.sqlite_path.get())
                messagebox.showinfo("Connection Successful", "Successfully opened SQLite database.")
                self._set_status("SQLite connection successful.", "green")
                return

            if db_type == "mysql":
                try:
                    import mysql.connector  # type: ignore
                except ImportError:
                    raise ImportError(
                        "mysql-connector-python is required for MySQL support.\n"
                        "Install with: pip install mysql-connector-python"
                    )

                conn = mysql.connector.connect(
                    host=self.db_host.get().strip(),
                    port=int(self.db_port.get()),
                    database=self.db_name.get().strip(),
                    user=self.db_username.get().strip(),
                    password=self.db_password.get().strip(),
                )
                conn.close()
                messagebox.showinfo("Connection Successful", "Successfully connected to MySQL database.")
                self._set_status("MySQL connection successful.", "green")
                return

            # If we reach here, it's an unsupported combination
            raise RuntimeError("Unsupported database type or missing driver.")

        except Exception as ex:
            messagebox.showerror("Connection Error", f"Failed to connect: {ex}")
            self._set_status("Connection error.", "red")

    def _on_table_load_mode_changed(self) -> None:
        """Enable/disable JSON-related controls based on source selection."""
        mode = self.table_load_mode.get()
        state = "normal" if mode == "json" else "disabled"
        if hasattr(self, "_tables_json_entry") and self._tables_json_entry is not None:
            self._tables_json_entry.configure(state=state)
        if hasattr(self, "_tables_json_browse") and self._tables_json_browse is not None:
            self._tables_json_browse.configure(state=state)

    def _on_load_tables(self) -> None:
        """Load tables either from the data source or from JSON."""
        if self.table_load_mode.get() == "json":
            self._load_tables_from_json_file()
        else:
            self._load_tables_from_database()

    def _load_tables_from_database(self) -> None:
        """Load tables from the connected database into the listbox."""
        if not self._validate_connection_inputs(test_only=True):
            return

        db_type = self.db_type.get()
        self._set_status("Loading table list from database...", "blue")
        self.root.update()

        include_columns = self.include_columns_with_tables.get()

        try:
            items = []

            if db_type in {"postgresql", "sqlserver", "oracle", "informix", "dataverse"} and DatabaseParser:
                items = self._load_table_names_with_parser(include_columns=include_columns)

            elif db_type == "sqlite":
                conn = sqlite3.connect(self.sqlite_path.get())
                try:
                    cur = conn.cursor()
                    cur.execute(
                        "SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%' ORDER BY name"
                    )
                    rows = cur.fetchall()
                    items = [(row[0], row[0]) for row in rows]

                    if include_columns:
                        self._table_columns = {}
                        for row in rows:
                            table_name = str(row[0])
                            safe_name = table_name.replace("'", "''")
                            cur.execute(f"PRAGMA table_info('{safe_name}')")
                            cols = [str(r[1]) for r in cur.fetchall()]
                            self._table_columns[table_name] = cols
                finally:
                    conn.close()

            elif db_type == "mysql":
                try:
                    import mysql.connector  # type: ignore
                except ImportError:
                    raise ImportError(
                        "mysql-connector-python is required for MySQL support.\n"
                        "Install with: pip install mysql-connector-python"
                    )

                conn = mysql.connector.connect(
                    host=self.db_host.get().strip(),
                    port=int(self.db_port.get()),
                    database=self.db_name.get().strip(),
                    user=self.db_username.get().strip(),
                    password=self.db_password.get().strip(),
                )
                try:
                    cur = conn.cursor()
                    cur.execute("SHOW TABLES")
                    rows = cur.fetchall()
                    for r in rows:
                        # MySQL returns table name in first column
                        if not r:
                            continue
                        name = r[0]
                        items.append((str(name), str(name)))

                    if include_columns:
                        self._table_columns = {}
                        for r in rows:
                            if not r:
                                continue
                            name = str(r[0])
                            cur.execute(f"SHOW COLUMNS FROM `{name}`")
                            cols = [str(c[0]) for c in cur.fetchall()]
                            self._table_columns[name] = cols
                finally:
                    conn.close()

            elif db_type == "salesforce":
                if requests is None:
                    raise ImportError(
                        "The 'requests' package is required for Salesforce support. "
                        "Install with: pip install requests"
                    )

                login_url = self.sf_login_url.get().strip().rstrip("/") or "https://login.salesforce.com"
                token_url = f"{login_url}/services/oauth2/token"

                body = {
                    "grant_type": "password",
                    "client_id": self.sf_client_id.get().strip(),
                    "client_secret": self.sf_client_secret.get().strip(),
                    "username": self.sf_username.get().strip(),
                    "password": self.sf_password_token.get().strip(),
                }

                resp = requests.post(token_url, data=body)
                if not (resp.ok and "access_token" in resp.json()):
                    try:
                        err_json = resp.json()
                        err_msg = err_json.get("error_description") or str(err_json)
                    except Exception:
                        err_msg = resp.text
                    raise RuntimeError(f"Salesforce authentication failed: {err_msg}")

                token_data = resp.json()
                access_token = token_data["access_token"]
                instance_url = token_data.get("instance_url", login_url)

                headers = {
                    "Authorization": f"Bearer {access_token}",
                    "Accept": "application/json",
                }

                # Use a recent API version; user can adjust script if needed
                api_version = "v59.0"
                sobjects_url = f"{instance_url}/services/data/{api_version}/sobjects/"
                sobj_resp = requests.get(sobjects_url, headers=headers)
                sobj_resp.raise_for_status()

                data = sobj_resp.json()
                sobjects = data.get("sobjects", [])
                for sobj in sobjects:
                    if not sobj.get("queryable", False):
                        continue
                    name = sobj.get("name")
                    label = sobj.get("label") or name
                    if name:
                        display = f"{name} ({label})" if label and label != name else name
                        items.append((display, name))

            else:
                raise RuntimeError("Loading tables is not supported for this database type.")

            # Store full, unfiltered list and reset selection
            self._all_table_items = sorted(items, key=lambda x: x[0].lower())
            self._selected_table_names.clear()
            self.tables_filter_text.set("")
            self._apply_table_filter()

            if items:
                self._set_status(f"Loaded {len(items)} tables.", "green")
            else:
                self._set_status("No tables found.", "orange")

        except Exception as ex:
            messagebox.showerror("Table Load Error", f"Failed to load tables:\n\n{ex}")
            self._set_status("Failed to load tables.", "red")

    def _load_tables_from_json_file(self) -> None:
        """Load table list (and optional columns) from a JSON file."""
        path = self.tables_json_path.get().strip()
        if not path:
            # Prompt the user to select a JSON file if none specified
            filename = filedialog.askopenfilename(
                title="Select Tables JSON File",
                filetypes=[("JSON files", "*.json"), ("All files", "*.*")],
            )
            if not filename:
                return
            path = filename
            self.tables_json_path.set(path)

        self._set_status("Loading table list from JSON...", "blue")
        self.root.update()

        try:
            with open(path, "r", encoding="utf-8") as f:
                data = json.load(f)

            # Support two simple formats:
            # 1) {{"tables": [ ... ]}}
            # 2) [ ... ]
            if isinstance(data, dict) and "tables" in data:
                table_entries = data.get("tables", [])
            else:
                table_entries = data

            if not isinstance(table_entries, list):
                raise ValueError("JSON file must contain a 'tables' array or be a list of tables.")

            items = []
            self._table_columns = {}

            for entry in table_entries:
                display = None
                name = None
                columns = None

                if isinstance(entry, str):
                    name = entry
                    display = entry
                elif isinstance(entry, dict):
                    name = entry.get("name") or entry.get("table")
                    display = entry.get("display") or name
                    cols_val = entry.get("columns")
                    if isinstance(cols_val, list):
                        # Columns can be a list of strings or objects
                        cols = []
                        for c in cols_val:
                            if isinstance(c, str):
                                cols.append(c)
                            elif isinstance(c, dict):
                                cname = c.get("name") or c.get("column")
                                if cname:
                                    cols.append(str(cname))
                        columns = cols
                else:
                    continue

                if not name:
                    continue

                display = str(display or name)
                name = str(name)
                items.append((display, name))
                if columns:
                    self._table_columns[name] = [str(c) for c in columns]

            self._all_table_items = sorted(items, key=lambda x: x[0].lower())
            self._selected_table_names.clear()
            self.tables_filter_text.set("")
            self._apply_table_filter()

            if items:
                self._set_status(f"Loaded {len(items)} tables from JSON.", "green")
            else:
                self._set_status("No tables found in JSON file.", "orange")
        except Exception as ex:
            messagebox.showerror("Table Load Error", f"Failed to load tables from JSON:\n\n{ex}")
            self._set_status("Failed to load tables from JSON.", "red")

    def _on_save_tables_to_json(self) -> None:
        """Save the current table list to a JSON file.

        The file will contain an array of table objects with optional
        column lists, depending on the "Include column names" option.
        """
        if not self._all_table_items:
            messagebox.showwarning("No Tables", "No tables are loaded to save.")
            return

        initial_dir = self.output_folder.get().strip() or str(Path.cwd())
        filename = filedialog.asksaveasfilename(
            title="Save Tables JSON File",
            defaultextension=".json",
            filetypes=[("JSON files", "*.json"), ("All files", "*.*")],
            initialdir=initial_dir,
            initialfile="tables.json",
        )
        if not filename:
            return

        include_columns = self.include_columns_with_tables.get()

        tables_payload = []
        for display, name in self._all_table_items:
            entry = {"name": name}
            # Preserve a friendly display label when it differs from name
            if display != name:
                entry["display"] = display

            if include_columns:
                cols = self._table_columns.get(name)
                if cols:
                    entry["columns"] = list(cols)

            tables_payload.append(entry)

        payload = {
            "version": 1,
            "db_type": self.db_type.get(),
            "tables": tables_payload,
        }

        try:
            with open(filename, "w", encoding="utf-8") as f:
                json.dump(payload, f, ensure_ascii=False, indent=2)
        except Exception as ex:
            messagebox.showerror("Save Error", f"Failed to save tables JSON file:\n\n{ex}")
            return

        messagebox.showinfo(
            "Tables Saved",
            f"Table list saved to JSON file:\n{filename}\n\n"
            "Use 'Load tables from: JSON file' to reload this list later.",
        )

    def _apply_table_filter(self, *args) -> None:
        """Apply the current filter text to the full table list."""
        if not self.tables_listbox:
            return

        filter_text = (self.tables_filter_text.get() or "").strip().lower()

        if not self._all_table_items:
            # Ensure UI is cleared when no items
            self.tables_listbox.delete(0, tk.END)
            self._table_display_to_name.clear()
            return

        if not filter_text:
            items = list(self._all_table_items)
        else:
            items = [
                (display, name)
                for display, name in self._all_table_items
                if filter_text in display.lower() or filter_text in str(name).lower()
            ]

        # Rebuild listbox with checkbox-style prefixes based on selection state
        self.tables_listbox.delete(0, tk.END)
        self._table_display_to_name.clear()

        for display, name in items:
            prefix = "[x] " if name in self._selected_table_names else "[ ] "
            label = f"{prefix}{display}"
            self.tables_listbox.insert(tk.END, label)
            self._table_display_to_name[label] = name

        # Clear the native selection highlight to rely on checkmarks instead
        self.tables_listbox.selection_clear(0, tk.END)

    def _on_tables_filter_changed(self, event=None) -> None:
        """Handle typing in the filter entry by reapplying the filter."""
        self._apply_table_filter()

    def _on_tables_listbox_click(self, event) -> None:
        """Toggle checkbox-style selection when the user clicks on a table."""
        if not self.tables_listbox:
            return

        index = self.tables_listbox.nearest(event.y)
        if index < 0:
            return

        label = self.tables_listbox.get(index)
        name = self._table_display_to_name.get(label)
        if not name:
            return

        if name in self._selected_table_names:
            self._selected_table_names.remove(name)
        else:
            self._selected_table_names.add(name)

        # Reapply filter to refresh the displayed checkmarks
        self._apply_table_filter()

    def _get_selected_table_names(self):
        """Return selected table names in the order of the full list."""
        if not self._all_table_items or not self._selected_table_names:
            return []

        selected = []
        seen = set()
        for display, name in self._all_table_items:
            if name in self._selected_table_names and name not in seen:
                selected.append(name)
                seen.add(name)
        return selected

    def _on_build_query_from_tables(self) -> None:
        """Build a basic SELECT statement from selected tables."""
        if not self.tables_listbox:
            return

        selected_names = self._get_selected_table_names()
        if not selected_names:
            messagebox.showwarning("No Tables Selected", "Unable to resolve selected table names.")
            return

        # Build a simple, database-agnostic SELECT template
        if len(selected_names) == 1:
            table = selected_names[0]
            sql = (
                f"SELECT *\nFROM {table}\n"
                "-- Add WHERE conditions as needed\n"
            )
        else:
            first = selected_names[0]
            others = selected_names[1:]
            lines = [f"SELECT *", f"FROM {first}"]
            for t in others:
                lines.append(f"-- JOIN {t} ON ...")
            sql = "\n".join(lines) + "\n"

        self.query_text.delete("1.0", tk.END)
        self.query_text.insert("1.0", sql)
        self._set_status("Query template created from selected tables.", "green")

    def _on_add_tables_to_export(self) -> None:
        """Add currently selected tables into the PowerShell export list."""
        if not self.tables_listbox or not self.ps_tables_listbox:
            return

        selected_names = self._get_selected_table_names()
        if not selected_names:
            messagebox.showwarning("No Tables Selected", "Please select one or more tables first.")
            return

        # Build a set of existing names to avoid duplicates
        existing = set()
        for i in range(self.ps_tables_listbox.size()):
            existing.add(self.ps_tables_listbox.get(i))

        added = 0
        for name in selected_names:
            # Use the logical/query name when available (e.g. Dataverse logical name)
            if name not in existing:
                self.ps_tables_listbox.insert(tk.END, name)
                existing.add(name)
                added += 1

        if added:
            self._set_status(f"Added {added} table(s) to PowerShell export list.", "green")
        else:
            self._set_status("Selected tables were already in the export list.", "orange")

    # ------------------------------------------------------------------
    # Query execution
    # ------------------------------------------------------------------
    def _on_execute_query(self) -> None:
        """Handle Execute Query button click."""
        if not self._validate_connection_inputs(test_only=False):
            return

        sql = self.query_text.get("1.0", tk.END).strip()
        if not sql or sql.startswith("-- Enter your SQL query"):
            messagebox.showerror("Validation Error", "Please enter a SQL query to execute.")
            return

        db_type = self.db_type.get()
        self._set_status(f"Executing query on {db_type}...", "blue")
        self.root.update()

        try:
            columns, rows = self._execute_query_internal(sql)
            self.last_columns = columns or []
            self.last_rows = list(rows) if rows else []

            if not self.last_columns:
                self._clear_results()
                messagebox.showinfo(
                    "Query Executed",
                    "Query executed successfully. No result set was returned (e.g. INSERT/UPDATE/DELETE).",
                )
                self._set_status("Query executed (no results).", "green")
                self.powerbi_button.configure(state="disabled")
                return

            # Display in GUI if requested
            if self.export_gui.get():
                self._display_results_in_tree(self.last_columns, self.last_rows)

            # Export to files if requested
            if (
                self.export_text.get()
                or self.export_csv.get()
                or self.export_excel.get()
                or self.export_json.get()
                or self.export_xml.get()
                or self.export_html.get()
                or self.export_pdf.get()
                or self.export_markdown.get()
            ):
                self._export_results(self.last_columns, self.last_rows)

            # Enable Power BI button when results exist
            if self.enable_powerbi_export.get() and self.last_rows and self.last_columns:
                self.powerbi_button.configure(state="normal")
            else:
                self.powerbi_button.configure(state="disabled")

            self._set_status(f"Query executed successfully. {len(self.last_rows)} rows returned.", "green")

        except Exception as ex:
            messagebox.showerror("Query Error", f"Failed to execute query:\n\n{ex}")
            self._set_status("Query execution failed.", "red")
            self.powerbi_button.configure(state="disabled")

    def _execute_query_internal(self, sql_query: str):
        """Execute the query depending on the database type.

        Returns (column_names, rows).
        """
        db_type = self.db_type.get()

        # Use DatabaseParser for supported server DBs
        if db_type in {"postgresql", "sqlserver", "oracle", "informix", "dataverse"} and DatabaseParser:
            parser = self._build_parser_for_supported_types()
            if not parser:
                raise RuntimeError("DatabaseParser is not available for this database type.")
            try:
                cols, rows = parser.execute_custom_query(sql_query)
                parser.disconnect()
                return cols, rows
            except Exception:
                # Ensure disconnect on failure
                try:
                    parser.disconnect()
                except Exception:
                    pass
                raise

        if db_type == "sqlite":
            conn = sqlite3.connect(self.sqlite_path.get())
            try:
                cur = conn.cursor()
                cur.execute(sql_query)
                if cur.description is None:
                    conn.commit()
                    return [], []
                cols = [d[0] for d in cur.description]
                rows = cur.fetchall()
                return cols, rows
            finally:
                conn.close()

        if db_type == "mysql":
            try:
                import mysql.connector  # type: ignore
            except ImportError:
                raise ImportError(
                    "mysql-connector-python is required for MySQL support.\n"
                    "Install with: pip install mysql-connector-python"
                )

            conn = mysql.connector.connect(
                host=self.db_host.get().strip(),
                port=int(self.db_port.get()),
                database=self.db_name.get().strip(),
                user=self.db_username.get().strip(),
                password=self.db_password.get().strip(),
            )
            try:
                cur = conn.cursor()
                cur.execute(sql_query)
                if cur.description is None:
                    conn.commit()
                    return [], []
                cols = [d[0] for d in cur.description]
                rows = cur.fetchall()
                return cols, rows
            finally:
                conn.close()

        if db_type == "salesforce":
            if requests is None:
                raise ImportError(
                    "The 'requests' package is required for Salesforce support. "
                    "Install with: pip install requests"
                )

            # Very small subset of SQL translated to SOQL:
            #   SELECT col1, col2 FROM ObjectName [WHERE ...]
            sql = sql_query.strip().rstrip(";")
            if not sql.lower().startswith("select "):
                raise ValueError(
                    "Salesforce queries must start with SELECT and use SOQL-compatible syntax."
                )

            lower_sql = sql.lower()
            from_idx = lower_sql.find(" from ")
            if from_idx == -1:
                raise ValueError("Could not find FROM clause in Salesforce query.")

            select_clause = sql[6:from_idx].strip()
            remainder = sql[from_idx + 6 :].strip()

            parts = remainder.split(None, 1)
            if not parts:
                raise ValueError("Salesforce query must specify an object name after FROM.")
            object_name = parts[0]
            tail = parts[1] if len(parts) > 1 else ""

            soql = f"SELECT {select_clause} FROM {object_name}"
            if tail:
                soql = f"{soql} {tail}"

            login_url = self.sf_login_url.get().strip().rstrip("/") or "https://login.salesforce.com"
            token_url = f"{login_url}/services/oauth2/token"

            body = {
                "grant_type": "password",
                "client_id": self.sf_client_id.get().strip(),
                "client_secret": self.sf_client_secret.get().strip(),
                "username": self.sf_username.get().strip(),
                "password": self.sf_password_token.get().strip(),
            }

            resp = requests.post(token_url, data=body)
            if not (resp.ok and "access_token" in resp.json()):
                try:
                    err_json = resp.json()
                    err_msg = err_json.get("error_description") or str(err_json)
                except Exception:
                    err_msg = resp.text
                raise RuntimeError(f"Salesforce authentication failed: {err_msg}")

            token_data = resp.json()
            access_token = token_data["access_token"]
            instance_url = token_data.get("instance_url", login_url)

            headers = {
                "Authorization": f"Bearer {access_token}",
                "Accept": "application/json",
            }

            api_version = "v59.0"
            query_url = f"{instance_url}/services/data/{api_version}/query"
            params = {"q": soql}

            q_resp = requests.get(query_url, headers=headers, params=params)
            q_resp.raise_for_status()
            data = q_resp.json()

            records = data.get("records", [])
            if not records:
                return [], []

            # Columns are all keys except attributes
            sample = records[0]
            columns = [k for k in sample.keys() if k != "attributes"]
            rows = []
            for rec in records:
                rows.append([rec.get(col) for col in columns])
            return columns, rows

        raise RuntimeError("Unsupported database type or missing driver.")

    # ------------------------------------------------------------------
    # Results display and export helpers
    # ------------------------------------------------------------------
    def _clear_results(self) -> None:
        """Remove all rows/columns from the Treeview."""
        self.results_tree.delete(*self.results_tree.get_children())
        self.results_tree["columns"] = []

    def _display_results_in_tree(self, columns, rows) -> None:
        """Display query results in the Treeview widget."""
        self._clear_results()
        if not columns:
            return

        self.results_tree["columns"] = list(range(len(columns)))

        for idx, col_name in enumerate(columns):
            col_id = str(idx)
            self.results_tree.heading(col_id, text=col_name)
            self.results_tree.column(col_id, width=max(80, min(300, len(str(col_name)) * 12)))

        for row in rows:
            values = [str(v) if v is not None else "" for v in row]
            self.results_tree.insert("", tk.END, values=values)

    def _export_results(self, columns, rows) -> None:
        """Export results in all selected formats."""
        if not columns or not rows:
            return

        output_dir = Path(self.output_folder.get())
        output_dir.mkdir(parents=True, exist_ok=True)

        base_name = "query_results"
        # Try to include database name when available
        if self.db_type.get() == "sqlite" and self.sqlite_path.get():
            base_name = Path(self.sqlite_path.get()).stem + "_results"
        elif self.db_type.get() == "dataverse" and self.dataverse_env_url.get():
            base_name = "dataverse_results"
        elif self.db_name.get():
            base_name = self.db_name.get().replace(" ", "_") + "_results"

        if self.export_text.get():
            self._export_as_text(output_dir / f"{base_name}.txt", columns, rows)

        if self.export_csv.get():
            self._export_as_csv(output_dir / f"{base_name}.csv", columns, rows)

        if self.export_excel.get():
            self._export_as_excel(output_dir / f"{base_name}.xlsx", columns, rows)

        if self.export_json.get():
            self._export_as_json(output_dir / f"{base_name}.json", columns, rows)

        if self.export_xml.get():
            self._export_as_xml(output_dir / f"{base_name}.xml", columns, rows)

        if self.export_html.get() or self.export_pdf.get():
            html_path = self._export_as_html(output_dir / f"{base_name}.html", columns, rows)
            if self.export_pdf.get():
                self._export_as_pdf(html_path, output_dir / f"{base_name}.pdf")

        if self.export_markdown.get():
            self._export_as_markdown(output_dir / f"{base_name}.md", columns, rows)

        messagebox.showinfo("Export Complete", f"Results exported to {output_dir}.")

    def _export_as_text(self, path: Path, columns, rows) -> None:
        """Export results as a simple fixed-width text table."""
        # Determine column widths based on a preview of rows
        preview_rows = rows[:100]
        col_widths = []
        for idx, col in enumerate(columns):
            max_width = len(str(col))
            for r in preview_rows:
                if idx < len(r):
                    val = "" if r[idx] is None else str(r[idx])
                    max_width = max(max_width, len(val))
            col_widths.append(min(max_width, 80))

        with open(path, "w", encoding="utf-8") as f:
            # Header
            header = " | ".join(str(col).ljust(col_widths[i]) for i, col in enumerate(columns))
            f.write(header + "\n")
            f.write("-" * len(header) + "\n")

            for r in rows:
                row_str = " | ".join(
                    ("" if r[i] is None else str(r[i]))[: col_widths[i]].ljust(col_widths[i])
                    for i in range(len(columns))
                )
                f.write(row_str + "\n")

    def _export_as_csv(self, path: Path, columns, rows) -> None:
        """Export results as CSV."""
        with open(path, "w", encoding="utf-8", newline="") as f:
            writer = csv.writer(f)
            writer.writerow(columns)
            writer.writerows(rows)

    def _export_as_excel(self, path: Path, columns, rows) -> None:
        """Export results to an Excel file using pandas."""
        try:
            import pandas as pd  # type: ignore
        except ImportError:
            messagebox.showwarning(
                "Excel Export Skipped",
                "pandas is required for Excel export. Install with: pip install pandas openpyxl",
            )
            return

        data = [list(r) for r in rows]
        df = pd.DataFrame(data, columns=columns)
        try:
            df.to_excel(path, index=False, engine="openpyxl")
        except Exception as ex:
            messagebox.showerror("Excel Export Error", f"Failed to export to Excel:\n\n{ex}")

    def _export_as_json(self, path: Path, columns, rows) -> None:
        """Export results as JSON array of objects."""
        data = []
        for r in rows:
            obj = {str(columns[i]): r[i] for i in range(len(columns))}
            data.append(obj)
        with open(path, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)

    def _export_as_xml(self, path: Path, columns, rows) -> None:
        """Export results as a simple XML document."""
        from xml.sax.saxutils import escape

        with open(path, "w", encoding="utf-8") as f:
            f.write("<?xml version=\"1.0\" encoding=\"UTF-8\"?>\n")
            f.write("<rows>\n")
            for r in rows:
                f.write("  <row>\n")
                for i, col in enumerate(columns):
                    tag = str(col).replace(" ", "_")
                    val = "" if r[i] is None else escape(str(r[i]))
                    f.write(f"    <{tag}>{val}</{tag}>\n")
                f.write("  </row>\n")
            f.write("</rows>\n")

    def _export_as_html(self, path: Path, columns, rows) -> Path:
        """Export results as a simple standalone HTML table."""
        with open(path, "w", encoding="utf-8") as f:
            f.write("<!DOCTYPE html>\n<html lang=\"en\">\n<head>\n")
            f.write("  <meta charset=\"UTF-8\">\n")
            f.write("  <title>Query Results</title>\n")
            f.write("  <style>\n")
            f.write("    table { border-collapse: collapse; width: 100%; }\n")
            f.write("    th, td { border: 1px solid #ccc; padding: 4px 8px; font-family: Arial, sans-serif; font-size: 12px; }\n")
            f.write("    th { background-color: #f0f0f0; }\n")
            f.write("    tbody tr:nth-child(even) { background-color: #fafafa; }\n")
            f.write("  </style>\n")
            f.write("</head>\n<body>\n")
            f.write("<h2>Query Results</h2>\n")
            f.write("<table>\n<thead><tr>")
            for col in columns:
                f.write(f"<th>{col}</th>")
            f.write("</tr></thead>\n<tbody>\n")
            for r in rows:
                f.write("<tr>")
                for val in r:
                    cell = "" if val is None else str(val)
                    f.write(f"<td>{cell}</td>")
                f.write("</tr>\n")
            f.write("</tbody>\n</table>\n")
            f.write("</body>\n</html>\n")
        return path

    def _export_as_pdf(self, html_path: Path, pdf_path: Path) -> None:
        """Export results to PDF by converting the generated HTML.

        Tries pdfkit (wkhtmltopdf) first, then WeasyPrint if available.
        """
        try:
            import pdfkit  # type: ignore

            config = None
            wkhtmltopdf_paths = [
                r"C:\\Program Files\\wkhtmltopdf\\bin\\wkhtmltopdf.exe",
                r"C:\\Program Files (x86)\\wkhtmltopdf\\bin\\wkhtmltopdf.exe",
            ]
            for p in wkhtmltopdf_paths:
                if os.path.exists(p):
                    config = pdfkit.configuration(wkhtmltopdf=p)
                    break

            options = {
                "enable-local-file-access": None,
                "encoding": "UTF-8",
                "page-size": "A4",
                "margin-top": "15mm",
                "margin-right": "15mm",
                "margin-bottom": "15mm",
                "margin-left": "15mm",
            }

            pdfkit.from_file(str(html_path), str(pdf_path), options=options, configuration=config)
            return
        except ImportError:
            # Try WeasyPrint
            pass
        except Exception as ex:
            messagebox.showwarning(
                "PDF Export Warning",
                f"PDF export via pdfkit failed: {ex}\n\n"
                "You can still open the HTML file and use 'Print to PDF'.",
            )
            return

        try:
            from weasyprint import HTML  # type: ignore

            HTML(filename=str(html_path)).write_pdf(str(pdf_path))
        except ImportError:
            messagebox.showwarning(
                "PDF Export Skipped",
                "No PDF library available. Install pdfkit+wkhtmltopdf or weasyprint.",
            )
        except Exception as ex:
            messagebox.showwarning(
                "PDF Export Warning",
                f"PDF export via WeasyPrint failed: {ex}\n\n"
                "You can still open the HTML file and use 'Print to PDF'.",
            )

    def _export_as_markdown(self, path: Path, columns, rows) -> None:
        """Export results as a simple Markdown table."""
        with open(path, "w", encoding="utf-8") as f:
            # Header
            f.write("| " + " | ".join(str(c) for c in columns) + " |\n")
            f.write("|" + "|".join([" --- " for _ in columns]) + "|\n")
            # Rows
            for r in rows:
                vals = ["" if v is None else str(v) for v in r]
                f.write("| " + " | ".join(vals) + " |\n")

    # ------------------------------------------------------------------
    # Power BI helper
    # ------------------------------------------------------------------
    def _on_create_powerbi_dataset(self) -> None:
        """Create a CSV and metadata file intended for use with Power BI.

        This does not attempt to create a PBIX file directly; instead it
        prepares a clean dataset and a small JSON description of the
        desired visuals (dimensions/measures) that the user can follow
        when building the report in Power BI Desktop.
        """
        if not self.last_columns or not self.last_rows:
            messagebox.showwarning("No Data", "Please execute a query with results first.")
            return

        output_dir = Path(self.output_folder.get())
        output_dir.mkdir(parents=True, exist_ok=True)

        # Ask user for a friendly dataset/report name
        name_window = tk.Toplevel(self.root)
        name_window.title("Power BI Dataset Settings")
        name_window.grab_set()

        ttk.Label(name_window, text="Dataset / Report Name:").grid(row=0, column=0, sticky="w", padx=5, pady=5)
        name_var = tk.StringVar(value="powerbi_dataset")
        ttk.Entry(name_window, textvariable=name_var, width=40).grid(row=0, column=1, padx=5, pady=5)

        # Simple layout options: choose dimension vs measure columns
        dims_var = tk.StringVar(value=",")
        meas_var = tk.StringVar(value=",")

        ttk.Label(name_window, text="Dimension Columns (comma-separated):").grid(
            row=1, column=0, sticky="w", padx=5, pady=5
        )
        ttk.Entry(name_window, textvariable=dims_var, width=60).grid(row=1, column=1, padx=5, pady=5)

        ttk.Label(name_window, text="Measure Columns (comma-separated):").grid(
            row=2, column=0, sticky="w", padx=5, pady=5
        )
        ttk.Entry(name_window, textvariable=meas_var, width=60).grid(row=2, column=1, padx=5, pady=5)

        ttk.Label(name_window, text="(Leave empty to auto-detect basic types)", font=("Arial", 8, "italic")).grid(
            row=3, column=0, columnspan=2, sticky="w", padx=5, pady=2
        )

        def on_ok():
            dataset_name = name_var.get().strip() or "powerbi_dataset"
            safe_name = dataset_name.replace(" ", "_")

            csv_path = output_dir / f"{safe_name}.csv"
            meta_path = output_dir / f"{safe_name}_powerbi_meta.json"

            # Always (re)write CSV for Power BI
            self._export_as_csv(csv_path, self.last_columns, self.last_rows)

            # Build metadata structure
            dims_input = [c.strip() for c in dims_var.get().split(",") if c.strip()]
            meas_input = [c.strip() for c in meas_var.get().split(",") if c.strip()]

            # If user left them blank, try a naive auto-classification
            if not dims_input and not meas_input:
                numeric_like = {"int", "float", "decimal", "numeric"}
                for idx, col in enumerate(self.last_columns):
                    # Look at first non-null value to guess
                    sample_val = None
                    for r in self.last_rows:
                        if r[idx] is not None:
                            sample_val = r[idx]
                            break
                    if sample_val is None:
                        dims_input.append(col)
                    elif isinstance(sample_val, (int, float)):
                        meas_input.append(col)
                    else:
                        dims_input.append(col)

            meta = {
                "dataset_name": dataset_name,
                "csv_file": str(csv_path),
                "dimensions": dims_input,
                "measures": meas_input,
                "notes": "Import the CSV file into Power BI Desktop, then use these dimension/measure suggestions to build visuals.",
            }

            with open(meta_path, "w", encoding="utf-8") as f:
                json.dump(meta, f, ensure_ascii=False, indent=2)

            messagebox.showinfo(
                "Power BI Dataset Created",
                f"Dataset CSV and metadata created in:\n{output_dir}\n\n"
                f"CSV: {csv_path.name}\nMetadata: {meta_path.name}",
            )

            name_window.destroy()

        ttk.Button(name_window, text="Create", command=on_ok).grid(row=4, column=0, padx=5, pady=10)
        ttk.Button(name_window, text="Cancel", command=name_window.destroy).grid(row=4, column=1, padx=5, pady=10)

    # ------------------------------------------------------------------
    # PowerShell script helper
    # ------------------------------------------------------------------
    def _on_create_powershell_script(self) -> None:
        """Create a PowerShell script that exports selected tables to CSV.

        The script is generated based on the current database type and
        connection settings and will export each table in the
        "Tables for PowerShell CSV Export" listbox.
        """
        if not self._validate_connection_inputs(test_only=True):
            return

        if not self.output_folder.get().strip():
            messagebox.showerror("Validation Error", "Please select an output folder first.")
            return

        if not self.ps_tables_listbox or self.ps_tables_listbox.size() == 0:
            messagebox.showwarning(
                "No Tables Selected",
                "Please add one or more tables to the PowerShell export list (using 'Add Selected to Export List').",
            )
            return

        tables = [self.ps_tables_listbox.get(i) for i in range(self.ps_tables_listbox.size())]
        db_type = self.db_type.get()
        output_dir = Path(self.output_folder.get())
        output_dir.mkdir(parents=True, exist_ok=True)

        script_path = output_dir / f"export_{db_type}_tables.ps1"

        try:
            script_content = self._build_powershell_script(db_type, tables, output_dir)
        except Exception as ex:
            messagebox.showerror("Script Error", f"Failed to build PowerShell script:\n\n{ex}")
            return

        try:
            with open(script_path, "w", encoding="utf-8") as f:
                f.write(script_content)
        except Exception as ex:
            messagebox.showerror("File Error", f"Failed to write script file:\n\n{ex}")
            return

        messagebox.showinfo(
            "PowerShell Script Created",
            f"PowerShell export script created:\n{script_path}\n\n"
            "You can open and run this script in PowerShell to export each table to CSV.",
        )
        self._set_status("PowerShell script created.", "green")

    def _build_powershell_script(self, db_type: str, tables, output_dir: Path) -> str:
        """Build the PowerShell script body for the specified database type."""
        if db_type == "dataverse":
            return self._build_powershell_script_dataverse(tables, output_dir)
        if db_type == "sqlserver":
            return self._build_powershell_script_sqlserver(tables, output_dir)
        if db_type == "salesforce":
            return self._build_powershell_script_salesforce(tables, output_dir)

        # Generic placeholder script for other relational types
        tables_literal = ", ".join(f"'" + t.replace("'", "''") + "'" for t in tables)
        return """# PowerShell export script generated by PowerBIGen
# NOTE: Direct export helpers are currently implemented for SQL Server, Dataverse, and Salesforce.
# This script is a template for database type: {db_type}

$OutputFolder = '{output_dir}'
$Tables = @({tables})

Write-Host "This is a template. Please customize the connection and export logic" -ForegroundColor Yellow
Write-Host "for your database type ('{db_type}')." -ForegroundColor Yellow

foreach ($t in $Tables) {{
    Write-Host "TODO: Export table $t to CSV in $OutputFolder" -ForegroundColor Cyan
}}
""".format(db_type=db_type, output_dir=str(output_dir).replace("'", "''"), tables=tables_literal)

    def _build_powershell_script_sqlserver(self, tables, output_dir: Path) -> str:
        """Generate a SQL Server PowerShell export script using SqlClient."""
        server = self.db_host.get().strip()
        port = self.db_port.get().strip()
        database = self.db_name.get().strip()
        use_windows = self.use_windows_auth.get()
        username = self.db_username.get().strip()
        password = self.db_password.get().strip()

        if port:
            server_part = f"{server},{port}"
        else:
            server_part = server

        if use_windows:
            conn_str = f"Server={server_part};Database={database};Integrated Security=True;"
        else:
            conn_str = f"Server={server_part};Database={database};User Id={username};Password={password};"

        tables_literal = ", ".join(f"'" + t.replace("'", "''") + "'" for t in tables)

        return """# PowerShell export script for SQL Server (generated by PowerBIGen)
param()

$OutputFolder = '{output_dir}'
$ConnectionString = '{conn_str}'
$Tables = @({tables})

Add-Type -AssemblyName 'System.Data'

$connection = New-Object System.Data.SqlClient.SqlConnection($ConnectionString)
$connection.Open()

foreach ($t in $Tables) {{
    Write-Host "Exporting table $t..." -ForegroundColor Cyan

    $query = "SELECT * FROM " + $t
    $command = $connection.CreateCommand()
    $command.CommandText = $query

    $adapter = New-Object System.Data.SqlClient.SqlDataAdapter $command
    $table = New-Object System.Data.DataTable
    [void]$adapter.Fill($table)

    $outFile = Join-Path $OutputFolder ("$t.csv")
    $table | Export-Csv -Path $outFile -NoTypeInformation -Encoding UTF8
}}

$connection.Close()
Write-Host "Done." -ForegroundColor Green
""".format(output_dir=str(output_dir).replace("'", "''"), conn_str=conn_str.replace("'", "''"), tables=tables_literal)

    def _build_powershell_script_dataverse(self, tables, output_dir: Path) -> str:
        """Generate a Dataverse PowerShell export script using client credentials."""
        env_url = self.dataverse_env_url.get().strip().rstrip("/")
        client_id = self.dataverse_client_id.get().strip()
        client_secret = self.dataverse_client_secret.get().strip()
        tenant_id = self.dataverse_tenant_id.get().strip()

        tables_literal = ", ".join(f"'" + t.replace("'", "''") + "'" for t in tables)

        return """# PowerShell export script for Dataverse (generated by PowerBIGen)
param()

$OutputFolder = '{output_dir}'
$EnvironmentUrl = '{env_url}'
$ClientId = '{client_id}'
$ClientSecret = '{client_secret}'
$TenantId = '{tenant_id}'
$Tables = @({tables})

New-Item -ItemType Directory -Force -Path $OutputFolder | Out-Null

Write-Host "Requesting access token..." -ForegroundColor Cyan

$tokenBody = @{{
    client_id     = $ClientId
    client_secret = $ClientSecret
    scope         = "$EnvironmentUrl/.default"
    grant_type    = 'client_credentials'
}}

$tokenResponse = Invoke-RestMethod -Method Post -Uri "https://login.microsoftonline.com/$TenantId/oauth2/v2.0/token" -Body $tokenBody -ContentType 'application/x-www-form-urlencoded'
$accessToken = $tokenResponse.access_token

$headers = @{{
    Authorization    = "Bearer $accessToken"
    'OData-MaxVersion' = '4.0'
    'OData-Version'    = '4.0'
    Accept             = 'application/json'
}}

foreach ($t in $Tables) {{
    try {{
        Write-Host "Resolving entity set for $t..." -ForegroundColor DarkCyan
        $entityDefUrl = "$EnvironmentUrl/api/data/v9.2/EntityDefinitions(LogicalName='$t')?`$select=EntitySetName"
        $entityDef = Invoke-RestMethod -Method Get -Uri $entityDefUrl -Headers $headers
        $entitySetName = $entityDef.EntitySetName

        if (-not $entitySetName) {{
            Write-Host "Could not resolve EntitySetName for $t" -ForegroundColor Yellow
            continue
        }}

        Write-Host "Exporting Dataverse table $t (set: $entitySetName)..." -ForegroundColor Cyan

        $url = "$EnvironmentUrl/api/data/v9.2/$entitySetName"
        Write-Host "url = $url"

        $response = Invoke-RestMethod -Method Get -Uri $url -Headers $headers
        $rows = $response.value

        if (-not $rows) {{
            Write-Host "No rows returned for $t" -ForegroundColor Yellow
            continue
        }}

        $outFile = Join-Path $OutputFolder ("$t.csv")
        $rows | Export-Csv -Path $outFile -NoTypeInformation -Encoding UTF8
    }}
    catch {{
        Write-Host "Error fetching data for $t`: $($_.Exception.Message)"
        continue
    }}
}}

Write-Host "Done." -ForegroundColor Green
""".format(
            output_dir=str(output_dir).replace("'", "''"),
            env_url=env_url.replace("'", "''"),
            client_id=client_id.replace("'", "''"),
            client_secret=client_secret.replace("'", "''"),
            tenant_id=tenant_id.replace("'", "''"),
            tables=tables_literal,
        )

    def _build_powershell_script_salesforce(self, tables, output_dir: Path) -> str:
        """Generate a Salesforce PowerShell export script using REST + SOQL."""

        login_url = self.sf_login_url.get().strip().rstrip("/") or "https://login.salesforce.com"
        client_id = self.sf_client_id.get().strip()
        client_secret = self.sf_client_secret.get().strip()
        username = self.sf_username.get().strip()

        tables_literal = ", ".join(f"'" + t.replace("'", "''") + "'" for t in tables)

        return """# PowerShell export script for Salesforce (generated by PowerBIGen)
param(
    [string]$LoginUrl = '{login_url}',
    [string]$ClientId = '{client_id}',
    [string]$ClientSecret = '{client_secret}',
    [string]$Username = '{username}',
    [string]$PasswordToken,
    [string]$OutputFolder = '{output_dir}'
)

$Tables = @({tables})

if (-not (Test-Path -Path $OutputFolder)) {{
    New-Item -ItemType Directory -Path $OutputFolder | Out-Null
}}

Add-Type -AssemblyName 'System.Web'

# Obtain OAuth token
$tokenUri = "$LoginUrl/services/oauth2/token"

$body = @{{
    grant_type    = 'password'
    client_id     = $ClientId
    client_secret = $ClientSecret
    username      = $Username
    password      = $PasswordToken
}}

Write-Host 'Requesting Salesforce access token...' -ForegroundColor Cyan
$tokenResponse = Invoke-RestMethod -Method Post -Uri $tokenUri -Body $body
if (-not $tokenResponse.access_token) {{
    throw "Failed to obtain Salesforce access token: $($tokenResponse | ConvertTo-Json -Depth 5)"
}}

$accessToken = $tokenResponse.access_token
$instanceUrl = $tokenResponse.instance_url

# Adjust API version if needed
$apiVersion = 'v59.0'

# Export each object to CSV
$Tables | ForEach-Object {{
    $obj = $_
    Write-Host "Exporting $obj to CSV..." -ForegroundColor Cyan

    $soql = "SELECT FIELDS(ALL) FROM $obj"
    $encoded = [System.Web.HttpUtility]::UrlEncode($soql)
    $queryUrl = "$instanceUrl/services/data/$apiVersion/query?q=$encoded"
    $headers = @{{ Authorization = "Bearer $accessToken" }}
    $resp = Invoke-RestMethod -Method Get -Uri $queryUrl -Headers $headers
    $records = $resp.records
    if (-not $records) {{
        Write-Host "No records returned for $obj." -ForegroundColor Yellow
        return
    }}

    # Remove 'attributes' property from each record
    $clean = $records | ForEach-Object {{
        $_.PSObject.Properties.Remove('attributes') | Out-Null
        $_
    }}

    $file = Join-Path -Path $OutputFolder -ChildPath ("$obj.csv")
    $clean | Export-Csv -Path $file -NoTypeInformation -Encoding UTF8
}}
""".format(
            login_url=login_url.replace("'", "''"),
            client_id=client_id.replace("'", "''"),
            client_secret=client_secret.replace("'", "''"),
            username=username.replace("'", "''"),
            output_dir=str(output_dir).replace("'", "''"),
            tables=tables_literal,
        )

    # ------------------------------------------------------------------
    # Utility
    # ------------------------------------------------------------------
    def _set_status(self, text: str, color: str = "black") -> None:
        """Update the status bar text and color."""
        if self.status_label is not None:
            self.status_label.configure(text=text, foreground=color)


def main() -> None:
    """Application entry point."""
    root = tk.Tk()
    app = PowerBIGenApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
