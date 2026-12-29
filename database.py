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


def get_applications(stage="All", search=""):
    """Return applications, newest first, filtered by stage and company/role."""
    return run("""SELECT * FROM applications
                  WHERE (? = 'All' OR stage = ?)
                    AND (instr(lower(company), lower(?)) > 0
                         OR instr(lower(role), lower(?)) > 0
                         OR ? = '')
                  ORDER BY id DESC""",
               (stage, stage, search, search, search))


def get_stats():
    """Count the numbers shown on the dashboard."""
    row = run("""SELECT COUNT(*) AS total,
                        COALESCE(SUM(stage = 'Interview'), 0) AS interviews,
                        COALESCE(SUM(stage = 'Offer'), 0) AS offers,
                        COALESCE(SUM(stage IN ('OA', 'Interview', 'Offer')), 0) AS responses
                 FROM applications""")[0]
    row["response_rate"] = 100 * row["responses"] / row["total"] if row["total"] else 0
    return row


def update_stage(app_id, stage):
    run("UPDATE applications SET stage = ? WHERE id = ?", (stage, app_id))


def delete_application(app_id):
    run("DELETE FROM applications WHERE id = ?", (app_id,))