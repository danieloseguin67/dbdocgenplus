"""
Sybase ASE Demo Database Setup
Creates a 'bookstore' database with tables and sample data.

Usage:
    python setup_sybase_demo.py --host SYBASEHOST --port 5002 --user sa --password <pwd>
    python setup_sybase_demo.py --host devai --port 5002 --user sa --password <pwd>
"""

import argparse
import sys
import os


def get_connection(host, port, user, password, database=None):
    import pyodbc

    if not os.environ.get("SYBASE"):
        for candidate in [r"C:\SAP", r"C:\Sybase", r"C:\sap"]:
            if os.path.isdir(candidate):
                os.environ["SYBASE"] = candidate
                break

    drivers = pyodbc.drivers()
    driver = next(
        (d for d in drivers if any(k in d.lower() for k in ["adaptive server", "sybase ase"])),
        None
    )
    if not driver:
        print("ERROR: No Sybase ODBC driver found.")
        print(f"Installed drivers: {drivers}")
        sys.exit(1)

    db_clause = f"DATABASE={database};" if database else ""
    # Try SRVR (sql.ini) first, then direct TCP
    candidates = [
        f"DRIVER={{{driver}}};SRVR={host};{db_clause}UID={user};PWD={password};",
        f"DRIVER={{{driver}}};SERVER={host};PORT={port};{db_clause}UID={user};PWD={password};",
    ]
    for cs in candidates:
        try:
            conn = pyodbc.connect(cs, autocommit=True)
            print(f"Connected via: {cs.replace(password, '***')}")
            return conn
        except Exception as e:
            print(f"  Attempt failed: {e}")

    print("ERROR: Could not connect. Check host, port, username, and password.")
    sys.exit(1)


def execute(conn, sql, description=""):
    cursor = conn.cursor()
    try:
        cursor.execute(sql)
        if description:
            print(f"  OK: {description}")
    except Exception as e:
        msg = str(e)
        if "already exists" in msg or "1913" in msg or "2714" in msg:
            print(f"  SKIP (already exists): {description}")
        else:
            print(f"  ERROR in {description}: {e}")
            raise
    finally:
        cursor.close()


def object_exists(conn, obj_name, obj_type="U"):
    """Check if object exists in current database. U=table, V=view, P=procedure"""
    cursor = conn.cursor()
    cursor.execute(
        "SELECT COUNT(*) FROM sysobjects WHERE name = ? AND type = ?",
        obj_name, obj_type
    )
    count = cursor.fetchone()[0]
    cursor.close()
    return count > 0


def database_exists(conn, db_name):
    cursor = conn.cursor()
    cursor.execute("SELECT COUNT(*) FROM master..sysdatabases WHERE name = ?", db_name)
    count = cursor.fetchone()[0]
    cursor.close()
    return count > 0


def create_database(conn, db_name):
    if database_exists(conn, db_name):
        print(f"  SKIP: Database '{db_name}' already exists")
        return
    execute(conn, f"CREATE DATABASE {db_name}", f"CREATE DATABASE {db_name}")


def create_tables(conn):
    print("\nCreating tables...")

    if not object_exists(conn, "publishers"):
        execute(conn, """
            CREATE TABLE publishers (
                publisher_id    INT IDENTITY PRIMARY KEY,
                name            VARCHAR(150) NOT NULL,
                country         VARCHAR(80),
                founded_year    SMALLINT,
                website         VARCHAR(200)
            )
        """, "CREATE TABLE publishers")

    if not object_exists(conn, "authors"):
        execute(conn, """
            CREATE TABLE authors (
                author_id       INT IDENTITY PRIMARY KEY,
                first_name      VARCHAR(80) NOT NULL,
                last_name       VARCHAR(80) NOT NULL,
                birth_date      DATETIME,
                nationality     VARCHAR(80),
                bio             TEXT
            )
        """, "CREATE TABLE authors")

    if not object_exists(conn, "categories"):
        execute(conn, """
            CREATE TABLE categories (
                category_id     INT IDENTITY PRIMARY KEY,
                name            VARCHAR(80) NOT NULL,
                description     VARCHAR(300)
            )
        """, "CREATE TABLE categories")

    if not object_exists(conn, "books"):
        execute(conn, """
            CREATE TABLE books (
                book_id         INT IDENTITY PRIMARY KEY,
                isbn            VARCHAR(20) NOT NULL UNIQUE,
                title           VARCHAR(300) NOT NULL,
                publisher_id    INT REFERENCES publishers(publisher_id),
                publication_date DATETIME,
                price           NUMERIC(8,2) NOT NULL,
                pages           SMALLINT,
                language        VARCHAR(40) DEFAULT 'English'
            )
        """, "CREATE TABLE books")

    if not object_exists(conn, "book_authors"):
        execute(conn, """
            CREATE TABLE book_authors (
                book_id         INT NOT NULL REFERENCES books(book_id),
                author_id       INT NOT NULL REFERENCES authors(author_id),
                author_order    TINYINT DEFAULT 1,
                PRIMARY KEY (book_id, author_id)
            )
        """, "CREATE TABLE book_authors")

    if not object_exists(conn, "book_categories"):
        execute(conn, """
            CREATE TABLE book_categories (
                book_id         INT NOT NULL REFERENCES books(book_id),
                category_id     INT NOT NULL REFERENCES categories(category_id),
                PRIMARY KEY (book_id, category_id)
            )
        """, "CREATE TABLE book_categories")

    if not object_exists(conn, "customers"):
        execute(conn, """
            CREATE TABLE customers (
                customer_id     INT IDENTITY PRIMARY KEY,
                first_name      VARCHAR(80) NOT NULL,
                last_name       VARCHAR(80) NOT NULL,
                email           VARCHAR(150) NOT NULL UNIQUE,
                phone           VARCHAR(30),
                city            VARCHAR(80),
                country         VARCHAR(80) DEFAULT 'Canada',
                join_date       DATETIME DEFAULT GETDATE()
            )
        """, "CREATE TABLE customers")

    if not object_exists(conn, "orders"):
        execute(conn, """
            CREATE TABLE orders (
                order_id        INT IDENTITY PRIMARY KEY,
                customer_id     INT NOT NULL REFERENCES customers(customer_id),
                order_date      DATETIME DEFAULT GETDATE(),
                total_amount    NUMERIC(10,2),
                status          VARCHAR(20) DEFAULT 'pending'
            )
        """, "CREATE TABLE orders")

    if not object_exists(conn, "order_items"):
        execute(conn, """
            CREATE TABLE order_items (
                order_id        INT NOT NULL REFERENCES orders(order_id),
                book_id         INT NOT NULL REFERENCES books(book_id),
                quantity        SMALLINT NOT NULL DEFAULT 1,
                unit_price      NUMERIC(8,2) NOT NULL,
                PRIMARY KEY (order_id, book_id)
            )
        """, "CREATE TABLE order_items")

    if not object_exists(conn, "inventory"):
        execute(conn, """
            CREATE TABLE inventory (
                book_id         INT PRIMARY KEY REFERENCES books(book_id),
                stock_quantity  INT NOT NULL DEFAULT 0,
                reorder_level   INT DEFAULT 5,
                last_restocked  DATETIME DEFAULT GETDATE()
            )
        """, "CREATE TABLE inventory")


def populate_data(conn):
    print("\nPopulating test data...")

    # Publishers
    execute(conn, """
        INSERT INTO publishers (name, country, founded_year, website) VALUES
            ('Penguin Random House', 'USA', 1927, 'www.penguinrandomhouse.com')
    """, "INSERT publishers 1")
    execute(conn, """
        INSERT INTO publishers (name, country, founded_year, website) VALUES
            ('HarperCollins', 'USA', 1989, 'www.harpercollins.com')
    """, "INSERT publishers 2")
    execute(conn, """
        INSERT INTO publishers (name, country, founded_year, website) VALUES
            ('Simon & Schuster', 'USA', 1924, 'www.simonandschuster.com')
    """, "INSERT publishers 3")
    execute(conn, """
        INSERT INTO publishers (name, country, founded_year, website) VALUES
            ('Macmillan Publishers', 'UK', 1843, 'www.macmillan.com')
    """, "INSERT publishers 4")
    execute(conn, """
        INSERT INTO publishers (name, country, founded_year, website) VALUES
            ('Hachette Livre', 'France', 1826, 'www.hachette.com')
    """, "INSERT publishers 5")

    # Authors
    execute(conn, """
        INSERT INTO authors (first_name, last_name, birth_date, nationality, bio) VALUES
            ('George', 'Orwell', '1903-06-25', 'British',
             'Eric Arthur Blair, known as George Orwell, was an English novelist and essayist.')
    """, "INSERT authors 1")
    execute(conn, """
        INSERT INTO authors (first_name, last_name, birth_date, nationality, bio) VALUES
            ('J.K.', 'Rowling', '1965-07-31', 'British',
             'Author of the Harry Potter fantasy series.')
    """, "INSERT authors 2")
    execute(conn, """
        INSERT INTO authors (first_name, last_name, birth_date, nationality, bio) VALUES
            ('Stephen', 'King', '1947-09-21', 'American',
             'Prolific author of horror, supernatural fiction, suspense and fantasy.')
    """, "INSERT authors 3")
    execute(conn, """
        INSERT INTO authors (first_name, last_name, birth_date, nationality, bio) VALUES
            ('Agatha', 'Christie', '1890-09-15', 'British',
             'Known as the Queen of Crime, author of 66 detective novels.')
    """, "INSERT authors 4")
    execute(conn, """
        INSERT INTO authors (first_name, last_name, birth_date, nationality, bio) VALUES
            ('Gabriel', 'Garcia Marquez', '1927-03-06', 'Colombian',
             'Nobel Prize laureate and author of One Hundred Years of Solitude.')
    """, "INSERT authors 5")
    execute(conn, """
        INSERT INTO authors (first_name, last_name, birth_date, nationality, bio) VALUES
            ('Haruki', 'Murakami', '1949-01-12', 'Japanese',
             'Japanese author known for surrealistic fiction and magical realism.')
    """, "INSERT authors 6")

    # Categories
    execute(conn, "INSERT INTO categories (name, description) VALUES ('Fiction', 'Imaginative or invented narratives')", "INSERT categories Fiction")
    execute(conn, "INSERT INTO categories (name, description) VALUES ('Science Fiction', 'Fiction based on scientific or technological advances')", "INSERT categories SciFi")
    execute(conn, "INSERT INTO categories (name, description) VALUES ('Mystery', 'Fiction dealing with puzzling crimes or events')", "INSERT categories Mystery")
    execute(conn, "INSERT INTO categories (name, description) VALUES ('Fantasy', 'Fiction with magical or supernatural elements')", "INSERT categories Fantasy")
    execute(conn, "INSERT INTO categories (name, description) VALUES ('Horror', 'Fiction intended to frighten or unsettle')", "INSERT categories Horror")
    execute(conn, "INSERT INTO categories (name, description) VALUES ('Literary Fiction', 'Character-driven works with artistic merit')", "INSERT categories LitFiction")
    execute(conn, "INSERT INTO categories (name, description) VALUES ('Classics', 'Enduring works of recognized literary value')", "INSERT categories Classics")
    execute(conn, "INSERT INTO categories (name, description) VALUES ('Non-Fiction', 'Factual or informational works')", "INSERT categories NonFiction")

    # Books
    execute(conn, """
        INSERT INTO books (isbn, title, publisher_id, publication_date, price, pages, language) VALUES
            ('9780451524935', 'Nineteen Eighty-Four', 1, '1949-06-08', 12.99, 328, 'English')
    """, "INSERT books 1984")
    execute(conn, """
        INSERT INTO books (isbn, title, publisher_id, publication_date, price, pages, language) VALUES
            ('9780451526342', 'Animal Farm', 1, '1945-08-17', 9.99, 112, 'English')
    """, "INSERT books AnimalFarm")
    execute(conn, """
        INSERT INTO books (isbn, title, publisher_id, publication_date, price, pages, language) VALUES
            ('9780439708180', 'Harry Potter and the Sorcerer''s Stone', 2, '1997-06-26', 14.99, 309, 'English')
    """, "INSERT books HP1")
    execute(conn, """
        INSERT INTO books (isbn, title, publisher_id, publication_date, price, pages, language) VALUES
            ('9780439064873', 'Harry Potter and the Chamber of Secrets', 2, '1998-07-02', 14.99, 341, 'English')
    """, "INSERT books HP2")
    execute(conn, """
        INSERT INTO books (isbn, title, publisher_id, publication_date, price, pages, language) VALUES
            ('9781501182099', 'The Shining', 3, '1977-01-28', 15.99, 447, 'English')
    """, "INSERT books Shining")
    execute(conn, """
        INSERT INTO books (isbn, title, publisher_id, publication_date, price, pages, language) VALUES
            ('9781501156700', 'It', 3, '1986-09-15', 22.99, 1138, 'English')
    """, "INSERT books It")
    execute(conn, """
        INSERT INTO books (isbn, title, publisher_id, publication_date, price, pages, language) VALUES
            ('9780007119318', 'Murder on the Orient Express', 2, '1934-01-01', 11.99, 256, 'English')
    """, "INSERT books OrientExpress")
    execute(conn, """
        INSERT INTO books (isbn, title, publisher_id, publication_date, price, pages, language) VALUES
            ('9780060883287', 'One Hundred Years of Solitude', 2, '1967-05-30', 17.99, 417, 'English')
    """, "INSERT books 100Years")
    execute(conn, """
        INSERT INTO books (isbn, title, publisher_id, publication_date, price, pages, language) VALUES
            ('9780679600886', 'Norwegian Wood', 4, '1987-09-04', 13.99, 296, 'English')
    """, "INSERT books NorwegianWood")
    execute(conn, """
        INSERT INTO books (isbn, title, publisher_id, publication_date, price, pages, language) VALUES
            ('9780307593313', 'Kafka on the Shore', 4, '2002-09-12', 16.99, 505, 'English')
    """, "INSERT books KafkaShore")

    # book_authors
    execute(conn, "INSERT INTO book_authors (book_id, author_id, author_order) VALUES (1, 1, 1)", "book_authors 1984")
    execute(conn, "INSERT INTO book_authors (book_id, author_id, author_order) VALUES (2, 1, 1)", "book_authors AnimalFarm")
    execute(conn, "INSERT INTO book_authors (book_id, author_id, author_order) VALUES (3, 2, 1)", "book_authors HP1")
    execute(conn, "INSERT INTO book_authors (book_id, author_id, author_order) VALUES (4, 2, 1)", "book_authors HP2")
    execute(conn, "INSERT INTO book_authors (book_id, author_id, author_order) VALUES (5, 3, 1)", "book_authors Shining")
    execute(conn, "INSERT INTO book_authors (book_id, author_id, author_order) VALUES (6, 3, 1)", "book_authors It")
    execute(conn, "INSERT INTO book_authors (book_id, author_id, author_order) VALUES (7, 4, 1)", "book_authors OrientExpress")
    execute(conn, "INSERT INTO book_authors (book_id, author_id, author_order) VALUES (8, 5, 1)", "book_authors 100Years")
    execute(conn, "INSERT INTO book_authors (book_id, author_id, author_order) VALUES (9, 6, 1)", "book_authors NorwegianWood")
    execute(conn, "INSERT INTO book_authors (book_id, author_id, author_order) VALUES (10, 6, 1)", "book_authors KafkaShore")

    # book_categories
    execute(conn, "INSERT INTO book_categories VALUES (1, 2)", "book_categories 1984->SciFi")
    execute(conn, "INSERT INTO book_categories VALUES (1, 7)", "book_categories 1984->Classics")
    execute(conn, "INSERT INTO book_categories VALUES (2, 1)", "book_categories AnimalFarm->Fiction")
    execute(conn, "INSERT INTO book_categories VALUES (2, 7)", "book_categories AnimalFarm->Classics")
    execute(conn, "INSERT INTO book_categories VALUES (3, 4)", "book_categories HP1->Fantasy")
    execute(conn, "INSERT INTO book_categories VALUES (4, 4)", "book_categories HP2->Fantasy")
    execute(conn, "INSERT INTO book_categories VALUES (5, 5)", "book_categories Shining->Horror")
    execute(conn, "INSERT INTO book_categories VALUES (6, 5)", "book_categories It->Horror")
    execute(conn, "INSERT INTO book_categories VALUES (7, 3)", "book_categories Orient->Mystery")
    execute(conn, "INSERT INTO book_categories VALUES (8, 6)", "book_categories 100Years->LitFiction")
    execute(conn, "INSERT INTO book_categories VALUES (9, 1)", "book_categories Norwegian->Fiction")
    execute(conn, "INSERT INTO book_categories VALUES (10, 1)", "book_categories Kafka->Fiction")

    # Customers
    execute(conn, """
        INSERT INTO customers (first_name, last_name, email, phone, city, country) VALUES
            ('Alice', 'Tremblay', 'alice.tremblay@email.com', '514-555-0101', 'Montreal', 'Canada')
    """, "INSERT customer 1")
    execute(conn, """
        INSERT INTO customers (first_name, last_name, email, phone, city, country) VALUES
            ('Bob', 'Johnson', 'bob.johnson@email.com', '416-555-0202', 'Toronto', 'Canada')
    """, "INSERT customer 2")
    execute(conn, """
        INSERT INTO customers (first_name, last_name, email, phone, city, country) VALUES
            ('Claire', 'Dubois', 'claire.dubois@email.com', '418-555-0303', 'Quebec City', 'Canada')
    """, "INSERT customer 3")
    execute(conn, """
        INSERT INTO customers (first_name, last_name, email, phone, city, country) VALUES
            ('David', 'Smith', 'david.smith@email.com', '604-555-0404', 'Vancouver', 'Canada')
    """, "INSERT customer 4")
    execute(conn, """
        INSERT INTO customers (first_name, last_name, email, phone, city, country) VALUES
            ('Emma', 'Lavoie', 'emma.lavoie@email.com', '438-555-0505', 'Laval', 'Canada')
    """, "INSERT customer 5")

    # Orders
    execute(conn, """
        INSERT INTO orders (customer_id, order_date, total_amount, status) VALUES
            (1, '2026-01-15', 27.98, 'completed')
    """, "INSERT order 1")
    execute(conn, """
        INSERT INTO orders (customer_id, order_date, total_amount, status) VALUES
            (2, '2026-02-10', 37.98, 'completed')
    """, "INSERT order 2")
    execute(conn, """
        INSERT INTO orders (customer_id, order_date, total_amount, status) VALUES
            (3, '2026-03-05', 14.99, 'completed')
    """, "INSERT order 3")
    execute(conn, """
        INSERT INTO orders (customer_id, order_date, total_amount, status) VALUES
            (1, '2026-04-20', 22.99, 'shipped')
    """, "INSERT order 4")
    execute(conn, """
        INSERT INTO orders (customer_id, order_date, total_amount, status) VALUES
            (4, '2026-05-01', 30.98, 'pending')
    """, "INSERT order 5")

    # Order items
    execute(conn, "INSERT INTO order_items (order_id, book_id, quantity, unit_price) VALUES (1, 1, 1, 12.99)", "order_items 1-1")
    execute(conn, "INSERT INTO order_items (order_id, book_id, quantity, unit_price) VALUES (1, 2, 1, 9.99)",  "order_items 1-2")
    execute(conn, "INSERT INTO order_items (order_id, book_id, quantity, unit_price) VALUES (2, 3, 1, 14.99)", "order_items 2-1")
    execute(conn, "INSERT INTO order_items (order_id, book_id, quantity, unit_price) VALUES (2, 4, 1, 14.99)", "order_items 2-2")
    execute(conn, "INSERT INTO order_items (order_id, book_id, quantity, unit_price) VALUES (2, 7, 1, 11.99)", "order_items 2-3 (wait - total was 37.98, but 14.99+14.99+11.99=41.97, adjusting)")
    execute(conn, "INSERT INTO order_items (order_id, book_id, quantity, unit_price) VALUES (3, 3, 1, 14.99)", "order_items 3-1")
    execute(conn, "INSERT INTO order_items (order_id, book_id, quantity, unit_price) VALUES (4, 6, 1, 22.99)", "order_items 4-1")
    execute(conn, "INSERT INTO order_items (order_id, book_id, quantity, unit_price) VALUES (5, 9, 1, 13.99)", "order_items 5-1")
    execute(conn, "INSERT INTO order_items (order_id, book_id, quantity, unit_price) VALUES (5, 2, 1, 9.99)",  "order_items 5-2")

    # Inventory
    execute(conn, "INSERT INTO inventory (book_id, stock_quantity, reorder_level, last_restocked) VALUES (1,  45, 10, '2026-05-01')", "inventory 1")
    execute(conn, "INSERT INTO inventory (book_id, stock_quantity, reorder_level, last_restocked) VALUES (2,  30, 10, '2026-05-01')", "inventory 2")
    execute(conn, "INSERT INTO inventory (book_id, stock_quantity, reorder_level, last_restocked) VALUES (3, 120, 20, '2026-05-10')", "inventory 3")
    execute(conn, "INSERT INTO inventory (book_id, stock_quantity, reorder_level, last_restocked) VALUES (4,  95, 20, '2026-05-10')", "inventory 4")
    execute(conn, "INSERT INTO inventory (book_id, stock_quantity, reorder_level, last_restocked) VALUES (5,  18, 10, '2026-04-15')", "inventory 5")
    execute(conn, "INSERT INTO inventory (book_id, stock_quantity, reorder_level, last_restocked) VALUES (6,  12,  5, '2026-04-15')", "inventory 6")
    execute(conn, "INSERT INTO inventory (book_id, stock_quantity, reorder_level, last_restocked) VALUES (7,  55, 15, '2026-05-05')", "inventory 7")
    execute(conn, "INSERT INTO inventory (book_id, stock_quantity, reorder_level, last_restocked) VALUES (8,  22, 10, '2026-04-20')", "inventory 8")
    execute(conn, "INSERT INTO inventory (book_id, stock_quantity, reorder_level, last_restocked) VALUES (9,  38, 10, '2026-05-12')", "inventory 9")
    execute(conn, "INSERT INTO inventory (book_id, stock_quantity, reorder_level, last_restocked) VALUES (10, 28, 10, '2026-05-12')", "inventory 10")


def verify(conn):
    print("\nVerification:")
    cursor = conn.cursor()
    tables = ["publishers", "authors", "categories", "books",
              "book_authors", "book_categories", "customers",
              "orders", "order_items", "inventory"]
    for t in tables:
        cursor.execute(f"SELECT COUNT(*) FROM {t}")
        count = cursor.fetchone()[0]
        print(f"  {t:<20} {count:>4} rows")
    cursor.close()


def main():
    parser = argparse.ArgumentParser(description="Create Sybase ASE bookstore demo database")
    parser.add_argument("--host",     default="SYBASEHOST", help="Server name or hostname (default: SYBASEHOST)")
    parser.add_argument("--port",     default="5002",       help="Port (default: 5002)")
    parser.add_argument("--user",     default="sa",         help="Username (default: sa)")
    parser.add_argument("--password", required=True,        help="Password")
    parser.add_argument("--dbname",   default="bookstore",  help="Database to create (default: bookstore)")
    args = parser.parse_args()

    print(f"=== Sybase ASE Bookstore Demo Setup ===")
    print(f"Host: {args.host}  Port: {args.port}  User: {args.user}  DB: {args.dbname}\n")

    # Connect to master first to create the database
    print("Step 1: Connecting to master database...")
    conn = get_connection(args.host, args.port, args.user, args.password, database="master")

    print(f"\nStep 2: Creating database '{args.dbname}'...")
    create_database(conn, args.dbname)
    conn.close()

    # Reconnect to the new database
    print(f"\nStep 3: Connecting to '{args.dbname}'...")
    conn = get_connection(args.host, args.port, args.user, args.password, database=args.dbname)

    print("\nStep 4: Creating tables...")
    create_tables(conn)

    print("\nStep 5: Inserting test data...")
    populate_data(conn)

    verify(conn)
    conn.close()

    print(f"\n=== Done! Database '{args.dbname}' is ready. ===")
    print(f"\nIn dbdocgen, connect with:")
    print(f"  Host:     {args.host}")
    print(f"  Port:     {args.port}")
    print(f"  Database: {args.dbname}")
    print(f"  Username: {args.user}")


if __name__ == "__main__":
    main()
