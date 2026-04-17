from pathlib import Path

from db.db_connection import DatabaseConnection
from services.security import hash_password


DEFAULT_ADMIN_EMAIL = "admin@exhub.com"
DEFAULT_ADMIN_NAME = "Administrator"
DEFAULT_ADMIN_PASSWORD = "Admin@123"
FALLBACK_RESULT_CATEGORY = "General"


def _migrate_legacy_passwords(cursor):
    cursor.execute("SELECT id, password FROM users")
    for row in cursor.fetchall():
        stored_password = row["password"]
        if stored_password and not stored_password.startswith("pbkdf2_sha256$"):
            cursor.execute(
                "UPDATE users SET password = ? WHERE id = ?",
                (hash_password(stored_password), row["id"]),
            )


def _ensure_default_admin(cursor):
    cursor.execute(
        "SELECT id FROM users WHERE email = ? AND role = 'admin'",
        (DEFAULT_ADMIN_EMAIL,),
    )
    if cursor.fetchone():
        return

    cursor.execute(
        "INSERT INTO users (name, email, password, role) VALUES (?, ?, ?, 'admin')",
        (DEFAULT_ADMIN_NAME, DEFAULT_ADMIN_EMAIL, hash_password(DEFAULT_ADMIN_PASSWORD)),
    )


def _backfill_result_categories(cursor):
    # Fill missing/Unknown categories from another known category for the same user.
    cursor.execute(
        """
        UPDATE results
        SET category = (
            SELECT r2.category
            FROM results r2
            WHERE r2.user_id = results.user_id
              AND r2.category IS NOT NULL
              AND TRIM(r2.category) <> ''
              AND r2.category <> 'Unknown'
            ORDER BY r2.date DESC
            LIMIT 1
        )
        WHERE category IS NULL
           OR TRIM(category) = ''
           OR category = 'Unknown'
        """
    )

    # Any remaining legacy rows get a stable fallback instead of Unknown.
    cursor.execute(
        """
        UPDATE results
        SET category = ?
        WHERE category IS NULL
           OR TRIM(category) = ''
           OR category = 'Unknown'
        """,
        (FALLBACK_RESULT_CATEGORY,),
    )


def initialize_database():
    connection = DatabaseConnection().get_connection()
    cursor = connection.cursor()

    schema_path = Path(__file__).resolve().parent.parent / "sql" / "schema.sql"
    seed_path = Path(__file__).resolve().parent.parent / "sql" / "seed_data.sql"

    try:
        with open(schema_path, "r", encoding="utf-8") as schema_file:
            cursor.executescript(schema_file.read())

        # Migration: Add category column to results table if it doesn't exist
        cursor.execute("PRAGMA table_info(results)")
        columns = [col[1] for col in cursor.fetchall()]
        if "category" not in columns:
            cursor.execute("ALTER TABLE results ADD COLUMN category TEXT DEFAULT 'Unknown'")

        cursor.execute("SELECT COUNT(*) AS total FROM questions")
        question_count = cursor.fetchone()["total"]

        if question_count == 0:
            with open(seed_path, "r", encoding="utf-8") as seed_file:
                cursor.executescript(seed_file.read())

        _migrate_legacy_passwords(cursor)
        _ensure_default_admin(cursor)
        _backfill_result_categories(cursor)

        connection.commit()
    except OSError as error:
        raise RuntimeError(f"Database initialization error: {error}") from error
    finally:
        connection.close()