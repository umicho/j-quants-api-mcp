"""Shared test fixtures."""

from __future__ import annotations

import pytest

from j_quants_api_mcp.config import Config
from j_quants_api_mcp.client import JQuantsClient


@pytest.fixture
def config() -> Config:
    return Config(api_key="test-api-key", base_url="https://api.jquants.com/v2")


@pytest.fixture
def client(config: Config) -> JQuantsClient:
    return JQuantsClient(config)
