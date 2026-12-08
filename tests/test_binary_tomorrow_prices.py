"""Tomorrow prices from a binary_sensor with a "prices" attribute."""

import asyncio
from datetime import datetime, timedelta, timezone
from types import SimpleNamespace

import pytest

from custom_components.ashp_flow_steer.sensor import AshpFlowSteerSensor

NOW = datetime(2026, 12, 8, 14, tzinfo=timezone.utc)


def _slots(day, price):
    # Same shape as Stromligning: datetime objects, not strings.
    start = day.replace(hour=0)
    return [
        {
            "price": price,
            "start": start + timedelta(hours=hour),
            "end": start + timedelta(hours=hour + 1),
        }
        for hour in range(24)
    ]


def _read(state, tomorrow_id="binary_sensor.tomorrow"):
    states = {
        "sensor.today": SimpleNamespace(
            state="1.0", attributes={"prices": _slots(NOW, 1.0)}
        ),
        "binary_sensor.tomorrow": SimpleNamespace(
            state=state,
            attributes={"prices": _slots(NOW + timedelta(days=1), 2.0)},
        ),
    }
    hass = SimpleNamespace(states=SimpleNamespace(get=states.get))
    entry = SimpleNamespace(
        entry_id="binary",
        data={},
        options={
            "electricity_price_entity": "sensor.today",
            "price_tomorrow_entity": tomorrow_id,
        },
    )
    sensor = AshpFlowSteerSensor(hass, entry)
    return asyncio.run(sensor._get_prices(sensor._cfg(), NOW))[0]


def test_available_binary_sensor_adds_tomorrow():
    assert _read("on") == [1.0] * 24 + [2.0] * 24


@pytest.mark.parametrize("state", ["off", "unknown", "unavailable"])
def test_unavailable_binary_sensor_uses_today_only(state):
    assert _read(state) == [1.0] * 24


def test_today_prices_are_never_repeated_as_tomorrow():
    assert _read("on", tomorrow_id="sensor.today") == [1.0] * 24
