"""Exception classes and error formatting utilities."""

from __future__ import annotations

from typing import Any


class JQuantsApiMCPError(Exception):
    """Base exception for j-quants-api-mcp."""

    def __init__(self, message: str, details: dict[str, Any] | None = None):
        super().__init__(message)
        self.message = message
        self.details = details or {}

    def to_dict(self) -> dict[str, Any]:
        result: dict[str, Any] = {
            "error": True,
            "error_type": self.__class__.__name__,
            "message": self.message,
        }
        if self.details:
            result["details"] = self.details
        return result


class AuthenticationError(JQuantsApiMCPError):
    """APIキーが無効または未設定。"""


class RateLimitError(JQuantsApiMCPError):
    """レート制限超過。"""


class NotFoundError(JQuantsApiMCPError):
    """リソースが見つからない。"""


class ServerError(JQuantsApiMCPError):
    """J-Quants APIサーバーエラー。"""


class ValidationError(JQuantsApiMCPError):
    """入力バリデーションエラー。"""


def format_error(error_type: str, message: str, **details: Any) -> dict[str, Any]:
    """Format an error response dict."""
    result: dict[str, Any] = {
        "error": True,
        "error_type": error_type,
        "message": message,
    }
    if details:
        result["details"] = details
    return result
