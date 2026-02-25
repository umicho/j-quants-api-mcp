"""Pydantic schemas for tool input validation."""

from __future__ import annotations

from pydantic import BaseModel, Field, model_validator


class GetEquitiesMasterInput(BaseModel):
    """get_equities_master の入力スキーマ。"""

    code: str | None = Field(None, description="5桁の銘柄コード (例: 27800)")
    date: str | None = Field(None, description="基準日 (YYYYMMDD or YYYY-MM-DD)")


class GetStockPricesInput(BaseModel):
    """get_stock_prices の入力スキーマ。"""

    code: str | None = Field(None, description="銘柄コード")
    date: str | None = Field(None, description="日付 (YYYYMMDD or YYYY-MM-DD)")
    from_date: str | None = Field(None, description="開始日")
    to_date: str | None = Field(None, description="終了日")

    @model_validator(mode="after")
    def code_or_date_required(self) -> GetStockPricesInput:
        if not self.code and not self.date:
            raise ValueError("code または date のいずれかは必須です")
        return self


class GetFinancialSummaryInput(BaseModel):
    """get_financial_summary の入力スキーマ。"""

    code: str | None = Field(None, description="銘柄コード")
    date: str | None = Field(None, description="開示日 (YYYYMMDD or YYYY-MM-DD)")

    @model_validator(mode="after")
    def code_or_date_required(self) -> GetFinancialSummaryInput:
        if not self.code and not self.date:
            raise ValueError("code または date のいずれかは必須です")
        return self


class GetDividendsInput(BaseModel):
    """get_dividends の入力スキーマ。"""

    code: str | None = Field(None, description="銘柄コード")
    date: str | None = Field(None, description="日付")
    from_date: str | None = Field(None, description="開始日")
    to_date: str | None = Field(None, description="終了日")


class GetEarningsCalendarInput(BaseModel):
    """get_earnings_calendar の入力スキーマ。パラメータなし。"""


class GetTradingCalendarInput(BaseModel):
    """get_trading_calendar の入力スキーマ。"""

    hol_div: str | None = Field(None, description="祝日区分コード")
    from_date: str | None = Field(None, description="開始日")
    to_date: str | None = Field(None, description="終了日")


class GetIndexPricesInput(BaseModel):
    """get_index_prices の入力スキーマ。"""

    code: str | None = Field(None, description="指数コード")
    date: str | None = Field(None, description="日付")
    from_date: str | None = Field(None, description="開始日")
    to_date: str | None = Field(None, description="終了日")
