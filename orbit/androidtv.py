"""Android TV remote behavior, checked against androidtvremote2 0.3.3.

The live session sends RemoteKeyInject and RemoteAppLinkLaunchRequest.
The TV reports volume with RemoteSetVolumeLevel. There is no client field
for an absolute level. Volume-set is therefore emulated with volume keys
until the reported level matches.

Key codes are the enum values in remotemessage.proto from that release:
https://github.com/tronikos/androidtvremote2/blob/v0.3.3/src/androidtvremote2/remotemessage.proto
"""

from __future__ import annotations

import json
from pathlib import Path

from orbit.catalog import launch_link
from orbit.model import Capability, ToolCall, ToolResult, TvState

_KEYS = json.loads(
    (Path(__file__).resolve().parent.parent / "data" / "keymap.json").read_text(
        encoding="utf-8"
    )
)["androidtv"]


class AndroidTvLink:
    """What the driver is allowed to do on the wire. Tests use the in-process link."""

    def key(self, code_name: str) -> None:
        raise NotImplementedError

    def app_link(self, url: str) -> str:
        raise NotImplementedError

    def state(self) -> TvState:
        raise NotImplementedError


class InProcessAndroidTv(AndroidTvLink):
    """A set that steps volume by a fixed amount and reports the result.

    volume_step is 5, matching a TV that will not land on every integer.
    """

    def __init__(self, step: int = 5) -> None:
        self.step = step
        self._state = TvState(power=True, volume=10, muted=False, app="home")
        self.paired = False
        self.code = "4F91C2"
        self.identity = "gti-fake-android-tv"
        self.address = "192.168.1.40"

    def key(self, code_name: str) -> None:
        if not self.paired:
            raise PermissionError("not paired")
        self._state.keys.append(code_name)
        if code_name == "KEYCODE_POWER":
            self._state.power = not self._state.power
            return
        if not self._state.power:
            return
        if code_name == "KEYCODE_VOLUME_UP":
            self._state.muted = False
            self._state.volume = min(100, self._state.volume + self.step)
        elif code_name == "KEYCODE_VOLUME_DOWN":
            self._state.volume = max(0, self._state.volume - self.step)
        elif code_name == "KEYCODE_VOLUME_MUTE":
            self._state.muted = not self._state.muted
        elif code_name == "KEYCODE_HOME":
            self._state.app = "home"

    def app_link(self, url: str) -> str:
        if not self.paired:
            raise PermissionError("not paired")
        if not self._state.power:
            return ""
        if url == "https://www.youtube.com":
            self._state.app = "youtube"
            return "youtube"
        return ""

    def state(self) -> TvState:
        return self._state

    def accept_code(self, typed: str) -> bool:
        if typed.strip().upper() == self.code:
            self.paired = True
            return True
        return False

    def move_address(self, address: str) -> None:
        self.address = address


class AndroidTvDriver:
    id = "androidtv_remote"
    platform = "ANDROID_TV"

    def __init__(self, link: AndroidTvLink) -> None:
        self.link = link

    def capabilities(self) -> list[Capability]:
        probe = self.link.state()
        feedback = probe.volume is not None
        return [
            Capability("tv.key", "NATIVE", True, "RemoteKeyInject"),
            Capability(
                "tv.volume_step",
                "NATIVE",
                feedback,
                "KEYCODE_VOLUME_UP and KEYCODE_VOLUME_DOWN",
            ),
            Capability(
                "tv.volume_set",
                "EMULATED",
                feedback,
                "No absolute volume field. Steps until the TV reports the level.",
            ),
            Capability("tv.mute", "NATIVE", feedback, "KEYCODE_VOLUME_MUTE"),
            Capability(
                "tv.launch_app",
                "NATIVE",
                True,
                "RemoteAppLinkLaunchRequest. Verified only for catalog rows marked verified.",
            ),
            Capability(
                "tv.power_on",
                "EMULATED",
                True,
                "This fake answers KEYCODE_POWER. Many real sets cannot wake over the network.",
            ),
            Capability("tv.power_off", "NATIVE", True, "KEYCODE_POWER while the session is up."),
            Capability("tv.get_state", "NATIVE", True, "Volume, power, and current app are reported."),
        ]

    def invoke(self, call: ToolCall) -> ToolResult:
        try:
            if (
                call.name not in {"tv.power_on", "tv.power_off", "tv.get_state"}
                and not self.link.state().power
            ):
                return ToolResult(
                    False,
                    "powered_off",
                    "The TV is off, so that was not sent.",
                    data=self.link.state().snapshot(),
                )
            if call.name == "tv.key":
                return self._key(str(call.args["key"]))
            if call.name == "tv.volume_step":
                return self._step(str(call.args["direction"]), int(call.args.get("steps", 1)))
            if call.name == "tv.volume_set":
                return self._set_volume(int(call.args["level"]))
            if call.name == "tv.mute":
                return self._mute(str(call.args.get("state", "on")))
            if call.name == "tv.launch_app":
                return self._launch(str(call.args["app"]))
            if call.name == "tv.power_on":
                return self._power(True)
            if call.name == "tv.power_off":
                return self._power(False)
            if call.name == "tv.get_state":
                return ToolResult(True, "ok", "State read.", data=self.link.state().snapshot())
        except PermissionError:
            return ToolResult(False, "not_paired", "Pair this TV first.", retryable=False)
        except KeyError as exc:
            return ToolResult(False, "bad_args", f"Missing {exc}.", retryable=False)
        return ToolResult(False, "unsupported", f"{call.name} is not supported on this TV.")

    def _key(self, name: str) -> ToolResult:
        code = _KEYS.get(name)
        if not code:
            return ToolResult(False, "unsupported", f"No key '{name}' on this TV.")
        if code != "KEYCODE_POWER" and not self.link.state().power:
            return ToolResult(
                False,
                "powered_off",
                "The TV is off, so that key was not sent.",
                data=self.link.state().snapshot(),
            )
        self.link.key(code)
        return ToolResult(True, "ok", f"Sent {code}.", data=self.link.state().snapshot())

    def _step(self, direction: str, steps: int) -> ToolResult:
        code = "KEYCODE_VOLUME_UP" if direction == "up" else "KEYCODE_VOLUME_DOWN"
        for _ in range(max(1, steps)):
            self.link.key(code)
        return ToolResult(True, "ok", "Volume stepped.", data=self.link.state().snapshot())

    def _set_volume(self, level: int) -> ToolResult:
        if not 0 <= level <= 100:
            return ToolResult(False, "bad_args", "Volume must be 0 to 100.")
        if self.link.state().muted and self.link.state().volume != level:
            self.link.key("KEYCODE_VOLUME_MUTE")
        for _ in range(40):
            now = self.link.state().volume
            if now == level and not self.link.state().muted:
                return ToolResult(
                    True,
                    "ok",
                    f"Volume is {level}, reached with volume keys.",
                    data=self.link.state().snapshot(),
                )
            if now < level:
                before = now
                self.link.key("KEYCODE_VOLUME_UP")
            else:
                before = now
                self.link.key("KEYCODE_VOLUME_DOWN")
            if self.link.state().volume == before:
                break
        return ToolResult(
            False,
            "volume_step",
            f"This TV changes volume in steps and cannot land on {level}. It is at {self.link.state().volume}.",
            retryable=False,
            data=self.link.state().snapshot(),
        )

    def _mute(self, state: str) -> ToolResult:
        want = state == "on"
        if self.link.state().muted != want:
            self.link.key("KEYCODE_VOLUME_MUTE")
        return ToolResult(True, "ok", "Mute updated.", data=self.link.state().snapshot())

    def _launch(self, app: str) -> ToolResult:
        url, reason = launch_link(app, "androidtv")
        if not url:
            return ToolResult(False, "unverified_app", reason)
        opened = self.link.app_link(url)
        if not opened:
            return ToolResult(
                False,
                "app_not_opened",
                "The TV did not open that link.",
                retryable=True,
            )
        return ToolResult(True, "ok", f"Opened {opened}.", data=self.link.state().snapshot())

    def _power(self, on: bool) -> ToolResult:
        if self.link.state().power != on:
            self.link.key("KEYCODE_POWER")
        if self.link.state().power != on:
            return ToolResult(False, "power_failed", "The TV did not change power.", retryable=True)
        return ToolResult(True, "ok", "Power updated.", data=self.link.state().snapshot())
