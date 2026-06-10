-- ============================================================
-- MyBookstore Demo Database for SAP ASE (Sybase)
-- Server: DEVAI  Port: 5002
-- Run with: isql -S DEVAI -U sa -P "" -i setup_mybookstore.sql
-- ============================================================
use master ;

drop database mybookstore ;

-- Create database
create database mybookstore
go

use mybookstore
go

-- ============================================================
-- TABLES
-- ============================================================

create table dbo.users (
    user_id       int identity primary key,
    username      varchar(50)  not null unique,
    email         varchar(100) not null unique,
    first_name    varchar(50)  not null,
    last_name     varchar(50)  not null,
    created_date  datetime     default getdate() not null
)
go

create table dbo.books (
    book_id    int identity primary key,
    title      varchar(200)   not null,
    author     varchar(100)   not null,
    isbn       varchar(20)    not null unique,
    price      numeric(10,2)  not null,
    stock_qty  int            default 0 not null,
    category   varchar(50)    null
)
go

create table dbo.orders (
    order_id      int identity primary key,
    user_id       int           not null references dbo.users(user_id),
    order_date    datetime      default getdate() not null,
    status        varchar(20)   default 'pending' not null,
    total_amount  numeric(10,2) not null
)
go

create table dbo.order_items (
    order_item_id  int identity primary key,
    order_id       int           not null references dbo.orders(order_id),
    book_id        int           not null references dbo.books(book_id),
    quantity       int           not null,
    unit_price     numeric(10,2) not null
)
go

create table dbo.payments (
    payment_id      int identity primary key,
    order_id        int           not null references dbo.orders(order_id),
    payment_date    datetime      default getdate() not null,
    amount          numeric(10,2) not null,
    payment_method  varchar(30)   not null,
    status          varchar(20)   default 'completed' not null
)
go

-- ============================================================
-- TEST DATA
-- ============================================================

-- Users
insert into dbo.users (username, email, first_name, last_name) values ('jsmith',    'john.smith@email.com',    'John',    'Smith')
insert into dbo.users (username, email, first_name, last_name) values ('mjohnson',  'mary.johnson@email.com',  'Mary',    'Johnson')
insert into dbo.users (username, email, first_name, last_name) values ('bwilliams', 'bob.williams@email.com',  'Bob',     'Williams')
insert into dbo.users (username, email, first_name, last_name) values ('sdavis',    'sarah.davis@email.com',   'Sarah',   'Davis')
insert into dbo.users (username, email, first_name, last_name) values ('cwilson',   'chris.wilson@email.com',  'Chris',   'Wilson')
go

-- Books
insert into dbo.books (title, author, isbn, price, stock_qty, category) values ('The Great Gatsby',              'F. Scott Fitzgerald', '978-0-7432-7356-5', 12.99,  50, 'Fiction')
insert into dbo.books (title, author, isbn, price, stock_qty, category) values ('To Kill a Mockingbird',         'Harper Lee',          '978-0-06-112008-4', 14.99,  40, 'Fiction')
insert into dbo.books (title, author, isbn, price, stock_qty, category) values ('1984',                          'George Orwell',       '978-0-45-228285-3', 13.99,  60, 'Fiction')
insert into dbo.books (title, author, isbn, price, stock_qty, category) values ('Clean Code',                    'Robert C. Martin',    '978-0-13-235088-4', 39.99,  25, 'Technology')
insert into dbo.books (title, author, isbn, price, stock_qty, category) values ('The Pragmatic Programmer',      'Andrew Hunt',         '978-0-13-595705-9', 44.99,  20, 'Technology')
insert into dbo.books (title, author, isbn, price, stock_qty, category) values ('Sapiens',                       'Yuval Noah Harari',   '978-0-06-231609-7', 18.99,  35, 'History')
insert into dbo.books (title, author, isbn, price, stock_qty, category) values ('Atomic Habits',                 'James Clear',         '978-0-73-521129-2', 16.99,  45, 'Self-Help')
insert into dbo.books (title, author, isbn, price, stock_qty, category) values ('The Art of War',                'Sun Tzu',             '978-1-59-990731-0',  9.99,  55, 'Philosophy')
go

-- Orders
insert into dbo.orders (user_id, order_date, status, total_amount) values (1, '2026-01-10', 'completed', 27.98)
insert into dbo.orders (user_id, order_date, status, total_amount) values (2, '2026-01-15', 'completed', 84.98)
insert into dbo.orders (user_id, order_date, status, total_amount) values (3, '2026-02-03', 'completed', 13.99)
insert into dbo.orders (user_id, order_date, status, total_amount) values (1, '2026-02-20', 'completed', 16.99)
insert into dbo.orders (user_id, order_date, status, total_amount) values (4, '2026-03-05', 'completed', 54.98)
insert into dbo.orders (user_id, order_date, status, total_amount) values (5, '2026-03-18', 'pending',   44.99)
insert into dbo.orders (user_id, order_date, status, total_amount) values (2, '2026-04-01', 'completed', 28.98)
insert into dbo.orders (user_id, order_date, status, total_amount) values (3, '2026-04-22', 'shipped',   39.99)
go

-- Order Items
insert into dbo.order_items (order_id, book_id, quantity, unit_price) values (1, 1, 1, 12.99)
insert into dbo.order_items (order_id, book_id, quantity, unit_price) values (1, 2, 1, 14.99)
insert into dbo.order_items (order_id, book_id, quantity, unit_price) values (2, 4, 1, 39.99)
insert into dbo.order_items (order_id, book_id, quantity, unit_price) values (2, 5, 1, 44.99)
insert into dbo.order_items (order_id, book_id, quantity, unit_price) values (3, 3, 1, 13.99)
insert into dbo.order_items (order_id, book_id, quantity, unit_price) values (4, 7, 1, 16.99)
insert into dbo.order_items (order_id, book_id, quantity, unit_price) values (5, 6, 1, 18.99)
insert into dbo.order_items (order_id, book_id, quantity, unit_price) values (5, 8, 4,  9.99)
insert into dbo.order_items (order_id, book_id, quantity, unit_price) values (6, 5, 1, 44.99)
insert into dbo.order_items (order_id, book_id, quantity, unit_price) values (7, 1, 1, 12.99)
insert into dbo.order_items (order_id, book_id, quantity, unit_price) values (7, 3, 1, 13.99)
insert into dbo.order_items (order_id, book_id, quantity, unit_price) values (8, 4, 1, 39.99)
go

-- Payments
insert into dbo.payments (order_id, payment_date, amount, payment_method, status) values (1, '2026-01-10', 27.98, 'Credit Card', 'completed')
insert into dbo.payments (order_id, payment_date, amount, payment_method, status) values (2, '2026-01-15', 84.98, 'PayPal',      'completed')
insert into dbo.payments (order_id, payment_date, amount, payment_method, status) values (3, '2026-02-03', 13.99, 'Credit Card', 'completed')
insert into dbo.payments (order_id, payment_date, amount, payment_method, status) values (4, '2026-02-20', 16.99, 'Debit Card',  'completed')
insert into dbo.payments (order_id, payment_date, amount, payment_method, status) values (5, '2026-03-05', 54.98, 'Credit Card', 'completed')
insert into dbo.payments (order_id, payment_date, amount, payment_method, status) values (7, '2026-04-01', 28.98, 'PayPal',      'completed')
insert into dbo.payments (order_id, payment_date, amount, payment_method, status) values (8, '2026-04-22', 39.99, 'Credit Card', 'completed')
go

-- Verify
select 'users'       as tbl, count(*) as row_count from dbo.users
select 'books'       as tbl, count(*) as row_count from dbo.books
select 'orders'      as tbl, count(*) as row_count from dbo.orders
select 'order_items' as tbl, count(*) as row_count from dbo.order_items
select 'payments'    as tbl, count(*) as row_count from dbo.payments
go

print 'mybookstore demo database created successfully!'
go
