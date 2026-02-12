"""Task repository for database operations."""

import sqlite3
from datetime import datetime
from typing import List, Optional

from src.db.connection import get_connection, initialize_schema
from src.models.task import Task, TaskStatus


class TaskRepository:
    """Repository for CRUD operations on tasks."""

    def __init__(self, conn: Optional[sqlite3.Connection] = None) -> None:
        """Initialize the repository.

        Args:
            conn: Optional SQLite connection. If None, creates a new connection.
        """
        if conn is None:
            conn = get_connection()
        self._conn = conn
        initialize_schema(self._conn)

    def create(self, task: Task) -> Task:
        """Create a new task in the database.

        Args:
            task: Task object to create. The id field should be None.

        Returns:
            The created Task with the assigned id.
        """
        cursor = self._conn.execute(
            """
            INSERT INTO tasks (title, description, status, due_time, created_at)
            VALUES (?, ?, ?, ?, ?)
            """,
            (
                task.title,
                task.description,
                task.status.value if isinstance(task.status, TaskStatus) else task.status,
                task.due_time.isoformat() if task.due_time else None,
                task.created_at.isoformat() if task.created_at else datetime.now().isoformat(),
            ),
        )
        task.id = cursor.lastrowid
        return task

    def get_by_id(self, task_id: int) -> Optional[Task]:
        """Get a task by its ID.

        Args:
            task_id: The unique identifier of the task.

        Returns:
            The Task if found, None otherwise.
        """
        row = self._conn.execute("SELECT * FROM tasks WHERE id = ?", (task_id,)).fetchone()
        if row is None:
            return None
        return self._row_to_task(row)

    def list_all(self) -> List[Task]:
        """Get all tasks, sorted by status (pending first) then by creation time.

        Returns:
            List of all tasks in the database.
        """
        cursor = self._conn.execute("""
            SELECT * FROM tasks
            ORDER BY
                CASE WHEN status = 'pending' THEN 0 ELSE 1 END,
                created_at DESC
            """)
        return [self._row_to_task(row) for row in cursor.fetchall()]

    def update_status(self, task_id: int, status: TaskStatus) -> Optional[Task]:
        """Update the status of a task.

        Args:
            task_id: The unique identifier of the task.
            status: The new status to set.

        Returns:
            The updated Task if found, None otherwise.
        """
        completed_at = None
        if status == TaskStatus.COMPLETED:
            completed_at = datetime.now().isoformat()

        cursor = self._conn.execute(
            """
            UPDATE tasks
            SET status = ?, completed_at = ?
            WHERE id = ?
            """,
            (status.value, completed_at, task_id),
        )

        if cursor.rowcount == 0:
            return None

        return self.get_by_id(task_id)

    def delete(self, task_id: int) -> bool:
        """Delete a task from the database.

        Args:
            task_id: The unique identifier of the task.

        Returns:
            True if the task was deleted, False if not found.
        """
        cursor = self._conn.execute("DELETE FROM tasks WHERE id = ?", (task_id,))
        return cursor.rowcount > 0

    def get_pending_with_due_time(self, current_time: datetime) -> List[tuple[Task, datetime]]:
        """Get pending tasks that have a due time.

        Args:
            current_time: The current time for comparison.

        Returns:
            List of tuples (task, due_time) for pending tasks with due times.
        """
        cursor = self._conn.execute("""
            SELECT * FROM tasks
            WHERE status = 'pending' AND due_time IS NOT NULL
            ORDER BY due_time ASC
            """)
        tasks = []
        for row in cursor.fetchall():
            task = self._row_to_task(row)
            if task.due_time:
                tasks.append((task, task.due_time))
        return tasks

    def _row_to_task(self, row: sqlite3.Row) -> Task:
        """Convert a database row to a Task object.

        Args:
            row: A sqlite3.Row object.

        Returns:
            A Task object.
        """
        return Task(
            id=row["id"],
            title=row["title"],
            description=row["description"],
            status=TaskStatus(row["status"]),
            due_time=datetime.fromisoformat(row["due_time"]) if row["due_time"] else None,
            created_at=datetime.fromisoformat(row["created_at"]),
            completed_at=(
                datetime.fromisoformat(row["completed_at"]) if row["completed_at"] else None
            ),
        )
