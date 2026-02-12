"""Data models for tasks in the TODO application."""

from dataclasses import dataclass
from datetime import datetime
from enum import Enum
from typing import Optional


class TaskStatus(str, Enum):
    """Status of a task in the TODO application."""

    PENDING = "pending"
    COMPLETED = "completed"


@dataclass
class Task:
    """Represents a task in the TODO application.

    Attributes:
        id: Unique identifier for the task (None for new tasks).
        title: Title of the task.
        description: Optional detailed description of the task.
        status: Current status of the task.
        due_time: Optional due time for the task.
        created_at: Timestamp when the task was created.
        completed_at: Timestamp when the task was marked as completed.
    """

    id: Optional[int] = None
    title: str = ""
    description: Optional[str] = None
    status: TaskStatus = TaskStatus.PENDING
    due_time: Optional[datetime] = None
    created_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None

    def is_pending(self) -> bool:
        """Check if the task is pending."""
        return self.status == TaskStatus.PENDING

    def is_completed(self) -> bool:
        """Check if the task is completed."""
        return self.status == TaskStatus.COMPLETED
