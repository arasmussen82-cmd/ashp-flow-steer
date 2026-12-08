"""Flow setpoint mode through the real sensor and output code, offline."""

import asyncio
from datetime import datetime, timedelta, timezone
from types import SimpleNamespace

import pytest

from custom_components.ashp_flow_steer import flow_output, ohmigo
from custom_components.ashp_flow_steer.relay_guard import configured_relay_entity
from custom_components.ashp_flow_steer.sensor import MODE_SAFE, AshpFlowSteerSensor

CURVE = "-15:40, 0:32, 15:24"


class _Services:
    def __init__(self):
        self.calls = []

    async def async_call(self, domain, service, data, blocking=False):
        self.calls.append((domain, service, data))


class _Template:
    def __init__(self, text, hass):
        pass

    def async_render(self, variables):
        assert set(variables) == {"flow_temp"}
        return {"value": variables["flow_temp"]}


def _state(value, **attributes):
    return SimpleNamespace(state=value, attributes=attributes)


@pytest.fixture
def env(monkeypatch):
    clock = [datetime(2026, 12, 8, 12, tzinfo=timezone.utc)]
    states = {
        "sensor.outdoor": _state("0"),
        "number.flow": _state("25", min=20, max=60, step=0.5),
    }
    hass = SimpleNamespace(states=SimpleNamespace(get=states.get), services=_Services())
    entry = SimpleNamespace(
        entry_id="flow-test",
        data={},
        options={
            "indoor_temp_entity": "sensor.indoor",
            "real_outdoor_entity": "sensor.outdoor",
            "output_mode": "flow_setpoint",
            "flow_setpoint_entity": "number.flow",
            "heat_curve": CURVE,
            # Left over from fake outdoor mode: must never be written.
            "ohmigo_entity": "number.ohmigo",
        },
    )
    monkeypatch.setattr(flow_output.dt_util, "now", lambda: clock[0])
    monkeypatch.setattr(ohmigo, "_modbus_last_push_by_entry", {})
    template_module = __import__(
        "homeassistant.helpers.template", fromlist=["Template"]
    )
    monkeypatch.setattr(template_module, "Template", _Template, raising=False)
    return AshpFlowSteerSensor(hass, entry), states, clock


@pytest.mark.parametrize(
    "outdoor,expected",
    [(0, 32), (-7.5, 36), (7.5, 28), (20, 21.333), (-30, 45), (25, 20)],
)
def test_curve_interpolates_extends_and_clamps(outdoor, expected):
    value = flow_output.flow_setpoint(outdoor, {"heat_curve": CURVE})
    assert value == pytest.approx(expected, abs=0.001)


@pytest.mark.parametrize(
    "text", [None, "", "0:30", "0:30, 0:31", "0:30, 10:35", "a:1, 2:3", "0 30, 5 28"]
)
def test_invalid_curves_are_rejected(text):
    assert flow_output.parse_heat_curve(text) is None


def test_safe_mode_writes_curve_value_and_never_the_fake_outdoor(env):
    sensor, _, _ = env

    asyncio.run(sensor.async_update())

    assert sensor.extra_state_attributes["mode"] == MODE_SAFE
    assert sensor.extra_state_attributes["flow_setpoint"] == 32
    assert sensor.hass.services.calls == [
        ("number", "set_value", {"entity_id": "number.flow", "value": 32})
    ]


def test_writes_respect_interval_and_skip_unchanged_values(env):
    sensor, states, clock = env
    asyncio.run(sensor.async_update())

    states["sensor.outdoor"].state = "-7.5"
    clock[0] += timedelta(minutes=1)
    asyncio.run(sensor.async_update())
    assert len(sensor.hass.services.calls) == 1

    clock[0] += timedelta(minutes=5)
    asyncio.run(sensor.async_update())
    assert sensor.hass.services.calls[-1][2]["value"] == 36

    states["number.flow"].state = "36"
    clock[0] += timedelta(minutes=10)
    asyncio.run(sensor.async_update())
    assert len(sensor.hass.services.calls) == 2


def test_climate_entity_and_entity_limits(env):
    sensor, states, _ = env
    sensor._config_entry.options["flow_setpoint_entity"] = "climate.flow"
    states["climate.flow"] = _state(
        "heat", temperature=25, min_temp=20, max_temp=30, target_temp_step=1
    )

    asyncio.run(sensor.async_update())

    assert sensor.hass.services.calls == [
        ("climate", "set_temperature", {"entity_id": "climate.flow", "temperature": 30})
    ]


@pytest.mark.parametrize(
    "state",
    [None, _state("unavailable"), _state("25", min=50, max=60, step=1)],
)
def test_unusable_target_is_not_written(env, state):
    sensor, states, _ = env
    if state is None:
        states.pop("number.flow")
    else:
        states["number.flow"] = state

    asyncio.run(sensor.async_update())

    assert sensor.hass.services.calls == []


def test_missing_outdoor_writes_nothing(env):
    sensor, states, _ = env
    states.pop("sensor.outdoor")

    asyncio.run(sensor.async_update())

    assert sensor.hass.services.calls == []


@pytest.mark.parametrize(
    "template,calls",
    [("value: {{ flow_temp }}", 1), ("value: {{ fake_temp }}", 0)],
)
def test_generic_output_requires_flow_temp_template(env, template, calls):
    sensor, _, _ = env
    options = sensor._config_entry.options
    options.pop("flow_setpoint_entity")
    options["modbus_service"] = "modbus.write_register"
    options["modbus_payload_template"] = template

    asyncio.run(sensor.async_update())

    assert len(sensor.hass.services.calls) == calls


def test_relay_guard_is_disabled_in_flow_mode():
    options = {"ohmigo_relay_entity": "switch.relay", "output_mode": "flow_setpoint"}
    assert configured_relay_entity(SimpleNamespace(data={}, options=options)) == ""
