# Tasks: 001 TODO Application

**Input**: Plan from `.specify/specs/001-todo-app/plan.md`  
**Created**: 2026-02-12  
**Status**: Draft

---

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Can run in parallel (different files, no dependencies)
- **[Story]**: Which user story this task belongs to (US1, US2, US3, US4, US5)
- Include exact file paths in descriptions

---

## Phase 1: Setup (Shared Infrastructure)

**Purpose**: Project initialization and basic structure

- [ ] T001 Create project structure per implementation plan
- [ ] T002 Initialize Python project with Click framework
- [ ] T003 Configure linting and formatting tools (black, mypy, flake8)
- [ ] T004 Create directory structure: src/db/, src/models/, src/notifications/, src/cli/, src/tests/
- [ ] T005 Create __init__.py files for all Python packages
- [ ] T006 Create empty configuration files: config/settings.yaml.example, data/.gitkeep
- [ ] T007 Create requirements.txt with dependencies: Click, pytest, pytest-cov, requests
- [ ] T008 Create .gitignore for Python artifacts (venv, __pycache__, *.pyc)
- [ ] T009 Create basic pytest configuration in conftest.py
- [ ] T010 Create example README.md with setup instructions

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: Core infrastructure that MUST be complete before ANY user story can be implemented

**⚠️ CRITICAL**: No user story work can begin until this phase is complete

Examples of foundational tasks (adjust based on your project):

- [ ] T011 Setup SQLite database schema and migrations
  - Create data/todos.db with proper schema
  - Create connection.py with thread-safe access
  - Create repository.py with CRUD operations (Create, Read, Update, Delete)
  - Add transaction support for data integrity
  - Use parameterized queries to prevent SQL injection

- [ ] T012 Create base models/entities that all stories depend on
  - Create src/models/task.py with Task dataclass
  - Define TaskStatus enum (pending, completed)
  - Add type hints for all fields
  - Create __init__.py for models package

- [ ] T013 Setup Feishu integration infrastructure
  - Create src/notifications/token_manager.py
  - Implement token refresh mechanism (pre-check 5 min before expiry)
  - Add retry logic on 401/403 errors
  - Cache token in memory for session
  - Token validity: 2 hours

- [ ] T014 Configure error handling and logging infrastructure
  - Setup structured logging with levels (DEBUG, INFO, WARNING, ERROR)
  - Add exception handling for database operations
  - Add exception handling for Feishu API calls
  - Ensure graceful degradation (Feishu failures don't block core functionality)

- [ ] T015 Setup environment configuration management
  - Create config/settings.yaml with Feishu configuration placeholders
  - Add support for environment variables (.env)
  - Add reminder advance time configuration (5 minutes, configurable)
  - Add database path configuration

**Checkpoint**: Foundation ready - user story implementation can now begin in parallel

---

## Phase 3: User Story 1 - Create Task (Priority: P1) 🎯 MVP

**Goal**: Allow users to create tasks with title and optional description

**Independent Test**: Can create a task and verify it appears in task list with pending status

### Tests for User Story 1 (OPTIONAL - only if tests requested)

> **NOTE: Write these tests FIRST, ensure they FAIL before implementation**

- [ ] T016 [P] [US1] Contract test for POST /tasks endpoint in tests/contract/test_create_task.py
- [ ] T017 [P] [US1] Integration test for create task user journey in tests/integration/test_create_task.py

### Implementation for User Story 1

- [ ] T018 [P] [US1] Create Task model in src/models/task.py with fields: id, title, description, status, due_time, created_at, completed_at
- [ ] T019 [P] [US1] Implement create_task method in src/db/repository.py
  - Insert new task into tasks table
  - Generate unique ID
  - Set created_at timestamp
  - Return created task object
- [ ] T020 [P] [US1] Implement POST /tasks endpoint in src/cli/main.py or src/api/tasks.py
  - Accept JSON with title and optional description
  - Validate input (title required)
  - Call repository to create task
  - Return created task with HTTP 201 status
- [ ] T021 [P] [US1] Add logging for create task operations
- [ ] T022 [P] [US1] Add validation and error handling

**Checkpoint**: At this point, User Story 1 should be fully functional and testable independently

---

## Phase 4: User Story 2 - Read Task List (Priority: P1)

**Goal**: Display all tasks sorted by status and creation time

**Independent Test**: Can list all tasks sorted by status (pending first) then by creation time

### Tests for User Story 2 (OPTIONAL - only if tests requested)

- [ ] T023 [P] [US2] Contract test for GET /tasks endpoint in tests/contract/test_list_tasks.py
- [ ] T024 [P] [US2] Integration test for list tasks user journey in tests/integration/test_list_tasks.py

### Implementation for User Story 2

- [ ] T025 [P] [US2] Implement get_all_tasks method in src/db/repository.py
  - Query all tasks from database
  - Support optional filtering by status
  - Sort by status (pending first) then by created_at (descending)
  - Return list of task objects
- [ ] T026 [P] [US2] Implement GET /tasks endpoint in src/cli/main.py or src/api/tasks.py
  - Accept optional status query parameter (?status=pending)
  - Call repository to get tasks
  - Return tasks with HTTP 200 status
  - Format response as JSON array
- [ ] T027 [P] [US2] Add logging for list operations
- [ ] T028 [P] [US2] Add error handling for empty results

**Checkpoint**: At this point, User Stories 1 AND 2 should both work independently

---

## Phase 5: User Story 3 - Update Task Status (Priority: P1)

**Goal**: Allow users to update task status between pending and completed

**Independent Test**: Can update a task's status from pending to completed or vice versa

### Tests for User Story 3 (OPTIONAL - only if tests requested)

- [ ] T029 [P] [US3] Contract test for PUT /tasks/{id}/status endpoint in tests/contract/test_update_status.py
- [ ] T030 [P] [US3] Integration test for update status user journey in tests/integration/test_update_status.py

### Implementation for User Story 3

- [ ] T031 [P] [US3] Implement update_task_status method in src/db/repository.py
  - Update task status field in database
  - Set completed_at timestamp when marking as completed
  - Clear completed_at when marking as pending
  - Use WHERE clause with task_id parameter
  - Return updated task object
- [ ] T032 [P] [US3] Implement PUT /tasks/{id}/status endpoint
  - Accept task_id in URL path
  - Accept JSON with new status field
  - Validate status (must be 'pending' or 'completed')
  - Call repository to update task
  - Return updated task with HTTP 200 status
- [ ] T033 [P] [US3] Add logging for update operations
- [ ] T034 [P] [US3] Add validation for task existence

**Checkpoint**: At this point, User Stories 1, 2, AND 3 should all work independently

---

## Phase 6: User Story 4 - Delete Task (Priority: P2)

**Goal**: Allow users to remove tasks they no longer need

**Independent Test**: Can delete a task and verify it no longer appears in task list

### Tests for User Story 4 (OPTIONAL - only if tests requested)

- [ ] T035 [P] [US4] Contract test for DELETE /tasks/{id} endpoint in tests/contract/test_delete_task.py
- [ ] T036 [P] [US4] Integration test for delete task user journey in tests/integration/test_delete_task.py

### Implementation for User Story 4

- [ ] T037 [P] [US4] Implement delete_task method in src/db/repository.py
  - Delete task from database by task_id
  - Use WHERE clause with task_id parameter
  - Return boolean success indicator
  - Add transaction for data integrity
- [ ] T038 [P] [US4] Implement DELETE /tasks/{id} endpoint
  - Accept task_id in URL path
  - Call repository to delete task
  - Return HTTP 204 No Content on success
  - Return HTTP 404 Not Found if task doesn't exist
- [ ] T039 [P] [US4] Add logging for delete operations
- [ ] T040 [P] [US4] Add validation for task existence before deletion

**Checkpoint**: At this point, User Stories 1-4 should all work independently

---

## Phase 7: User Story 5 - Feishu Notifications (Priority: P1)

**Goal**: Feishu robot push notifications with reminder 5 minutes before due time and completion notification, Material Design card style

**Independent Test**: Can configure Feishu notifications and verify they are sent correctly

### Tests for User Story 5 (OPTIONAL - only if tests requested)

- [ ] T041 [P] [US5] Unit test for FeishuTokenManager in tests/unit/test_feishu_token.py
  - Test token refresh logic (5 min buffer)
  - Test retry mechanism on 401/403 errors
  - Test token caching
- [ ] T042 [P] [US5] Unit test for FeishuNotifier in tests/unit/test_feishu_notifier.py
  - Mock requests library
  - Test send_text() method
  - Test send_card() method
  - Test notify_task_reminder() method
  - Test notify_task_completed() method
  - Verify card JSON structure matches Material Design spec
- [ ] T043 [P] [US5] Integration test for reminder notification in tests/integration/test_reminder.py
- [ ] T044 [P] [US5] Integration test for completion notification in tests/integration/test_completion.py

### Implementation for User Story 5

- [ ] T045 [P] [US5] Create FeishuTokenManager in src/notifications/token_manager.py
  - Implement get_token() method
  - Implement _is_expired() method with 5-minute buffer
  - Implement _refresh_token() method
  - Cache token in memory (self.token, self.expires_at)
  - Handle 401/403 errors with retry logic
  - Token validity: 2 hours (7200 seconds)

- [ ] T046 [P] [US5] Create FeishuNotifier in src/notifications/feishu.py
  - Implement send_text() method
  - Implement send_card() method with Material Design cards
  - Implement notify_task_reminder(task_id, title, due_time) method
    - Sends reminder card (orange #FF9800, ⏰ icon) 5 minutes before due time
  - Implement notify_task_completed(task_id, title, completed_time) method
    - Sends completion card (green #4CAF50, 🎉 icon)
  - Add proper error handling and logging

- [ ] T047 [P] [US5] Create Material Design card builders in src/notifications/cards.py
  - _create_reminder_card() function:
    - Header: orange background (#FF9800), "⏰ 任务提醒"
    - Divider
    - Task title and description
    - Due time display ("⏰ 截止时间: {due_time}")
  - _create_completion_card() function:
    - Header: green background (#4CAF50), "🎉 任务完成"
    - Divider
    - Task title and description
    - Completion time display ("✅ 完成时间: {completed_time}")
  - Ensure consistent spacing (16px padding, 8px margins)
  - Border radius: 4px for Material look
  - Card config: {"wide_screen_mode": True}

- [ ] T048 [P] [US5] Integrate Feishu notifications with Task CRUD operations
  - Modify create_task() to NOT send reminder (too early)
  - Modify update_task_status() to send completion notification when status changes to 'completed'
  - Add background scheduler or timer check for 5-minute reminder
    - Option A: Use Python schedule library
    - Option B: Simple polling loop in CLI
    - Option C: External cron/scheduler
  - Read Feishu credentials from config/settings.yaml (app_id, app_secret, chat_id)
  - Handle Feishu API failures gracefully (don't block core functionality)

- [ ] T049 [P] [US5] Add configuration support
  - Create config/settings.yaml.example with Feishu configuration
  - Add fields: feishu.enabled, feishu.app_id, feishu.app_secret, feishu.chat_id
  - Add reminder.advance_minutes (default: 5)
  - Add support for environment variables (.env)

- [ ] T050 [P] [US5] Add CLI command to configure Feishu
  - Add configure-feishu subcommand to main.py
  - Allow setting app_id, app_secret, chat_id
  - Validate Feishu connection with test notification on successful configuration

**Checkpoint**: At this point, ALL user stories (1-5) should be independently functional

---

## Phase N: Polish & Cross-Cutting Concerns

**Purpose**: Improvements that affect multiple user stories

- [ ] T051 [P] Documentation updates in docs/
- [ ] T052 [P] Code cleanup and refactoring across all user stories
- [ ] T053 [P] Performance optimization across all database queries
  - Add database indexes if needed
  - Optimize frequent queries
- [ ] T054 [P] Security hardening
  - Validate all SQL queries
  - Add input sanitization
  - Ensure Feishu credentials are not exposed
- [ ] T055 [P] Additional unit tests (if requested)
  - Test edge cases in database operations
  - Test error scenarios in Feishu integration
  - Test concurrent SQLite access
- [ ] T056 [P] Run quickstart.md validation

---

## Dependencies & Execution Order

### Phase Dependencies

- **Setup (Phase 1)**: No dependencies - can start immediately
- **Foundational (Phase 2)**: Depends on Setup completion - BLOCKS all user stories
- **User Stories (Phase 3-7)**: All depend on Foundational phase completion
- **Polish (Phase N)**: Depends on all desired user stories being complete

### User Story Dependencies

- **User Story 1 (P1)**: Can start after Foundational (Phase 2) - No dependencies on other stories
- **User Story 2 (P1)**: Can start after Foundational (Phase 2) - May integrate with US1 but should be independently testable
- **User Story 3 (P1)**: Can start after Foundational (Phase 2) - May integrate with US1/US2 but should be independently testable
- **User Story 4 (P2)**: Can start after Foundational (Phase 2) - Should work with all existing stories
- **User Story 5 (P1)**: Can start after Foundational (Phase 2) - Should work with all task-related stories

### Within Each User Story

- Tests (if included) MUST be written and FAIL before implementation
- Models before services
- Services before endpoints
- Core implementation before integration
- Story complete before moving to next priority

### Parallel Opportunities

- All Setup tasks (T001-T010) marked [P] can run in parallel
- All Foundational tasks (T011-T015) marked [P] can run in parallel
- Once Foundational phase completes, all user stories can start in parallel (if team capacity allows)
- All tests for a user story marked [P] can run in parallel
- Models within a story marked [P] can run in parallel
- Different user stories can be worked on in parallel by different team members

---

## Implementation Strategy

### MVP First (User Story 1 Only)

1. Complete Phase 1: Setup
2. Complete Phase 2: Foundational (CRITICAL - blocks all stories)
3. Complete Phase 3: User Story 1
4. **STOP and VALIDATE**: Test User Story 1 independently
5. Deploy/demo if ready

### Incremental Delivery

1. Complete Setup + Foundational → Foundation ready
2. Add User Story 1 → Test independently → Deploy/Demo (MVP!)
3. Add User Story 2 → Test independently → Deploy/Demo
4. Add User Story 3 → Test independently → Deploy/Demo
5. Add User Story 4 → Test independently → Deploy/Demo
6. Add User Story 5 → Test independently → Deploy/Demo
7. Each story adds value without breaking previous stories

### Parallel Team Strategy

With multiple developers:

1. Team completes Setup + Foundational together
2. Once Foundational is done:
   - Developer A: User Story 1
   - Developer B: User Story 2
   - Developer C: User Story 3
3. Stories complete and integrate independently

---

## Notes

- [P] tasks = different files, no dependencies
- [Story] label maps task to specific user story for traceability
- Each user story should be independently completable and testable
- Verify tests fail before implementing
- Commit after each task or logical group
- Stop at any checkpoint to validate story independently
- Avoid: vague tasks, same file conflicts, cross-story dependencies that break independence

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
