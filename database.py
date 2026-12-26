
import sqlite3
from pathlib import Path


class Database:
    def __init__(self, database_path="carwash_premium.db"):
        self.database_path = str(database_path)
        self.create_tables()

    def connect(self):
        connection = sqlite3.connect(self.database_path)
        connection.row_factory = sqlite3.Row
        return connection

    def create_tables(self):
        with self.connect() as db:
            db.execute("""
                CREATE TABLE IF NOT EXISTS customers (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    name TEXT NOT NULL,
                    phone TEXT,
                    registration TEXT,
                    vehicle TEXT,
                    created_at TEXT DEFAULT CURRENT_TIMESTAMP
                )
            """)

            db.execute("""
                CREATE TABLE IF NOT EXISTS services (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    name TEXT NOT NULL,
                    price REAL NOT NULL,
                    active INTEGER DEFAULT 1
                )
            """)

            db.execute("""
                CREATE TABLE IF NOT EXISTS sales (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    customer_id INTEGER,
                    staff_email TEXT NOT NULL,
                    service_name TEXT NOT NULL,
                    amount REAL NOT NULL,
                    payment_method TEXT,
                    created_at TEXT DEFAULT CURRENT_TIMESTAMP,
                    synced INTEGER DEFAULT 0,
                    FOREIGN KEY (customer_id)
                        REFERENCES customers(id)
                )
            """)

            db.execute("""
                CREATE TABLE IF NOT EXISTS staff (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    email TEXT UNIQUE NOT NULL,
                    password_hash TEXT NOT NULL,
                    role TEXT NOT NULL,
                    active INTEGER DEFAULT 1
                )
            """)

            db.execute("""
                CREATE TABLE IF NOT EXISTS sync_queue (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    record_type TEXT NOT NULL,
                    record_id INTEGER NOT NULL,
                    created_at TEXT DEFAULT CURRENT_TIMESTAMP,
                    synced INTEGER DEFAULT 0
                )
            """)

    def add_customer(self, name, phone="", registration="", vehicle=""):
        with self.connect() as db:
            cursor = db.execute("""
                INSERT INTO customers
                (name, phone, registration, vehicle)
                VALUES (?, ?, ?, ?)
            """, (name, phone, registration, vehicle))

            return cursor.lastrowid

    def get_customers(self):
        with self.connect() as db:
            rows = db.execute("""
                SELECT * FROM customers
                ORDER BY name COLLATE NOCASE
            """).fetchall()

            return [dict(row) for row in rows]

    def add_service(self, name, price):
        with self.connect() as db:
            cursor = db.execute("""
                INSERT INTO services (name, price)
                VALUES (?, ?)
            """, (name, price))

            return cursor.lastrowid

    def get_services(self):
        with self.connect() as db:
            rows = db.execute("""
                SELECT * FROM services
                WHERE active = 1
                ORDER BY name
            """).fetchall()

            return [dict(row) for row in rows]

    def record_sale(
        self,
        staff_email,
        service_name,
        amount,
        customer_id=None,
        payment_method="Cash",
    ):
        with self.connect() as db:
            cursor = db.execute("""
                INSERT INTO sales (
                    customer_id,
                    staff_email,
                    service_name,
                    amount,
                    payment_method
                )
                VALUES (?, ?, ?, ?, ?)
            """, (
                customer_id,
                staff_email,
                service_name,
                amount,
                payment_method,
            ))

            return cursor.lastrowid

    def get_sales(self, staff_email=None):
        with self.connect() as db:
            if staff_email:
                rows = db.execute("""
                    SELECT * FROM sales
                    WHERE staff_email = ?
                    ORDER BY created_at DESC
                """, (staff_email,)).fetchall()
            else:
                rows = db.execute("""
                    SELECT * FROM sales
                    ORDER BY created_at DESC
                """).fetchall()

            return [dict(row) for row in rows]

    def close(self):
        pass
