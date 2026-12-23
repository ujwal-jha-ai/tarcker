import sqlite3
import os
from flask import g

DATABASE = os.path.join(os.path.dirname(__file__), 'spendly.db')

def get_db():
    """Returns a SQLite connection with row_factory and foreign keys enabled."""
    if 'db' not in g:
        g.db = sqlite3.connect(DATABASE)
        g.db.row_factory = sqlite3.Row
        # Enable foreign key support
        g.db.execute("PRAGMA foreign_keys = ON;")
    return g.db

def close_db(e=None):
    """Closes the database connection at the end of a request."""
    db = g.pop('db', None)
    if db is not None:
        db.close()

def init_db():
    """Creates all tables using CREATE TABLE IF NOT EXISTS."""
    db = sqlite3.connect(DATABASE)
    with open(os.path.join(os.path.dirname(__file__), 'schema.sql'), 'r') as f:
        db.executescript(f.read())
    db.commit()
    db.close()
    print("Database initialized.")

def seed_db():
    """Inserts sample data for development."""
    db = sqlite3.connect(DATABASE)
    db.row_factory = sqlite3.Row

    # Sample user (password is 'password123' - though we'll hash it in the app)
    # Using a placeholder hash for now
    db.execute(
        "INSERT OR IGNORE INTO users (name, email, password_hash) VALUES (?, ?, ?)",
        ("Test User", "test@example.com", "pbkdf2:sha256:260000$ntYm0H9Y$7f3f3f3f3f3f3f3f3f3f3f3f3f3f3f3f3f3f3f3f3f3f3f3f3f3f3f3f3f3f3f3f")
    )

    user = db.execute("SELECT id FROM users WHERE email = ?", ("test@example.com",)).fetchone()
    if user:
        user_id = user['id']
        expenses = [
            (user_id, 4500.0, 'Bills', 'Rent for March', '2026-03-01'),
            (user_id, 3200.0, 'Food', 'Grocery shopping', '2026-03-05'),
            (user_id, 2050.0, 'Health', 'Pharmacy', '2026-03-10'),
            (user_id, 1800.0, 'Transport', 'Fuel', '2026-03-12')
        ]
        db.executemany(
            "INSERT INTO expenses (user_id, amount, category, description, date) VALUES (?, ?, ?, ?, ?)",
            expenses
        )

    db.commit()
    db.close()
    print("Database seeded.")

if __name__ == "__main__":
    # If run directly, initialize and seed
    # Create schema.sql first if it doesn't exist? No, I'll create it now.
    pass
