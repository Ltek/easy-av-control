"""Device states at run time: what says a device is on, how long to wait for it, what to do when it doesn't.

PLAN.md phase 2. A device's **state source** is, in order:

1. ``state_source: none``: none. The device uses fixed times only, as AV Scenes did.
2. ``state_source: {...}``: set by hand (an entity, default the device's own, and what its values mean).
3. Otherwise automatic: the profile of the device entity's integration (device_profiles.py), if it has one of its
   own and that profile finds an indicator on the device. The generic media player profile is never used here,
   so a device without a profile behaves exactly as before.

Waiting for a state is **debounced**: the state must hold for ``debounce`` seconds before it counts, so a flicker
(a projector reporting "on" for a moment before it starts warming, an HDMI handshake) neither ends a wait nor
counts as a failure.
"""
from __future__ import annotations

import asyncio
from collections.abc import Callable
from dataclasses import dataclass
from typing import Any

from homeassistant.core import (
    CALLBACK_TYPE,
    Event,
    EventStateChangedData,
    HomeAssistant,
    State,
    callback,
)
from homeassistant.helpers.event import async_track_state_change_event
from homeassistant.util import dt as dt_util

from .const import (
    CHECK_PICTURE,
    CHECK_TURN_OFF,
    CHECK_TURN_ON,
    CONF_ATTRIBUTE,
    CONF_AVAILABLE_IS_ON,
    CONF_DEBOUNCE,
    CONF_ENTITY_ID,
    CONF_ON_FAILURE,
    CONF_PICTURE_READY,
    CONF_STATE,
    CONF_STATE_SOURCE,
    CONF_TIMEOUT,
    CONF_TIMEOUT_OFF,
    CONF_TIMEOUT_ON,
    CONF_WAIT_OFF,
    CONF_WAIT_ON,
    FAILURE_WARN,
    STATE_SOURCE_NONE,
    WAIT_NONE,
    WAIT_STATUS,
    WAIT_TIME,
)
from .device_profiles import (
    DEFAULT_DEBOUNCE,
    DEFAULT_TIMEOUT_OFF,
    DEFAULT_TIMEOUT_ON,
    GROUP_ERROR,
    GROUP_OFF,
    GROUP_ON,
    GROUP_UNKNOWN,
    Profile,
    classify,
    resolve,
)
from .profile_library import profile_for_device

# A check on an entity of your own: how long its state must hold, and how long to wait for it
DEFAULT_CHECK_DEBOUNCE = 2.0
DEFAULT_CHECK_TIMEOUT = 30.0

RESULT_OK = "ok"
RESULT_ERROR = "error"
RESULT_TIMEOUT = "timeout"


@dataclass
class StateSource:
    """The indicator a device is watched by, with its timing."""

    entity_id: str
    indicator: dict[str, Any]
    debounce: float = DEFAULT_DEBOUNCE
    timeout_on: float = DEFAULT_TIMEOUT_ON
    timeout_off: float = DEFAULT_TIMEOUT_OFF
    profile_id: str | None = None

    def group(self, state: State | None) -> str:
        return classify(self.indicator, state)

    def value(self, state: State | None) -> str | None:
        """The device's own word for its state ("warming"), for the card and messages."""
        if state is None:
            return None
        if self.indicator.get(CONF_AVAILABLE_IS_ON):
            return state.state
        attribute = self.indicator.get(CONF_ATTRIBUTE)
        value = state.attributes.get(attribute) if attribute else state.state
        return None if value is None else str(value)

    def current(self, hass: HomeAssistant) -> tuple[str, str | None]:
        state = hass.states.get(self.entity_id)
        return self.group(state), self.value(state)


def lock_reader(source: StateSource) -> Any:
    """(the device's word, group) of a state, for the lock markers of the Reports time line: group "on" = locked."""
    return lambda st: (source.value(st) or (st.state if st is not None else "unknown"), source.group(st))


def effective_source(
    hass: HomeAssistant, profiles: dict[str, Profile], device: dict[str, Any]
) -> StateSource | None:
    """The state source a device is watched by, or None for fixed times only."""
    raw = device.get(CONF_STATE_SOURCE)
    if raw == STATE_SOURCE_NONE:
        return None
    entity_id = device[CONF_ENTITY_ID]
    profile = profile_for_device(hass, profiles, device)

    if isinstance(raw, dict):
        indicator = {k: v for k, v in raw.items() if k != CONF_ENTITY_ID}
        target = raw.get(CONF_ENTITY_ID) or entity_id
    else:
        if profile is None or profile.indicator is None:
            return None
        resolved = resolve(hass, profile, entity_id)
        if not resolved.has_indicator:
            return None
        indicator = dict(profile.indicator)
        target = resolved.indicator_entity

    return StateSource(
        entity_id=target,
        indicator=indicator,
        debounce=device.get(CONF_DEBOUNCE, profile.debounce if profile else DEFAULT_DEBOUNCE),
        timeout_on=device.get(CONF_TIMEOUT_ON, profile.timeout(GROUP_ON) if profile else DEFAULT_TIMEOUT_ON),
        timeout_off=device.get(CONF_TIMEOUT_OFF, profile.timeout(GROUP_OFF) if profile else DEFAULT_TIMEOUT_OFF),
        profile_id=profile.id if profile else None,
    )


def _block_source(
    hass: HomeAssistant, profiles: dict[str, Profile], device: dict[str, Any], key: str
) -> tuple[StateSource, float] | None:
    """A profile's ``picture`` or ``signal`` block as a state source, with its timeout; or None."""
    profile = profile_for_device(hass, profiles, device)
    if profile is None or (block := profile.data.get(key)) is None:
        return None
    resolved = resolve(hass, profile, device[CONF_ENTITY_ID])
    entity = resolved.picture_entity if key == "picture" else resolved.signal_entity
    if entity is None:
        return None
    indicator: dict[str, Any] = (
        {"on": list(block["ok"]), "off": list(block["fail"])} if block["ok"] else {"on_unless": list(block["fail"])}
    )
    if block.get("attribute"):
        indicator[CONF_ATTRIBUTE] = block["attribute"]
    return StateSource(entity, indicator, debounce=block["debounce"], profile_id=profile.id), block["timeout"]


def picture_source(
    hass: HomeAssistant, profiles: dict[str, Profile], device: dict[str, Any]
) -> tuple[StateSource, float] | None:
    """The device's picture check (its profile's ``picture``) as a state source, with its timeout; or None."""
    return _block_source(hass, profiles, device, "picture")


def signal_source(
    hass: HomeAssistant, profiles: dict[str, Profile], device: dict[str, Any]
) -> tuple[StateSource, float] | None:
    """The device's audio signal (its profile's ``signal``) as a state source, with its timeout; or None."""
    return _block_source(hass, profiles, device, "signal")


def picture_ready_source(
    hass: HomeAssistant, profiles: dict[str, Profile], device: dict[str, Any]
) -> StateSource | None:
    """The device's picture check when it counts for the room's Picture ready: its own setting, else its
    profile's (``ready``, true unless the profile says otherwise); None when it has no picture check."""
    found = picture_source(hass, profiles, device)
    if found is None:
        return None
    counts = device.get(CONF_PICTURE_READY)
    if counts is None:
        profile = profile_for_device(hass, profiles, device)
        counts = bool(((profile.data.get("picture") if profile else None) or {}).get("ready", True))
    return found[0] if counts else None


def check_source(
    hass: HomeAssistant, profiles: dict[str, Profile], device: dict[str, Any], check: dict[str, Any]
) -> tuple[StateSource, float] | None:
    """What an activity's check watches, with its timeout: its own entity and values, else the device's
    picture check from its profile; None when there is nothing to watch."""
    if check.get(CONF_ENTITY_ID):
        indicator = {"on": list(check.get(CONF_STATE) or ["on"])}
        source = StateSource(check[CONF_ENTITY_ID], indicator, debounce=check.get(CONF_DEBOUNCE, DEFAULT_CHECK_DEBOUNCE))
        return source, check.get(CONF_TIMEOUT, DEFAULT_CHECK_TIMEOUT)
    found = picture_source(hass, profiles, device)
    if found is None:
        return None
    source, timeout = found
    return source, check.get(CONF_TIMEOUT, timeout)


def check_failure(device: dict[str, Any], check: dict[str, Any]) -> str:
    """What a failed check does: its own choice, else the device's for a missing picture (warn by default)."""
    return check.get(CONF_ON_FAILURE) or failure_action(device, CHECK_PICTURE)


def wait_mode(device: dict[str, Any], source: StateSource | None, *, on: bool) -> str:
    """status, time, both or none. Status needs a state source; without one it is time (or none)."""
    if device.get(CONF_WAIT_ON if on else CONF_WAIT_OFF) == WAIT_NONE:
        return WAIT_NONE
    if source is None:
        return WAIT_TIME
    return device.get(CONF_WAIT_ON if on else CONF_WAIT_OFF) or WAIT_STATUS


def failure_action(device: dict[str, Any], check: str) -> str:
    """What to do when a check fails: warn (default), stop or retry."""
    raw = device.get(CONF_ON_FAILURE)
    if isinstance(raw, dict):
        return raw.get(check, FAILURE_WARN)
    return raw or FAILURE_WARN


async def async_wait_for(
    hass: HomeAssistant,
    source: StateSource,
    target: str,
    timeout: float,
    *,
    on_change: Callable[[str | None], None] | None = None,
) -> tuple[str, str | None]:
    """Wait until the device's state is in ``target`` (or reports an error), debounced.

    Returns (ok | error | timeout, the device's own word for its state). An error state ends the wait like the
    target does, after the same debounce.
    """
    loop = asyncio.get_running_loop()
    done: asyncio.Future[tuple[str, str | None]] = loop.create_future()
    timer: asyncio.TimerHandle | None = None
    holding: str | None = None  # the group the running debounce timer is for
    last_value: list[str | None] = [None]

    def finish(result: tuple[str, str | None]) -> None:
        if not done.done():
            done.set_result(result)

    def evaluate(state: State | None, *, fresh: bool) -> None:
        nonlocal timer, holding
        group, value = source.group(state), source.value(state)
        if value != last_value[0]:
            last_value[0] = value
            if on_change is not None:
                on_change(value)
        outcome = RESULT_OK if group == target else RESULT_ERROR if group == GROUP_ERROR else None
        if outcome is None:
            if timer is not None:
                timer.cancel()
            timer, holding = None, None
            return
        if timer is not None and holding == group:
            return  # still the same group (e.g. an attribute changed): keep counting
        if timer is not None:
            timer.cancel()
        held = 0.0
        if not fresh and state is not None:
            since = state.last_updated if source.indicator.get(CONF_ATTRIBUTE) else state.last_changed
            held = max(0.0, (dt_util.utcnow() - since).total_seconds())
        remaining = source.debounce - held
        if remaining <= 0:
            finish((outcome, value))
            return
        holding = group
        timer = loop.call_later(remaining, finish, (outcome, value))

    @callback
    def _changed(event: Event[EventStateChangedData]) -> None:
        evaluate(event.data["new_state"], fresh=True)

    unsub: CALLBACK_TYPE = async_track_state_change_event(hass, [source.entity_id], _changed)
    try:
        evaluate(hass.states.get(source.entity_id), fresh=False)
        try:
            async with asyncio.timeout(timeout):
                return await done
        except TimeoutError:
            return RESULT_TIMEOUT, source.value(hass.states.get(source.entity_id))
    finally:
        unsub()
        if timer is not None:
            timer.cancel()


def describe_failure(name: str, result: str, value: str | None, target: str, timeout: float) -> str:
    """The message for a check that failed: the device's own error, or what it showed when time ran out."""
    if result == RESULT_ERROR:
        return f"{name} reports an error ({value})"
    shown = f", it shows {value}" if value not in (None, "") else ""
    return f"{name} isn't {target} after {timeout:g} s{shown}"


__all__ = [
    "CHECK_TURN_OFF",
    "CHECK_TURN_ON",
    "GROUP_UNKNOWN",
    "RESULT_ERROR",
    "RESULT_OK",
    "RESULT_TIMEOUT",
    "StateSource",
    "async_wait_for",
    "describe_failure",
    "effective_source",
    "failure_action",
    "wait_mode",
]
