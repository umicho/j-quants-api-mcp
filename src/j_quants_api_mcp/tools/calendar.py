"""Tool: get_trading_calendar - 取引カレンダー取得。"""

from __future__ import annotations

import logging
from typing import Any

from ..client import JQuantsClient

logger = logging.getLogger(__name__)

PATH = "/markets/calendar"


def get_trading_calendar(
    client: JQuantsClient,
    hol_div: str | None = None,
    from_date: str | None = None,
    to_date: str | None = None,
) -> dict[str, Any]:
    params: dict[str, str] = {}
    if hol_div:
        params["hol_div"] = hol_div
    if from_date:
        params["from"] = from_date
    if to_date:
        params["to"] = to_date

    data = client.get(PATH, params or None)

    return {
        "count": len(data),
        "data": data,
        "endpoint": PATH,
        "params": params,
    }
