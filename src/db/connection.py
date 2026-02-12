"""SQLite database connection management for the TODO application."""

import sqlite3
from dataclasses import dataclass
from pathlib import Path
from typing import Optional


@dataclass
class ConnectionConfig:
    """Configuration for database connection."""

    db_path: Path
    timeout: float = 5.0
    isolation_level: Optional[str] = None
    check_same_thread: bool = False


# Default database path
DEFAULT_DB_PATH = Path(__file__).parent.parent.parent / "data" / "todos.db"


def get_connection(db_path: Path = DEFAULT_DB_PATH) -> sqlite3.Connection:
    """Create and return a SQLite database connection.

    Args:
        db_path: Path to the SQLite database file. Will be created if it doesn't exist.

    Returns:
        A SQLite connection object with row factory enabled for dict-like row access.
    """
    # Ensure parent directory exists
    db_path.parent.mkdir(parents=True, exist_ok=True)

    conn = sqlite3.connect(
        db_path,
        timeout=5.0,
        isolation_level=None,  # Autocommit mode
        check_same_thread=False,
    )
    conn.row_factory = sqlite3.Row

    return conn


def initialize_schema(conn: sqlite3.Connection) -> None:
    """Initialize the database schema.

    Creates the tasks table if it doesn't exist.

    Args:
        conn: SQLite database connection.
    """
    conn.execute("""
        CREATE TABLE IF NOT EXISTS tasks (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            description TEXT,
            status TEXT NOT NULL DEFAULT 'pending',
            due_time TEXT,
            created_at TEXT NOT NULL DEFAULT (datetime('now', 'localtime')),
            completed_at TEXT,
            CHECK(status IN ('pending', 'completed'))
        )
        """)

    # Create index on status and created_at for efficient sorting
    conn.execute("""
        CREATE INDEX IF NOT EXISTS idx_tasks_status_created
        ON tasks(status, created_at)
        """)
