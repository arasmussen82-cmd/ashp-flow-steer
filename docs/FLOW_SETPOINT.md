# Flow setpoint mode

ASHP Flow Steer can write the heat pump's **flow (supply) temperature setpoint**
instead of presenting a fake outdoor temperature.

## How it works

The controller (PI, price braking, preheat, precool) is unchanged. Its result,
the "control temperature", is translated through your heating curve:

    flow setpoint = curve(control temperature), limited to min/max

With the curve `-15:40, 0:32, 15:24` and 0 °C outside, normal operation gives
32 °C. A full brake (+10 °C control temperature) gives about 26.7 °C.

## Setup (Settings → Devices & services → ASHP Flow Steer → Configure)

| Setting | Meaning |
|---|---|
| Output mode | `Flow temperature setpoint` |
| Flow setpoint entity | `number`, `input_number` or `climate` holding the **flow** setpoint |
| Heating curve | `outdoor:flow` points, comma separated, dot as decimal mark |
| Minimum / maximum flow temperature | Hard limits, defaults 20 / 45 °C |
| Write interval | Default 5 minutes; unchanged values are not rewritten |

Put the heat pump in fixed flow temperature / external setpoint mode, so that
its own curve does not override or add to the value.

Leave the entity empty to dry run: `sensor.ashp_flow_steer_flow_setpoint` shows what
would be written.

### Generic Output System

Instead of an entity you can use the generic output with the `flow_temp`
variable, for example for a register holding tenths of a degree:

```yaml
hub: heatpump
slave: 1
address: 1234
value: "{{ (flow_temp * 10) | round | int }}"
```

A template that still uses `fake_temp` is not sent in flow mode.

## Behaviour to be aware of

- In safe mode with a valid outdoor sensor, the plain curve value is written.
- If the outdoor sensor is lost, Home Assistant stops, or the integration is
  removed, **the heat pump keeps the last setpoint**, which may be a braked or
  boosted one. Use the pump's own timeout/fallback if it has one.
- Summer mode writes the curve value (down to the minimum). It does not stop
  the heat pump; rely on the pump's own summer stop.
- Nothing is sent to Ohmigo and the Relay Guard is off. Put an installed Ohmigo
  in bypass so the heat pump reads its real outdoor sensor.
