"""Unit tests for Feishu notifications."""

from unittest.mock import MagicMock, Mock, patch

import pytest
import requests

from src.notifications.cards import (
    create_completion_card,
    create_reminder_card,
    create_text_message,
)
from src.notifications.feishu import FeishuConfig, FeishuNotifier
from src.notifications.token_manager import TokenManager


class TestTokenManager:
    """Test suite for TokenManager."""

    def test_init(self) -> None:
        """Test TokenManager initialization."""
        manager = TokenManager(app_id="test_id", app_secret="test_secret")
        assert manager.app_id == "test_id"
        assert manager.app_secret == "test_secret"
        assert manager._token is None

    @patch("src.notifications.token_manager.requests.post")
    def test_refresh_token_success(self, mock_post: MagicMock) -> None:
        """Test successful token refresh."""
        mock_response = Mock()
        mock_response.json.return_value = {
            "code": 0,
            "tenant_access_token": "test_token",
            "expire": 7200,
        }
        mock_response.raise_for_status = Mock()
        mock_post.return_value = mock_response

        manager = TokenManager(app_id="test_id", app_secret="test_secret")
        token = manager.get_token()

        assert token == "test_token"
        mock_post.assert_called_once()

    @patch("src.notifications.token_manager.requests.post")
    def test_token_reuse_before_expiry(self, mock_post: MagicMock) -> None:
        """Test that token is reused if not expired."""
        mock_response = Mock()
        mock_response.json.return_value = {
            "code": 0,
            "tenant_access_token": "test_token",
            "expire": 7200,
        }
        mock_response.raise_for_status = Mock()
        mock_post.return_value = mock_response

        manager = TokenManager(app_id="test_id", app_secret="test_secret")
        token1 = manager.get_token()
        token2 = manager.get_token()

        assert token1 == token2
        # Should only call POST once (token reused)
        assert mock_post.call_count == 1

    @patch("src.notifications.token_manager.requests.post")
    def test_force_refresh(self, mock_post: MagicMock) -> None:
        """Test force_refresh refreshes the token."""
        mock_response = Mock()
        mock_response.json.return_value = {
            "code": 0,
            "tenant_access_token": "new_token",
            "expire": 7200,
        }
        mock_response.raise_for_status = Mock()
        mock_post.return_value = mock_response

        manager = TokenManager(app_id="test_id", app_secret="test_secret")
        manager.force_refresh()

        assert manager._token == "new_token"

    @patch("src.notifications.token_manager.requests.post")
    def test_refresh_token_error_handling(self, mock_post: MagicMock) -> None:
        """Test error handling when token refresh fails."""
        mock_post.side_effect = requests.RequestException("Network error")

        manager = TokenManager(app_id="test_id", app_secret="test_secret")

        with pytest.raises(RuntimeError, match="Failed to refresh token"):
            manager.get_token()


class TestFeishuCards:
    """Test suite for Feishu card builders."""

    def test_create_reminder_card(self) -> None:
        """Test reminder card structure."""
        card = create_reminder_card(task_id=1, title="Test Task", due_time="2024-12-31 23:59")

        assert card["msg_type"] == "interactive"
        assert "content" in card
        assert card["content"]["config"]["wide_screen_mode"] is True
        assert card["content"]["header"]["template"] == "#FF9800"

    def test_create_completion_card(self) -> None:
        """Test completion card structure."""
        card = create_completion_card(
            task_id=1, title="Test Task", completed_time="2024-12-31 23:59"
        )

        assert card["msg_type"] == "interactive"
        assert card["content"]["header"]["template"] == "#4CAF50"

    def test_create_text_message(self) -> None:
        """Test text message structure."""
        message = create_text_message("Test content")

        assert message["msg_type"] == "text"
        assert message["content"]["text"] == "Test content"

    def test_reminder_card_content(self) -> None:
        """Test reminder card contains task information."""
        card = create_reminder_card(task_id=123, title="Important Task", due_time="2024-12-31")

        elements = card["content"]["elements"]
        # Check title is present
        assert "Important Task" in str(elements)

    def test_completion_card_content(self) -> None:
        """Test completion card contains task information."""
        card = create_completion_card(task_id=456, title="Done Task", completed_time="2024-12-31")

        elements = card["content"]["elements"]
        # Check title is present
        assert "Done Task" in str(elements)


class TestFeishuNotifier:
    """Test suite for FeishuNotifier."""

    def test_init(self) -> None:
        """Test FeishuNotifier initialization."""
        config = FeishuConfig(
            app_id="test_id",
            app_secret="test_secret",
            webhook_url="https://test.webhook.com",
            enabled=True,
        )
        notifier = FeishuNotifier(config=config)

        assert notifier.config.app_id == "test_id"
        assert notifier.config.enabled is True

    def test_send_text_when_disabled(self) -> None:
        """Test send_text returns False when notifications disabled."""
        config = FeishuConfig(
            app_id="test_id", app_secret="test_secret", webhook_url="http://test.com", enabled=False
        )
        notifier = FeishuNotifier(config=config)

        result = notifier.send_text("Test message")
        assert result is False

    def test_send_card_when_disabled(self) -> None:
        """Test send_card returns False when notifications disabled."""
        config = FeishuConfig(
            app_id="test_id", app_secret="test_secret", webhook_url="http://test.com", enabled=False
        )
        notifier = FeishuNotifier(config=config)

        result = notifier.send_card({"msg_type": "text"})
        assert result is False

    @patch("src.notifications.feishu.requests.post")
    def test_send_text_success(self, mock_post: MagicMock) -> None:
        """Test successful text message sending."""
        mock_response = Mock()
        mock_response.json.return_value = {"code": 0}
        mock_response.raise_for_status = Mock()
        mock_post.return_value = mock_response

        config = FeishuConfig(
            app_id="test_id", app_secret="test_secret", webhook_url="http://test.com", enabled=True
        )
        notifier = FeishuNotifier(config=config)

        result = notifier.send_text("Test message")

        assert result is True
        mock_post.assert_called_once()

    @patch("src.notifications.feishu.requests.post")
    def test_send_card_success(self, mock_post: MagicMock) -> None:
        """Test successful card message sending."""
        mock_response = Mock()
        mock_response.json.return_value = {"code": 0}
        mock_response.raise_for_status = Mock()
        mock_post.return_value = mock_response

        config = FeishuConfig(
            app_id="test_id", app_secret="test_secret", webhook_url="http://test.com", enabled=True
        )
        notifier = FeishuNotifier(config=config)

        card = create_reminder_card(1, "Test", "2024-12-31")
        result = notifier.send_card(card)

        assert result is True

    @patch("src.notifications.feishu.requests.post")
    def test_notify_task_reminder(self, mock_post: MagicMock) -> None:
        """Test task reminder notification."""
        mock_response = Mock()
        mock_response.json.return_value = {"code": 0}
        mock_response.raise_for_status = Mock()
        mock_post.return_value = mock_response

        config = FeishuConfig(
            app_id="test_id", app_secret="test_secret", webhook_url="http://test.com", enabled=True
        )
        notifier = FeishuNotifier(config=config)

        result = notifier.notify_task_reminder(
            task_id=1, title="Important Task", due_time="2024-12-31 23:59"
        )

        assert result is True

    @patch("src.notifications.feishu.requests.post")
    def test_notify_task_completed(self, mock_post: MagicMock) -> None:
        """Test task completion notification."""
        mock_response = Mock()
        mock_response.json.return_value = {"code": 0}
        mock_response.raise_for_status = Mock()
        mock_post.return_value = mock_response

        config = FeishuConfig(
            app_id="test_id", app_secret="test_secret", webhook_url="http://test.com", enabled=True
        )
        notifier = FeishuNotifier(config=config)

        result = notifier.notify_task_completed(
            task_id=1, title="Done Task", completed_time="2024-12-31 23:59"
        )

        assert result is True

    @patch("src.notifications.feishu.requests.post")
    def test_send_handles_network_error(self, mock_post: MagicMock) -> None:
        """Test that network errors are handled gracefully."""
        mock_post.side_effect = Exception("Network error")

        config = FeishuConfig(
            app_id="test_id", app_secret="test_secret", webhook_url="http://test.com", enabled=True
        )
        notifier = FeishuNotifier(config=config)

        result = notifier.send_text("Test")
        assert result is False
