import hashlib
import hmac
import secrets
import sqlite3
import uuid

DB_NAME = "recalldesk.db"
PBKDF2_ITERATIONS = 310_000


def _connect():
    conn = sqlite3.connect(DB_NAME, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    return conn


def initialize_database():
    with _connect() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS customers (
                customer_id TEXT PRIMARY KEY,
                name TEXT NOT NULL,
                email TEXT
            )
        """)
        conn.execute("""
            CREATE TABLE IF NOT EXISTS users (
                user_id INTEGER PRIMARY KEY AUTOINCREMENT,
                full_name TEXT NOT NULL,
                email TEXT NOT NULL UNIQUE COLLATE NOCASE,
                password_hash TEXT NOT NULL,
                password_salt TEXT NOT NULL,
                customer_id TEXT NOT NULL UNIQUE,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY(customer_id) REFERENCES customers(customer_id)
            )
        """)


def add_customer(customer_id, name, email):
    with _connect() as conn:
        conn.execute("""
            INSERT INTO customers (customer_id, name, email)
            VALUES (?, ?, ?)
            ON CONFLICT(customer_id)
            DO UPDATE SET name=excluded.name, email=excluded.email
        """, (customer_id, name, email))


def get_customers():
    with _connect() as conn:
        rows = conn.execute("""
            SELECT customer_id, name, email FROM customers ORDER BY name
        """).fetchall()
        return [tuple(row) for row in rows]


def _hash_password(password, salt):
    return hashlib.pbkdf2_hmac(
        "sha256", password.encode("utf-8"),
        bytes.fromhex(salt), PBKDF2_ITERATIONS
    ).hex()


def register_user(full_name, email, password):
    full_name = full_name.strip()
    email = email.strip().lower()

    if not full_name or not email or not password:
        return False, "Please complete all fields."
    if len(password) < 8:
        return False, "Password must contain at least 8 characters."

    salt = secrets.token_hex(16)
    password_hash = _hash_password(password, salt)

    # Keep the existing hackathon demo identity for this email.
    customer_id = "1001" if email == "sindhu28@gmail.com" else f"C{uuid.uuid4().hex[:8].upper()}"

    try:
        with _connect() as conn:
            conn.execute("""
                INSERT INTO customers (customer_id, name, email)
                VALUES (?, ?, ?)
                ON CONFLICT(customer_id)
                DO UPDATE SET name=excluded.name, email=excluded.email
            """, (customer_id, full_name, email))
            conn.execute("""
                INSERT INTO users (full_name, email, password_hash, password_salt, customer_id)
                VALUES (?, ?, ?, ?, ?)
            """, (full_name, email, password_hash, salt, customer_id))
        return True, "Registration successful. You can now log in."
    except sqlite3.IntegrityError:
        return False, "An account with this email already exists."


def authenticate_user(email, password):
    email = email.strip().lower()
    with _connect() as conn:
        user = conn.execute("""
            SELECT full_name, email, password_hash, password_salt, customer_id
            FROM users WHERE email = ?
        """, (email,)).fetchone()

    if not user:
        return None

    candidate = _hash_password(password, user["password_salt"])
    if not hmac.compare_digest(candidate, user["password_hash"]):
        return None

    return {
        "name": user["full_name"],
        "email": user["email"],
        "customer_id": user["customer_id"]
    }


def update_customer_profile(customer_id, name, email):
    name = name.strip()
    email = email.strip().lower()
    with _connect() as conn:
        conn.execute("""
            UPDATE customers SET name=?, email=? WHERE customer_id=?
        """, (name, email, customer_id))
        conn.execute("""
            UPDATE users SET full_name=?, email=? WHERE customer_id=?
        """, (name, email, customer_id))


def get_customer(customer_id):
    with _connect() as conn:
        row = conn.execute("""
            SELECT customer_id, name, email FROM customers WHERE customer_id=?
        """, (customer_id,)).fetchone()
        return tuple(row) if row else None
