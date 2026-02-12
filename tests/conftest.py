"""Pytest configuration and fixtures for the TODO application."""

import sqlite3
from datetime import datetime
from pathlib import Path
from typing import Generator

import pytest

from src.db.connection import get_connection, initialize_schema
from src.db.repository import TaskRepository
from src.models.task import Task, TaskStatus


@pytest.fixture
def temp_db_path(tmp_path: Path) -> Path:
    """Create a path for a temporary test database.

    Args:
        tmp_path: Pytest's temporary path fixture.

    Returns:
        Path to the temporary database file.
    """
    return tmp_path / "test.db"


@pytest.fixture
def test_db(temp_db_path: Path) -> Generator[sqlite3.Connection, None, None]:
    """Create an in-memory SQLite database for testing.

    Args:
        temp_db_path: Path to temporary database file.

    Yields:
        A SQLite connection with initialized schema.
    """
    conn = get_connection(temp_db_path)
    initialize_schema(conn)
    yield conn
    conn.close()


@pytest.fixture
def repo(test_db: sqlite3.Connection) -> Generator[TaskRepository, None, None]:
    """Create a TaskRepository with a test database.

    Args:
        test_db: Test database connection.

    Yields:
        A TaskRepository instance.
    """
    repo = TaskRepository(test_db)
    yield repo


@pytest.fixture
def sample_task() -> Task:
    """Create a sample task for testing.

    Returns:
        A Task object with sample data.
    """
    return Task(
        title="Test Task",
        description="A test task description",
        status=TaskStatus.PENDING,
        due_time=datetime(2024, 12, 31, 23, 59, 59),
    )


@pytest.fixture
def multiple_tasks(repo: TaskRepository) -> list[Task]:
    """Create multiple tasks in the database for testing.

    Args:
        repo: TaskRepository instance.

    Returns:
        List of created tasks.
    """
    tasks = [
        Task(title="First Task", description="First task description"),
        Task(title="Second Task", description="Second task description"),
        Task(
            title="Third Task",
            description="Third task description",
            status=TaskStatus.COMPLETED,
        ),
    ]
    created = []
    for task in tasks:
        created.append(repo.create(task))
    return created
