"""Tool: get_equities_master - 上場銘柄一覧取得。"""

from __future__ import annotations

import logging
from typing import Any

from ..client import JQuantsClient

logger = logging.getLogger(__name__)

PATH = "/equities/master"


def get_equities_master(
    client: JQuantsClient,
    code: str | None = None,
    date: str | None = None,
) -> dict[str, Any]:
    params: dict[str, str] = {}
    if code:
        params["code"] = code
    if date:
        params["date"] = date

    data = client.get(PATH, params or None)

    return {
        "count": len(data),
        "data": data,
        "endpoint": PATH,
        "params": params,
    }
