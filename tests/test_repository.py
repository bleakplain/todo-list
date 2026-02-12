"""Unit tests for TaskRepository."""

import sqlite3
from datetime import datetime

from src.db.connection import get_connection, initialize_schema
from src.db.repository import TaskRepository
from src.models.task import Task, TaskStatus


class TestTaskRepository:
    """Test suite for TaskRepository CRUD operations."""

    def test_create_task(self, repo: TaskRepository) -> None:
        """Test creating a new task."""
        task = Task(title="New Task", description="Task description")
        created = repo.create(task)

        assert created.id is not None
        assert created.id > 0
        assert created.title == "New Task"
        assert created.description == "Task description"
        assert created.status == TaskStatus.PENDING

    def test_create_task_with_due_time(self, repo: TaskRepository) -> None:
        """Test creating a task with a due time."""
        due_time = datetime(2024, 12, 31, 23, 59)
        task = Task(title="Task with due time", due_time=due_time)
        created = repo.create(task)

        assert created.due_time is not None
        assert created.due_time.year == 2024
        assert created.due_time.month == 12
        assert created.due_time.day == 31

    def test_get_by_id_existing(self, repo: TaskRepository, sample_task: Task) -> None:
        """Test retrieving an existing task by ID."""
        created = repo.create(sample_task)
        retrieved = repo.get_by_id(created.id)

        assert retrieved is not None
        assert retrieved.id == created.id
        assert retrieved.title == sample_task.title

    def test_get_by_id_not_existing(self, repo: TaskRepository) -> None:
        """Test retrieving a non-existing task returns None."""
        result = repo.get_by_id(99999)
        assert result is None

    def test_list_all_empty(self, repo: TaskRepository) -> None:
        """Test listing all tasks when database is empty."""
        tasks = repo.list_all()
        assert tasks == []

    def test_list_all_multiple_tasks(
        self, repo: TaskRepository, multiple_tasks: list[Task]
    ) -> None:
        """Test listing all tasks returns all tasks."""
        tasks = repo.list_all()
        assert len(tasks) == 3

    def test_list_all_sorting_pending_first(self, repo: TaskRepository) -> None:
        """Test that pending tasks appear before completed tasks."""
        # Create completed task first
        repo.create(Task(title="Completed Task", status=TaskStatus.COMPLETED))
        # Create pending task
        pending = repo.create(Task(title="Pending Task", status=TaskStatus.PENDING))
        # Create another completed task
        repo.create(Task(title="Another Completed", status=TaskStatus.COMPLETED))

        tasks = repo.list_all()

        # First task should be the pending one
        assert tasks[0].id == pending.id
        assert tasks[0].status == TaskStatus.PENDING

    def test_update_status_to_completed(self, repo: TaskRepository, sample_task: Task) -> None:
        """Test updating a task status to completed."""
        created = repo.create(sample_task)
        updated = repo.update_status(created.id, TaskStatus.COMPLETED)

        assert updated is not None
        assert updated.status == TaskStatus.COMPLETED
        assert updated.completed_at is not None

    def test_update_status_to_pending(self, repo: TaskRepository) -> None:
        """Test updating a completed task back to pending."""
        task = repo.create(Task(title="Task", status=TaskStatus.COMPLETED))
        updated = repo.update_status(task.id, TaskStatus.PENDING)

        assert updated is not None
        assert updated.status == TaskStatus.PENDING

    def test_update_status_non_existing(self, repo: TaskRepository) -> None:
        """Test updating status of non-existing task returns None."""
        result = repo.update_status(99999, TaskStatus.COMPLETED)
        assert result is None

    def test_delete_existing_task(self, repo: TaskRepository, sample_task: Task) -> None:
        """Test deleting an existing task."""
        created = repo.create(sample_task)
        deleted = repo.delete(created.id)

        assert deleted is True

        # Verify task is gone
        assert repo.get_by_id(created.id) is None

    def test_delete_non_existing_task(self, repo: TaskRepository) -> None:
        """Test deleting a non-existing task returns False."""
        result = repo.delete(99999)
        assert result is False

    def test_get_pending_with_due_time(self, repo: TaskRepository) -> None:
        """Test retrieving pending tasks with due times."""
        due_time = datetime(2024, 12, 31, 23, 59)
        task = repo.create(Task(title="Task with due time", due_time=due_time))

        # Create a task without due time
        repo.create(Task(title="Task without due time"))

        # Create a completed task with due time
        repo.create(
            Task(title="Completed with due time", status=TaskStatus.COMPLETED, due_time=due_time)
        )

        tasks_with_due = repo.get_pending_with_due_time(datetime.now())

        assert len(tasks_with_due) == 1
        assert tasks_with_due[0][0].id == task.id


class TestDatabaseConnection:
    """Test suite for database connection management."""

    def test_get_connection_creates_file(self, tmp_path) -> None:
        """Test that get_connection creates the database file."""
        db_path = tmp_path / "test.db"
        conn = get_connection(db_path)

        assert db_path.exists()
        conn.close()

    def test_initialize_schema_creates_tasks_table(self, test_db: sqlite3.Connection) -> None:
        """Test that initialize_schema creates the tasks table."""
        cursor = test_db.execute(
            "SELECT name FROM sqlite_master WHERE type='table' AND name='tasks'"
        )
        tables = cursor.fetchall()

        assert len(tables) == 1

    def test_initialize_schema_is_idempotent(self, test_db: sqlite3.Connection) -> None:
        """Test that initialize_schema can be called multiple times safely."""
        initialize_schema(test_db)
        initialize_schema(test_db)

        # Should not raise an error
        cursor = test_db.execute("SELECT COUNT(*) FROM tasks")
        assert cursor.fetchone()[0] == 0


class TestTaskModel:
    """Test suite for Task model."""

    def test_task_is_pending(self) -> None:
        """Test is_pending method returns True for pending tasks."""
        task = Task(title="Test", status=TaskStatus.PENDING)
        assert task.is_pending() is True
        assert task.is_completed() is False

    def test_task_is_completed(self) -> None:
        """Test is_completed method returns True for completed tasks."""
        task = Task(title="Test", status=TaskStatus.COMPLETED)
        assert task.is_completed() is True
        assert task.is_pending() is False
