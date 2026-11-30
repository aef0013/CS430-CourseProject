import sqlite3
from pathlib import Path
from contextlib import contextmanager

# Database location
BASE_DIR = Path(__file__).resolve().parent.parent
DATABASE_DIR = BASE_DIR / "database"
DATABASE_PATH = DATABASE_DIR / "phishing_detector.db"


@contextmanager
def get_connection():
    """Create and manage a database connection."""

    DATABASE_DIR.mkdir(parents=True, exist_ok=True)

    conn = sqlite3.connect(DATABASE_PATH)
    conn.row_factory = sqlite3.Row

    try:
        yield conn
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


def init_database():
    """Create the database table if it does not exist."""

    with get_connection() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS email_scans (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                sender TEXT,
                subject TEXT,
                body TEXT NOT NULL,
                prediction TEXT NOT NULL
                    CHECK (prediction IN ('Phishing', 'Legitimate')),
                confidence REAL NOT NULL
                    CHECK (confidence BETWEEN 0 AND 1),
                created_at DATETIME DEFAULT CURRENT_TIMESTAMP
            )
        """)


def save_scan(sender, subject, body, prediction, confidence):
    """Save an email analysis result."""

    with get_connection() as conn:
        cursor = conn.execute("""
            INSERT INTO email_scans (
                sender,
                subject,
                body,
                prediction,
                confidence
            )
            VALUES (?, ?, ?, ?, ?)
        """, (
            sender,
            subject,
            body,
            prediction,
            confidence
        ))

        return cursor.lastrowid


def get_scans(search="", prediction="All", limit=None):
    """Retrieve saved email analysis records."""

    query = """
        SELECT *
        FROM email_scans
        WHERE 1 = 1
    """

    params = []

    if search:
        query += """
            AND (
                sender LIKE ?
                OR subject LIKE ?
            )
        """

        search_term = f"%{search}%"

        params.extend([
            search_term,
            search_term
        ])

    if prediction != "All":
        query += " AND prediction = ?"
        params.append(prediction)

    query += " ORDER BY id DESC"

    if limit is not None:
        query += " LIMIT ?"
        params.append(limit)

    with get_connection() as conn:
        rows = conn.execute(query, params).fetchall()

        return [dict(row) for row in rows]


def get_statistics():
    """Retrieve overall analysis statistics."""

    with get_connection() as conn:
        row = conn.execute("""
            SELECT
                COUNT(*) AS total,
                COUNT(
                    CASE WHEN prediction = 'Phishing'
                    THEN 1 END
                ) AS phishing,
                COUNT(
                    CASE WHEN prediction = 'Legitimate'
                    THEN 1 END
                ) AS legitimate
            FROM email_scans
        """).fetchone()

        return dict(row)


def delete_scan(scan_id):
    """Delete a saved analysis record."""

    with get_connection() as conn:
        conn.execute("""
            DELETE FROM email_scans
            WHERE id = ?
        """, (scan_id,))