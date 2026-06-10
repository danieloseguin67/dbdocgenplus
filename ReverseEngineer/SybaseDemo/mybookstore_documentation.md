# Database Documentation: mybookstore

**Database Type:** SYBASE

**Generated:** 2026-05-22 09:15:14

---

## Table of Contents

1. [Database Overview](#database-overview)
2. [Entity Relationship Diagram](#entity-relationship-diagram)
3. [Tables](#tables)
   1. [books](#books)
   2. [order_items](#order_items)
   3. [orders](#orders)
   4. [payments](#payments)
   5. [users](#users)
4. [Views](#views)
   1. [sysquerymetrics](#sysquerymetrics)
5. [Relationships](#relationships)


## Database Overview

### Statistics

- **Total Tables:** 5
- **Total Views:** 1
- **Total Relationships:** 4

### Tables List

- **books** (7 columns)
- **order_items** (5 columns)
- **orders** (5 columns)
- **payments** (6 columns)
- **users** (6 columns)


## Entity Relationship Diagram

```mermaid
erDiagram
    books {
        int book_id PK
        varchar title
        varchar author
        varchar isbn
        numeric price
        int stock_qty
        varchar category
    }
    order_items {
        int order_item_id PK
        int order_id FK
        int book_id FK
        int quantity
        numeric unit_price
    }
    orders {
        int order_id PK
        int user_id FK
        datetime order_date
        varchar status
        numeric total_amount
    }
    payments {
        int payment_id PK
        int order_id FK
        datetime payment_date
        numeric amount
        varchar payment_method
        varchar status
    }
    users {
        int user_id PK
        varchar username
        varchar email
        varchar first_name
        varchar last_name
        datetime created_date
    }
    order_items }o--|| orders : has
    order_items }o--|| books : has
    orders }o--|| users : has
    payments }o--|| orders : has
```

## Tables

Detailed information about each table in the database.

---

### books

**Full Name:** books

#### Columns

| Column Name | Data Type | Nullable | Default | Description |
|-------------|-----------|----------|---------|-------------|
| book_id | int | Yes | None | 🔑 PK |
| title | varchar(200) | Yes | None |  |
| author | varchar(100) | Yes | None |  |
| isbn | varchar(20) | Yes | None |  |
| price | numeric(10,2) | Yes | None |  |
| stock_qty | int | Yes | DEFAULT  0  |  |
| category | varchar(50) | No | None |  |

**Primary Key:** book_id

#### Indexes

| Index Name | Columns | Unique |
|------------|---------|--------|
| books_book_i_6720023941 | book_id | Yes |
| books_isbn_6720023942 | isbn | Yes |

#### Sample Queries

**SELECT - Retrieve all records:**

```sql
SELECT book_id, title, author, isbn, price, stock_qty, category
FROM books;
```

**SELECT - Retrieve specific record:**

```sql
SELECT book_id, title, author, isbn, price, stock_qty, category
FROM books
WHERE book_id = <value>;
```

**INSERT - Add new record:**

```sql
INSERT INTO books (book_id, title, author, isbn, price, stock_qty, category)
VALUES (<value>, <value>, <value>, <value>, <value>, <value>, <value>);
```

**UPDATE - Modify existing record:**

```sql
UPDATE books
SET title = <new_value>
WHERE book_id = <value>;
```

**DELETE - Remove record:**

```sql
DELETE FROM books
WHERE book_id = <value>;
```

---

### order_items

**Full Name:** order_items

#### Columns

| Column Name | Data Type | Nullable | Default | Description |
|-------------|-----------|----------|---------|-------------|
| order_item_id | int | Yes | None | 🔑 PK |
| order_id | int | Yes | None | 🔗 FK → orders |
| book_id | int | Yes | None | 🔗 FK → books |
| quantity | int | Yes | None |  |
| unit_price | numeric(10,2) | Yes | None |  |

**Primary Key:** order_item_id

#### Foreign Keys

| Constraint Name | Column(s) | Referenced Table | Referenced Column(s) |
|----------------|-----------|------------------|---------------------|
| order_item_order__832002964 | order_id | orders | order_id |
| order_item_book_i_848003021 | book_id | books | book_id |

#### Indexes

| Index Name | Columns | Unique |
|------------|---------|--------|
| order_item_order__8160029071 | order_item_id | Yes |

#### Sample Queries

**SELECT - Retrieve all records:**

```sql
SELECT order_item_id, order_id, book_id, quantity, unit_price
FROM order_items;
```

**SELECT - Retrieve specific record:**

```sql
SELECT order_item_id, order_id, book_id, quantity, unit_price
FROM order_items
WHERE order_item_id = <value>;
```

**INSERT - Add new record:**

```sql
INSERT INTO order_items (order_item_id, order_id, book_id, quantity, unit_price)
VALUES (<value>, <value>, <value>, <value>, <value>);
```

**UPDATE - Modify existing record:**

```sql
UPDATE order_items
SET order_id = <new_value>
WHERE order_item_id = <value>;
```

**DELETE - Remove record:**

```sql
DELETE FROM order_items
WHERE order_item_id = <value>;
```

---

### orders

**Full Name:** orders

#### Columns

| Column Name | Data Type | Nullable | Default | Description |
|-------------|-----------|----------|---------|-------------|
| order_id | int | Yes | None | 🔑 PK |
| user_id | int | Yes | None | 🔗 FK → users |
| order_date | datetime | Yes | DEFAULT  getdate()  |  |
| status | varchar(20) | Yes | DEFAULT  'pending'  |  |
| total_amount | numeric(10,2) | Yes | None |  |

**Primary Key:** order_id

#### Foreign Keys

| Constraint Name | Column(s) | Referenced Table | Referenced Column(s) |
|----------------|-----------|------------------|---------------------|
| orders_user_i_784002793 | user_id | users | user_id |

#### Indexes

| Index Name | Columns | Unique |
|------------|---------|--------|
| orders_order__7360026221 | order_id | Yes |

#### Sample Queries

**SELECT - Retrieve all records:**

```sql
SELECT order_id, user_id, order_date, status, total_amount
FROM orders;
```

**SELECT - Retrieve specific record:**

```sql
SELECT order_id, user_id, order_date, status, total_amount
FROM orders
WHERE order_id = <value>;
```

**INSERT - Add new record:**

```sql
INSERT INTO orders (order_id, user_id, order_date, status, total_amount)
VALUES (<value>, <value>, <value>, <value>, <value>);
```

**UPDATE - Modify existing record:**

```sql
UPDATE orders
SET user_id = <new_value>
WHERE order_id = <value>;
```

**DELETE - Remove record:**

```sql
DELETE FROM orders
WHERE order_id = <value>;
```

---

### payments

**Full Name:** payments

#### Columns

| Column Name | Data Type | Nullable | Default | Description |
|-------------|-----------|----------|---------|-------------|
| payment_id | int | Yes | None | 🔑 PK |
| order_id | int | Yes | None | 🔗 FK → orders |
| payment_date | datetime | Yes | DEFAULT  getdate()  |  |
| amount | numeric(10,2) | Yes | None |  |
| payment_method | varchar(30) | Yes | None |  |
| status | varchar(20) | Yes | DEFAULT  'completed'  |  |

**Primary Key:** payment_id

#### Foreign Keys

| Constraint Name | Column(s) | Referenced Table | Referenced Column(s) |
|----------------|-----------|------------------|---------------------|
| payments_order__928003306 | order_id | orders | order_id |

#### Indexes

| Index Name | Columns | Unique |
|------------|---------|--------|
| payments_paymen_8800031351 | payment_id | Yes |

#### Sample Queries

**SELECT - Retrieve all records:**

```sql
SELECT payment_id, order_id, payment_date, amount, payment_method, status
FROM payments;
```

**SELECT - Retrieve specific record:**

```sql
SELECT payment_id, order_id, payment_date, amount, payment_method, status
FROM payments
WHERE payment_id = <value>;
```

**INSERT - Add new record:**

```sql
INSERT INTO payments (payment_id, order_id, payment_date, amount, payment_method, status)
VALUES (<value>, <value>, <value>, <value>, <value>, <value>);
```

**UPDATE - Modify existing record:**

```sql
UPDATE payments
SET order_id = <new_value>
WHERE payment_id = <value>;
```

**DELETE - Remove record:**

```sql
DELETE FROM payments
WHERE payment_id = <value>;
```

---

### users

**Full Name:** users

#### Columns

| Column Name | Data Type | Nullable | Default | Description |
|-------------|-----------|----------|---------|-------------|
| user_id | int | Yes | None | 🔑 PK |
| username | varchar(50) | Yes | None |  |
| email | varchar(100) | Yes | None |  |
| first_name | varchar(50) | Yes | None |  |
| last_name | varchar(50) | Yes | None |  |
| created_date | datetime | Yes | DEFAULT  getdate()  |  |

**Primary Key:** user_id

#### Indexes

| Index Name | Columns | Unique |
|------------|---------|--------|
| users_user_i_5920021091 | user_id | Yes |
| users_email_5920021093 | email | Yes |
| users_userna_5920021092 | username | Yes |

#### Sample Queries

**SELECT - Retrieve all records:**

```sql
SELECT user_id, username, email, first_name, last_name, created_date
FROM users;
```

**SELECT - Retrieve specific record:**

```sql
SELECT user_id, username, email, first_name, last_name, created_date
FROM users
WHERE user_id = <value>;
```

**INSERT - Add new record:**

```sql
INSERT INTO users (user_id, username, email, first_name, last_name, created_date)
VALUES (<value>, <value>, <value>, <value>, <value>, <value>);
```

**UPDATE - Modify existing record:**

```sql
UPDATE users
SET username = <new_value>
WHERE user_id = <value>;
```

**DELETE - Remove record:**

```sql
DELETE FROM users
WHERE user_id = <value>;
```

---

## Views

Detailed information about each view in the database.

---

### sysquerymetrics

**Full Name:** sysquerymetrics

#### Definition

```sql
create view sysquerymetrics (uid, gid, hashkey, id, sequence, exec_min, exec_max, exec_avg, elap_min, elap_max, elap_avg, lio_min, lio_max, lio_avg, pio_min, pio_max, pio_avg, cnt, abort_cnt, qtext) as select  a.uid, -a.gid, a.hashkey, a.id, a.sequence, c
```

---

## Relationships

Foreign key relationships between tables.

| From Table | From Columns | To Table | To Columns | Constraint Name |
|------------|--------------|----------|------------|----------------|
| order_items | order_id | orders | order_id | order_item_order__832002964 |
| order_items | book_id | books | book_id | order_item_book_i_848003021 |
| orders | user_id | users | user_id | orders_user_i_784002793 |
| payments | order_id | orders | order_id | payments_order__928003306 |
