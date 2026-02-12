"""Unit tests for CLI commands."""

from datetime import datetime
from pathlib import Path
from unittest.mock import MagicMock, patch

import pytest
from click.testing import CliRunner

from src.cli.main import cli, load_config
from src.models.task import Task, TaskStatus


@pytest.fixture
def runner() -> CliRunner:
    """Create a Click CLI test runner."""
    return CliRunner()


@pytest.fixture
def temp_config(tmp_path: Path) -> Path:
    """Create a temporary config file."""
    config_path = tmp_path / "settings.yaml"
    return config_path


class TestCLIConfig:
    """Test suite for CLI configuration."""

    def test_load_config_missing_file(self, runner: CliRunner) -> None:
        """Test loading config when file doesn't exist returns defaults."""
        with patch("src.cli.main.CONFIG_PATH", Path("/nonexistent/path.yaml")):
            config = load_config()
            assert config.get("feishu", {}).get("enabled") is False

    def test_load_config_with_feishu_disabled(self, temp_config: Path) -> None:
        """Test loading config with Feishu disabled."""
        import yaml

        with open(temp_config, "w") as f:
            yaml.dump({"feishu": {"enabled": False}}, f)

        with patch("src.cli.main.CONFIG_PATH", temp_config):
            config = load_config()
            assert config["feishu"]["enabled"] is False


class TestCLIAddCommand:
    """Test suite for CLI add command."""

    def test_add_task_basic(self, runner: CliRunner, tmp_path: Path) -> None:
        """Test adding a basic task."""
        with patch("src.cli.main.TaskRepository") as mock_repo_class:
            mock_repo = MagicMock()
            mock_repo_class.return_value = mock_repo

            mock_task = Task(id=1, title="Test Task")
            mock_repo.create.return_value = mock_task

            result = runner.invoke(cli, ["add", "--title", "Test Task"])

            assert result.exit_code == 0
            assert "Created task #1" in result.output
            assert "Test Task" in result.output

    def test_add_task_with_description(self, runner: CliRunner) -> None:
        """Test adding a task with description."""
        with patch("src.cli.main.TaskRepository") as mock_repo_class:
            mock_repo = MagicMock()
            mock_repo_class.return_value = mock_repo

            mock_task = Task(id=1, title="Test Task", description="Test description")
            mock_repo.create.return_value = mock_task

            result = runner.invoke(
                cli, ["add", "--title", "Test Task", "--description", "Test description"]
            )

            assert result.exit_code == 0
            assert "Created task" in result.output

    def test_add_task_with_due_time(self, runner: CliRunner) -> None:
        """Test adding a task with due time."""
        with patch("src.cli.main.TaskRepository") as mock_repo_class:
            mock_repo = MagicMock()
            mock_repo_class.return_value = mock_repo

            due_time = datetime(2024, 12, 31, 15, 30)
            mock_task = Task(id=1, title="Test Task", due_time=due_time)
            mock_repo.create.return_value = mock_task

            result = runner.invoke(
                cli, ["add", "--title", "Test Task", "--due", "2024-12-31T15:30:00"]
            )

            assert result.exit_code == 0
            assert "Due:" in result.output

    def test_add_task_invalid_due_time(self, runner: CliRunner) -> None:
        """Test adding a task with invalid due time format."""
        result = runner.invoke(cli, ["add", "--title", "Test Task", "--due", "invalid"])

        assert result.exit_code == 0
        assert "Invalid due time format" in result.output

    def test_add_task_missing_title(self, runner: CliRunner) -> None:
        """Test adding a task without title fails."""
        result = runner.invoke(cli, ["add"])

        assert result.exit_code != 0
        assert "Missing option" in result.output or "--title" in result.output


class TestCLIListCommand:
    """Test suite for CLI list command."""

    def test_list_empty(self, runner: CliRunner) -> None:
        """Test listing when no tasks exist."""
        with patch("src.cli.main.TaskRepository") as mock_repo_class:
            mock_repo = MagicMock()
            mock_repo_class.return_value = mock_repo
            mock_repo.list_all.return_value = []

            result = runner.invoke(cli, ["list"])

            assert result.exit_code == 0
            assert "No tasks found" in result.output

    def test_list_all_tasks(self, runner: CliRunner) -> None:
        """Test listing all tasks."""
        with patch("src.cli.main.TaskRepository") as mock_repo_class:
            mock_repo = MagicMock()
            mock_repo_class.return_value = mock_repo

            mock_repo.list_all.return_value = [
                Task(
                    id=1,
                    title="Pending Task",
                    description="A pending task",
                    status=TaskStatus.PENDING,
                    created_at=datetime(2024, 1, 1, 12, 0),
                ),
                Task(
                    id=2,
                    title="Completed Task",
                    status=TaskStatus.COMPLETED,
                    created_at=datetime(2024, 1, 2, 12, 0),
                ),
            ]

            result = runner.invoke(cli, ["list"])

            assert result.exit_code == 0
            assert "Pending Task" in result.output
            assert "Completed Task" in result.output

    def test_list_pending_only(self, runner: CliRunner) -> None:
        """Test listing only pending tasks."""
        with patch("src.cli.main.TaskRepository") as mock_repo_class:
            mock_repo = MagicMock()
            mock_repo_class.return_value = mock_repo

            mock_repo.list_all.return_value = [
                Task(id=1, title="Pending Task", status=TaskStatus.PENDING),
                Task(id=2, title="Completed Task", status=TaskStatus.COMPLETED),
            ]

            result = runner.invoke(cli, ["list", "--status", "pending"])

            assert result.exit_code == 0
            assert "Pending Task" in result.output

    def test_list_completed_only(self, runner: CliRunner) -> None:
        """Test listing only completed tasks."""
        with patch("src.cli.main.TaskRepository") as mock_repo_class:
            mock_repo = MagicMock()
            mock_repo_class.return_value = mock_repo

            mock_repo.list_all.return_value = [
                Task(id=1, title="Pending Task", status=TaskStatus.PENDING),
                Task(id=2, title="Completed Task", status=TaskStatus.COMPLETED),
            ]

            result = runner.invoke(cli, ["list", "--status", "completed"])

            assert result.exit_code == 0
            assert "Completed Task" in result.output


class TestCLIUpdateCommand:
    """Test suite for CLI update command."""

    def test_update_to_completed(self, runner: CliRunner) -> None:
        """Test updating a task to completed status."""
        with patch("src.cli.main.TaskRepository") as mock_repo_class:
            with patch("src.cli.main.get_feishu_notifier") as mock_notifier:
                mock_repo = MagicMock()
                mock_repo_class.return_value = mock_repo
                mock_notifier.return_value = None

                completed_at = datetime(2024, 12, 31, 15, 30)
                mock_task = Task(
                    id=1, title="Test Task", status=TaskStatus.COMPLETED, completed_at=completed_at
                )
                mock_repo.update_status.return_value = mock_task

                result = runner.invoke(cli, ["update", "1", "--complete"])

                assert result.exit_code == 0
                assert "Updated task #1" in result.output
                assert "Status: Completed" in result.output

    def test_update_to_pending(self, runner: CliRunner) -> None:
        """Test updating a task to pending status."""
        with patch("src.cli.main.TaskRepository") as mock_repo_class:
            with patch("src.cli.main.get_feishu_notifier") as mock_notifier:
                mock_repo = MagicMock()
                mock_repo_class.return_value = mock_repo
                mock_notifier.return_value = None

                mock_task = Task(id=1, title="Test Task", status=TaskStatus.PENDING)
                mock_repo.update_status.return_value = mock_task

                result = runner.invoke(cli, ["update", "1", "--pending"])

                assert result.exit_code == 0
                assert "Status: Pending" in result.output

    def test_update_non_existing_task(self, runner: CliRunner) -> None:
        """Test updating a non-existing task."""
        with patch("src.cli.main.TaskRepository") as mock_repo_class:
            with patch("src.cli.main.get_feishu_notifier"):
                mock_repo = MagicMock()
                mock_repo_class.return_value = mock_repo
                mock_repo.update_status.return_value = None

                result = runner.invoke(cli, ["update", "999", "--complete"])

                assert result.exit_code == 0
                assert "not found" in result.output

    def test_update_both_flags_error(self, runner: CliRunner) -> None:
        """Test error when both --complete and --pending are specified."""
        result = runner.invoke(cli, ["update", "1", "--complete", "--pending"])

        assert result.exit_code == 0
        assert "Cannot specify both" in result.output

    def test_update_no_flag_error(self, runner: CliRunner) -> None:
        """Test error when neither --complete nor --pending is specified."""
        result = runner.invoke(cli, ["update", "1"])

        assert result.exit_code == 0
        assert "Please specify" in result.output


class TestCLIDeleteCommand:
    """Test suite for CLI delete command."""

    def test_delete_task_success(self, runner: CliRunner) -> None:
        """Test deleting a task successfully."""
        with patch("src.cli.main.TaskRepository") as mock_repo_class:
            mock_repo = MagicMock()
            mock_repo_class.return_value = mock_repo
            mock_repo.delete.return_value = True

            result = runner.invoke(cli, ["delete", "1"], input="y\n")

            assert result.exit_code == 0
            assert "Deleted task #1" in result.output

    def test_delete_task_not_found(self, runner: CliRunner) -> None:
        """Test deleting a non-existing task."""
        with patch("src.cli.main.TaskRepository") as mock_repo_class:
            mock_repo = MagicMock()
            mock_repo_class.return_value = mock_repo
            mock_repo.delete.return_value = False

            result = runner.invoke(cli, ["delete", "999"], input="y\n")

            assert result.exit_code == 0
            assert "not found" in result.output

    def test_delete_abort(self, runner: CliRunner) -> None:
        """Test aborting task deletion."""
        with patch("src.cli.main.TaskRepository") as mock_repo_class:
            mock_repo = MagicMock()
            mock_repo_class.return_value = mock_repo

            result = runner.invoke(cli, ["delete", "1"], input="n\n")

            # Click returns exit code 1 when confirmation is aborted
            assert result.exit_code == 1
            assert "Aborted" in result.output or result.exit_code == 1


class TestCLICheckDueCommand:
    """Test suite for CLI check-due command."""

    def test_check_due_no_tasks(self, runner: CliRunner) -> None:
        """Test check-due when no pending tasks with due times exist."""
        with patch("src.cli.main.TaskRepository") as mock_repo_class:
            with patch("src.cli.main.load_config", return_value={"reminder_advance_minutes": 5}):
                mock_repo = MagicMock()
                mock_repo_class.return_value = mock_repo
                mock_repo.get_pending_with_due_time.return_value = []

                result = runner.invoke(cli, ["check-due"])

                assert result.exit_code == 0
                assert "No pending tasks with due times" in result.output

    def test_check_due_dry_run(self, runner: CliRunner) -> None:
        """Test check-due with dry-run flag."""
        with patch("src.cli.main.TaskRepository") as mock_repo_class:
            with patch("src.cli.main.load_config", return_value={"reminder_advance_minutes": 5}):
                mock_repo = MagicMock()
                mock_repo_class.return_value = mock_repo

                due_time = datetime(2024, 12, 31, 23, 59)
                mock_task = Task(id=1, title="Urgent Task", due_time=due_time)
                mock_repo.get_pending_with_due_time.return_value = [(mock_task, due_time)]

                # Use --dry-run
                result = runner.invoke(cli, ["check-due", "--dry-run"])

                assert result.exit_code == 0
                assert "Urgent Task" in result.output
                assert "Dry run" in result.output
