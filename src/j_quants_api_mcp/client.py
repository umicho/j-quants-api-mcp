"""Synchronous HTTP client for J-Quants API v2."""

from __future__ import annotations

import logging
import time
from typing import Any

import httpx

from .config import Config
from .exceptions import (
    AuthenticationError,
    JQuantsApiMCPError,
    NotFoundError,
    RateLimitError,
    ServerError,
)

logger = logging.getLogger(__name__)


class JQuantsClient:
    """Synchronous HTTP client with auth, pagination, and retry."""

    def __init__(self, config: Config):
        self._config = config
        self._client: httpx.Client | None = None

    @property
    def client(self) -> httpx.Client:
        if self._client is None or self._client.is_closed:
            self._client = httpx.Client(
                base_url=self._config.base_url,
                headers={
                    "x-api-key": self._config.api_key,
                    "Accept": "application/json",
                },
                timeout=self._config.timeout,
            )
        return self._client

    def get(
        self,
        path: str,
        params: dict[str, Any] | None = None,
        *,
        auto_paginate: bool = True,
    ) -> list[dict[str, Any]]:
        """GET request with automatic pagination and retry.

        Args:
            path: API endpoint path (e.g. "/equities/master")
            params: Query parameters
            auto_paginate: Collect all pages automatically

        Returns:
            List of data records from all pages
        """
        all_data: list[dict[str, Any]] = []
        pagination_key: str | None = None

        while True:
            request_params = dict(params or {})
            if pagination_key:
                request_params["pagination_key"] = pagination_key

            response_json = self._request_with_retry(path, request_params)

            # J-Quants API returns data under various keys, but commonly uses
            # a key matching the endpoint pattern. We try common patterns.
            data = self._extract_data(response_json)
            all_data.extend(data)

            if not auto_paginate:
                break

            pagination_key = response_json.get("pagination_key")
            if not pagination_key:
                break

            logger.info(f"Paginating {path} (collected {len(all_data)} records)")
            time.sleep(self._config.page_interval)

        return all_data

    def _extract_data(self, response_json: dict[str, Any]) -> list[dict[str, Any]]:
        """Extract data list from API response.

        J-Quants API v2 endpoints consistently use "data" as the response key
        (confirmed via j-quants-doc-mcp: all endpoints have response_data_key="data").
        """
        data = response_json.get("data")
        if isinstance(data, list):
            return data

        # Fallback: try first list value in response
        for value in response_json.values():
            if isinstance(value, list):
                return value

        logger.warning(f"No data found in response. Keys: {list(response_json.keys())}")
        return []

    def _request_with_retry(self, path: str, params: dict[str, Any]) -> dict[str, Any]:
        """Single request with exponential backoff retry on 429/5xx."""
        last_error: Exception | None = None

        for attempt in range(self._config.max_retries):
            try:
                response = self.client.get(path, params=params)
            except httpx.HTTPError as e:
                last_error = e
                wait = self._config.base_wait_time * (2**attempt)
                logger.warning(f"HTTP error on {path}: {e}. Retrying in {wait}s")
                time.sleep(wait)
                continue

            if response.status_code == 200:
                return response.json()

            if response.status_code == 400:
                # J-Quants API returns 400 with a message (e.g. plan date range)
                try:
                    body = response.json()
                    msg = body.get("message", response.text)
                except Exception:
                    msg = response.text
                raise JQuantsApiMCPError(f"リクエストエラー: {msg}")

            if response.status_code == 401:
                raise AuthenticationError(
                    "APIキーが無効です。JQUANTS_API_KEY を確認してください。"
                )

            if response.status_code == 403:
                raise AuthenticationError(
                    "このエンドポイントへのアクセス権限がありません。"
                    "ご利用のプランを確認してください。"
                )

            if response.status_code == 404:
                raise NotFoundError(f"エンドポイント {path} が見つかりません。")

            if response.status_code == 429:
                retry_after = response.headers.get("Retry-After")
                wait = (
                    float(retry_after)
                    if retry_after
                    else self._config.base_wait_time * (2**attempt)
                )
                logger.warning(
                    f"Rate limited on {path}. Waiting {wait}s (attempt {attempt + 1})"
                )
                time.sleep(wait)
                last_error = RateLimitError("レート制限に達しました。")
                continue

            if response.status_code >= 500:
                wait = self._config.base_wait_time * (2**attempt)
                logger.warning(
                    f"Server error {response.status_code} on {path}. "
                    f"Retrying in {wait}s"
                )
                last_error = ServerError(f"サーバーエラー: {response.status_code}")
                time.sleep(wait)
                continue

            raise JQuantsApiMCPError(
                f"予期しないステータスコード: {response.status_code}"
            )

        if isinstance(last_error, JQuantsApiMCPError):
            raise last_error
        raise RateLimitError("リトライ回数の上限に達しました。")

    def close(self) -> None:
        if self._client and not self._client.is_closed:
            self._client.close()
