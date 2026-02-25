"""Configuration for J-Quants API client."""

from __future__ import annotations

import os
from dataclasses import dataclass


@dataclass(frozen=True)
class Config:
    """API client configuration."""

    api_key: str
    base_url: str = "https://api.jquants.com/v2"
    timeout: float = 30.0
    max_retries: int = 3
    base_wait_time: float = 1.0
    page_interval: float = 0.3


def load_config() -> Config:
    """Load configuration from environment variables.

    Raises:
        ValueError: JQUANTS_API_KEY が未設定の場合
    """
    api_key = os.environ.get("JQUANTS_API_KEY", "")
    if not api_key:
        raise ValueError(
            "JQUANTS_API_KEY 環境変数が設定されていません。"
            "J-Quants DashboardからAPIキーを取得し、環境変数に設定してください。"
        )
    return Config(api_key=api_key)
