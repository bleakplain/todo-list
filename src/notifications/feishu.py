"""Feishu notification integration for the TODO application."""

import logging
from dataclasses import dataclass
from typing import Any, Optional

import requests

from src.notifications.cards import (
    create_completion_card,
    create_reminder_card,
    create_text_message,
)
from src.notifications.token_manager import TokenManager

logger = logging.getLogger(__name__)


@dataclass
class FeishuConfig:
    """Configuration for Feishu notifications."""

    app_id: str
    app_secret: str
    webhook_url: str
    enabled: bool = True


class FeishuNotifier:
    """Handles Feishu API notifications for TODO application."""

    def __init__(
        self,
        config: FeishuConfig,
        token_manager: Optional[TokenManager] = None,
    ) -> None:
        """Initialize the Feishu notifier.

        Args:
            config: Feishu configuration.
            token_manager: Optional token manager. If None, creates from config.
        """
        self.config = config
        self._token_manager = token_manager or TokenManager(
            app_id=config.app_id, app_secret=config.app_secret
        )

    def send_text(self, text: str) -> bool:
        """Send a text message.

        Args:
            text: The text message to send.

        Returns:
            True if sent successfully, False otherwise.
        """
        if not self.config.enabled:
            return False

        try:
            message = create_text_message(text)
            return self._send_message(message)
        except Exception as e:
            logger.error(f"Failed to send text message: {e}")
            return False

    def send_card(self, card: dict[str, Any]) -> bool:
        """Send an interactive card message.

        Args:
            card: The card dictionary to send.

        Returns:
            True if sent successfully, False otherwise.
        """
        if not self.config.enabled:
            return False

        try:
            return self._send_message(card)
        except Exception as e:
            logger.error(f"Failed to send card message: {e}")
            return False

    def notify_task_reminder(self, task_id: int, title: str, due_time: str) -> bool:
        """Send a reminder notification for a task.

        Args:
            task_id: The unique identifier of the task.
            title: The title of the task.
            due_time: The due time of the task.

        Returns:
            True if sent successfully, False otherwise.
        """
        card = create_reminder_card(task_id, title, due_time)
        return self.send_card(card)

    def notify_task_completed(self, task_id: int, title: str, completed_time: str) -> bool:
        """Send a completion notification for a task.

        Args:
            task_id: The unique identifier of the task.
            title: The title of the task.
            completed_time: The completion time of the task.

        Returns:
            True if sent successfully, False otherwise.
        """
        card = create_completion_card(task_id, title, completed_time)
        return self.send_card(card)

    def _send_message(self, message: dict[str, Any]) -> bool:
        """Send a message to Feishu webhook.

        Args:
            message: The message dictionary to send.

        Returns:
            True if sent successfully, False otherwise.
        """
        try:
            response = requests.post(self.config.webhook_url, json=message, timeout=10)
            response.raise_for_status()
            data = response.json()

            # Feishu webhook returns code 0 for success
            if data.get("code") != 0 and data.get("StatusCode") != 0:
                logger.warning(f"Feishu returned non-success code: {data}")
                return False

            return True

        except requests.RequestException as e:
            logger.error(f"Failed to send message to Feishu: {e}")
            return False
