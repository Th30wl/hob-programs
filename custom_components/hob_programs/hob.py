"""Talks to the hob through the connection the Home Connect Local integration holds.

What this hob needs (see PR 558 of homeconnect_local_hass):
* A program is *selected*, never started. The hob then blinks its play button and only a
  tap on the glass starts the heating. That is a safety feature. This module never sends a
  start and never sends a Bluetooth presence token.
* Switching on, and even stopping, also wait for a tap on the glass (tested on the hob on
  2026-12-27). So this module offers neither: a remote stop that does not stop is worse than
  none. A program sent while the hob is off waits here until someone turns the hob on.
* For some seconds after a touch on the glass the hob refuses remote requests (400). Its
  SelectedProgram is not writable then, so sending waits for that.
* Zone, level and duration must always be sent together. Otherwise the hob drops the
  selection, or reuses the level of the previous dish.
"""

from __future__ import annotations

import asyncio
import logging
import math
import time
from typing import TYPE_CHECKING, Any

from homeassistant.exceptions import HomeAssistantError, ServiceValidationError
from homeassistant.util import dt as dt_util
from homeconnect_websocket.entities import Access
from homeconnect_websocket.errors import (
    AccessError,
    CodeResponsError,
    HomeConnectError,
    NotConnectedError,
)

from .const import (
    DISH_PREFIX,
    DISHES,
    JOINED_LEFT,
    LEFT_HALVES,
    POWER_PROGRAM,
    SENSOR_PROGRAM,
    SENSOR_ZONES,
    SOURCE_DOMAIN,
    ZONES,
)
from .texts import DISH_NAMES, MESSAGES, ZONE_NAMES

if TYPE_CHECKING:
    from homeassistant.core import HomeAssistant
    from homeconnect_websocket import HomeAppliance

_LOGGER = logging.getLogger(__name__)

OPT_ZONE = "Cooking.Hob.Option.ZoneSelector"
OPT_POWER = "Cooking.Hob.Option.PowerLevel"
OPT_FRYING = "Cooking.Hob.Option.FryingSensorLevel"
OPT_JOIN = "Cooking.Hob.Option.JoinZone"
OPT_DURATION = "BSH.Common.Option.Duration"
POWER_STATE = "BSH.Common.Setting.PowerState"
OPERATION_STATE = "BSH.Common.Status.OperationState"
CHILD_LOCK = "BSH.Common.Setting.ChildLock"
CONFIRM_EVENT = "Cooking.Common.Event.ConfirmActionAtAppliance"
SELECTED = "BSH.Common.Root.SelectedProgram"

TURN_ON_TIMEOUT = 120
ERROR_SHOWN = 30
ACCEPT_TIMEOUT = 4
CONFIRM_TIMEOUT = 60
LOCAL_CONTROL_TIMEOUT = 20
UNSEEN_TIMEOUT = 45
PENDING_GRACE = 4
RECONNECT_SETTLE = 3
# The hob said no, or the message never left.
REFUSALS = (CodeResponsError, AccessError, NotConnectedError)
# Also covers a lost reply, where the hob may have acted on the message.
IO_ERRORS = (HomeConnectError, TimeoutError, OSError)


class Hob:
    """The hob."""

    def __init__(self, hass: HomeAssistant, language: str) -> None:
        self._language = language
        self._timers: dict[int, dict[str, Any]] = {}
        self._hass = hass
        self._lock = asyncio.Lock()
        self._pending: dict[str, Any] | None = None
        self._queued: dict[str, Any] | None = None
        self._waiter: asyncio.Task[None] | None = None
        self._error: tuple[str, float] | None = None
        self._connected_since: float | None = None

    def _text(self, key: str, **values: Any) -> str:
        return MESSAGES[self._language][key].format(**values)

    # ---- reading ---------------------------------------------------------

    def _appliance(self) -> HomeAppliance | None:
        """Find the hob each time, so a reload of the other integration is harmless."""
        for entry in self._hass.config_entries.async_loaded_entries(SOURCE_DOMAIN):
            appliance = entry.runtime_data.appliance
            if OPT_ZONE in appliance.entities and POWER_PROGRAM in appliance.programs:
                return appliance if self._has_values(appliance) else None
        self._connected_since = None
        return None

    def _has_values(self, appliance: HomeAppliance) -> bool:
        """Connected, and the values are the hob's own rather than defaults or old ones."""
        if not appliance.session.connected:
            self._connected_since = None
            return False
        now = time.monotonic()
        if self._connected_since is None:
            self._connected_since = now
        # OperationState has no default, so it is empty until the hob has reported.
        return (
            now - self._connected_since >= RECONNECT_SETTLE
            and _raw(appliance, OPERATION_STATE) is not None
        )

    @staticmethod
    def _value(appliance: HomeAppliance, name: str) -> Any:
        entity = appliance.entities.get(name)
        return None if entity is None else entity.value

    def _zone_value(self, appliance: HomeAppliance, zone: int, name: str) -> Any:
        return self._value(appliance, f"Cooking.Hob.Status.Zone.{zone}.{name}")

    def _zone_state(self, appliance: HomeAppliance, zone: int) -> str:
        return str(self._zone_value(appliance, zone, "State")).lower()

    @staticmethod
    def _program_key(appliance: HomeAppliance, uid: Any) -> str | None:
        """Turn a program uid into our key."""
        entity = appliance.entities_uid.get(uid) if uid else None
        if entity is None:
            return None
        if entity.name == POWER_PROGRAM:
            return "power"
        if entity.name == SENSOR_PROGRAM:
            return "sensor"
        return entity.name.rsplit(".", 1)[-1].lower()

    def snapshot(self) -> dict[str, Any] | None:
        """Everything the dashboard shows, or None while the hob is unreachable."""
        appliance = self._appliance()
        if appliance is None:
            return None
        self._expire_pending(appliance)
        pending = self._queued or self._pending or self._pending_from_hob(appliance)

        zones: dict[str, dict[str, Any]] = {}
        for zone in ZONES:
            key = self._program_key(appliance, self._zone_value(appliance, zone, "ActiveProgram"))
            remaining = self._zone_value(appliance, zone, "RemainingProgramTime") or 0
            zones[str(zone)] = {
                "state": self._zone_state(appliance, zone),
                "power": str(self._zone_value(appliance, zone, "PowerLevel") or "Off").lower(),
                "target": _degrees(self._zone_value(appliance, zone, "FryingSensorLevel")),
                "temperature": self._zone_value(appliance, zone, "CurrentTemperature") or None,
                "heatup": self._zone_value(appliance, zone, "HeatupProgress") or None,
                "minutes_left": math.ceil(remaining / 60) if remaining else None,
                "timer": self._timer(appliance, zone, remaining),
                "program": key,
                "label": DISH_NAMES[self._language].get(key),
            }

        operation = str(self._value(appliance, OPERATION_STATE)).lower()
        is_off = str(self._value(appliance, POWER_STATE)).lower() == "off"
        if self._queued:
            state = "turn_on" if is_off else "waiting"
        elif pending:
            state = "waiting"
        elif any(zone["state"] == "active" for zone in zones.values()):
            state = "cooking"
        elif is_off and operation == "inactive":
            state = "off"
        else:
            state = "ready"
        return {
            "state": state,
            "zones": zones,
            "pending": {
                k: pending[k] for k in ("program", "label", "zone", "minutes", "level", "seen")
            }
            if pending
            else None,
            "error": self._error[0]
            if self._error and time.monotonic() - self._error[1] < ERROR_SHOWN
            else None,
            "child_lock": bool(self._value(appliance, CHILD_LOCK)),
        }

    def _timer(self, appliance: HomeAppliance, zone: int, remaining: int) -> dict[str, Any] | None:
        """Seconds left, whether they count down, and since when this value holds.

        The hob reports every five seconds. With this, a dashboard can count in between.
        """
        if not remaining:
            self._timers.pop(zone, None)
            return None
        counting = bool(self._zone_value(appliance, zone, "RemainingProgramTime.AutoCounting"))
        timer = self._timers.get(zone)
        if timer is None or (timer["seconds"], timer["counting"]) != (remaining, counting):
            timer = {
                "seconds": int(remaining),
                "counting": counting,
                "since": dt_util.utcnow().isoformat(),
            }
            self._timers[zone] = timer
        return timer

    def _hob_shows_selection(self, appliance: HomeAppliance, pending: dict[str, Any]) -> bool:
        uid = pending["uid"]
        confirm = str(self._value(appliance, CONFIRM_EVENT)).lower() == "present"
        if pending["changes"]:
            # The running program may be the same one, so only the question itself counts.
            return confirm
        return (
            _raw(appliance, SELECTED) == uid
            or _raw(appliance, f"Cooking.Hob.Status.Zone.{pending['zone']}.SelectedProgram") == uid
            or confirm
        )

    def _expire_pending(self, appliance: HomeAppliance) -> None:
        """Stop saying "confirm on the hob" once that is no longer true."""
        pending = self._pending
        if pending is None:
            return
        age = time.monotonic() - pending["since"]
        if self._hob_shows_selection(appliance, pending):
            pending["seen"] = True
            gone = False
        else:
            gone = pending["seen"] and (pending["changes"] or age > PENDING_GRACE)
        if (
            gone
            or (not pending["seen"] and age > UNSEEN_TIMEOUT)
            or (not pending["changes"] and self._zone_state(appliance, pending["zone"]) == "active")
            or str(self._value(appliance, POWER_STATE)).lower() == "off"
        ):
            self._pending = None

    def _pending_from_hob(self, appliance: HomeAppliance) -> dict[str, Any] | None:
        """A selection the hob still waits for, for example after a restart."""
        uid = _raw(appliance, SELECTED)
        # While a zone cooks, the hob also asks to confirm other things, such as a stop.
        if self._cooking(appliance):
            return None
        if not uid or str(self._value(appliance, CONFIRM_EVENT)).lower() != "present":
            return None
        key = self._program_key(appliance, uid)
        return {
            "program": key,
            "label": DISH_NAMES[self._language].get(key),
            "zone": _raw(appliance, OPT_ZONE),
            "minutes": 0,
            "level": None,
            "seen": True,
        }

    def _cooking(self, appliance: HomeAppliance) -> bool:
        return any(self._zone_state(appliance, zone) == "active" for zone in ZONES)

    # ---- sending ---------------------------------------------------------

    async def send(self, program: str, zone: int, minutes: int, level: str | None) -> None:
        """Send a program now, or as soon as someone turns the hob on.

        The hob starts it only after a tap on the glass.
        """
        self.stop_waiting()
        self._error = None
        appliance = self._require()
        asked = program
        if program == "keep":
            program, level = self._running_on_the_left(appliance)
        name, level_option, level_raw, label = self._resolve(appliance, program, level)
        if bool(self._value(appliance, CHILD_LOCK)):
            raise ServiceValidationError(self._text("child_lock"))
        if level_option == OPT_FRYING and zone not in SENSOR_ZONES:
            raise ServiceValidationError(
                self._text("no_sensor")
            )
        job = {
            "uid": appliance.programs[name].uid,
            "name": name,
            "option": level_option,
            "raw": level_raw,
            "program": program,
            "program_was": asked,
            "label": label,
            "zone": zone,
            "minutes": minutes,
            "level": level,
            "seen": False,
        }
        self._queued = job
        if self._is_on():
            try:
                await self._transmit(job)
            finally:
                if self._queued is job:
                    self._queued = None
            return
        self._waiter = self._hass.async_create_background_task(
            self._send_when_on(job), "hob_programs waits for the hob"
        )

    def stop_waiting(self) -> None:
        """Forget a program that waits for the hob to be turned on."""
        if self._waiter is not None:
            self._waiter.cancel()
        self._waiter = self._queued = None

    def _is_on(self) -> bool:
        appliance = self._appliance()
        return (
            appliance is not None
            and str(self._value(appliance, POWER_STATE)).lower() == "on"
            and str(self._value(appliance, OPERATION_STATE)).lower() != "inactive"
        )

    async def _send_when_on(self, job: dict[str, Any]) -> None:
        try:
            if not await _wait_for(self._is_on, TURN_ON_TIMEOUT):
                return
            await self._transmit(job)
        except HomeAssistantError as exc:
            self._error = (str(exc), time.monotonic())
        finally:
            if self._queued is job:
                self._queued = None

    async def _transmit(self, job: dict[str, Any]) -> None:
        async with self._lock:
            appliance = self._require()
            if not await _wait_for(lambda: self._accepts_remote(appliance), LOCAL_CONTROL_TIMEOUT):
                raise HomeAssistantError(self._text("glass_in_use"))
            if self._queued is not job:
                return  # a newer choice replaced this one while waiting
            zone, join, source = self._plan_zone(
                appliance, job["zone"], job["program_was"] == "keep"
            )
            if join is False and source is None:
                await self._split_idle(appliance)
                join = None
            changes = source is not None
            seconds = job["minutes"] * 60
            if changes and not seconds:
                # A new level must not silently drop the timer that is running.
                left = self._zone_value(appliance, source, "RemainingProgramTime")
                seconds = int(left or 0)
            options = {
                appliance.entities[OPT_ZONE].uid: zone,
                appliance.entities[job["option"]].uid: job["raw"],
                appliance.entities[OPT_DURATION].uid: seconds,
            }
            name = job["name"]
            pending = {
                **job,
                "zone": zone,
                "minutes": math.ceil(seconds / 60),
                "changes": changes,
                "since": time.monotonic(),
            }
            _LOGGER.debug("Selecting %s with %s", name, options)
            attempts = [options]
            if join is not None and OPT_JOIN in appliance.entities:
                attempts.insert(0, {**options, appliance.entities[OPT_JOIN].uid: join})
            if job["program_was"] == "keep" and join is False:
                # Splitting while it cooks: the hob ignores the zone of one half here. Asked for
                # the joined zone without JoinZone, it splits and both halves go on as they were.
                attempts = [{**attempts[0], appliance.entities[OPT_ZONE].uid: JOINED_LEFT}]
            try:
                for attempt in attempts:
                    try:
                        await appliance.programs[name].select(attempt, override_options=True)
                        break
                    except CodeResponsError as exc:
                        if attempt is attempts[-1]:
                            raise
                        _LOGGER.warning("The hob refused %s (%s), trying without join", attempt, exc)
            except REFUSALS as exc:
                _LOGGER.warning("The hob refused %s on zone %s: %s", name, zone, exc)
                raise HomeAssistantError(self._text("refused", error=exc)) from exc
            except IO_ERRORS as exc:
                _LOGGER.warning("No answer from the hob for %s on zone %s: %r", name, zone, exc)
                self._pending = pending
                raise HomeAssistantError(
                    self._text("no_answer")
                ) from exc
            self._pending = pending
            if self._queued is job:
                self._queued = None

        # Outside the lock, so the next program does not wait for this.
        if not await _wait_for(
            lambda: (
                self._pending is not pending
                or self._hob_shows_selection(appliance, pending)
                or (not changes and self._zone_state(appliance, zone) == "active")
            ),
            ACCEPT_TIMEOUT,
        ):
            _LOGGER.warning("The hob did not report the selection of %s", name)
        elif self._hob_shows_selection(appliance, pending):
            pending["seen"] = True  # a quick tap can come before the next snapshot

    def _require(self) -> HomeAppliance:
        appliance = self._appliance()
        if appliance is None:
            raise HomeAssistantError(self._text("not_connected"))
        return appliance

    def _resolve(
        self, appliance: HomeAppliance, program: str, level: str | None
    ) -> tuple[str, str, int, str | None]:
        """Return program name, level option, raw level and label."""
        label = None
        if program == "power":
            name, option = POWER_PROGRAM, OPT_POWER
        elif program == "sensor":
            name, option = SENSOR_PROGRAM, OPT_FRYING
        elif program in DISHES:
            option = OPT_FRYING
            label = DISH_NAMES[self._language][program]
            level = level or str(DISHES[program])
            name = next(
                (n for n in appliance.programs if n.lower() == (DISH_PREFIX + program).lower()), ""
            )
        else:
            raise ServiceValidationError(self._text("unknown_program", program=program))
        if name not in appliance.programs:
            raise ServiceValidationError(self._text("no_such_program"))

        wanted = str(level or "").lower().removesuffix("dc")
        for raw, text in (appliance.entities[option].enum or {}).items():
            if raw and str(text).lower().removesuffix("dc") == wanted:
                return name, option, int(raw), label
        raise ServiceValidationError(self._text("unknown_level", level=level))

    async def _split_idle(self, appliance: HomeAppliance) -> None:
        """Split joined zones that are off.

        A program for one half with JoinZone false is confirmed but ignored by the hob, so
        JoinZone is written on its own first.
        """

        def is_split() -> bool:
            return self._zone_state(appliance, JOINED_LEFT) == "notselectable"

        def asks() -> bool:
            return str(self._value(appliance, CONFIRM_EVENT)).lower() == "present"

        try:
            await appliance.entities[OPT_JOIN].set_value(False)
        except (*IO_ERRORS, KeyError) as exc:
            _LOGGER.warning("The hob refused to split the left zones: %r", exc)
        else:
            if await _wait_for(lambda: is_split() or asks(), ACCEPT_TIMEOUT) and not is_split():
                await _wait_for(lambda: is_split() or not asks(), CONFIRM_TIMEOUT)
                await _wait_for(is_split, 2)
        if not is_split():
            raise HomeAssistantError(
                self._text("split_on_glass")
            )

    @staticmethod
    def _accepts_remote(appliance: HomeAppliance) -> bool:
        selected = appliance.selected_program_entity
        return selected is None or selected.access in (Access.READ_WRITE, Access.WRITE_ONLY)

    def _running_on_the_left(self, appliance: HomeAppliance) -> tuple[str, str]:
        """Program and level of the left side, to join or split it while it cooks."""
        for zone in (JOINED_LEFT, *LEFT_HALVES):
            if self._zone_state(appliance, zone) != "active":
                continue
            key = self._program_key(appliance, self._zone_value(appliance, zone, "ActiveProgram"))
            sensor = _degrees(self._zone_value(appliance, zone, "FryingSensorLevel"))
            if sensor:
                return (key if key in DISHES else "sensor"), str(sensor)
            return "power", str(self._zone_value(appliance, zone, "PowerLevel")).lower()
        raise ServiceValidationError(self._text("left_is_off"))

    def _plan_zone(
        self, appliance: HomeAppliance, zone: int, keep: bool
    ) -> tuple[int, bool | None, int | None]:
        """Return the zone, whether to join or split, and the running zone this changes."""

        def running(*zones: int) -> int | None:
            return next((z for z in zones if self._zone_state(appliance, z) == "active"), None)

        if zone == JOINED_LEFT:
            return zone, True, running(JOINED_LEFT, *LEFT_HALVES)
        unavailable = self._zone_state(appliance, zone) == "notselectable"
        if zone in LEFT_HALVES:
            source = running(zone, JOINED_LEFT)
            if source == JOINED_LEFT and not keep:
                raise ServiceValidationError(
                    self._text("split_first")
                )
            return zone, False if unavailable else None, source
        if unavailable:
            raise ServiceValidationError(
                self._text("zone_unavailable", zone=ZONE_NAMES[self._language][zone])
            )
        return zone, None, running(zone)


def _raw(appliance: HomeAppliance, name: str) -> Any:
    entity = appliance.entities.get(name)
    return None if entity is None else entity.value_raw


def _degrees(level: Any) -> int | None:
    text = str(level or "").lower().removesuffix("dc")
    return int(text) if text.isdigit() and int(text) else None


async def _wait_for(check: Any, seconds: float) -> bool:
    end = time.monotonic() + seconds
    while not check():
        if time.monotonic() > end:
            return False
        await asyncio.sleep(0.1)
    return True
