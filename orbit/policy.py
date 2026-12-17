"""Gate every call. BLOCKED never runs. CONFIRM waits for the phone."""

from __future__ import annotations

from dataclasses import dataclass

from orbit.model import Route


@dataclass(frozen=True)
class Decision:
    action: str  # execute, confirm, block, clarify
    message: str


def decide(found: Route, confirmed: bool) -> Decision:
    if not found.understood or not found.calls:
        if found.confidence >= 0.5:
            return Decision("clarify", found.prompt or "Say a little more.")
        return Decision("clarify", found.prompt or "Didn't understand.")
    if any(call.risk == "BLOCKED" for call in found.calls):
        return Decision("block", "Blocked. Nothing was sent.")
    if found.confidence < 0.85 or any(call.risk == "CONFIRM" for call in found.calls):
        if not confirmed:
            return Decision("confirm", found.prompt or "Send this?")
    return Decision("execute", "Sending.")
