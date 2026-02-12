# Implementation Plan: 001 TODO Application

**Feature Branch**: `001-todo-app`  
**Created**: 2026-02-12  
**Status**: Draft

---

## Architecture Overview

### Component Structure

Based on constitution, project uses ≤3 main components:

```
src/
├── db/              # Database layer (SQLite)
│   ├── __init__.py
│   ├── connection.py    # SQLite connection management
│   └── repository.py   # Task repository
├── models/           # Data models
│   ├── __init__.py
│   └── task.py        # Task model
├── notifications/     # Feishu integration
│   ├── __init__.py
│   ├── feishu.py       # Feishu API wrapper
│   ├── token_manager.py # Token refresh mechanism
│   └── cards.py         # Material Design card builders
├── cli/              # CLI interface
│   ├── __init__.py
│   └── main.py         # Click CLI application
└── tests/           # Test files
    ├── __init__.py
    ├── test_repository.py
    ├── test_notifications.py
    └── conftest.py      # Pytest configuration
```

### Technology Stack

- **Language**: Python 3.12+
- **CLI Framework**: Click (subcommand based)
- **Database**: SQLite (sqlite3 module)
- **HTTP Client**: requests (for Feishu API)
- **Testing**: pytest, pytest-cov
- **Code Quality**: black, mypy, flake8
- **Type Checking**: mypy (strict mode)

---

## Implementation Details

### Phase 1: Database Layer (`src/db/`)

**File**: `connection.py`

- Establish SQLite connection with thread-safe access
- Support context managers for automatic cleanup
- Error handling for connection failures

**File**: `repository.py`

- Implement CRUD operations (Create, Read, Update, Delete)
- Use parameterized queries to prevent SQL injection
- Add transaction support for data integrity

**Data Schema**:

```sql
CREATE TABLE tasks (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    title TEXT NOT NULL,
    description TEXT,
    status TEXT NOT NULL DEFAULT 'pending',  -- 'pending' | 'completed'
    due_time TEXT,  -- ISO 8601 format or NULL
    created_at TEXT NOT NULL DEFAULT (datetime('now', 'localtime')),
    completed_at TEXT,  -- NULL until completed
    UNIQUE(id, title)  -- Prevent duplicate tasks with same title
    CHECK(status IN ('pending', 'completed'))
);
```

---

### Phase 2: Data Models (`src/models/`)

**File**: `task.py`

```python
from dataclasses import dataclass
from datetime import datetime
from enum import Enum
from typing import Optional

class TaskStatus(str, Enum):
    PENDING = "pending"
    COMPLETED = "completed"

@dataclass
class Task:
    id: Optional[int] = None
    title: str
    description: Optional[str] = None
    status: TaskStatus = TaskStatus.PENDING
    due_time: Optional[datetime] = None
    created_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None
```

---

### Phase 3: Notifications Layer (`src/notifications/`)

**File**: `token_manager.py`

- Implement Feishu token refresh mechanism
- Pre-check refresh 5 minutes before expiry
- Cache token in memory for session
- Retry on 401/403 errors with exponential backoff

**File**: `feishu.py`

```python
class FeishuNotifier:
    def send_text(self, text: str) -> bool
    def send_card(self, card: dict) -> bool
    def notify_task_reminder(self, task_id: int, title: str, due_time: str) -> bool
    def notify_task_completed(self, task_id: int, title: str, completed_time: str) -> bool
```

**File**: `cards.py`

- Material Design card builder functions
- Reminder card (orange, #FF9800, ⏰ icon)
- Completion card (green, #4CAF50, 🎉 icon)
- Consistent spacing (16px padding, 8px margins)
- Border radius 4px for Material look

---

### Phase 4: CLI Interface (`src/cli/`)

**File**: `main.py`

```python
import click
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.db.repository import TaskRepository
from src.notifications.feishu import FeishuNotifier

@click.group()
def main():
    """Simple TODO application with Feishu notifications"""
    pass

@main.command()
@click.option('--title', required=True, help='Task title')
@click.option('--description', help='Task description')
@click.option('--add', is_flag=True, help='Create a new task')
@click.option('--list', is_flag=True, help='List all tasks')
@click.option('--update', type=int, help='Update task by ID')
@click.option('--delete', type=int, help='Delete task by ID')
@click.option('--complete', type=int, help='Mark task as completed')
def todo():
    """Add, list, update, delete, or complete tasks"""
    # Implementation will be added in tasks.md
    pass
```

---

### Phase 5: Testing (`src/tests/`)

**File**: `test_repository.py`

```python
import pytest
from src.db.repository import TaskRepository
from src.models.task import Task

@pytest.fixture
def repo(tmp_path):
    """Create a test database"""
    from src.db.connection import get_connection
    conn = get_connection(tmp_path / "test.db")
    repo = TaskRepository(conn)
    yield repo
    conn.close()
```

**File**: `test_notifications.py`

- Mock Feishu API calls
- Test token refresh mechanism
- Verify card JSON structure matches Material Design spec

**File**: `conftest.py`

```python
import pytest

# Mock SQLite database for all tests
@pytest.fixture
def mock_db(monkeypatch):
    # Patch connection to use in-memory database
    pass

# Mock requests library
@pytest.fixture
def mock_requests(monkeypatch):
    # Patch requests.post to return success
    pass
```

---

## Development Workflow

### TDD Workflow

1. **Red Phase**: Write failing test first
   ```bash
   # Before writing implementation
   pytest tests/test_repository.py -v
   ```

2. **Green Phase**: Implement minimum code to make test pass
   - Write repository methods
   - Run tests again

3. **Refactor Phase**: Improve code quality while keeping tests green

### Integration Testing Strategy

- Use real SQLite database (no mocking)
- Test actual file persistence
- Verify transaction handling

### Code Quality Enforcement

```bash
# Run all quality checks before committing
black src/ tests/
mypy src/ --strict
flake8 src/ tests/
```

---

## File Generation Checklist

- [ ] `src/db/__init__.py`
- [ ] `src/db/connection.py`
- [ ] `src/db/repository.py`
- [ ] `src/models/__init__.py`
- [ ] `src/models/task.py`
- [ ] `src/notifications/__init__.py`
- [ ] `src/notifications/token_manager.py`
- [ ] `src/notifications/feishu.py`
- [ ] `src/notifications/cards.py`
- [ ] `src/cli/__init__.py`
- [ ] `src/cli/main.py`
- [ ] `src/tests/__init__.py`
- [ ] `src/tests/test_repository.py`
- [ ] `src/tests/test_notifications.py`
- [ ] `src/tests/conftest.py`
- [ ] `tests/__init__.py`
- [ ] `requirements.txt`
- [ ] `README.md`
- [ ] `config/settings.yaml.example`

---

## Risk Mitigation

- **SQL Injection**: Use parameterized queries exclusively
- **Feishu API Rate Limits**: Implement token caching and retry logic
- **Data Corruption**: Use SQLite transactions for write operations
- **Concurrent Access**: SQLite handles with file-level locking

---

## Success Criteria

- [ ] All unit tests pass (pytest)
- [ ] Coverage ≥ 80% (pytest-cov)
- [ ] Code passes black formatting
- [ ] Code passes mypy strict type checking
- [ ] Code passes flake8 linting
- [ ] CLI commands work as specified
- [ ] Feishu notifications send successfully (configured)
- [ ] Database operations persist correctly
- [ ] Material Design cards render correctly in Feishu

---

## Open Questions

- Should we implement a background scheduler for reminder notifications?
- Should task due times be timezone-aware?
- Should we support task categories/tags?

---

**Last Amended**: 2026-02-12  
**Amended By**: Jude 🦞
