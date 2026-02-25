"""Tool: get_earnings_calendar - 決算発表予定日取得。"""

from __future__ import annotations

import logging
from typing import Any

from ..client import JQuantsClient

logger = logging.getLogger(__name__)

PATH = "/equities/earnings-calendar"


def get_earnings_calendar(
    client: JQuantsClient,
) -> dict[str, Any]:
    data = client.get(PATH)

    return {
        "count": len(data),
        "data": data,
        "endpoint": PATH,
        "params": {},
    }
