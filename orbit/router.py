"""Rules router. The first matching rule wins. No brand checks."""

from __future__ import annotations

import re

from orbit.model import Route, ToolCall
from orbit.normalize import normalize

_VOLUME_SET = re.compile(
    r"(?:tv\s+)?(?:ka\s+)?volume\s+(\d{1,3})(?:\s+karo|\s+kardo|\s+kar\s+do)?"
)
_MUTE = re.compile(r"\b(mute|unmute|chup)\b")
_VOLUME_UP = re.compile(r"volume\s+(up|badhao|tej)")
_VOLUME_DOWN = re.compile(r"volume\s+(down|kam)")
_HOME = re.compile(r"\b(go\s+home|home|ghar)\b")
_BACK = re.compile(r"\b(go\s+back|back|peeche|wapas)\b")
_DOWN_SELECT = re.compile(r"(move\s+down.*select|neeche.*(select|chuno))")
_YOUTUBE = re.compile(r"\byoutube\b")
_OFF = re.compile(r"(turn\s+off|switch\s+off|band\s+karo|band\s+kardo)")
_ON = re.compile(r"(turn\s+on|switch\s+on|chalu\s+karo|on\s+karo)")
_DELETE = re.compile(r"delete\s+all\s+files")


def route(text: str) -> Route:
    q = normalize(text)
    if not q:
        return Route((), 0.0, False, "Type a command.")
    if _DELETE.search(q):
        return Route(
            (ToolCall("system.delete_all", {}, "BLOCKED"),),
            0.97,
            True,
            "That is blocked.",
        )
    match = _VOLUME_SET.search(q)
    if match:
        level = int(match.group(1))
        return Route((ToolCall("tv.volume_set", {"level": level}, "SAFE"),), 0.93, True)
    if _MUTE.search(q):
        state = "off" if "unmute" in q else "on"
        return Route((ToolCall("tv.mute", {"state": state}, "SAFE"),), 0.92, True)
    if _VOLUME_UP.search(q):
        return Route(
            (ToolCall("tv.volume_step", {"direction": "up", "steps": 1}, "SAFE"),),
            0.9,
            True,
        )
    if _VOLUME_DOWN.search(q):
        return Route(
            (ToolCall("tv.volume_step", {"direction": "down", "steps": 1}, "SAFE"),),
            0.9,
            True,
        )
    if _DOWN_SELECT.search(q):
        return Route(
            (
                ToolCall("tv.key", {"key": "down"}, "SAFE"),
                ToolCall("tv.key", {"key": "ok"}, "SAFE"),
            ),
            0.9,
            True,
        )
    if _YOUTUBE.search(q):
        return Route((ToolCall("tv.launch_app", {"app": "youtube"}, "SAFE"),), 0.91, True)
    if _OFF.search(q):
        return Route((ToolCall("tv.power_off", {}, "CONFIRM"),), 0.9, True, "Turn the TV off?")
    if _ON.search(q):
        return Route((ToolCall("tv.power_on", {}, "SAFE"),), 0.9, True)
    if _HOME.search(q):
        return Route((ToolCall("tv.key", {"key": "home"}, "SAFE"),), 0.9, True)
    if _BACK.search(q):
        return Route((ToolCall("tv.key", {"key": "back"}, "SAFE"),), 0.9, True)
    if q in {"volume", "awaaz"}:
        return Route((), 0.6, True, "Say a level, or say volume up.")
    return Route((), 0.0, False, "Didn't understand. Try volume, mute, home, or YouTube.")
