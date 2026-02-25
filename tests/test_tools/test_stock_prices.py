"""Tests for stock_prices tool."""

from __future__ import annotations

from unittest.mock import MagicMock

from j_quants_api_mcp.tools.stock_prices import get_stock_prices


class TestGetStockPrices:
    def test_code_only(self):
        mock_client = MagicMock()
        mock_client.get.return_value = [
            {"Date": "2025-01-06", "Code": "27800", "O": 1000, "H": 1050}
        ]

        result = get_stock_prices(mock_client, code="27800")

        mock_client.get.assert_called_once_with(
            "/equities/bars/daily", {"code": "27800"}
        )
        assert result["count"] == 1

    def test_code_with_range(self):
        mock_client = MagicMock()
        mock_client.get.return_value = []

        get_stock_prices(
            mock_client, code="27800", from_date="20250101", to_date="20250131"
        )

        mock_client.get.assert_called_once_with(
            "/equities/bars/daily",
            {"code": "27800", "from": "20250101", "to": "20250131"},
        )

    def test_date_only(self):
        mock_client = MagicMock()
        mock_client.get.return_value = [{"Code": "10000"}, {"Code": "20000"}]

        result = get_stock_prices(mock_client, date="20250106")

        mock_client.get.assert_called_once_with(
            "/equities/bars/daily", {"date": "20250106"}
        )
        assert result["count"] == 2
