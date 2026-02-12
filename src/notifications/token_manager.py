"""Feishu API token management for the TODO application."""

import time
from dataclasses import dataclass
from typing import Optional

import requests


@dataclass
class TokenResponse:
    """Response from Feishu token API."""

    access_token: str
    expires_in: int  # seconds
    refresh_token: Optional[str] = None


class TokenManager:
    """Manages Feishu API access token lifecycle."""

    def __init__(
        self,
        app_id: str,
        app_secret: str,
        token_url: str = "https://open.feishu.cn/open-apis/auth/v3/tenant_access_token/internal",
        buffer_seconds: int = 300,  # 5 minutes buffer
    ) -> None:
        """Initialize the token manager.

        Args:
            app_id: Feishu app ID.
            app_secret: Feishu app secret.
            token_url: URL for token endpoint.
            buffer_seconds: Buffer time in seconds to refresh token before expiry.
        """
        self.app_id = app_id
        self.app_secret = app_secret
        self.token_url = token_url
        self.buffer_seconds = buffer_seconds
        self._token: Optional[str] = None
        self._expires_at: float = 0.0

    def get_token(self) -> str:
        """Get a valid access token, refreshing if necessary.

        Returns:
            A valid access token.
        """
        if self._is_expired():
            self._refresh_token()
        return self._token or ""

    def force_refresh(self) -> str:
        """Force refresh the access token.

        Returns:
            The new access token.
        """
        self._refresh_token()
        return self._token or ""

    def _is_expired(self) -> bool:
        """Check if the current token is expired or will expire soon.

        Returns:
            True if token is expired or will expire within buffer time.
        """
        return self._token is None or time.time() >= (self._expires_at - self.buffer_seconds)

    def _refresh_token(self) -> None:
        """Refresh the access token from Feishu API.

        Raises:
            RuntimeError: If token refresh fails.
        """
        try:
            response = requests.post(
                self.token_url,
                json={"app_id": self.app_id, "app_secret": self.app_secret},
                timeout=10,
            )
            response.raise_for_status()

            data = response.json()
            if data.get("code") != 0:
                raise RuntimeError(f"Token refresh failed: {data.get('msg')}")

            self._token = data["tenant_access_token"]
            self._expires_at = time.time() + data["expire"]

        except requests.RequestException as e:
            raise RuntimeError(f"Failed to refresh token: {e}") from e
