"""Append-only log. Secrets in the text are redacted before they are stored."""

from __future__ import annotations

import re
from dataclasses import dataclass

_SECRET = re.compile(
    r"(?i)\b(token|password|secret|code)\s*[:=]\s*\S+"
)


def redact(text: str) -> str:
    return _SECRET.sub(lambda match: f"{match.group(1)}=[redacted]", text)


@dataclass
class AuditEntry:
    text: str
    tool: str
    outcome: str
    transport: str
    detail: str


class AuditLog:
    def __init__(self) -> None:
        self._rows: list[AuditEntry] = []

    def add(self, text: str, tool: str, outcome: str, transport: str, detail: str) -> None:
        self._rows.append(
            AuditEntry(redact(text), tool, outcome, transport, redact(detail))
        )

    def rows(self) -> list[dict[str, str]]:
        return [entry.__dict__.copy() for entry in self._rows]

    def contains_raw(self, secret: str) -> bool:
        blob = " ".join(
            f"{entry.text} {entry.detail} {entry.tool}" for entry in self._rows
        )
        return secret in blob
