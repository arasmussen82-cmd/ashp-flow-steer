"""Flow (supply) temperature setpoint output.

ASHP Flow Steer's controller works in "virtual outdoor temperature" degrees. In flow
setpoint mode that value is not sent to the heat pump. It is translated through
a heating curve into a flow temperature setpoint, so PI, braking and preheating
behave as before while the heat pump keeps its real outdoor sensor.
"""

from __future__ import annotations

import logging
import math
from datetime import datetime
from typing import Any, Callable, List, Optional, Tuple

import homeassistant.util.dt as dt_util
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant

from .const import (
    FLOW_ENTITY_OPTION,
    FLOW_INTERVAL_OPTION,
    FLOW_MAX_OPTION,
    FLOW_MIN_OPTION,
    HEAT_CURVE_OPTION,
    OUTPUT_MODE_FLOW,
    OUTPUT_MODE_OPTION,
)
from .utils import safe_float

_LOGGER = logging.getLogger(__name__)

DEFAULT_FLOW_MIN_C: float = 20.0
DEFAULT_FLOW_MAX_C: float = 45.0
DEFAULT_FLOW_INTERVAL_MINUTES: float = 5.0

FLOW_ENTITY_DOMAINS = ("number", "input_number", "climate")


def is_flow_mode(cfg: dict) -> bool:
    return cfg.get(OUTPUT_MODE_OPTION) == OUTPUT_MODE_FLOW


def parse_heat_curve(text: Any) -> Optional[List[Tuple[float, float]]]:
    """Parse "outdoor:flow" pairs, e.g. "-15:40, 0:32, 15:24".

    Pairs are separated by commas, semicolons or new lines; decimals use a dot.
    Returns None unless there are at least two points with unique outdoor
    temperatures and the flow temperature never rises as it gets warmer.
    """
    if not isinstance(text, str):
        return None
    points: List[Tuple[float, float]] = []
    for part in text.replace(";", ",").replace("\n", ",").split(","):
        if not part.strip():
            continue
        outdoor_text, separator, flow_text = part.partition(":")
        outdoor = safe_float(outdoor_text.strip())
        flow = safe_float(flow_text.strip())
        if not separator or outdoor is None or flow is None:
            return None
        points.append((outdoor, flow))
    points.sort()
    if len(points) < 2:
        return None
    for (x0, y0), (x1, y1) in zip(points, points[1:]):
        if x0 == x1 or y1 > y0:
            return None
    return points


def flow_limits(cfg: dict) -> Tuple[float, float]:
    low = safe_float(cfg.get(FLOW_MIN_OPTION))
    high = safe_float(cfg.get(FLOW_MAX_OPTION))
    return (
        DEFAULT_FLOW_MIN_C if low is None else low,
        DEFAULT_FLOW_MAX_C if high is None else high,
    )


def flow_setpoint(outdoor: float, cfg: dict) -> Optional[float]:
    """Return the flow setpoint for a (virtual) outdoor temperature.

    Outside the configured points the nearest segment is extended, so braking
    still has an effect at the ends of the curve. Min/max limits always apply.
    """
    points = parse_heat_curve(cfg.get(HEAT_CURVE_OPTION))
    low, high = flow_limits(cfg)
    if points is None or low >= high or not math.isfinite(outdoor):
        return None

    index = 0
    while index < len(points) - 2 and outdoor > points[index + 1][0]:
        index += 1
    (x0, y0), (x1, y1) = points[index], points[index + 1]
    value = y0 + (y1 - y0) * (outdoor - x0) / (x1 - x0)
    return max(low, min(high, value))


def _entity_value(
    hass: HomeAssistant, entity_id: str, setpoint: float, cfg: dict
) -> Optional[Tuple[str, str, dict, bool]]:
    """Build (domain, service, data, unchanged) for the target entity."""
    domain = entity_id.split(".", 1)[0]
    state = hass.states.get(entity_id)
    if domain not in FLOW_ENTITY_DOMAINS or state is None:
        return None
    # A number may be "unknown" until its first write; a climate must be live.
    if state.state == "unavailable" or (
        domain == "climate" and state.state == "unknown"
    ):
        return None

    attrs = state.attributes or {}
    if domain == "climate":
        min_key, max_key, step_key = "min_temp", "max_temp", "target_temp_step"
        current = safe_float(attrs.get("temperature"))
        default_step = 0.5
    else:
        min_key, max_key, step_key = "min", "max", "step"
        current = safe_float(state.state)
        default_step = 0.1

    low, high = flow_limits(cfg)
    entity_min = safe_float(attrs.get(min_key))
    entity_max = safe_float(attrs.get(max_key))
    base = entity_min if entity_min is not None else 0.0
    if entity_min is not None:
        low = max(low, entity_min)
    if entity_max is not None:
        high = min(high, entity_max)

    step = safe_float(attrs.get(step_key))
    if step is None or step <= 0:
        step = default_step

    value = base + round((max(low, min(high, setpoint)) - base) / step) * step
    if value > high + 1e-9:
        value -= step
    elif value < low - 1e-9:
        value += step
    # No valid step inside both the user's limits and the entity's limits.
    if not low - 1e-9 <= value <= high + 1e-9:
        return None
    value = round(value, 3)

    # Avoid needless writes: many heat pumps store setpoints in flash memory.
    unchanged = current is not None and abs(current - value) < step / 2
    if domain == "climate":
        return (
            domain,
            "set_temperature",
            {"entity_id": entity_id, "temperature": value},
            unchanged,
        )
    return domain, "set_value", {"entity_id": entity_id, "value": value}, unchanged


async def async_push_flow(
    hass: HomeAssistant,
    entry: ConfigEntry,
    setpoint: float,
    last_push_time: Optional[datetime],
    *,
    temperature_check: Callable[[], bool],
) -> Optional[datetime]:
    """Write the flow setpoint to the configured entity."""
    cfg = {**entry.data, **entry.options}
    entity_id = str(cfg.get(FLOW_ENTITY_OPTION, "") or "").strip()
    if not entity_id:
        return last_push_time

    interval = safe_float(cfg.get(FLOW_INTERVAL_OPTION))
    if interval is None:
        interval = DEFAULT_FLOW_INTERVAL_MINUTES
    now = dt_util.now()
    if (
        last_push_time is not None
        and (now - last_push_time).total_seconds() < interval * 60.0
    ):
        return last_push_time

    call = _entity_value(hass, entity_id, setpoint, cfg)
    if call is None:
        _LOGGER.warning(
            "Flow setpoint not written: %s is unavailable, unsupported or its "
            "range does not overlap the configured flow limits",
            entity_id,
        )
        return last_push_time
    domain, service, data, unchanged = call
    if unchanged or not temperature_check():
        return last_push_time

    try:
        await hass.services.async_call(domain, service, data, blocking=True)
    except Exception as err:
        _LOGGER.warning("Flow setpoint push failed for %s: %s", entity_id, err)
        return last_push_time
    _LOGGER.debug("Flow setpoint push: %s → %s", entity_id, data)
    return now
