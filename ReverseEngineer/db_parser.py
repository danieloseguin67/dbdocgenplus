"""
Database Schema Parser
Extracts schema information from various database types
Supports PostgreSQL, Informix, Oracle, SQL Server, and Sybase
"""

import sys


class DatabaseParser:
    """Parser for extracting database schema information"""
    
    def __init__(self, db_type, host, port, database, username, password, schema=None, use_windows_auth=False, sqlserver_driver="17", dataverse_table_limit=0):
        """
        Initialize database parser
        
        Args:
            db_type: Type of database (postgresql, sqlserver, oracle, informix, dataverse)
            host: Database host (or Environment URL for Dataverse)
            port: Database port
            database: Database name
            username: Database username (or Client ID for Dataverse)
            password: Database password (or Client Secret for Dataverse)
            schema: Schema name (optional, for PostgreSQL and Oracle; Tenant ID for Dataverse)
            use_windows_auth: Use Windows Authentication (SQL Server only)
            sqlserver_driver: SQL Server ODBC driver version ("13", "17", or "18")
            dataverse_table_limit: Limit number of Dataverse tables to process (0 = all)
        """
        self.db_type = db_type.lower()
        self.host = host
        self.port = port
        self.database = database
        self.username = username
        self.password = password
        self.schema = schema
        self.use_windows_auth = use_windows_auth
        self.sqlserver_driver = sqlserver_driver
        self.dataverse_table_limit = dataverse_table_limit
        self.connection = None
        self.last_error = None
        
        # Import appropriate database driver
        self._import_driver()
    
    def _import_driver(self):
        """Import the appropriate database driver"""
        try:
            if self.db_type == "postgresql":
                import psycopg2
                self.driver = psycopg2
            elif self.db_type == "sqlserver":
                import pyodbc
                self.driver = pyodbc
            elif self.db_type == "oracle":
                import cx_Oracle
                self.driver = cx_Oracle
            elif self.db_type == "informix":
                import pyodbc
                self.driver = pyodbc
            elif self.db_type == "sybase":
                import pyodbc
                self.driver = pyodbc
            elif self.db_type == "dataverse":
                # For Dataverse, we use requests for REST API calls and msal for authentication
                import requests
                import msal
                self.driver = {"requests": requests, "msal": msal}
            else:
                raise ValueError(f"Unsupported database type: {self.db_type}")
        except ImportError as e:
            raise ImportError(
                f"Required database driver not installed for {self.db_type}. "
                f"Please install the appropriate package: {str(e)}"
            )
    
    def connect(self):
        """Establish database connection"""
        try:
            if self.db_type == "postgresql":
                self.connection = self.driver.connect(
                    host=self.host,
                    port=self.port,
                    database=self.database,
                    user=self.username,
                    password=self.password
                )
            elif self.db_type == "sqlserver":
                # Try to find available SQL Server ODBC driver
                available_drivers = self.driver.drivers()
                
                # Priority order for drivers (prefer MSOLEDBSQL - it contains "SQL Server" in name)
                driver_name = None
                
                # Debug: print available drivers to help troubleshoot
                print(f"Available drivers: {available_drivers}")
                
                # First, look for MSOLEDBSQL (full driver name check)
                for d in available_drivers:
                    # Check for MSOLEDBSQL driver (may appear as "MSOLEDBSQL", "MSOLEDBSQL SQL Server", etc.)
                    if 'MSOLEDBSQL' in d.upper():
                        driver_name = d
                        print(f"Selected MSOLEDBSQL driver: {driver_name}")
                        break
                    elif 'OLE DB Driver' in d:
                        driver_name = d
                        print(f"Selected OLE DB driver: {driver_name}")
                        break
                
                # If not found, try ODBC drivers - use specified version or fallback
                if not driver_name:
                    # Try user-specified driver first
                    preferred_driver = f'ODBC Driver {self.sqlserver_driver} for SQL Server'
                    for d in available_drivers:
                        if preferred_driver in d:
                            driver_name = d
                            print(f"Using preferred driver: {driver_name}")
                            break
                    
                    # If preferred not found, fallback to any available
                    if not driver_name:
                        for d in available_drivers:
                            if 'ODBC Driver 18 for SQL Server' in d:
                                driver_name = d
                                break
                            elif 'ODBC Driver 17 for SQL Server' in d:
                                driver_name = d
                                break
                            elif 'ODBC Driver 13 for SQL Server' in d:
                                driver_name = d
                                break
                
                # Try SQL Server Native Client (but skip RDA version which has issues)
                if not driver_name:
                    for d in available_drivers:
                        if 'SQL Server Native Client' in d and 'RDA' not in d:
                            driver_name = d
                            break
                
                # Fallback to generic SQL Server
                if not driver_name:
                    driver_name = "SQL Server"
                
                # Build connection string based on authentication type and driver type
                if self.use_windows_auth:
                    # Windows Authentication (TrustedConnection=1 in PowerBuilder)
                    conn_str = (
                        f"DRIVER={{{driver_name}}};"
                        f"SERVER={self.host};"
                        f"DATABASE={self.database};"
                        f"Trusted_Connection=yes;"
                        f"TrustServerCertificate=yes;"
                    )
                else:
                    # SQL Server Authentication
                    conn_str = (
                        f"DRIVER={{{driver_name}}};"
                        f"SERVER={self.host};"
                        f"DATABASE={self.database};"
                        f"UID={self.username};"
                        f"PWD={self.password};"
                        f"Encrypt=yes;"
                        f"TrustServerCertificate=yes;"
                    )
                
                print(f"Connection string: {conn_str.replace(self.password if self.password else '', '***')}")
                
                try:
                    self.connection = self.driver.connect(conn_str)
                    print("Connection successful!")
                except Exception as first_error:
                    print(f"Connection failed: {str(first_error)}")
                    
                    # If connection fails, try alternative approaches
                    error_str = str(first_error).lower()
                    
                    # Try without Encrypt if that's the issue
                    if 'encrypt' in error_str or 'ssl' in error_str or 'certificate' in error_str:
                        conn_str_no_encrypt = conn_str.replace('Encrypt=yes;', '').replace('TrustServerCertificate=yes;', '')
                        print(f"Retrying without encryption...")
                        try:
                            self.connection = self.driver.connect(conn_str_no_encrypt)
                            print("Connection successful (without encryption)!")
                            return True
                        except Exception as e:
                            print(f"Retry failed: {str(e)}")
                            pass
                    
                    # Re-raise the original error if all retries failed
                    raise first_error
            elif self.db_type == "oracle":
                dsn = self.driver.makedsn(self.host, self.port, service_name=self.database)
                self.connection = self.driver.connect(
                    user=self.username,
                    password=self.password,
                    dsn=dsn
                )
            elif self.db_type == "informix":
                conn_str = (
                    f"DRIVER={{IBM INFORMIX ODBC DRIVER}};"
                    f"SERVER={self.host};"
                    f"DATABASE={self.database};"
                    f"HOST={self.host};"
                    f"SERVICE={self.port};"
                    f"UID={self.username};"
                    f"PWD={self.password};"
                    f"PROTOCOL=onsoctcp"
                )
                self.connection = self.driver.connect(conn_str)
            elif self.db_type == "sybase":
                # Ensure SYBASE env var is set so the ODBC driver can find sql.ini
                import os as _os
                sybase_dir = _os.environ.get("SYBASE", "")
                if not sybase_dir:
                    for candidate in [r"C:\SAP", r"C:\Sybase", r"C:\sap"]:
                        if _os.path.isdir(candidate):
                            sybase_dir = candidate
                            _os.environ["SYBASE"] = candidate
                            print(f"Set SYBASE={candidate}")
                            break

                # Parse sql.ini to resolve server name -> actual hostname:port
                def _resolve_from_sql_ini(sdir, server_name):
                    """Read %SYBASE%/ini/sql.ini and return (host, port) for server_name."""
                    import configparser as _cp
                    ini_path = _os.path.join(sdir, "ini", "sql.ini")
                    if not _os.path.exists(ini_path):
                        return None, None
                    cfg = _cp.ConfigParser()
                    cfg.read(ini_path)
                    section = server_name.upper()
                    # configparser lowercases keys; find case-insensitively
                    for s in cfg.sections():
                        if s.upper() == section:
                            master = cfg[s].get("master", "")
                            parts = [p.strip() for p in master.split(",")]
                            if len(parts) >= 3:
                                print(f"sql.ini resolved {server_name} -> {parts[1]}:{parts[2]}")
                                return parts[1], parts[2]
                    return None, None

                resolved_host, resolved_port = _resolve_from_sql_ini(sybase_dir, self.host)

                # Try Sybase ASE ODBC driver names in order of preference
                available_drivers = self.driver.drivers()
                print(f"Available drivers: {available_drivers}")

                sybase_driver = None
                preferred_names = [
                    "Adaptive Server Enterprise",
                    "Sybase ASE ODBC Driver",
                    "SYBASE",
                ]
                for pref in preferred_names:
                    for d in available_drivers:
                        if pref.lower() in d.lower():
                            sybase_driver = d
                            break
                    if sybase_driver:
                        break

                if not sybase_driver:
                    sybase_driver = "Adaptive Server Enterprise"
                    print(f"No Sybase ODBC driver found, falling back to: {sybase_driver}")
                else:
                    print(f"Selected Sybase driver: {sybase_driver}")

                # Escape password for ODBC only when it contains characters
                # that would break connection string parsing: { } ;
                # Do NOT wrap in {} unconditionally — older ASE drivers pass
                # the braces as literal characters instead of stripping them.
                def _odbc_escape(val):
                    if not val:
                        return val
                    if any(c in val for c in ('{', '}', ';')):
                        return "{" + val.replace("}", "}}") + "}"
                    return val

                pwd_escaped = _odbc_escape(self.password)
                db_clause = f"DATABASE={self.database};" if self.database else ""

                # Build connection string candidates (tried in order):
                # 1. SRVR= uses sql.ini to resolve server name
                # 2. Direct TCP using hostname resolved from sql.ini (most reliable)
                # 3. Direct TCP using whatever host the user typed + configured port
                conn_candidates = [
                    # Via sql.ini (SRVR keyword)
                    (
                        f"DRIVER={{{sybase_driver}}};"
                        f"SRVR={self.host};"
                        f"{db_clause}"
                        f"UID={self.username};"
                        f"PWD={pwd_escaped};"
                    ),
                ]
                if resolved_host:
                    # Direct TCP to the hostname found in sql.ini (e.g. devai:5002)
                    conn_candidates.append(
                        f"DRIVER={{{sybase_driver}}};"
                        f"SERVER={resolved_host};"
                        f"PORT={resolved_port or self.port};"
                        f"{db_clause}"
                        f"UID={self.username};"
                        f"PWD={pwd_escaped};"
                    )
                # Direct TCP using user-supplied host + port as last resort
                conn_candidates.append(
                    f"DRIVER={{{sybase_driver}}};"
                    f"SERVER={self.host};"
                    f"PORT={self.port};"
                    f"{db_clause}"
                    f"UID={self.username};"
                    f"PWD={pwd_escaped};"
                )

                last_error = None
                for conn_str in conn_candidates:
                    safe = conn_str
                    if self.password:
                        safe = safe.replace(pwd_escaped, "***").replace(self.password, "***")
                    print(f"Trying connection: {safe}")
                    try:
                        self.connection = self.driver.connect(conn_str)
                        self.connection.autocommit = True
                        print("Sybase connection successful!")
                        last_error = None
                        break
                    except Exception as ce:
                        last_error = ce
                        print(f"  Failed: {ce}")
                        # 4002 = Login failed — server was reached but credentials wrong.
                        # No point trying more connection strings; raise immediately.
                        if "4002" in str(ce):
                            break

                if last_error is not None:
                    raise last_error
            elif self.db_type == "dataverse":
                # For Dataverse, authenticate using MSAL and get access token
                # host = environment URL, username = client_id, password = client_secret, schema = tenant_id
                msal_lib = self.driver["msal"]
                requests_lib = self.driver["requests"]
                
                # Ensure URL has proper format - clean thoroughly
                env_url = str(self.host).strip()
                # Remove trailing slashes
                while env_url.endswith("/"):
                    env_url = env_url[:-1]
                # Ensure https prefix
                if not env_url.startswith("http"):
                    env_url = f"https://{env_url}"
                
                tenant_id = str(self.schema).strip()  # Tenant ID is passed via schema parameter
                client_id = str(self.username).strip()  # Client ID is passed via username parameter
                client_secret = str(self.password).strip()  # Client Secret is passed via password parameter
                
                print(f"=== Dataverse Connection Details ===")
                print(f"Environment URL: {env_url}")
                print(f"Client ID: {client_id}")
                print(f"Tenant ID: {tenant_id}")
                
                # Create MSAL confidential client application
                authority = f"https://login.microsoftonline.com/{tenant_id}"
                app = msal_lib.ConfidentialClientApplication(
                    client_id,
                    authority=authority,
                    client_credential=client_secret
                )
                
                # Get access token using client credentials flow
                # Dataverse scope format: {environment_url}/.default
                scope = [f"{env_url}/.default"]
                result = app.acquire_token_for_client(scopes=scope)
                
                if "access_token" in result:
                    # Store connection info as a dictionary
                    self.connection = {
                        "env_url": env_url,
                        "access_token": result["access_token"],
                        "requests": requests_lib
                    }
                    print(f"Successfully authenticated to Dataverse: {env_url}")
                else:
                    error_msg = result.get("error_description", result.get("error", "Unknown authentication error"))
                    raise Exception(f"Dataverse authentication failed: {error_msg}")
            
            return True
        except Exception as e:
            self.last_error = str(e)
            print(f"Connection error: {self.last_error}")
            return False
    
    def disconnect(self):
        """Close database connection"""
        if self.connection:
            # Dataverse uses a dictionary, not a connection object
            if self.db_type == "dataverse" and isinstance(self.connection, dict):
                self.connection = None
            else:
                self.connection.close()
                self.connection = None
    
    def get_available_drivers(self):
        """Get list of available ODBC drivers"""
        try:
            if self.db_type in ["sqlserver", "informix"]:
                import pyodbc
                return pyodbc.drivers()
        except:
            pass
        return []
    
    def test_connection(self):
        """Test database connection and return (success, error_message)"""
        try:
            result = self.connect()
            if result:
                self.disconnect()
                return True, None
            else:
                error_msg = self.last_error if self.last_error else "Connection failed with unknown error"
                return False, error_msg
        except Exception as e:
            self.last_error = str(e)
            return False, str(e)
    
    def parse_schema(self, include_tables=True, include_views=True, 
                    include_indexes=True, include_constraints=True, 
                    include_relationships=True):
        """
        Parse database schema and extract information
        
        Returns:
            Dictionary containing schema information
        """
        if not self.connect():
            raise Exception("Failed to connect to database")
        
        try:
            schema_data = {
                "database_type": self.db_type,
                "database_name": self.database,
                "schema_name": self.schema,
                "tables": [],
                "views": [],
                "relationships": []
            }
            
            if include_tables:
                schema_data["tables"] = self._get_tables()
            
            if include_views:
                schema_data["views"] = self._get_views()
            
            if include_relationships:
                schema_data["relationships"] = self._get_relationships()
            
            return schema_data
        
        finally:
            self.disconnect()
    
    def _get_tables(self):
        """Get all tables with their columns, indexes, and constraints"""
        if self.db_type == "dataverse":
            return self._get_dataverse_entities()
        
        cursor = self.connection.cursor()
        tables = []
        
        try:
            # Get table list
            table_names = self._get_table_names(cursor)
            
            for table_name in table_names:
                table_info = {
                    "name": table_name,
                    "columns": self._get_columns(cursor, table_name),
                    "primary_key": self._get_primary_key(cursor, table_name),
                    "indexes": self._get_indexes(cursor, table_name),
                    "constraints": self._get_constraints(cursor, table_name),
                    "foreign_keys": self._get_foreign_keys(cursor, table_name)
                }
                tables.append(table_info)
        
        finally:
            cursor.close()
        
        return tables
    
    def _get_table_names(self, cursor):
        """Get list of table names"""
        if self.db_type == "postgresql":
            schema_filter = self.schema if self.schema else "public"
            cursor.execute("""
                SELECT table_name 
                FROM information_schema.tables 
                WHERE table_schema = %s 
                AND table_type = 'BASE TABLE'
                ORDER BY table_name
            """, (schema_filter,))
        
        elif self.db_type == "sqlserver":
            schema_filter = self.schema if self.schema else "dbo"
            cursor.execute("""
                SELECT TABLE_NAME 
                FROM INFORMATION_SCHEMA.TABLES 
                WHERE TABLE_SCHEMA = ? 
                AND TABLE_TYPE = 'BASE TABLE'
                ORDER BY TABLE_NAME
            """, (schema_filter,))
        
        elif self.db_type == "oracle":
            if self.schema:
                cursor.execute("""
                    SELECT table_name 
                    FROM all_tables 
                    WHERE owner = :schema
                    ORDER BY table_name
                """, schema=self.schema.upper())
            else:
                cursor.execute("""
                    SELECT table_name 
                    FROM user_tables 
                    ORDER BY table_name
                """)
        
        elif self.db_type == "informix":
            cursor.execute("""
                SELECT tabname 
                FROM systables 
                WHERE tabtype = 'T' 
                AND tabid >= 100
                ORDER BY tabname
            """)
        
        elif self.db_type == "sybase":
            cursor.execute("""
                SELECT name
                FROM dbo.sysobjects
                WHERE type = 'U'
                ORDER BY name
            """)

        elif self.db_type == "dataverse":
            # For Dataverse, this shouldn't be called as _get_tables handles it directly
            return []
        
        return [row[0] for row in cursor.fetchall()]
    
    def _get_columns(self, cursor, table_name):
        """Get column information for a table"""
        columns = []
        
        if self.db_type == "postgresql":
            schema_filter = self.schema if self.schema else "public"
            cursor.execute("""
                SELECT 
                    column_name,
                    data_type,
                    character_maximum_length,
                    numeric_precision,
                    numeric_scale,
                    is_nullable,
                    column_default
                FROM information_schema.columns
                WHERE table_schema = %s 
                AND table_name = %s
                ORDER BY ordinal_position
            """, (schema_filter, table_name))
            
            for row in cursor.fetchall():
                col_type = row[1]
                if row[2]:  # character_maximum_length
                    col_type += f"({row[2]})"
                elif row[3]:  # numeric_precision
                    if row[4]:  # numeric_scale
                        col_type += f"({row[3]},{row[4]})"
                    else:
                        col_type += f"({row[3]})"
                
                columns.append({
                    "name": row[0],
                    "type": col_type,
                    "nullable": row[5] == "YES",
                    "default": row[6]
                })
        
        elif self.db_type == "sqlserver":
            schema_filter = self.schema if self.schema else "dbo"
            cursor.execute("""
                SELECT 
                    COLUMN_NAME,
                    DATA_TYPE,
                    CHARACTER_MAXIMUM_LENGTH,
                    NUMERIC_PRECISION,
                    NUMERIC_SCALE,
                    IS_NULLABLE,
                    COLUMN_DEFAULT
                FROM INFORMATION_SCHEMA.COLUMNS
                WHERE TABLE_SCHEMA = ? 
                AND TABLE_NAME = ?
                ORDER BY ORDINAL_POSITION
            """, (schema_filter, table_name))
            
            for row in cursor.fetchall():
                col_type = row[1]
                if row[2]:
                    length = "max" if row[2] == -1 else row[2]
                    col_type += f"({length})"
                elif row[3]:
                    if row[4]:
                        col_type += f"({row[3]},{row[4]})"
                    else:
                        col_type += f"({row[3]})"
                
                columns.append({
                    "name": row[0],
                    "type": col_type,
                    "nullable": row[5] == "YES",
                    "default": row[6]
                })
        
        elif self.db_type == "oracle":
            if self.schema:
                cursor.execute("""
                    SELECT 
                        column_name,
                        data_type,
                        data_length,
                        data_precision,
                        data_scale,
                        nullable,
                        data_default
                    FROM all_tab_columns
                    WHERE owner = :schema 
                    AND table_name = :table_name
                    ORDER BY column_id
                """, schema=self.schema.upper(), table_name=table_name.upper())
            else:
                cursor.execute("""
                    SELECT 
                        column_name,
                        data_type,
                        data_length,
                        data_precision,
                        data_scale,
                        nullable,
                        data_default
                    FROM user_tab_columns
                    WHERE table_name = :table_name
                    ORDER BY column_id
                """, table_name=table_name.upper())
            
            for row in cursor.fetchall():
                col_type = row[1]
                if row[3]:  # precision
                    if row[4]:  # scale
                        col_type += f"({row[3]},{row[4]})"
                    else:
                        col_type += f"({row[3]})"
                elif row[2] and row[1] in ('VARCHAR2', 'CHAR', 'NVARCHAR2', 'NCHAR'):
                    col_type += f"({row[2]})"
                
                columns.append({
                    "name": row[0],
                    "type": col_type,
                    "nullable": row[5] == "Y",
                    "default": row[6].strip() if row[6] else None
                })
        
        elif self.db_type == "informix":
            cursor.execute("""
                SELECT 
                    c.colname,
                    c.coltype,
                    c.collength
                FROM syscolumns c
                JOIN systables t ON c.tabid = t.tabid
                WHERE t.tabname = ?
                ORDER BY c.colno
            """, (table_name,))
            
            for row in cursor.fetchall():
                col_name = row[0]
                col_type = self._informix_type_name(row[1], row[2])
                nullable = (row[1] % 256) < 256
                
                columns.append({
                    "name": col_name,
                    "type": col_type,
                    "nullable": nullable,
                    "default": None
                })
        
        elif self.db_type == "sybase":
            cursor.execute("""
                SELECT
                    c.name,
                    t.name AS type_name,
                    c.length,
                    c.prec,
                    c.scale,
                    c.status,
                    cm.text AS col_default
                FROM dbo.syscolumns c
                JOIN dbo.systypes t ON c.usertype = t.usertype
                LEFT JOIN dbo.syscomments cm ON c.cdefault = cm.id AND cm.colid = 1
                WHERE c.id = OBJECT_ID(?)
                ORDER BY c.colid
            """, (table_name,))

            for row in cursor.fetchall():
                col_type = row[1]
                if row[1] in ('varchar', 'char', 'nvarchar', 'nchar', 'binary', 'varbinary'):
                    length = "max" if row[2] == -1 else row[2]
                    col_type += f"({length})"
                elif row[1] in ('numeric', 'decimal') and row[3] is not None:
                    if row[4] is not None:
                        col_type += f"({row[3]},{row[4]})"
                    else:
                        col_type += f"({row[3]})"

                # status bit 8 = NOT NULL
                nullable = not bool(row[5] & 8) if row[5] is not None else True

                columns.append({
                    "name": row[0],
                    "type": col_type,
                    "nullable": nullable,
                    "default": row[6]
                })

        return columns
    
    def _informix_type_name(self, coltype, collength):
        """Convert Informix column type code to type name"""
        type_map = {
            0: "CHAR", 1: "SMALLINT", 2: "INTEGER", 3: "FLOAT",
            4: "SMALLFLOAT", 5: "DECIMAL", 6: "SERIAL", 7: "DATE",
            8: "MONEY", 9: "NULL", 10: "DATETIME", 11: "BYTE",
            12: "TEXT", 13: "VARCHAR", 14: "INTERVAL", 15: "NCHAR",
            16: "NVARCHAR", 17: "INT8", 18: "SERIAL8", 19: "SET",
            20: "MULTISET", 21: "LIST", 22: "ROW", 23: "COLLECTION",
            40: "LVARCHAR", 41: "BOOLEAN"
        }
        
        base_type = coltype % 256
        type_name = type_map.get(base_type, "UNKNOWN")
        
        if type_name in ("CHAR", "VARCHAR", "NCHAR", "NVARCHAR", "LVARCHAR"):
            type_name += f"({collength})"
        
        return type_name
    
    def _get_primary_key(self, cursor, table_name):
        """Get primary key information"""
        primary_key = []
        
        if self.db_type == "postgresql":
            schema_filter = self.schema if self.schema else "public"
            cursor.execute("""
                SELECT kcu.column_name
                FROM information_schema.table_constraints tc
                JOIN information_schema.key_column_usage kcu
                    ON tc.constraint_name = kcu.constraint_name
                    AND tc.table_schema = kcu.table_schema
                WHERE tc.constraint_type = 'PRIMARY KEY'
                    AND tc.table_schema = %s
                    AND tc.table_name = %s
                ORDER BY kcu.ordinal_position
            """, (schema_filter, table_name))
            
            primary_key = [row[0] for row in cursor.fetchall()]
        
        elif self.db_type == "sqlserver":
            schema_filter = self.schema if self.schema else "dbo"
            cursor.execute("""
                SELECT COLUMN_NAME
                FROM INFORMATION_SCHEMA.KEY_COLUMN_USAGE
                WHERE OBJECTPROPERTY(OBJECT_ID(CONSTRAINT_SCHEMA + '.' + CONSTRAINT_NAME), 'IsPrimaryKey') = 1
                    AND TABLE_SCHEMA = ?
                    AND TABLE_NAME = ?
                ORDER BY ORDINAL_POSITION
            """, (schema_filter, table_name))
            
            primary_key = [row[0] for row in cursor.fetchall()]
        
        elif self.db_type == "oracle":
            if self.schema:
                cursor.execute("""
                    SELECT cols.column_name
                    FROM all_constraints cons
                    JOIN all_cons_columns cols
                        ON cons.constraint_name = cols.constraint_name
                        AND cons.owner = cols.owner
                    WHERE cons.constraint_type = 'P'
                        AND cons.owner = :schema
                        AND cons.table_name = :table_name
                    ORDER BY cols.position
                """, schema=self.schema.upper(), table_name=table_name.upper())
            else:
                cursor.execute("""
                    SELECT cols.column_name
                    FROM user_constraints cons
                    JOIN user_cons_columns cols
                        ON cons.constraint_name = cols.constraint_name
                    WHERE cons.constraint_type = 'P'
                        AND cons.table_name = :table_name
                    ORDER BY cols.position
                """, table_name=table_name.upper())
            
            primary_key = [row[0] for row in cursor.fetchall()]
        
        elif self.db_type == "informix":
            cursor.execute("""
                SELECT c.colname
                FROM syscolumns c
                JOIN systables t ON c.tabid = t.tabid
                JOIN sysindexes i ON t.tabid = i.tabid
                WHERE t.tabname = ?
                    AND i.idxtype = 'U'
                    AND MOD(c.colno, 256) IN (
                        SELECT part1 FROM sysindexes WHERE tabid = t.tabid AND idxtype = 'U'
                    )
                ORDER BY c.colno
            """, (table_name,))
            
            primary_key = [row[0] for row in cursor.fetchall()]

        elif self.db_type == "sybase":
            pk_cursor = cursor.connection.cursor()
            try:
                pk_rows = pk_cursor.primaryKeys(table=table_name)
                rows = sorted(pk_rows.fetchall(), key=lambda r: r[4])  # sort by KEY_SEQ
                primary_key = [row[3] for row in rows]  # COLUMN_NAME
            finally:
                pk_cursor.close()

            primary_key = primary_key

        return primary_key
    
    def _get_indexes(self, cursor, table_name):
        """Get index information"""
        indexes = []
        
        if self.db_type == "postgresql":
            schema_filter = self.schema if self.schema else "public"
            cursor.execute("""
                SELECT
                    i.relname AS index_name,
                    a.attname AS column_name,
                    ix.indisunique AS is_unique
                FROM pg_class t
                JOIN pg_index ix ON t.oid = ix.indrelid
                JOIN pg_class i ON i.oid = ix.indexrelid
                JOIN pg_attribute a ON a.attrelid = t.oid AND a.attnum = ANY(ix.indkey)
                JOIN pg_namespace n ON n.oid = t.relnamespace
                WHERE t.relname = %s
                    AND n.nspname = %s
                    AND t.relkind = 'r'
                ORDER BY i.relname, a.attnum
            """, (table_name, schema_filter))
            
            index_dict = {}
            for row in cursor.fetchall():
                index_name = row[0]
                if index_name not in index_dict:
                    index_dict[index_name] = {
                        "name": index_name,
                        "columns": [],
                        "unique": row[2]
                    }
                index_dict[index_name]["columns"].append(row[1])
            
            indexes = list(index_dict.values())
        
        elif self.db_type == "sqlserver":
            schema_filter = self.schema if self.schema else "dbo"
            cursor.execute("""
                SELECT
                    i.name AS index_name,
                    c.name AS column_name,
                    i.is_unique
                FROM sys.indexes i
                JOIN sys.index_columns ic ON i.object_id = ic.object_id AND i.index_id = ic.index_id
                JOIN sys.columns c ON ic.object_id = c.object_id AND ic.column_id = c.column_id
                JOIN sys.tables t ON i.object_id = t.object_id
                JOIN sys.schemas s ON t.schema_id = s.schema_id
                WHERE t.name = ?
                    AND s.name = ?
                    AND i.type > 0
                ORDER BY i.name, ic.key_ordinal
            """, (table_name, schema_filter))
            
            index_dict = {}
            for row in cursor.fetchall():
                index_name = row[0]
                if index_name not in index_dict:
                    index_dict[index_name] = {
                        "name": index_name,
                        "columns": [],
                        "unique": row[2]
                    }
                index_dict[index_name]["columns"].append(row[1])
            
            indexes = list(index_dict.values())
        
        elif self.db_type == "oracle":
            if self.schema:
                cursor.execute("""
                    SELECT
                        i.index_name,
                        ic.column_name,
                        i.uniqueness
                    FROM all_indexes i
                    JOIN all_ind_columns ic
                        ON i.index_name = ic.index_name
                        AND i.owner = ic.index_owner
                    WHERE i.table_name = :table_name
                        AND i.owner = :schema
                    ORDER BY i.index_name, ic.column_position
                """, table_name=table_name.upper(), schema=self.schema.upper())
            else:
                cursor.execute("""
                    SELECT
                        i.index_name,
                        ic.column_name,
                        i.uniqueness
                    FROM user_indexes i
                    JOIN user_ind_columns ic
                        ON i.index_name = ic.index_name
                    WHERE i.table_name = :table_name
                    ORDER BY i.index_name, ic.column_position
                """, table_name=table_name.upper())
            
            index_dict = {}
            for row in cursor.fetchall():
                index_name = row[0]
                if index_name not in index_dict:
                    index_dict[index_name] = {
                        "name": index_name,
                        "columns": [],
                        "unique": row[2] == "UNIQUE"
                    }
                index_dict[index_name]["columns"].append(row[1])
            
            indexes = list(index_dict.values())
        
        elif self.db_type == "sybase":
            stat_cursor = cursor.connection.cursor()
            try:
                stat_rows = stat_cursor.statistics(table=table_name)
                index_dict = {}
                for row in stat_rows.fetchall():
                    # ODBC statistics columns:
                    # 0=TABLE_CAT, 1=TABLE_SCHEM, 2=TABLE_NAME, 3=NON_UNIQUE,
                    # 4=INDEX_QUALIFIER, 5=INDEX_NAME, 6=TYPE, 7=ORDINAL_POSITION,
                    # 8=COLUMN_NAME, 9=ASC_OR_DESC, ...
                    index_name = row[5]
                    col_name = row[8]
                    non_unique = row[3]
                    if index_name is None or col_name is None:
                        continue
                    if index_name not in index_dict:
                        index_dict[index_name] = {
                            "name": index_name,
                            "columns": [],
                            "unique": (non_unique == 0)
                        }
                    index_dict[index_name]["columns"].append(col_name)
                indexes = list(index_dict.values())
            finally:
                stat_cursor.close()

        return indexes
    
    def _get_constraints(self, cursor, table_name):
        """Get constraint information (check, unique)"""
        constraints = []
        
        if self.db_type == "postgresql":
            schema_filter = self.schema if self.schema else "public"
            cursor.execute("""
                SELECT
                    con.conname AS constraint_name,
                    con.contype AS constraint_type,
                    pg_get_constraintdef(con.oid) AS definition
                FROM pg_constraint con
                JOIN pg_class rel ON rel.oid = con.conrelid
                JOIN pg_namespace nsp ON nsp.oid = rel.relnamespace
                WHERE rel.relname = %s
                    AND nsp.nspname = %s
                    AND con.contype IN ('c', 'u')
                ORDER BY con.conname
            """, (table_name, schema_filter))
            
            for row in cursor.fetchall():
                constraint_type = {"c": "CHECK", "u": "UNIQUE"}.get(row[1], row[1])
                constraints.append({
                    "name": row[0],
                    "type": constraint_type,
                    "definition": row[2]
                })
        
        elif self.db_type == "sqlserver":
            schema_filter = self.schema if self.schema else "dbo"
            cursor.execute("""
                SELECT
                    CONSTRAINT_NAME,
                    CONSTRAINT_TYPE
                FROM INFORMATION_SCHEMA.TABLE_CONSTRAINTS
                WHERE TABLE_SCHEMA = ?
                    AND TABLE_NAME = ?
                    AND CONSTRAINT_TYPE IN ('CHECK', 'UNIQUE')
                ORDER BY CONSTRAINT_NAME
            """, (schema_filter, table_name))
            
            for row in cursor.fetchall():
                constraints.append({
                    "name": row[0],
                    "type": row[1],
                    "definition": ""
                })
        
        elif self.db_type == "oracle":
            if self.schema:
                cursor.execute("""
                    SELECT
                        constraint_name,
                        constraint_type,
                        search_condition
                    FROM all_constraints
                    WHERE owner = :schema
                        AND table_name = :table_name
                        AND constraint_type IN ('C', 'U')
                    ORDER BY constraint_name
                """, schema=self.schema.upper(), table_name=table_name.upper())
            else:
                cursor.execute("""
                    SELECT
                        constraint_name,
                        constraint_type,
                        search_condition
                    FROM user_constraints
                    WHERE table_name = :table_name
                        AND constraint_type IN ('C', 'U')
                    ORDER BY constraint_name
                """, table_name=table_name.upper())
            
            for row in cursor.fetchall():
                constraint_type = {"C": "CHECK", "U": "UNIQUE"}.get(row[1], row[1])
                constraints.append({
                    "name": row[0],
                    "type": constraint_type,
                    "definition": row[2] if row[2] else ""
                })
        
        return constraints
    
    def _get_foreign_keys(self, cursor, table_name):
        """Get foreign key information"""
        foreign_keys = []
        
        if self.db_type == "postgresql":
            schema_filter = self.schema if self.schema else "public"
            cursor.execute("""
                SELECT
                    tc.constraint_name,
                    kcu.column_name,
                    ccu.table_name AS foreign_table_name,
                    ccu.column_name AS foreign_column_name
                FROM information_schema.table_constraints tc
                JOIN information_schema.key_column_usage kcu
                    ON tc.constraint_name = kcu.constraint_name
                    AND tc.table_schema = kcu.table_schema
                JOIN information_schema.constraint_column_usage ccu
                    ON ccu.constraint_name = tc.constraint_name
                    AND ccu.table_schema = tc.table_schema
                WHERE tc.constraint_type = 'FOREIGN KEY'
                    AND tc.table_schema = %s
                    AND tc.table_name = %s
                ORDER BY tc.constraint_name, kcu.ordinal_position
            """, (schema_filter, table_name))
            
            fk_dict = {}
            for row in cursor.fetchall():
                fk_name = row[0]
                if fk_name not in fk_dict:
                    fk_dict[fk_name] = {
                        "name": fk_name,
                        "columns": [],
                        "referenced_table": row[2],
                        "referenced_columns": []
                    }
                fk_dict[fk_name]["columns"].append(row[1])
                fk_dict[fk_name]["referenced_columns"].append(row[3])
            
            foreign_keys = list(fk_dict.values())
        
        elif self.db_type == "sqlserver":
            schema_filter = self.schema if self.schema else "dbo"
            cursor.execute("""
                SELECT
                    fk.name AS constraint_name,
                    c1.name AS column_name,
                    t2.name AS foreign_table_name,
                    c2.name AS foreign_column_name
                FROM sys.foreign_keys fk
                JOIN sys.foreign_key_columns fkc ON fk.object_id = fkc.constraint_object_id
                JOIN sys.columns c1 ON fkc.parent_object_id = c1.object_id AND fkc.parent_column_id = c1.column_id
                JOIN sys.columns c2 ON fkc.referenced_object_id = c2.object_id AND fkc.referenced_column_id = c2.column_id
                JOIN sys.tables t1 ON fk.parent_object_id = t1.object_id
                JOIN sys.tables t2 ON fk.referenced_object_id = t2.object_id
                JOIN sys.schemas s ON t1.schema_id = s.schema_id
                WHERE t1.name = ?
                    AND s.name = ?
                ORDER BY fk.name, fkc.constraint_column_id
            """, (table_name, schema_filter))
            
            fk_dict = {}
            for row in cursor.fetchall():
                fk_name = row[0]
                if fk_name not in fk_dict:
                    fk_dict[fk_name] = {
                        "name": fk_name,
                        "columns": [],
                        "referenced_table": row[2],
                        "referenced_columns": []
                    }
                fk_dict[fk_name]["columns"].append(row[1])
                fk_dict[fk_name]["referenced_columns"].append(row[3])
            
            foreign_keys = list(fk_dict.values())
        
        elif self.db_type == "oracle":
            if self.schema:
                cursor.execute("""
                    SELECT
                        c.constraint_name,
                        cc.column_name,
                        c.r_constraint_name,
                        rc.table_name AS referenced_table
                    FROM all_constraints c
                    JOIN all_cons_columns cc
                        ON c.constraint_name = cc.constraint_name
                        AND c.owner = cc.owner
                    JOIN all_constraints rc
                        ON c.r_constraint_name = rc.constraint_name
                        AND c.r_owner = rc.owner
                    WHERE c.constraint_type = 'R'
                        AND c.owner = :schema
                        AND c.table_name = :table_name
                    ORDER BY c.constraint_name, cc.position
                """, schema=self.schema.upper(), table_name=table_name.upper())
            else:
                cursor.execute("""
                    SELECT
                        c.constraint_name,
                        cc.column_name,
                        c.r_constraint_name,
                        rc.table_name AS referenced_table
                    FROM user_constraints c
                    JOIN user_cons_columns cc
                        ON c.constraint_name = cc.constraint_name
                    JOIN user_constraints rc
                        ON c.r_constraint_name = rc.constraint_name
                    WHERE c.constraint_type = 'R'
                        AND c.table_name = :table_name
                    ORDER BY c.constraint_name, cc.position
                """, table_name=table_name.upper())
            
            fk_dict = {}
            for row in cursor.fetchall():
                fk_name = row[0]
                if fk_name not in fk_dict:
                    # Get referenced columns
                    if self.schema:
                        cursor.execute("""
                            SELECT column_name
                            FROM all_cons_columns
                            WHERE constraint_name = :r_constraint_name
                                AND owner = :schema
                            ORDER BY position
                        """, r_constraint_name=row[2], schema=self.schema.upper())
                    else:
                        cursor.execute("""
                            SELECT column_name
                            FROM user_cons_columns
                            WHERE constraint_name = :r_constraint_name
                            ORDER BY position
                        """, r_constraint_name=row[2])
                    
                    ref_cols = [r[0] for r in cursor.fetchall()]
                    
                    fk_dict[fk_name] = {
                        "name": fk_name,
                        "columns": [],
                        "referenced_table": row[3],
                        "referenced_columns": ref_cols
                    }
                fk_dict[fk_name]["columns"].append(row[1])
            
            foreign_keys = list(fk_dict.values())
        
        elif self.db_type == "sybase":
            # sysreferences stores FK relationships; each row has up to 8 key pairs
            cursor.execute("""
                SELECT
                    OBJECT_NAME(r.constrid) AS fk_name,
                    r.fokey1, r.fokey2, r.fokey3, r.fokey4,
                    r.fokey5, r.fokey6, r.fokey7, r.fokey8,
                    OBJECT_NAME(r.reftabid) AS ref_table,
                    r.refkey1, r.refkey2, r.refkey3, r.refkey4,
                    r.refkey5, r.refkey6, r.refkey7, r.refkey8
                FROM dbo.sysreferences r
                WHERE r.tableid = OBJECT_ID(?)
            """, (table_name,))

            for row in cursor.fetchall():
                fk_name = row[0]
                ref_table = row[9]
                # Collect non-zero column id pairs
                fk_cols = []
                ref_cols = []
                for i in range(8):
                    fo_colid = row[1 + i]
                    ref_colid = row[10 + i]
                    if fo_colid:
                        fo_name = cursor.execute(
                            "SELECT name FROM dbo.syscolumns WHERE id = OBJECT_ID(?) AND colid = ?",
                            (table_name, fo_colid)
                        ).fetchone()
                        ref_name = cursor.execute(
                            "SELECT name FROM dbo.syscolumns WHERE id = OBJECT_ID(?) AND colid = ?",
                            (ref_table, ref_colid)
                        ).fetchone() if ref_colid else None
                        if fo_name:
                            fk_cols.append(fo_name[0])
                        if ref_name:
                            ref_cols.append(ref_name[0])

                if fk_cols:
                    foreign_keys.append({
                        "name": fk_name,
                        "columns": fk_cols,
                        "referenced_table": ref_table,
                        "referenced_columns": ref_cols
                    })

        return foreign_keys
    
    def _get_views(self):
        """Get all views with their definitions"""
        # Dataverse doesn't have views in the traditional database sense
        if self.db_type == "dataverse":
            return []
        
        cursor = self.connection.cursor()
        views = []
        
        try:
            if self.db_type == "postgresql":
                schema_filter = self.schema if self.schema else "public"
                cursor.execute("""
                    SELECT
                        table_name,
                        view_definition
                    FROM information_schema.views
                    WHERE table_schema = %s
                    ORDER BY table_name
                """, (schema_filter,))
                
                for row in cursor.fetchall():
                    views.append({
                        "name": row[0],
                        "definition": row[1],
                        "columns": self._get_columns(cursor, row[0])
                    })
            
            elif self.db_type == "sqlserver":
                schema_filter = self.schema if self.schema else "dbo"
                cursor.execute("""
                    SELECT
                        TABLE_NAME,
                        VIEW_DEFINITION
                    FROM INFORMATION_SCHEMA.VIEWS
                    WHERE TABLE_SCHEMA = ?
                    ORDER BY TABLE_NAME
                """, (schema_filter,))
                
                for row in cursor.fetchall():
                    views.append({
                        "name": row[0],
                        "definition": row[1],
                        "columns": self._get_columns(cursor, row[0])
                    })
            
            elif self.db_type == "oracle":
                if self.schema:
                    cursor.execute("""
                        SELECT
                            view_name,
                            text
                        FROM all_views
                        WHERE owner = :schema
                        ORDER BY view_name
                    """, schema=self.schema.upper())
                else:
                    cursor.execute("""
                        SELECT
                            view_name,
                            text
                        FROM user_views
                        ORDER BY view_name
                    """)
                
                for row in cursor.fetchall():
                    views.append({
                        "name": row[0],
                        "definition": row[1],
                        "columns": []
                    })
            
            elif self.db_type == "informix":
                cursor.execute("""
                    SELECT tabname
                    FROM systables
                    WHERE tabtype = 'V'
                    ORDER BY tabname
                """)
                
                for row in cursor.fetchall():
                    views.append({
                        "name": row[0],
                        "definition": "",
                        "columns": []
                    })

            elif self.db_type == "sybase":
                cursor.execute("""
                    SELECT o.name, cm.text
                    FROM dbo.sysobjects o
                    LEFT JOIN dbo.syscomments cm ON o.id = cm.id AND cm.colid = 1
                    WHERE o.type = 'V'
                    ORDER BY o.name
                """)

                for row in cursor.fetchall():
                    views.append({
                        "name": row[0],
                        "definition": row[1] if row[1] else "",
                        "columns": []
                    })
        
        finally:
            cursor.close()
        
        return views
    
    def _get_relationships(self):
        """Get relationships between tables"""
        # For Dataverse, relationships are extracted per entity in _get_dataverse_entities
        if self.db_type == "dataverse":
            return []
        
        relationships = []
        cursor = self.connection.cursor()
        
        try:
            table_names = self._get_table_names(cursor)
            
            for table_name in table_names:
                foreign_keys = self._get_foreign_keys(cursor, table_name)
                
                for fk in foreign_keys:
                    relationships.append({
                        "from_table": table_name,
                        "to_table": fk["referenced_table"],
                        "from_columns": fk["columns"],
                        "to_columns": fk["referenced_columns"],
                        "constraint_name": fk["name"]
                    })
        
        finally:
            cursor.close()
        
        return relationships
    
    def execute_custom_query(self, sql_query):
        """
        Execute a custom SQL query and return results
        
        Args:
            sql_query: SQL query string to execute
            
        Returns:
            Tuple of (column_names, rows) where:
                column_names: List of column names
                rows: List of tuples containing row data
        """
        # Handle Dataverse queries differently (check before connection validation)
        if self.db_type == "dataverse":
            if not self.connection:
                if not self.connect():
                    raise Exception("Failed to connect to database")
            return self._execute_dataverse_query(sql_query)
        
        # For traditional databases
        if not self.connection:
            if not self.connect():
                raise Exception("Failed to connect to database")
        
        cursor = self.connection.cursor()
        
        try:
            # Strip trailing semicolons — some ODBC drivers (e.g. SAP ASE) reject them
            sql_query = sql_query.rstrip().rstrip(';').rstrip()

            cursor.execute(sql_query)
            
            # Get column names
            if cursor.description:
                column_names = [desc[0] for desc in cursor.description]
                
                # Fetch all rows
                rows = cursor.fetchall()
                
                return column_names, rows
            else:
                # For queries that don't return results (INSERT, UPDATE, DELETE)
                self.connection.commit()
                return [], []
        
        except Exception as e:
            self.last_error = str(e)
            raise Exception(f"Query execution failed: {str(e)}")
        
        finally:
            cursor.close()
    
    def _execute_dataverse_query(self, sql_query):
        """
        Execute a query against Dataverse by converting SQL to OData
        
        Args:
            sql_query: SQL query string (supports basic SELECT statements)
            
        Returns:
            Tuple of (column_names, rows)
        """
        env_url = self.connection["env_url"]
        access_token = self.connection["access_token"]
        requests = self.connection["requests"]
        
        headers = {
            "Authorization": f"Bearer {access_token}",
            "Accept": "application/json",
            "OData-MaxVersion": "4.0",
            "OData-Version": "4.0",
            "Prefer": "odata.maxpagesize=5000"
        }
        
        try:
            # Parse SQL query to extract table name and columns
            sql_clean = sql_query.strip()
            sql_upper = sql_clean.upper()
            
            # Handle SELECT queries
            if not sql_upper.startswith("SELECT"):
                raise Exception("Only SELECT queries are supported for Dataverse")

            # Joins are not supported in this lightweight SQL-to-OData helper
            # because Dataverse Web API requires $expand / navigation properties
            # instead of traditional SQL JOIN syntax.
            if " JOIN " in sql_upper:
                raise Exception(
                    "JOIN statements are not supported for Dataverse queries in this tool. "
                    "Please query a single table at a time (e.g. SELECT * FROM table) "
                    "or create relationships in Power BI/Desktop using the exported tables."
                )
            
            # Extract table name using uppercase for finding positions
            from_index = sql_upper.find("FROM")
            if from_index == -1:
                raise Exception("Invalid SQL: FROM clause not found")
            
            # Get the table name (entity logical name) - use original case
            after_from = sql_clean[from_index + 4:].strip()
            # Handle potential WHERE, ORDER BY, semicolon, etc.
            # Split by whitespace and common SQL keywords/punctuation
            import re
            # Extract just the table name using regex to stop at whitespace, semicolon, or other SQL keywords
            table_match = re.match(r'^([a-zA-Z0-9_]+)', after_from)
            if table_match:
                table_name = table_match.group(1)
            else:
                raise Exception("Invalid SQL: Table name not found after FROM")
            
            print(f"DEBUG: Extracted table name: '{table_name}'")
            
            # Extract column names (between SELECT and FROM) - use original case
            select_clause = sql_clean[6:from_index].strip()
            
            # Get the correct EntitySetName from EntityDefinitions
            # In Dataverse, the Web API uses EntitySetName, not LogicalName
            print(f"DEBUG: Looking up EntitySetName for table '{table_name}'...")
            
            try:
                entity_check_url = f"{env_url}/api/data/v9.2/EntityDefinitions(LogicalName='{table_name}')"
                entity_params = {"$select": "LogicalName,EntitySetName"}
                entity_response = requests.get(entity_check_url, headers=headers, params=entity_params)
                entity_response.raise_for_status()
                entity_def = entity_response.json()
                
                entity_set_name = entity_def.get("EntitySetName", table_name)
                print(f"DEBUG: Found EntitySetName: '{entity_set_name}' for LogicalName: '{table_name}'")
                
                # Use the EntitySetName for the Web API query
                table_name = entity_set_name
                
            except requests.exceptions.HTTPError as e:
                print(f"DEBUG: Could not find entity definition: {e.response.status_code}")
                print(f"DEBUG: Attempting to use table name as-is: '{table_name}'")
                # Continue with the original table name
            
            # Build OData query
            api_url = f"{env_url}/api/data/v9.2/{table_name}"
            params = {}
            
            print(f"DEBUG: OData URL: {api_url}")
            
            # Handle column selection
            selected_columns = None
            # If the SELECT list contains any wildcard ("*" or "table.*"),
            # fall back to SELECT * so we don't send invalid column names.
            wildcard_present = "*" in select_clause
            if not wildcard_present and select_clause != "*":
                # Clean up column names
                selected_columns = [col.strip() for col in select_clause.split(",")]
                params["$select"] = ",".join(selected_columns)
            
            # Execute the OData query
            all_records = []
            
            try:
                while api_url:
                    response = requests.get(api_url, headers=headers, params=params)
                    response.raise_for_status()
                    
                    data = response.json()
                    records = data.get("value", [])
                    all_records.extend(records)
                    
                    # Check for pagination
                    api_url = data.get("@odata.nextLink")
                    params = {}  # Params are included in nextLink
            except requests.exceptions.HTTPError as e:
                error_msg = str(e)
                if e.response.status_code == 404:
                    # Try plural form if singular failed
                    plural_table_name = table_name + "s" if not table_name.endswith("s") else table_name[:-1]
                    print(f"DEBUG: Trying plural form: '{plural_table_name}'")
                    try:
                        api_url_plural = f"{env_url}/api/data/v9.2/{plural_table_name}"
                        response = requests.get(api_url_plural, headers=headers, params=params)
                        response.raise_for_status()
                        data = response.json()
                        all_records = data.get("value", [])
                        print(f"Success! Table found as '{plural_table_name}'")
                    except:
                        raise Exception(f"Table '{table_name}' not found in Dataverse. Please verify the table name is correct (use logical name, not display name). Also tried plural form '{plural_table_name}'.")
                elif e.response.status_code == 400 and selected_columns:
                    raise Exception(f"Invalid column names in SELECT clause. One or more columns do not exist in table '{table_name}'. Use SELECT * to see all available columns.")
                else:
                    raise Exception(f"Dataverse query execution failed: {error_msg}")
            
            if not all_records:
                return [], []
            
            # Extract column names from first record
            all_column_names = list(all_records[0].keys())
            # Filter out OData metadata columns (keep regular fields and _value lookups)
            column_names = [col for col in all_column_names if not col.startswith("@odata") and (not col.startswith("_") or col.endswith("_value"))]
            
            # If specific columns were requested, try to match them (case-insensitive)
            if selected_columns:
                # Create a mapping of lowercase column names to actual column names
                col_map = {col.lower(): col for col in column_names}
                matched_columns = []
                for sel_col in selected_columns:
                    sel_col_lower = sel_col.lower()
                    if sel_col_lower in col_map:
                        matched_columns.append(col_map[sel_col_lower])
                    else:
                        # Try to find close matches
                        print(f"Warning: Column '{sel_col}' not found in results, skipping")
                
                # Use matched columns if any were found, otherwise use all
                if matched_columns:
                    column_names = matched_columns
            
            # Convert records to rows (tuples)
            rows = []
            for record in all_records:
                row = tuple(record.get(col) for col in column_names)
                rows.append(row)
            
            return column_names, rows
            
        except Exception as e:
            self.last_error = str(e)
            raise Exception(f"Dataverse query execution failed: {str(e)}")
    
    def _get_dataverse_entities(self):
        """Get all Dataverse entities (tables) with their attributes"""
        if not isinstance(self.connection, dict):
            raise Exception("Invalid Dataverse connection")
        
        env_url = self.connection["env_url"]
        access_token = self.connection["access_token"]
        requests = self.connection["requests"]
        
        headers = {
            "Authorization": f"Bearer {access_token}",
            "Accept": "application/json",
            "OData-MaxVersion": "4.0",
            "OData-Version": "4.0"
        }
        
        entities = []
        
        try:
            # Query EntityDefinitions to get entity metadata
            # Use minimal filter to avoid OData errors
            api_url = f"{env_url}/api/data/v9.2/EntityDefinitions"
            params = {
                "$select": "LogicalName,SchemaName,DisplayName,Description,PrimaryIdAttribute,PrimaryNameAttribute,IsCustomEntity,IsCustomizable"
            }
            
            response = requests.get(api_url, headers=headers, params=params)
            response.raise_for_status()
            
            data = response.json()
            all_entities = data.get("value", [])
            
            # Filter to custom or customizable entities and sort by logical name
            entity_definitions = []
            for e in all_entities:
                # Check if it's a custom entity or customizable
                is_custom = e.get("IsCustomEntity", False)
                is_customizable_obj = e.get("IsCustomizable")
                is_customizable = False
                if isinstance(is_customizable_obj, dict):
                    is_customizable = is_customizable_obj.get("Value", False)
                elif isinstance(is_customizable_obj, bool):
                    is_customizable = is_customizable_obj
                
                if is_custom or is_customizable:
                    entity_definitions.append(e)
            
            # Sort by logical name
            entity_definitions.sort(key=lambda x: x.get("LogicalName", ""))
            
            print(f"Found {len(entity_definitions)} customizable Dataverse entities (out of {len(all_entities)} total)")
            
            # Apply table limit if specified
            if self.dataverse_table_limit > 0:
                entity_definitions = entity_definitions[:self.dataverse_table_limit]
                print(f"Processing {len(entity_definitions)} entities (limited for demo/testing)")
            else:
                print(f"Processing all {len(entity_definitions)} entities")
            
            # Process entities
            for entity_def in entity_definitions:
                try:
                    logical_name = entity_def.get("LogicalName", "")
                    schema_name = entity_def.get("SchemaName", logical_name)
                    
                    print(f"Processing entity: {logical_name}")
                    
                    # Safely extract display name
                    display_name_obj = entity_def.get("DisplayName")
                    if display_name_obj and isinstance(display_name_obj, dict):
                        user_label = display_name_obj.get("UserLocalizedLabel")
                        if user_label and isinstance(user_label, dict):
                            display_name = user_label.get("Label", schema_name)
                        else:
                            display_name = schema_name
                    else:
                        display_name = schema_name
                    
                    # Ensure display_name is a string
                    if not isinstance(display_name, str):
                        display_name = str(display_name) if display_name else schema_name
                    
                    # Safely extract description
                    description_obj = entity_def.get("Description")
                    if description_obj and isinstance(description_obj, dict):
                        user_label = description_obj.get("UserLocalizedLabel")
                        if user_label and isinstance(user_label, dict):
                            description = user_label.get("Label", "")
                        else:
                            description = ""
                    else:
                        description = ""
                    
                    # Ensure description is a string
                    if not isinstance(description, str):
                        description = str(description) if description else ""
                    primary_id = entity_def.get("PrimaryIdAttribute", "")
                    primary_name = entity_def.get("PrimaryNameAttribute", "")
                    
                    # Ensure all string fields are actually strings
                    logical_name = str(logical_name) if logical_name else ""
                    schema_name = str(schema_name) if schema_name else ""
                    primary_id = str(primary_id) if primary_id else ""
                    primary_name = str(primary_name) if primary_name else ""
                    display_name = str(display_name) if display_name else logical_name
                    
                    # Get attributes (columns) for this entity
                    print(f"  Getting columns for {logical_name}...")
                    columns = self._get_dataverse_attributes(logical_name, headers, env_url, requests)
                    print(f"  Got {len(columns)} columns")
                    
                    # Get relationships
                    print(f"  Getting relationships for {logical_name}...")
                    relationships = self._get_dataverse_relationships(logical_name, headers, env_url, requests)
                    print(f"  Got {len(relationships)} relationships")
                    
                    entity_info = {
                        "name": f"{logical_name} ({display_name})",
                        "logical_name": logical_name,
                        "schema_name": schema_name,
                        "description": description,
                        "columns": columns,
                        "primary_key": [{"column": str(primary_id), "name": f"PK_{str(logical_name)}"}] if primary_id else [],
                        "indexes": [],  # Dataverse manages indexes automatically
                        "constraints": [],
                        "foreign_keys": relationships
                    }
                    entities.append(entity_info)
                    print(f"  Successfully added entity: {logical_name}")
                    
                except Exception as e:
                    print(f"ERROR processing entity {entity_def.get('LogicalName', 'unknown')}: {str(e)}")
                    print(f"  Error type: {type(e).__name__}")
                    import traceback
                    traceback.print_exc()
                    # Continue with next entity instead of failing completely
                    continue
            
            return entities
            
        except Exception as e:
            print(f"Error retrieving Dataverse entities: {str(e)}")
            raise Exception(f"Failed to retrieve Dataverse entities: {str(e)}")
    
    def _get_dataverse_attributes(self, entity_logical_name, headers, env_url, requests):
        """Get attributes (columns) for a Dataverse entity"""
        try:
            api_url = f"{env_url}/api/data/v9.2/EntityDefinitions(LogicalName='{entity_logical_name}')/Attributes"
            params = {
                "$select": "LogicalName,SchemaName,DisplayName,Description,AttributeType,IsPrimaryId,IsPrimaryName,IsValidForCreate,IsValidForUpdate,RequiredLevel",
                "$filter": "IsValidForRead eq true"
            }
            
            response = requests.get(api_url, headers=headers, params=params)
            response.raise_for_status()
            
            data = response.json()
            attributes = data.get("value", [])
            
            columns = []
            for attr in attributes:
                logical_name = attr.get("LogicalName", "")
                schema_name = attr.get("SchemaName", logical_name)
                
                # Safely extract display name
                display_name_obj = attr.get("DisplayName")
                if display_name_obj and isinstance(display_name_obj, dict):
                    user_label = display_name_obj.get("UserLocalizedLabel")
                    if user_label and isinstance(user_label, dict):
                        display_name = user_label.get("Label", schema_name)
                    else:
                        display_name = schema_name
                else:
                    display_name = schema_name
                
                # Safely extract description
                description_obj = attr.get("Description")
                if description_obj and isinstance(description_obj, dict):
                    user_label = description_obj.get("UserLocalizedLabel")
                    if user_label and isinstance(user_label, dict):
                        description = user_label.get("Label", "")
                    else:
                        description = ""
                else:
                    description = ""
                
                # Ensure all values are strings
                logical_name = str(logical_name) if logical_name else ""
                schema_name = str(schema_name) if schema_name else ""
                if not isinstance(display_name, str):
                    display_name = str(display_name) if display_name else schema_name
                if not isinstance(description, str):
                    description = str(description) if description else ""
                
                attr_type_raw = attr.get("AttributeType", "String")
                attr_type = str(attr_type_raw) if attr_type_raw else "String"
                is_primary = attr.get("IsPrimaryId", False)
                
                # Safely extract required level
                req_level_obj = attr.get("RequiredLevel")
                if req_level_obj and isinstance(req_level_obj, dict):
                    is_required = req_level_obj.get("Value", "None") == "ApplicationRequired"
                else:
                    is_required = False
                
                columns.append({
                    "name": logical_name,
                    "type": attr_type,
                    "nullable": not is_required,
                    "default": None,
                    "max_length": None,
                    "precision": None,
                    "scale": None,
                    "is_primary_key": is_primary,
                    "description": description or f"{display_name} ({attr_type})"
                })
            
            return columns
            
        except Exception as e:
            print(f"Error retrieving attributes for {entity_logical_name}: {str(e)}")
            return []
    
    def _get_dataverse_relationships(self, entity_logical_name, headers, env_url, requests):
        """Get relationships (foreign keys) for a Dataverse entity"""
        try:
            # Get Many-to-One relationships (foreign keys where this entity is the child)
            api_url = f"{env_url}/api/data/v9.2/EntityDefinitions(LogicalName='{entity_logical_name}')/ManyToOneRelationships"
            params = {
                "$select": "SchemaName,ReferencedEntity,ReferencedAttribute,ReferencingEntity,ReferencingAttribute"
            }
            
            response = requests.get(api_url, headers=headers, params=params)
            response.raise_for_status()
            
            data = response.json()
            relationships = data.get("value", [])
            
            foreign_keys = []
            for rel in relationships[:20]:  # Limit to avoid too many relationships
                try:
                    schema_name = rel.get("SchemaName", "")
                    referenced_entity = rel.get("ReferencedEntity", "")
                    referenced_attr = rel.get("ReferencedAttribute", "")
                    referencing_attr = rel.get("ReferencingAttribute", "")
                    
                    # Ensure all values are strings (they might be dict objects with localized labels)
                    if isinstance(schema_name, dict):
                        schema_name = schema_name.get("UserLocalizedLabel", {}).get("Label", "") if schema_name else ""
                    schema_name = str(schema_name) if schema_name else ""
                    
                    if isinstance(referenced_entity, dict):
                        referenced_entity = referenced_entity.get("UserLocalizedLabel", {}).get("Label", "") if referenced_entity else ""
                    referenced_entity = str(referenced_entity) if referenced_entity else ""
                    
                    if isinstance(referenced_attr, dict):
                        referenced_attr = referenced_attr.get("UserLocalizedLabel", {}).get("Label", "") if referenced_attr else ""
                    referenced_attr = str(referenced_attr) if referenced_attr else ""
                    
                    if isinstance(referencing_attr, dict):
                        referencing_attr = referencing_attr.get("UserLocalizedLabel", {}).get("Label", "") if referencing_attr else ""
                    referencing_attr = str(referencing_attr) if referencing_attr else ""
                    
                    if not referencing_attr or not referenced_attr:
                        continue  # Skip if we don't have valid column names
                    
                    foreign_keys.append({
                        "name": schema_name,
                        "column": referencing_attr,
                        "referenced_table": referenced_entity,
                        "referenced_column": referenced_attr,
                        "columns": [referencing_attr],
                        "referenced_columns": [referenced_attr]
                    })
                except Exception as e:
                    print(f"Error processing relationship: {str(e)}")
                    continue
            
            return foreign_keys
            
        except Exception as e:
            print(f"Error retrieving relationships for {entity_logical_name}: {str(e)}")
            return []
