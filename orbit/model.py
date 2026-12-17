"""Shared types. No brand names."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Literal

Risk = Literal["SAFE", "CONFIRM", "BLOCKED"]
Level = Literal["NATIVE", "EMULATED", "UNSUPPORTED"]


@dataclass(frozen=True)
class ToolCall:
    name: str
    args: dict[str, Any] = field(default_factory=dict)
    risk: Risk = "SAFE"


@dataclass(frozen=True)
class Route:
    calls: tuple[ToolCall, ...]
    confidence: float
    understood: bool
    prompt: str = ""


@dataclass(frozen=True)
class ToolResult:
    ok: bool
    code: str
    message: str
    retryable: bool = False
    data: dict[str, Any] | None = None


@dataclass(frozen=True)
class Capability:
    name: str
    level: Level
    feedback: bool
    notes: str


@dataclass
class TvState:
    power: bool
    volume: int
    muted: bool
    app: str
    keys: list[str] = field(default_factory=list)

    def snapshot(self) -> dict[str, Any]:
        return {
            "power": self.power,
            "volume": self.volume,
            "muted": self.muted,
            "app": self.app,
            "last_key": self.keys[-1] if self.keys else None,
        }
