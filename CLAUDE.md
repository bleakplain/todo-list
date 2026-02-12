# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

This is a TODO application with Feishu (Lark) notifications, built using a **specification-driven development** approach. The project emphasizes TDD, simple architecture, and minimal external dependencies.

**Technology Stack:**
- Python 3.12+
- Click (CLI interface)
- SQLite (sqlite3 module)
- requests (Feishu API)
- pytest (testing)

**No traditional build tools** - this is a Python CLI application with direct src/ execution.

---

## Development Commands

### Code Quality (must pass before committing)
```bash
# Format code
black src/ tests/

# Type checking (strict mode)
mypy src/ --strict

# Linting
flake8 src/ tests/
```

### Testing
```bash
# Run all tests
pytest

# Run specific test file
pytest tests/test_repository.py

# Run with coverage
pytest --cov=src --cov-report=term-missing
```

### Running the Application
```bash
# From project root
python -m src.cli.main --help
python -m src.cli.main add --title "Task name"
python -m src.cli.main list
```

### Spec-Driven Development Workflow
```bash
# Check prerequisites and get feature paths
.specify/scripts/bash/check-prerequisites.sh --paths-only

# Check implementation prerequisites
.specify/scripts/bash/check-prerequisites.sh --json --require-tasks
```

---

## Architecture

The project follows a **simple 3-component architecture** (per constitution):

```
src/
├── db/              # Database layer (SQLite)
│   ├── connection.py    # Connection management, context managers
│   └── repository.py   # Task CRUD operations
├── models/           # Data models
│   └── task.py        # Task dataclass with TaskStatus enum
├── notifications/     # Feishu integration
│   ├── token_manager.py # Token refresh with 5-min pre-check
│   ├── feishu.py       # Feishu API wrapper
│   └── cards.py         # Material Design card builders
└── cli/              # CLI interface
    └── main.py         # Click application with subcommands
```

**Configuration:** `config/settings.yaml` (Feishu credentials, reminder timing)
**Database:** `data/todos.db` (auto-created if missing)

### Key Design Patterns

1. **TDD is non-negotiable** - Write tests first, then implementation
2. **Integration-first testing** - Use real SQLite, not mocks
3. **Parameterized queries** - Prevent SQL injection
4. **Token refresh strategy** - Pre-check 5 minutes before expiry + retry on 401/403
5. **Material Design cards** - Orange (#FF9800) for reminders, Green (#4CAF50) for completion

---

## Spec-Driven Development

This project uses a custom framework called **Speckit** for specification-driven development. Features are organized by numbered branches:

```
.specify/specs/001-todo-app/
├── spec.md      # User requirements, acceptance criteria, constraints
├── plan.md      # Technical implementation plan, architecture details
└── tasks.md     # Numbered, dependency-ordered task breakdown
```

### Branch Naming Convention
- Feature branches: `NNN-feature-name` (e.g., `001-todo-app`)
- Specs directory matches branch numeric prefix

### Development Workflow
1. **Create spec** - Use `/speckit.specify` to generate feature specification
2. **Create plan** - Use `/speckit.plan` to generate implementation plan
3. **Create tasks** - Use `/speckit.tasks` to generate detailed task list
4. **Implement** - Use `/speckit.implement` to execute tasks with TDD

### Speckit Commands
Available via `/speckit.*` commands:
- `speckit.specify` - Create feature specification from natural language
- `speckit.plan` - Generate implementation plan from spec
- `speckit.tasks` - Generate actionable task breakdown
- `speckit.implement` - Execute the task list
- `speckit.constitution` - Manage project constitution/principles
- `speckit.clarify` - Identify underspecified areas

---

## Project Constitution

Located at `.specify/memory/constitution.md`, it defines:

1. **Code Quality** - black, mypy, flake8, type hints
2. **TDD Required** - ≥80% coverage, integration tests
3. **Simple Structure** - ≤3 main components, no over-engineering
4. **Integration-First Testing** - Real data sources (SQLite, not mocks)
5. **Feishu Integration** - Token refresh, Material Design cards

**All code changes must align with constitution principles.**

---

## Database Schema

```sql
CREATE TABLE tasks (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    title TEXT NOT NULL,
    description TEXT,
    status TEXT NOT NULL DEFAULT 'pending',
    due_time TEXT,
    created_at TEXT NOT NULL DEFAULT (datetime('now', 'localtime')),
    completed_at TEXT,
    CHECK(status IN ('pending', 'completed'))
);
```

---

## Critical Constraints

1. **Minimal dependencies** - Only Click, pytest, requests allowed
2. **SQLite only** - Use sqlite3 module, no external DB libraries
3. **Feishu degradation** - Notification failures must not block core functionality
4. **Type annotations** - Required on all public functions
5. **Comments explain "why"** - Not "what" the code does

---

## Feature Specifications

Current feature: `001-todo-app`

**User Stories:**
1. Create Task (P1) - Core functionality
2. Read Task List (P1) - View all tasks
3. Update Task Status (P1) - Mark complete/incomplete
4. Delete Task (P2) - Remove tasks
5. Feishu Notifications (P1) - Reminders (5 min before due) + completion notifications

See `.specify/specs/001-todo-app/spec.md` for full requirements and acceptance criteria.
