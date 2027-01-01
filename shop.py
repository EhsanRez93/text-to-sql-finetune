import os
import sqlite3

DB = "shop.db"

TABLES = """
CREATE TABLE customers (id INTEGER, name TEXT, city TEXT);
CREATE TABLE products (id INTEGER, name TEXT, price REAL);
CREATE TABLE orders (id INTEGER, customer_id INTEGER, product_id INTEGER, quantity INTEGER, order_date TEXT);

INSERT INTO customers VALUES (1, 'Anna', 'Bratislava'), (2, 'Peter', 'Vienna'), (3, 'Sara', 'Prague'), (4, 'Tom', 'Bratislava');
INSERT INTO products VALUES (1, 'Coffee', 8.5), (2, 'Tea', 5.0), (3, 'Mug', 12.0), (4, 'Teapot', 30.0);
INSERT INTO orders VALUES
(1, 1, 1, 3, '2026-11-05'), (2, 2, 3, 1, '2026-11-12'), (3, 1, 2, 2, '2026-11-20'),
(4, 3, 1, 5, '2026-12-01'), (5, 4, 4, 1, '2026-12-03'), (6, 2, 1, 2, '2026-12-10'),
(7, 1, 3, 4, '2026-12-15'), (8, 3, 2, 6, '2026-12-18');
"""


def create_shop():
    if os.path.exists(DB):
        os.remove(DB)
    conn = sqlite3.connect(DB)
    conn.executescript(TABLES)
    conn.close()


def read_only(sql):
    conn = sqlite3.connect(f"file:{DB}?mode=ro", uri=True)
    try:
        return conn.execute(sql).fetchall()
    finally:
        conn.close()


if __name__ == "__main__":
    create_shop()
    print(read_only("SELECT name, price FROM products"))