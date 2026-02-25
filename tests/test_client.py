"""Tests for JQuantsClient."""

from __future__ import annotations

import pytest

from j_quants_api_mcp.client import JQuantsClient
from j_quants_api_mcp.config import Config
from j_quants_api_mcp.exceptions import (
    AuthenticationError,
    NotFoundError,
    RateLimitError,
    ServerError,
)


@pytest.fixture
def config() -> Config:
    return Config(
        api_key="test-key",
        base_url="https://api.jquants.com/v2",
        max_retries=2,
        base_wait_time=0.01,
        page_interval=0.01,
    )


@pytest.fixture
def api_client(config: Config) -> JQuantsClient:
    return JQuantsClient(config)


class TestGet:
    def test_simple_request(self, api_client: JQuantsClient, httpx_mock):
        httpx_mock.add_response(
            url="https://api.jquants.com/v2/equities/master?code=27800",
            json={
                "data": [{"Code": "27800", "CoName": "テスト株式会社", "Mkt": "0111"}]
            },
        )

        result = api_client.get("/equities/master", {"code": "27800"})
        assert len(result) == 1
        assert result[0]["Code"] == "27800"

    def test_auto_pagination(self, api_client: JQuantsClient, httpx_mock):
        # Page 1
        httpx_mock.add_response(
            url="https://api.jquants.com/v2/equities/master",
            json={
                "data": [{"Code": "10000"}],
                "pagination_key": "page2",
            },
        )
        # Page 2
        httpx_mock.add_response(
            url="https://api.jquants.com/v2/equities/master?pagination_key=page2",
            json={
                "data": [{"Code": "20000"}],
            },
        )

        result = api_client.get("/equities/master")
        assert len(result) == 2
        assert result[0]["Code"] == "10000"
        assert result[1]["Code"] == "20000"

    def test_no_auto_paginate(self, api_client: JQuantsClient, httpx_mock):
        httpx_mock.add_response(
            json={
                "data": [{"Code": "10000"}],
                "pagination_key": "page2",
            },
        )

        result = api_client.get("/equities/master", auto_paginate=False)
        assert len(result) == 1

    def test_api_key_header(self, api_client: JQuantsClient, httpx_mock):
        httpx_mock.add_response(json={"data": []})

        api_client.get("/equities/master")

        request = httpx_mock.get_request()
        assert request.headers["x-api-key"] == "test-key"

    def test_empty_response(self, api_client: JQuantsClient, httpx_mock):
        httpx_mock.add_response(json={"data": []})

        result = api_client.get("/equities/master")
        assert result == []


class TestErrorHandling:
    def test_401_raises_auth_error(self, api_client: JQuantsClient, httpx_mock):
        httpx_mock.add_response(status_code=401)

        with pytest.raises(AuthenticationError, match="APIキーが無効"):
            api_client.get("/equities/master")

    def test_403_raises_auth_error(self, api_client: JQuantsClient, httpx_mock):
        httpx_mock.add_response(status_code=403)

        with pytest.raises(AuthenticationError, match="アクセス権限"):
            api_client.get("/equities/master")

    def test_404_raises_not_found(self, api_client: JQuantsClient, httpx_mock):
        httpx_mock.add_response(status_code=404)

        with pytest.raises(NotFoundError):
            api_client.get("/nonexistent")

    def test_429_retries_then_raises(self, api_client: JQuantsClient, httpx_mock):
        httpx_mock.add_response(status_code=429)
        httpx_mock.add_response(status_code=429)

        with pytest.raises(RateLimitError):
            api_client.get("/equities/master")

    def test_429_then_success(self, api_client: JQuantsClient, httpx_mock):
        httpx_mock.add_response(status_code=429)
        httpx_mock.add_response(json={"data": [{"Code": "10000"}]})

        result = api_client.get("/equities/master")
        assert len(result) == 1

    def test_500_retries_then_raises(self, api_client: JQuantsClient, httpx_mock):
        httpx_mock.add_response(status_code=500)
        httpx_mock.add_response(status_code=500)

        with pytest.raises(ServerError):
            api_client.get("/equities/master")

    def test_500_then_success(self, api_client: JQuantsClient, httpx_mock):
        httpx_mock.add_response(status_code=500)
        httpx_mock.add_response(json={"data": [{"Code": "10000"}]})

        result = api_client.get("/equities/master")
        assert len(result) == 1


class TestExtractData:
    def test_data_key(self, api_client: JQuantsClient):
        result = api_client._extract_data({"data": [{"a": 1}]})
        assert result == [{"a": 1}]

    def test_fallback_to_first_list(self, api_client: JQuantsClient):
        result = api_client._extract_data({"other_key": [{"b": 2}]})
        assert result == [{"b": 2}]

    def test_no_list_returns_empty(self, api_client: JQuantsClient):
        result = api_client._extract_data({"pagination_key": "abc"})
        assert result == []
