import sqlite3
from session import logged_in_user

def connect_db():
    return sqlite3.connect("vanlife_expenses.db")

def create_tables(conn):
    cursor = conn.cursor()
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS categories (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL UNIQUE
        )
    ''')

    cursor.execute('''
        CREATE TABLE IF NOT EXISTS expense_details (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            expense_id INTEGER NOT NULL,
            key TEXT NOT NULL,
            value TEXT,
            FOREIGN KEY (expense_id) REFERENCES expenses(id)
        )
    ''')
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS expenses (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER NOT NULL,
        category_id INTEGER NOT NULL,
        date TEXT NOT NULL,
        amount REAL NOT NULL,
        note TEXT,
        FOREIGN KEY (user_id) REFERENCES users(id),
        FOREIGN KEY (category_id) REFERENCES categories(id)
    )
    ''')
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS budget (
        user_id INTEGER,
        year TEXT,
        month TEXT,
        amount REAL,
        PRIMARY KEY (user_id, year, month),
        FOREIGN KEY(user_id) REFERENCES users(id)
    )
    ''')

    conn.commit()

def get_or_create_category(conn, name):
    cursor = conn.cursor()
    cursor.execute("SELECT id FROM categories WHERE name = ?", (name,))
    result = cursor.fetchone()
    if result:
        return result[0]
    cursor.execute("INSERT INTO categories (name) VALUES (?)", (name,))
    conn.commit()
    print("Creating or getting category:", name)
    return cursor.lastrowid


def get_all_categories(conn):
    cursor = conn.cursor()
    cursor.execute("SELECT name FROM categories ORDER BY name ASC")
    rows = cursor.fetchall()
    return [row[0] for row in rows]

