# Database Documentation: mybookstore

**Database Type:** SQLSERVER

**Generated:** 2026-06-09 15:16:42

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
5. [Relationships](#relationships)


## Database Overview

### Statistics

- **Total Tables:** 5
- **Total Views:** 0
- **Total Relationships:** 4

### Tables List

- **books** (12 columns)
- **order_items** (5 columns)
- **orders** (12 columns)
- **payments** (8 columns)
- **users** (10 columns)


## Entity Relationship Diagram

```mermaid
erDiagram
    books {
        bigint id PK
        varchar title
        varchar author
        varchar genre
        nvarchar description
        decimal price
        int stock_quantity
        varchar image_url
        varchar isbn
        int published_year
        bit featured
        datetime created_at
    }
    order_items {
        bigint id PK
        bigint order_id FK
        bigint book_id FK
        int quantity
        decimal unit_price
    }
    orders {
        bigint id PK
        bigint user_id FK
        varchar status
        decimal total_amount
        varchar shipping_name
        varchar shipping_address
        varchar shipping_city
        varchar shipping_state
        varchar shipping_zip
        varchar shipping_country
        datetime created_at
        datetime updated_at
    }
    payments {
        bigint id PK
        bigint order_id FK
        varchar stripe_payment_intent_id
        decimal amount
        varchar currency
        varchar status
        datetime created_at
        datetime updated_at
    }
    users {
        bigint id PK
        varchar email
        varchar password_hash
        varchar first_name
        varchar last_name
        varchar role
        varchar reset_token
        datetime reset_token_expiry
        datetime created_at
        datetime updated_at
    }
    order_items }o--|| books : has
    order_items }o--|| orders : has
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
| id | bigint(19) | No | None | 🔑 PK |
| title | varchar(255) | No | None |  |
| author | varchar(255) | No | None |  |
| genre | varchar(100) | Yes | None |  |
| description | nvarchar(max) | Yes | None |  |
| price | decimal(10,2) | No | None |  |
| stock_quantity | int(10) | No | ((0)) |  |
| image_url | varchar(500) | Yes | None |  |
| isbn | varchar(20) | Yes | None |  |
| published_year | int(10) | Yes | None |  |
| featured | bit | No | ((0)) |  |
| created_at | datetime | No | (getdate()) |  |

**Primary Key:** id

#### Indexes

| Index Name | Columns | Unique |
|------------|---------|--------|
| IX_books_author | author | No |
| IX_books_genre | genre | No |
| PK__books__3213E83F5F67B478 | id | Yes |

#### Sample Queries

**SELECT - Retrieve all records:**

```sql
SELECT id, title, author, genre, description, price, stock_quantity, image_url, isbn, published_year, ...
FROM books;
```

**SELECT - Retrieve specific record:**

```sql
SELECT id, title, author, genre, description, price, stock_quantity, image_url, isbn, published_year, ...
FROM books
WHERE id = <value>;
```

**INSERT - Add new record:**

```sql
INSERT INTO books (id, title, author, genre, description, price, stock_quantity, image_url, isbn, published_year, ...)
VALUES (<value>, <value>, <value>, <value>, <value>, <value>, <value>, <value>, <value>, <value>, ...);
```

**UPDATE - Modify existing record:**

```sql
UPDATE books
SET title = <new_value>
WHERE id = <value>;
```

**DELETE - Remove record:**

```sql
DELETE FROM books
WHERE id = <value>;
```

---

### order_items

**Full Name:** order_items

#### Columns

| Column Name | Data Type | Nullable | Default | Description |
|-------------|-----------|----------|---------|-------------|
| id | bigint(19) | No | None | 🔑 PK |
| order_id | bigint(19) | No | None | 🔗 FK → orders |
| book_id | bigint(19) | No | None | 🔗 FK → books |
| quantity | int(10) | No | None |  |
| unit_price | decimal(10,2) | No | None |  |

**Primary Key:** id

#### Foreign Keys

| Constraint Name | Column(s) | Referenced Table | Referenced Column(s) |
|----------------|-----------|------------------|---------------------|
| FK__order_ite__book___48CFD27E | book_id | books | id |
| FK__order_ite__order__47DBAE45 | order_id | orders | id |

#### Indexes

| Index Name | Columns | Unique |
|------------|---------|--------|
| IX_order_items_order_id | order_id | No |
| PK__order_it__3213E83F90226182 | id | Yes |

#### Sample Queries

**SELECT - Retrieve all records:**

```sql
SELECT id, order_id, book_id, quantity, unit_price
FROM order_items;
```

**SELECT - Retrieve specific record:**

```sql
SELECT id, order_id, book_id, quantity, unit_price
FROM order_items
WHERE id = <value>;
```

**INSERT - Add new record:**

```sql
INSERT INTO order_items (id, order_id, book_id, quantity, unit_price)
VALUES (<value>, <value>, <value>, <value>, <value>);
```

**UPDATE - Modify existing record:**

```sql
UPDATE order_items
SET order_id = <new_value>
WHERE id = <value>;
```

**DELETE - Remove record:**

```sql
DELETE FROM order_items
WHERE id = <value>;
```

---

### orders

**Full Name:** orders

#### Columns

| Column Name | Data Type | Nullable | Default | Description |
|-------------|-----------|----------|---------|-------------|
| id | bigint(19) | No | None | 🔑 PK |
| user_id | bigint(19) | No | None | 🔗 FK → users |
| status | varchar(50) | No | ('PENDING') |  |
| total_amount | decimal(10,2) | No | None |  |
| shipping_name | varchar(200) | Yes | None |  |
| shipping_address | varchar(500) | Yes | None |  |
| shipping_city | varchar(100) | Yes | None |  |
| shipping_state | varchar(100) | Yes | None |  |
| shipping_zip | varchar(20) | Yes | None |  |
| shipping_country | varchar(100) | Yes | None |  |
| created_at | datetime | No | (getdate()) |  |
| updated_at | datetime | No | (getdate()) |  |

**Primary Key:** id

#### Foreign Keys

| Constraint Name | Column(s) | Referenced Table | Referenced Column(s) |
|----------------|-----------|------------------|---------------------|
| FK__orders__user_id__4222D4EF | user_id | users | id |

#### Indexes

| Index Name | Columns | Unique |
|------------|---------|--------|
| IX_orders_user_id | user_id | No |
| PK__orders__3213E83F11C4F08D | id | Yes |

#### Sample Queries

**SELECT - Retrieve all records:**

```sql
SELECT id, user_id, status, total_amount, shipping_name, shipping_address, shipping_city, shipping_state, shipping_zip, shipping_country, ...
FROM orders;
```

**SELECT - Retrieve specific record:**

```sql
SELECT id, user_id, status, total_amount, shipping_name, shipping_address, shipping_city, shipping_state, shipping_zip, shipping_country, ...
FROM orders
WHERE id = <value>;
```

**INSERT - Add new record:**

```sql
INSERT INTO orders (id, user_id, status, total_amount, shipping_name, shipping_address, shipping_city, shipping_state, shipping_zip, shipping_country, ...)
VALUES (<value>, <value>, <value>, <value>, <value>, <value>, <value>, <value>, <value>, <value>, ...);
```

**UPDATE - Modify existing record:**

```sql
UPDATE orders
SET user_id = <new_value>
WHERE id = <value>;
```

**DELETE - Remove record:**

```sql
DELETE FROM orders
WHERE id = <value>;
```

---

### payments

**Full Name:** payments

#### Columns

| Column Name | Data Type | Nullable | Default | Description |
|-------------|-----------|----------|---------|-------------|
| id | bigint(19) | No | None | 🔑 PK |
| order_id | bigint(19) | No | None | 🔗 FK → orders |
| stripe_payment_intent_id | varchar(255) | No | None |  |
| amount | decimal(10,2) | No | None |  |
| currency | varchar(10) | No | ('usd') |  |
| status | varchar(50) | No | ('PENDING') |  |
| created_at | datetime | No | (getdate()) |  |
| updated_at | datetime | No | (getdate()) |  |

**Primary Key:** id

#### Foreign Keys

| Constraint Name | Column(s) | Referenced Table | Referenced Column(s) |
|----------------|-----------|------------------|---------------------|
| FK__payments__order___4CA06362 | order_id | orders | id |

#### Indexes

| Index Name | Columns | Unique |
|------------|---------|--------|
| PK__payments__3213E83F6C85DDAF | id | Yes |
| UQ__payments__051F88973F788EEE | stripe_payment_intent_id | Yes |

#### Constraints

| Constraint Name | Type | Definition |
|----------------|------|------------|
| UQ__payments__051F88973F788EEE | UNIQUE |  |

#### Sample Queries

**SELECT - Retrieve all records:**

```sql
SELECT id, order_id, stripe_payment_intent_id, amount, currency, status, created_at, updated_at
FROM payments;
```

**SELECT - Retrieve specific record:**

```sql
SELECT id, order_id, stripe_payment_intent_id, amount, currency, status, created_at, updated_at
FROM payments
WHERE id = <value>;
```

**INSERT - Add new record:**

```sql
INSERT INTO payments (id, order_id, stripe_payment_intent_id, amount, currency, status, created_at, updated_at)
VALUES (<value>, <value>, <value>, <value>, <value>, <value>, <value>, <value>);
```

**UPDATE - Modify existing record:**

```sql
UPDATE payments
SET order_id = <new_value>
WHERE id = <value>;
```

**DELETE - Remove record:**

```sql
DELETE FROM payments
WHERE id = <value>;
```

---

### users

**Full Name:** users

#### Columns

| Column Name | Data Type | Nullable | Default | Description |
|-------------|-----------|----------|---------|-------------|
| id | bigint(19) | No | None | 🔑 PK |
| email | varchar(255) | No | None |  |
| password_hash | varchar(255) | No | None |  |
| first_name | varchar(100) | Yes | None |  |
| last_name | varchar(100) | Yes | None |  |
| role | varchar(20) | No | ('USER') |  |
| reset_token | varchar(255) | Yes | None |  |
| reset_token_expiry | datetime | Yes | None |  |
| created_at | datetime | No | (getdate()) |  |
| updated_at | datetime | No | (getdate()) |  |

**Primary Key:** id

#### Indexes

| Index Name | Columns | Unique |
|------------|---------|--------|
| PK__users__3213E83F6D62814D | id | Yes |
| UQ__users__AB6E616461386354 | email | Yes |

#### Constraints

| Constraint Name | Type | Definition |
|----------------|------|------------|
| UQ__users__AB6E616461386354 | UNIQUE |  |

#### Sample Queries

**SELECT - Retrieve all records:**

```sql
SELECT id, email, password_hash, first_name, last_name, role, reset_token, reset_token_expiry, created_at, updated_at
FROM users;
```

**SELECT - Retrieve specific record:**

```sql
SELECT id, email, password_hash, first_name, last_name, role, reset_token, reset_token_expiry, created_at, updated_at
FROM users
WHERE id = <value>;
```

**INSERT - Add new record:**

```sql
INSERT INTO users (id, email, password_hash, first_name, last_name, role, reset_token, reset_token_expiry, created_at, updated_at)
VALUES (<value>, <value>, <value>, <value>, <value>, <value>, <value>, <value>, <value>, <value>);
```

**UPDATE - Modify existing record:**

```sql
UPDATE users
SET email = <new_value>
WHERE id = <value>;
```

**DELETE - Remove record:**

```sql
DELETE FROM users
WHERE id = <value>;
```

---

## Relationships

Foreign key relationships between tables.

| From Table | From Columns | To Table | To Columns | Constraint Name |
|------------|--------------|----------|------------|----------------|
| order_items | book_id | books | id | FK__order_ite__book___48CFD27E |
| order_items | order_id | orders | id | FK__order_ite__order__47DBAE45 |
| orders | user_id | users | id | FK__orders__user_id__4222D4EF |
| payments | order_id | orders | id | FK__payments__order___4CA06362 |
