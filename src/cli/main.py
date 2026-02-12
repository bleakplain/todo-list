"""CLI interface for the TODO application."""

import logging
import sys
from datetime import datetime
from pathlib import Path
from typing import Any, Optional

import click
import yaml

# Add parent directory to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.db.repository import TaskRepository  # noqa: E402
from src.models.task import Task, TaskStatus  # noqa: E402
from src.notifications.feishu import FeishuConfig, FeishuNotifier  # noqa: E402

# Configure logging
logging.basicConfig(level=logging.INFO, format="%(message)s")
logger = logging.getLogger(__name__)

# Configuration paths
CONFIG_PATH = Path(__file__).parent.parent.parent / "config" / "settings.yaml"


def load_config() -> dict[str, Any]:
    """Load configuration from settings.yaml.

    Returns:
        Configuration dictionary.
    """
    if not CONFIG_PATH.exists():
        logger.warning(f"Config file not found: {CONFIG_PATH}. Using defaults.")
        return {"feishu": {"enabled": False}}

    with open(CONFIG_PATH, "r") as f:
        return yaml.safe_load(f) or {}


def get_feishu_notifier() -> Optional[FeishuNotifier]:
    """Create Feishu notifier from config.

    Returns:
        FeishuNotifier instance or None if not configured.
    """
    config = load_config()
    feishu_config = config.get("feishu", {})

    if not feishu_config.get("enabled", False):
        return None

    return FeishuNotifier(
        config=FeishuConfig(
            app_id=feishu_config.get("app_id", ""),
            app_secret=feishu_config.get("app_secret", ""),
            webhook_url=feishu_config.get("webhook_url", ""),
            enabled=True,
        )
    )


@click.group()
@click.version_option(version="0.1.0", prog_name="todo")
def cli() -> None:
    """Simple TODO application with Feishu notifications."""
    pass


@cli.command()
@click.option("--title", "-t", required=True, help="Task title")
@click.option("--description", "-d", help="Task description")
@click.option("--due", help="Due time (ISO 8601 format, e.g., 2024-02-12T15:30:00)")
def add(title: str, description: Optional[str], due: Optional[str]) -> None:
    """Add a new task."""
    repo = TaskRepository()

    due_time: Optional[datetime] = None
    if due:
        try:
            due_time = datetime.fromisoformat(due)
        except ValueError:
            click.echo(
                "Error: Invalid due time format. Use ISO 8601 format (e.g., 2024-02-12T15:30:00)"
            )
            return

    task = Task(
        title=title,
        description=description,
        status=TaskStatus.PENDING,
        due_time=due_time,
    )

    created = repo.create(task)

    click.echo(f"Created task #{created.id}: {created.title}")

    if created.due_time:
        click.echo(f"  Due: {created.due_time.strftime('%Y-%m-%d %H:%M')}")


@cli.command()
@click.option(
    "--status",
    "-s",
    type=click.Choice(["all", "pending", "completed"]),
    default="all",
    help="Filter by status",
)
def list(status: str) -> None:
    """List all tasks."""
    repo = TaskRepository()

    tasks = repo.list_all()

    if status == "pending":
        tasks = [t for t in tasks if t.status == TaskStatus.PENDING]
    elif status == "completed":
        tasks = [t for t in tasks if t.status == TaskStatus.COMPLETED]

    if not tasks:
        click.echo("No tasks found.")
        return

    click.echo(f"\n{'=' * 60}")
    click.echo(f"{'Tasks'}")
    click.echo(f"{'=' * 60}")

    for task in tasks:
        status_symbol = "✓" if task.status == TaskStatus.COMPLETED else "○"
        click.echo(f"\n{status_symbol} [{task.id}] {task.title}")

        if task.description:
            click.echo(f"    {task.description}")

        if task.due_time:
            due_str = task.due_time.strftime("%Y-%m-%d %H:%M")
            click.echo(f"    Due: {due_str}")

        created_str = task.created_at.strftime("%Y-%m-%d %H:%M") if task.created_at else ""
        click.echo(f"    Created: {created_str}")

    click.echo(f"\n{'=' * 60}")
    click.echo(f"Total: {len(tasks)} task(s)")


@cli.command()
@click.argument("task_id", type=int)
@click.option("--complete", is_flag=True, help="Mark task as completed")
@click.option("--pending", is_flag=True, help="Mark task as pending")
def update(task_id: int, complete: bool, pending: bool) -> None:
    """Update a task status."""
    repo = TaskRepository()
    notifier = get_feishu_notifier()

    if complete and pending:
        click.echo("Error: Cannot specify both --complete and --pending")
        return

    if not complete and not pending:
        click.echo("Error: Please specify --complete or --pending")
        return

    new_status = TaskStatus.COMPLETED if complete else TaskStatus.PENDING
    updated = repo.update_status(task_id, new_status)

    if updated is None:
        click.echo(f"Error: Task #{task_id} not found")
        return

    click.echo(f"Updated task #{task_id}: {updated.title}")

    if updated.status == TaskStatus.COMPLETED:
        completed_at = (
            updated.completed_at.strftime("%Y-%m-%d %H:%M") if updated.completed_at else ""
        )
        click.echo(f"  Status: Completed at {completed_at}")

        # Send Feishu notification
        if notifier and updated.id is not None:
            notifier.notify_task_completed(
                task_id=updated.id,
                title=updated.title,
                completed_time=completed_at,
            )
            click.echo("  Feishu notification sent")
    else:
        click.echo("  Status: Pending")


@cli.command()
@click.argument("task_id", type=int)
@click.confirmation_option(prompt="Are you sure you want to delete this task?")
def delete(task_id: int) -> None:
    """Delete a task."""
    repo = TaskRepository()

    deleted = repo.delete(task_id)

    if deleted:
        click.echo(f"Deleted task #{task_id}")
    else:
        click.echo(f"Error: Task #{task_id} not found")


@cli.command()
@click.option(
    "--dry-run",
    "dry_run",
    is_flag=True,
    help="Show pending tasks with due times without sending notifications",
)
def check_due(dry_run: bool) -> None:
    """Check and send notifications for tasks due within 5 minutes."""
    from datetime import timedelta

    config = load_config()
    advance_minutes = config.get("reminder_advance_minutes", 5)

    repo = TaskRepository()
    notifier = get_feishu_notifier()

    current_time = datetime.now()
    tasks_with_due = repo.get_pending_with_due_time(current_time)

    if not tasks_with_due:
        click.echo("No pending tasks with due times.")
        return

    click.echo(f"\nChecking for tasks due within {advance_minutes} minutes...")

    notified_count = 0
    threshold = timedelta(minutes=advance_minutes)

    for task, due_time in tasks_with_due:
        time_until_due = due_time - current_time
        time_str = due_time.strftime("%Y-%m-%d %H:%M")

        click.echo(f"\nTask #{task.id}: {task.title}")
        click.echo(f"  Due: {time_str}")

        if time_until_due.total_seconds() <= 0:
            click.echo(f"  Status: OVERDUE by {abs(time_until_due)}")
        elif time_until_due <= threshold:
            click.echo(f"  Status: Due soon ({time_until_due})")

            if not dry_run and notifier and task.id is not None:
                notifier.notify_task_reminder(
                    task_id=task.id,
                    title=task.title,
                    due_time=time_str,
                )
                notified_count += 1
                click.echo("  Feishu notification sent")
        else:
            click.echo(f"  Status: Not due yet ({time_until_due.total_seconds() / 60:.0f} minutes)")

    if notified_count > 0:
        click.echo(f"\nSent {notified_count} notification(s)")
    elif not dry_run:
        click.echo("\nNo notifications sent (Feishu not configured or no tasks due soon)")
    else:
        click.echo("\nDry run: No notifications sent")


if __name__ == "__main__":
    cli()
