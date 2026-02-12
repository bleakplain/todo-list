"""Feishu card builders following Material Design guidelines."""

from typing import Any


# Material Design color palette
class Colors:
    """Material Design colors for TODO cards."""

    REMINDER = "#FF9800"  # Orange for reminders
    SUCCESS = "#4CAF50"  # Green for completion
    TEXT_PRIMARY = "#000000"
    TEXT_SECONDARY = "#666666"
    DIVIDER = "#E0E0E0"


def create_reminder_card(task_id: int, title: str, due_time: str) -> dict[str, Any]:
    """Create a Material Design reminder card for task due time.

    Args:
        task_id: The unique identifier of the task.
        title: The title of the task.
        due_time: The due time of the task (ISO format or readable string).

    Returns:
        A Feishu interactive card dictionary.
    """
    return {
        "msg_type": "interactive",
        "content": {
            "config": {"wide_screen_mode": True},
            "header": {
                "title": {
                    "tag": "plain_text",
                    "content": "Task Reminder",
                },
                "template": Colors.REMINDER,
            },
            "elements": [
                {
                    "tag": "div",
                    "text": {
                        "tag": "lark_md",
                        "content": f"**Task:** {title}",
                    },
                },
                {
                    "tag": "hr",
                },
                {
                    "tag": "div",
                    "fields": [
                        {
                            "is_short": True,
                            "text": {
                                "tag": "plain_text",
                                "content": f"ID: {task_id}",
                            },
                        },
                        {
                            "is_short": True,
                            "text": {
                                "tag": "plain_text",
                                "content": f"Due: {due_time}",
                            },
                        },
                    ],
                },
                {
                    "tag": "div",
                    "text": {
                        "tag": "plain_text",
                        "content": "This task is due soon. Please complete it on time.",
                    },
                },
            ],
        },
    }


def create_completion_card(task_id: int, title: str, completed_time: str) -> dict[str, Any]:
    """Create a Material Design completion card for a finished task.

    Args:
        task_id: The unique identifier of the task.
        title: The title of the task.
        completed_time: The completion time of the task.

    Returns:
        A Feishu interactive card dictionary.
    """
    return {
        "msg_type": "interactive",
        "content": {
            "config": {"wide_screen_mode": True},
            "header": {
                "title": {
                    "tag": "plain_text",
                    "content": "Task Completed",
                },
                "template": Colors.SUCCESS,
            },
            "elements": [
                {
                    "tag": "div",
                    "text": {
                        "tag": "lark_md",
                        "content": f"**Task:** {title}",
                    },
                },
                {
                    "tag": "hr",
                },
                {
                    "tag": "div",
                    "fields": [
                        {
                            "is_short": True,
                            "text": {
                                "tag": "plain_text",
                                "content": f"ID: {task_id}",
                            },
                        },
                        {
                            "is_short": True,
                            "text": {
                                "tag": "plain_text",
                                "content": f"Completed: {completed_time}",
                            },
                        },
                    ],
                },
                {
                    "tag": "div",
                    "text": {
                        "tag": "plain_text",
                        "content": "Great job! Task has been completed.",
                    },
                },
            ],
        },
    }


def create_text_message(content: str) -> dict[str, Any]:
    """Create a simple text message.

    Args:
        content: The text content.

    Returns:
        A Feishu text message dictionary.
    """
    return {
        "msg_type": "text",
        "content": {
            "text": content,
        },
    }
