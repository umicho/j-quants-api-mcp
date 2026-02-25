"""Tool: get_stock_prices - 株価四本値取得。"""

from __future__ import annotations

import logging
from typing import Any

from ..client import JQuantsClient

logger = logging.getLogger(__name__)

PATH = "/equities/bars/daily"


def get_stock_prices(
    client: JQuantsClient,
    code: str | None = None,
    date: str | None = None,
    from_date: str | None = None,
    to_date: str | None = None,
) -> dict[str, Any]:
    params: dict[str, str] = {}
    if code:
        params["code"] = code
    if date:
        params["date"] = date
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
