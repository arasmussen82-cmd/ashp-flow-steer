---
layout: default
title: Dashboard Setup
nav_order: 4
---

# 📊 Dashboard Setup
{: .no_toc }

<details open markdown="block">
  <summary>Contents</summary>
  {: .text-delta }
- TOC
{:toc}
</details>

---

{: .important }
The YAML examples below are based on a real ASHP Flow Steer installation and may need to be
adapted to match your setup. In particular, replace any entity IDs that are specific
to this installation (such as `sensor.elpris_spot_avgifter` and `sensor.temperatur_nu`)
with your own entity IDs. All ASHP Flow Steer-owned entities (prefixed `sensor.ashp_flow_steer`,
`number.ashp_flow_steer`, `switch.ashp_flow_steer`, `datetime.ashp_flow_steer`) are registered
automatically. They match a new installation; installations first set up with an older
ASHP Flow Steer version may keep earlier IDs (for example `number.ashp_flow_steer_house_inertia`
instead of `number.ashp_flow_steer_brake_ramp_time`).

---

## Built-in sidebar panel

ASHP Flow Steer can add its own page to the Home Assistant sidebar. No custom cards
or HACS frontend plugins are needed, and it works fully locally.

**Enable it:** Settings → Devices & services → ASHP Flow Steer → Configure →
**Show ASHP Flow Steer panel in the sidebar**. Turning the option off removes the page.
The panel is display only: settings changed there use the normal ASHP Flow Steer
number and switch entities.

The page shows:

- the signal sent to the heat pump next to the real outdoor temperature
- indoor vs target temperature, current price and P30/P80 class
- price bars for the next 24 hours (from the `price_plan` attribute on
  `sensor.ashp_flow_steer`) with the expected action per slot
- a plain-language explanation of the current mode
- the **Estimated Savings** chart (7 days, 30 days, year) — beta, see below
- a comfort history chart (indoor vs target with brake/preheat periods)
- aggressiveness, target temperature, summer threshold, preheat, holiday mode
  and Brake Ramp Time, each with a **?** explaining what it does

Turning on holiday mode from the panel asks for confirmation first, since it
lowers the target to 17 °C. The dialog can also schedule a period using
`datetime.ashp_flow_steer_holiday_start` / `datetime.ashp_flow_steer_holiday_end`.

If the page looks outdated after an update, reload the browser (the panel file
is cache-busted on its modification time, but some browsers hold on to it).

### How Estimated Savings is calculated (beta)

{: .warning }
Estimated Savings is a **beta** feature. The method and the default
`savings_kwh_per_c_hour` may change in later releases. The sensor carries the
attribute `beta: true`. If you don't want it, disable the entity under
Settings → Entities; the panel then hides the savings section.

`sensor.ashp_flow_steer_estimated_savings` is an **estimate, not a measurement**. Nobody
can observe the same day without ASHP Flow Steer. The sensor never affects control.

For every control cycle:

```
offset_c  = signal sent − signal PI would send without price logic
            (positive while braking, negative while preheating)
kWh       = savings_kwh_per_c_hour × offset_c × hours
value     = kWh × (price now − today's mean price)
```

Only the *shift* of energy in time is valued: every braked kWh is assumed to be
bought back later at today's mean price, and every preheated kWh replaces one
that would have been bought at that price. Precool, summer mode and pure PI
regulation are not counted.

`savings_kwh_per_c_hour` (options, default 0.07) is the assumed electricity use
per °C of signal offset per hour. 0.07 roughly matches a house losing ~200 W/K
with a COP of ~3. Tune it to your house; it only changes the estimate.

The sensor uses `state_class: total`, so Home Assistant keeps long-term
statistics. The chart reads those statistics, which are compiled once per hour,
so a fresh install shows no bars for the first hour.

---

## Prerequisites

Install these cards via HACS (Home Assistant 2026.10 or older) or the Marketplace
(**Settings** → **Marketplace**, Home Assistant 2026.11 or newer) before using the
dashboard templates:

- [**mini-graph-card**](https://github.com/kalkih/mini-graph-card) — for temperature and price charts
- [**apexcharts-card**](https://github.com/RomRider/apexcharts-card) — for the braking vs price chart

---

## Ready-made example files

The repository includes ready-to-use example files in the [`other/`](https://github.com/JohanAlvedal/PumpSteer/tree/main/other) folder.
These are based on a real installation and are a good starting point.

{: .note }
All files in `other/` contain entity IDs specific to one installation.
You will need to replace price sensor IDs, outdoor temperature entity IDs,
and Nordpool config entry IDs with your own before using them.

### `packages.yaml`

A Home Assistant [package file](https://www.home-assistant.io/docs/configuration/packages/)
that adds helper template sensors on top of the built-in ASHP Flow Steer entities:

| Sensor | Description |
|---|---|
| `sensor.ashp_flow_steer_operating_mode` | Human-readable mode with icon (Regulating / Saving / Pre-heating / etc.) |
| `sensor.ashp_flow_steer_status` | One-line status summary with emoji |
| `sensor.ashp_flow_steer_price` | Price category as readable text (Cheap / Normal / Expensive) |
| `sensor.ashp_flow_steer_temperature_difference` | Indoor vs target temperature delta |
| `sensor.ashp_flow_steer_fake_temp_delta` | Virtual vs real outdoor temperature delta |
| `sensor.ashp_flow_steer_brake_factor` | Brake factor as percentage (0–100 %) |
| `sensor.ashp_flow_steer_is_saving` | Boolean — true when in braking, brake_hold, pre_braking, or preheating mode |
| `sensor.ashp_flow_steer_holiday_status` | Holiday mode state with scheduled start/end times |
| `sensor.ashp_flow_steer_price_thresholds` | P30/P80 thresholds as a readable string |

Add it to your HA config by placing the file in your `packages/` folder (for example as
`packages/ashp_flow_steer.yaml`) and adding
this to `configuration.yaml` if not already present:

```yaml
homeassistant:
  packages: !include_dir_named packages
```

### `nordpool.yaml`

A complete Nordpool price package for SE3 (Sweden) that creates:

- `sensor.elpris_today` — current price including markup, with full `today` raw list
- `sensor.elpris_tomorrow` — tomorrow's prices as raw list (available from ~13:00)
- `sensor.elpris_spot_avgifter` — current price with `min`/`max` attributes
- `sensor.elpriskoefficient` — relative price level for the day
- `sensor.nordpool_price_band` — very_cheap / cheap / normal / expensive / very_expensive
- `binary_sensor.elpris_ok` — true when price is below threshold

{: .important }
This package requires the built-in [Nord Pool integration](https://www.home-assistant.io/integrations/nordpool/)
(it uses the `nordpool.get_prices_for_date` action) and a hardcoded `config_entry` ID. You must replace `01KHAXM5D239V0B77VNTXXXXXX`
with your own Nordpool config entry ID, found under
**Settings → Devices & Services → Nordpool → Configure**.

### `ashp_flow_steer_cards_for_lovelace`

A complete Lovelace dashboard layout including:

- Glance card with mode, price category and saving status
- Settings panel with all ASHP Flow Steer controls
- Status details card (P30/P80, brake factor, heating demand)
- Temperature history chart (virtual vs real outdoor)
- Price vs P30/P80 chart (mini-graph-card)
- Full ApexCharts card: braking factor vs price vs P80 over 24h

Copy individual cards from this file into your own dashboard via the
**Raw Configuration Editor**.

### `nordpool_lovelacecard.yaml`

A dashboard view for the Nord Pool price sensors created by `nordpool.yaml`.

---

## ASHP Flow Steer entities reference

### Sensors

| Entity | State | Key attributes |
|---|---|---|
| `sensor.ashp_flow_steer` | Fake outdoor temperature (°C) | `mode`, `price_category`, `current_price`, `current_price_unit`, `brake_factor`, `heating_demand_c`, `p30`, `p80`, `indoor_temperature`, `outdoor_temperature`, `minutes_until_expensive`, `price_offset_c`, `price_reference`, `price_plan`, `status`, `last_updated` |
| `sensor.ashp_flow_steer_thermal_outlook` | `preheat` / `precool` / `idle` | `preheat_worthwhile`, `preheat_strength`, `expected_drop_c`, `warming_trend`, `cooling_trend`, `precool_risk`, `night_min_temp`, `day_max_temp` |
| `sensor.ashp_flow_steer_indoor_temperature` | Validated indoor temperature used for control (°C) | — |
| `sensor.ashp_flow_steer_outdoor_temperature` | Validated real outdoor temperature used for control (°C) | — |
| `sensor.ashp_flow_steer_estimated_savings` | Accumulated estimated value (currency) — beta | `reduced_kwh`, `added_kwh`, `kwh_per_c_hour`, `method`, `beta` |

### Numbers

| Entity | Description |
|---|---|
| `number.ashp_flow_steer_target_temperature` | Target indoor temperature |
| `number.ashp_flow_steer_summer_mode_threshold` | Summer mode activation temperature |
| `number.ashp_flow_steer_saving_level` | Aggressiveness / saving level (0–5) |
| `number.ashp_flow_steer_brake_ramp_time` | Brake ramp time (house inertia) |

### Switches

| Entity | Description |
|---|---|
| `switch.ashp_flow_steer_preheat_boost` | Preheat boost on/off |
| `switch.ashp_flow_steer_notifications` | Price notifications on/off |
| `switch.ashp_flow_steer_holiday_mode` | Holiday mode on/off |
| `switch.ashp_flow_steer_ohmigo_push` | Ohmigo push on/off |
| `switch.ashp_flow_steer_ohmigo_relay_guard` | Optional Active/Bypass relay recovery guard; only exists when a relay is configured |

### Datetime helpers

| Entity | Description |
|---|---|
| `datetime.ashp_flow_steer_holiday_start` | Holiday start (auto-activates holiday mode) |
| `datetime.ashp_flow_steer_holiday_end` | Holiday end (auto-deactivates holiday mode) |

---

## Control panel

Settings and switches for quick adjustment directly from the dashboard.

{: .note }
This example uses `sensor.elpris_spot_avgifter` as the electricity price entity.
Replace this with your own price sensor entity ID.

```yaml
type: grid
columns: 1
cards:
  - type: vertical-stack
    cards:
      - type: glance
        show_name: true
        show_icon: true
        show_state: true
        columns: 3
        entities:
          - entity: sensor.ashp_flow_steer_operating_mode
            name: Mode
          - entity: sensor.ashp_flow_steer_price
            name: Price
          - entity: sensor.ashp_flow_steer_brake_factor
            name: Brake
  - type: vertical-stack
    cards:
      - type: entities
        title: Settings
        show_header_toggle: false
        entities:
          - entity: number.ashp_flow_steer_target_temperature
            name: Target Temperature
            icon: mdi:thermometer
          - entity: number.ashp_flow_steer_saving_level
            name: Aggressiveness (0 = Off, 5 = Max)
            icon: mdi:lightning-bolt-circle
          - entity: number.ashp_flow_steer_summer_mode_threshold
            name: Summer Threshold
            icon: mdi:weather-sunny
          - entity: number.ashp_flow_steer_brake_ramp_time
            icon: mdi:home-thermometer
          - entity: switch.ashp_flow_steer_notifications
            name: Notifications
          - entity: switch.ashp_flow_steer_ohmigo_push
            name: Ohmigo Push
          - entity: switch.ashp_flow_steer_preheat_boost
          - entity: datetime.ashp_flow_steer_holiday_start
            name: Holiday Start
          - entity: datetime.ashp_flow_steer_holiday_end
            name: Holiday End
          - entity: switch.ashp_flow_steer_holiday_mode
            name: Holiday Mode
          - entity: sensor.ashp_flow_steer_thermal_outlook
  - type: custom:mini-graph-card
    name: Price vs P30 / P80 (12h)
    hours_to_show: 12
    points_per_hour: 4
    line_width: 3
    font_size: 75
    animate: true
    show:
      labels: false
      legend: true
      icon: false
    entities:
      - entity: sensor.elpris_spot_avgifter  # ← replace with your price entity
        name: Price
        show_state: true
      - entity: sensor.ashp_flow_steer
        attribute: p30
        name: P30
        show_state: true
      - entity: sensor.ashp_flow_steer
        attribute: p80
        name: P80
        show_state: true
```

---

## Data overview

Detailed status card showing all sensor attributes.

{: .note }
Replace `sensor.elpris_spot_avgifter` with your electricity price entity ID.

```yaml
type: grid
cards:
  - type: entities
    title: ASHP Flow Steer Data
    entities:
      - type: attribute
        entity: sensor.ashp_flow_steer
        attribute: status
        name: Status
        icon: mdi:check-circle
      - type: attribute
        entity: sensor.ashp_flow_steer
        attribute: mode
        name: Mode
        icon: mdi:cog
      - type: attribute
        entity: sensor.ashp_flow_steer
        attribute: price_category
        name: Price Category
        icon: mdi:tag
      - entity: sensor.ashp_flow_steer
        icon: mdi:thermometer-chevron-down
        name: Virtual Outdoor Temperature
        secondary_info: last-changed
      - type: attribute
        entity: sensor.ashp_flow_steer
        attribute: indoor_temperature
        name: Indoor Temperature
        suffix: °C
        icon: mdi:home-thermometer
      - type: attribute
        entity: sensor.ashp_flow_steer
        attribute: outdoor_temperature
        name: Outdoor Temperature
        suffix: °C
        icon: mdi:thermometer
      - type: attribute
        entity: sensor.ashp_flow_steer
        attribute: p30
        name: Price P30 Today
        suffix: SEK/kWh
        icon: mdi:chart-bell-curve
      - type: attribute
        entity: sensor.ashp_flow_steer
        attribute: p80
        name: Price P80 Today
        suffix: SEK/kWh
        icon: mdi:chart-bell-curve
      - entity: sensor.elpris_spot_avgifter  # ← replace with your price entity
        name: Price Now
        secondary_info: last-changed
      - type: attribute
        entity: sensor.ashp_flow_steer
        attribute: last_updated
        name: Last Updated
        icon: mdi:clock-outline
      - type: attribute
        entity: sensor.ashp_flow_steer
        attribute: minutes_until_expensive
        name: Minutes to Expensive
        icon: mdi:chart-bell-curve
        suffix: min
  - type: custom:mini-graph-card
    name: Real vs ASHP Flow Steer Temperatures
    icon: mdi:thermometer-lines
    entities:
      - entity: sensor.ashp_flow_steer
        name: ASHP Flow Steer Temp
        color: "#e87d0d"
        show_state: true
      - entity: sensor.temperatur_nu  # ← replace with your outdoor temp entity
        name: Outdoor Temp
        color: "#44739e"
        show_state: true
    hours_to_show: 24
    points_per_hour: 4
    line_width: 2
    smoothing: true
    show:
      labels: true
      points: false
      legend: true
      fill: fade
```

---

## Mode color indicator

A template sensor for color-coding the current mode — useful in custom cards.
Add this to `configuration.yaml` or a package file:

{% raw %}
```yaml
template:
  - sensor:
      - name: ASHP Flow Steer Mode Color
        state: >
          {% set mode = state_attr('sensor.ashp_flow_steer', 'mode') %}
          {% if mode == 'braking' %} red
          {% elif mode == 'brake_hold' %} amber
          {% elif mode == 'pre_braking' %} orange
          {% elif mode == 'preheating' %} blue
          {% elif mode == 'summer_mode' %} yellow
          {% elif mode == 'safe_mode' %} grey
          {% else %} green
          {% endif %}
```
{% endraw %}

---
