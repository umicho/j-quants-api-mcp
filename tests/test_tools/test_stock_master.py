"""Tests for equities_master tool."""

from __future__ import annotations

from unittest.mock import MagicMock

from j_quants_api_mcp.tools.stock_master import get_equities_master


class TestGetEquitiesMaster:
    def test_returns_structured_response(self):
        mock_client = MagicMock()
        mock_client.get.return_value = [{"Code": "27800", "CoName": "テスト株式会社"}]

        result = get_equities_master(mock_client, code="27800")

        assert result["count"] == 1
        assert result["endpoint"] == "/equities/master"
        assert result["params"] == {"code": "27800"}
        assert len(result["data"]) == 1

    def test_no_params(self):
        mock_client = MagicMock()
        mock_client.get.return_value = []

        result = get_equities_master(mock_client)

        mock_client.get.assert_called_once_with("/equities/master", None)
        assert result["count"] == 0
        assert result["params"] == {}

    def test_with_date(self):
        mock_client = MagicMock()
        mock_client.get.return_value = [{"Code": "10000"}]

        result = get_equities_master(mock_client, date="20250101")

        mock_client.get.assert_called_once_with(
            "/equities/master", {"date": "20250101"}
        )
        assert result["params"] == {"date": "20250101"}
