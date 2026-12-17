"""App launch ids. Unverified rows are refused."""

from __future__ import annotations

import json
from pathlib import Path

_DATA = Path(__file__).resolve().parent.parent / "data" / "app_catalog.json"


def launch_link(app: str, platform: str) -> tuple[str | None, str]:
    catalog = json.loads(_DATA.read_text(encoding="utf-8"))
    row = catalog.get(app, {}).get(platform)
    if not row:
        return None, "This app is not in the catalog."
    if not row.get("verified"):
        return None, "This launch link is not verified, so it was not sent."
    return row["app_link"], ""
