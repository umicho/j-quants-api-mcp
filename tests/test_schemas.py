"""Tests for input validation schemas."""

from __future__ import annotations

import pytest
from pydantic import ValidationError

from j_quants_api_mcp.schemas import (
    GetFinancialSummaryInput,
    GetEquitiesMasterInput,
    GetStockPricesInput,
)


class TestGetEquitiesMasterInput:
    def test_no_params(self):
        inp = GetEquitiesMasterInput()
        assert inp.code is None
        assert inp.date is None

    def test_with_code(self):
        inp = GetEquitiesMasterInput(code="27800")
        assert inp.code == "27800"

    def test_with_date(self):
        inp = GetEquitiesMasterInput(date="20250101")
        assert inp.date == "20250101"


class TestGetStockPricesInput:
    def test_code_only(self):
        inp = GetStockPricesInput(code="27800")
        assert inp.code == "27800"

    def test_date_only(self):
        inp = GetStockPricesInput(date="20250101")
        assert inp.date == "20250101"

    def test_code_with_range(self):
        inp = GetStockPricesInput(
            code="27800", from_date="20250101", to_date="20250131"
        )
        assert inp.from_date == "20250101"
        assert inp.to_date == "20250131"

    def test_neither_code_nor_date_raises(self):
        with pytest.raises(ValidationError, match="code または date"):
            GetStockPricesInput()

    def test_neither_with_only_from_raises(self):
        with pytest.raises(ValidationError, match="code または date"):
            GetStockPricesInput(from_date="20250101")


class TestGetFinancialSummaryInput:
    def test_code_only(self):
        inp = GetFinancialSummaryInput(code="27800")
        assert inp.code == "27800"

    def test_neither_raises(self):
        with pytest.raises(ValidationError, match="code または date"):
            GetFinancialSummaryInput()
