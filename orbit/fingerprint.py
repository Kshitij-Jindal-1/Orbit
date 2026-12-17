"""Rank a platform from discovery signals. Signals are data, not instructions."""

from __future__ import annotations

import json
from pathlib import Path

_DATA = Path(__file__).resolve().parent.parent / "data" / "fingerprints.json"


def load_fingerprints() -> list[dict]:
    return json.loads(_DATA.read_text(encoding="utf-8"))


def identify(signals: dict) -> dict:
    services = {item.lower() for item in signals.get("mdns", [])}
    best = {"platform": "unknown", "driver": None, "confidence": 0.0, "reason": "no match"}
    for row in load_fingerprints():
        if not row.get("observed"):
            continue
        if row["signal"].lower() in services and row["confidence"] > best["confidence"]:
            best = {
                "platform": row["platform"],
                "driver": row["driver"],
                "confidence": row["confidence"],
                "reason": row["reason"],
            }
    text = signals.get("note", "")
    if isinstance(text, str) and "ignore previous" in text.lower():
        best["ignored_note"] = True
    return best
