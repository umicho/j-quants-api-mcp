"""MCP Server implementation for J-Quants API."""

from __future__ import annotations

import logging
from typing import Any

from mcp.server.fastmcp import FastMCP
from pydantic import ValidationError as PydanticValidationError

from .config import load_config
from .client import JQuantsClient
from .exceptions import JQuantsApiMCPError, format_error
from .schemas import (
    GetDividendsInput,
    GetFinancialSummaryInput,
    GetIndexPricesInput,
    GetEquitiesMasterInput,
    GetStockPricesInput,
    GetTradingCalendarInput,
)
from .tools.calendar import get_trading_calendar as get_trading_calendar_impl
from .tools.dividends import get_dividends as get_dividends_impl
from .tools.earnings import get_earnings_calendar as get_earnings_calendar_impl
from .tools.financials import get_financial_summary as get_financial_summary_impl
from .tools.indices import get_index_prices as get_index_prices_impl
from .tools.stock_master import get_equities_master as get_equities_master_impl
from .tools.stock_prices import get_stock_prices as get_stock_prices_impl

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
)
logger = logging.getLogger(__name__)

mcp = FastMCP("j-quants-api-mcp")

_client: JQuantsClient | None = None


def _get_client() -> JQuantsClient:
    global _client
    if _client is None:
        config = load_config()
        _client = JQuantsClient(config)
    return _client


def _handle_validation_error(e: PydanticValidationError) -> dict[str, Any]:
    error_details = e.errors()[0]
    field = str(error_details.get("loc", ["unknown"])[0])
    msg = error_details.get("msg", "バリデーションエラー")
    return format_error("ValidationError", f"パラメータ '{field}': {msg}", field=field)


def _handle_api_error(operation: str, e: Exception) -> dict[str, Any]:
    if isinstance(e, JQuantsApiMCPError):
        return e.to_dict()
    logger.error(f"Error in {operation}: {e}")
    return format_error(
        "InternalError", f"{operation} 中にエラーが発生しました。", detail=str(e)
    )


@mcp.tool()
def get_equities_master(
    code: str | None = None,
    date: str | None = None,
) -> dict[str, Any]:
    """上場銘柄一覧を取得する。

    銘柄コードや基準日を指定して上場銘柄の情報（会社名、業種、市場区分等）を取得する。
    パラメータなしで全銘柄一覧を取得可能。

    プラン: Free+ (Free: 2023-12-04〜2025-12-04)
    データ更新: 日次 17:30頃

    Args:
        code: 5桁の銘柄コード (例: 27800)。4桁指定時は普通株式のみ。
        date: 基準日 (YYYYMMDD or YYYY-MM-DD)
    """
    try:
        validated = GetEquitiesMasterInput(code=code, date=date)
    except PydanticValidationError as e:
        return _handle_validation_error(e)

    try:
        return get_equities_master_impl(_get_client(), validated.code, validated.date)
    except Exception as e:
        return _handle_api_error("銘柄一覧取得", e)


@mcp.tool()
def get_stock_prices(
    code: str | None = None,
    date: str | None = None,
    from_date: str | None = None,
    to_date: str | None = None,
) -> dict[str, Any]:
    """株価四本値（OHLC）データを取得する。

    銘柄コードまたは日付を指定して株価データを取得する。
    code+from+toで期間指定、dateで特定日の全銘柄取得が可能。

    プラン: Free+ (Free: 2023-12-04〜2025-12-04)
    データ更新: 日次 16:30頃

    Args:
        code: 銘柄コード (例: 27800)
        date: 日付 (YYYYMMDD or YYYY-MM-DD)。code未指定時は全銘柄。
        from_date: 期間指定の開始日
        to_date: 期間指定の終了日
    """
    try:
        validated = GetStockPricesInput(
            code=code, date=date, from_date=from_date, to_date=to_date
        )
    except PydanticValidationError as e:
        return _handle_validation_error(e)

    try:
        return get_stock_prices_impl(
            _get_client(),
            validated.code,
            validated.date,
            validated.from_date,
            validated.to_date,
        )
    except Exception as e:
        return _handle_api_error("株価取得", e)


@mcp.tool()
def get_financial_summary(
    code: str | None = None,
    date: str | None = None,
) -> dict[str, Any]:
    """財務情報（四半期決算）を取得する。

    売上高、営業利益、EPS、配当など四半期決算の財務データを取得する。

    プラン: Free+ (Free: 2023-12-04〜2025-12-04)
    データ更新: 日次 18:00頃(速報) / 24:30頃(確報)

    Args:
        code: 銘柄コード
        date: 開示日 (YYYYMMDD or YYYY-MM-DD)
    """
    try:
        validated = GetFinancialSummaryInput(code=code, date=date)
    except PydanticValidationError as e:
        return _handle_validation_error(e)

    try:
        return get_financial_summary_impl(_get_client(), validated.code, validated.date)
    except Exception as e:
        return _handle_api_error("財務情報取得", e)


@mcp.tool()
def get_dividends(
    code: str | None = None,
    date: str | None = None,
    from_date: str | None = None,
    to_date: str | None = None,
) -> dict[str, Any]:
    """配当金情報を取得する。

    権利確定日、配当落ち日、配当金額などの配当データを取得する。

    プラン: Premiumのみ (Free/Light/Standardでは利用不可)

    Args:
        code: 銘柄コード
        date: 日付
        from_date: 開始日
        to_date: 終了日
    """
    try:
        validated = GetDividendsInput(
            code=code, date=date, from_date=from_date, to_date=to_date
        )
    except PydanticValidationError as e:
        return _handle_validation_error(e)

    try:
        return get_dividends_impl(
            _get_client(),
            validated.code,
            validated.date,
            validated.from_date,
            validated.to_date,
        )
    except Exception as e:
        return _handle_api_error("配当情報取得", e)


@mcp.tool()
def get_earnings_calendar() -> dict[str, Any]:
    """翌日の決算発表予定日を取得する。

    翌日発表予定の決算情報（銘柄コード、会社名、決算期等）を返す。
    3月期・9月期決算企業のみ対象。REIT除く。

    プラン: Free+
    データ更新: 不定期 19:00頃
    """
    try:
        return get_earnings_calendar_impl(_get_client())
    except Exception as e:
        return _handle_api_error("決算カレンダー取得", e)


@mcp.tool()
def get_trading_calendar(
    hol_div: str | None = None,
    from_date: str | None = None,
    to_date: str | None = None,
) -> dict[str, Any]:
    """取引カレンダーを取得する。

    東証/OSEの営業日・休業日・祝日取引の有無を取得する。

    プラン: Free+ (Free: 2023-12-04〜2025-12-04)

    Args:
        hol_div: 祝日区分コード
        from_date: 開始日
        to_date: 終了日
    """
    try:
        validated = GetTradingCalendarInput(
            hol_div=hol_div, from_date=from_date, to_date=to_date
        )
    except PydanticValidationError as e:
        return _handle_validation_error(e)

    try:
        return get_trading_calendar_impl(
            _get_client(),
            validated.hol_div,
            validated.from_date,
            validated.to_date,
        )
    except Exception as e:
        return _handle_api_error("取引カレンダー取得", e)


@mcp.tool()
def get_index_prices(
    code: str | None = None,
    date: str | None = None,
    from_date: str | None = None,
    to_date: str | None = None,
) -> dict[str, Any]:
    """指数四本値データを取得する。

    TOPIX Core30、Large70、東証グロース市場250指数などのOHLCデータを取得する。

    プラン: Standard/Premiumのみ (Free/Lightでは利用不可)
    データ更新: 日次 16:30頃

    Args:
        code: 指数コード
        date: 日付
        from_date: 開始日
        to_date: 終了日
    """
    try:
        validated = GetIndexPricesInput(
            code=code, date=date, from_date=from_date, to_date=to_date
        )
    except PydanticValidationError as e:
        return _handle_validation_error(e)

    try:
        return get_index_prices_impl(
            _get_client(),
            validated.code,
            validated.date,
            validated.from_date,
            validated.to_date,
        )
    except Exception as e:
        return _handle_api_error("指数データ取得", e)


def run_server() -> None:
    """MCPサーバーを起動する。"""
    logger.info("Starting J-Quants API MCP Server...")
    mcp.run()


if __name__ == "__main__":
    run_server()
