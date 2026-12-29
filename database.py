"""All database code for the job tracker."""
import sqlite3
from contextlib import closing
from pathlib import Path

# The database file sits next to this script
DB_FILE = Path(__file__).with_name("jobs.db")


def run(sql, params=()):
    """Run one SQL statement, save the change and return any rows."""
    with closing(sqlite3.connect(DB_FILE)) as conn:
        conn.row_factory = sqlite3.Row
        with conn:  # commits automatically
            return [dict(row) for row in conn.execute(sql, params)]


def create_table():
    run("""CREATE TABLE IF NOT EXISTS applications (
               id INTEGER PRIMARY KEY AUTOINCREMENT,
               company TEXT NOT NULL,
               role TEXT NOT NULL,
               salary TEXT,
               stage TEXT NOT NULL,
               applied_on TEXT,
               link TEXT)""")


def add_application(company, role, salary, stage, applied_on, link):
    run("""INSERT INTO applications (company, role, salary, stage, applied_on, link)
           VALUES (?, ?, ?, ?, ?, ?)""",
        (company, role, salary, stage, applied_on.isoformat(), link))


def get_applications():
    """Return all applications, newest first."""
    return run("SELECT * FROM applications ORDER BY id DESC")


def update_stage(app_id, stage):
    run("UPDATE applications SET stage = ? WHERE id = ?", (stage, app_id))


def delete_application(app_id):
    run("DELETE FROM applications WHERE id = ?", (app_id,))