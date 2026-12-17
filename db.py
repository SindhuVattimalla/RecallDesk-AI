
import sqlite3

DB_NAME = "recalldesk.db"


def initialize_database():
    conn = sqlite3.connect(DB_NAME)
    conn.execute("""
        CREATE TABLE IF NOT EXISTS customers (
            customer_id TEXT PRIMARY KEY,
            name TEXT NOT NULL,
            email TEXT
        )
    """)
    conn.commit()
    conn.close()


def add_customer(customer_id, name, email):
    conn = sqlite3.connect(DB_NAME)
    conn.execute("""
        INSERT INTO customers (customer_id, name, email)
        VALUES (?, ?, ?)
        ON CONFLICT(customer_id)
        DO UPDATE SET
            name = excluded.name,
            email = excluded.email
    """, (customer_id, name, email))
    conn.commit()
    conn.close()


def get_customers():
    conn = sqlite3.connect(DB_NAME)
    customers = conn.execute("""
        SELECT customer_id, name, email
        FROM customers
    """).fetchall()
    conn.close()
    return customers
