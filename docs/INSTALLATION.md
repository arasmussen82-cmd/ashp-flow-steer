---
layout: default
title: Installation
nav_order: 2
---

# 🚀 Installation Guide
{: .no_toc }

<details open markdown="block">
  <summary>Contents</summary>
  {: .text-delta }
- TOC
{:toc}
</details>

---

## Requirements

Before installing, make sure you have:

- **Home Assistant** 2024.4 or later
- A **Nordpool** (or compatible) electricity price source with `today` / `raw_today` and `tomorrow` / `raw_tomorrow` price lists
- An **indoor temperature** sensor
- An **outdoor temperature** sensor
- *(Optional)* A **weather entity** — required for forecast-based preheat and precool
- *(Optional)* An **[Ohmigo](https://www.ohmigo.io/)** WiFi controller for direct hardware push

---

## New Installation

### Step 1 — Install ASHP Flow Steer

[![Open your Home Assistant instance and open ASHP Flow Steer in HACS / the Marketplace.](https://my.home-assistant.io/badges/hacs_repository.svg)](https://my.home-assistant.io/redirect/hacs_repository/?owner=JohanAlvedal&repository=ASHP Flow Steer&category=integration)

The button opens ASHP Flow Steer in HACS on Home Assistant 2026.10 or older, and in the
Marketplace on Home Assistant 2026.11 or newer.

**Home Assistant 2026.11 or newer (Marketplace)**

1. Go to **Settings** → **Marketplace**.
2. Search for **ASHP Flow Steer**.
3. Select ASHP Flow Steer and click **Download**.

**Home Assistant 2026.10 or older (HACS)**

1. Open HACS in your Home Assistant sidebar.
2. Go to **Integrations**.
3. Search for **ASHP Flow Steer**.
4. Select ASHP Flow Steer and click **Download**.

{: .note }
ASHP Flow Steer is in the default catalog used by both HACS and the Marketplace. You do not
need to add it as a custom repository.

{: .note }
Upgrading Home Assistant to 2026.11 or newer replaces HACS with the built-in
Marketplace automatically. An existing ASHP Flow Steer installation stays installed, keeps
its configuration and entity IDs, and keeps receiving updates. No action is needed.

### Step 2 — Restart Home Assistant

A full restart is required after installing a new custom integration.

### Step 3 — Add the integration
Go to Settings → Devices & Services → Add Integration.
Search for ASHP Flow Steer and select it.
Fill in the required entities:

| Field | Description |
|---|---|
| **Indoor temperature sensor** | Your indoor thermometer sensor |
| **Outdoor temperature sensor** | The real outdoor temperature |
| **Electricity price sensor** | Today's price list (e.g. Nordpool) |
| **Tomorrow price sensor** | Tomorrow's price list |
| **Weather entity** *(optional)* | Used for forecast-based preheat |

### Step 4 — Verify

After setup, check that:

- `sensor.ashp_flow_steer` is active and shows a temperature value
- The `status` attribute reads `ok`
- The `mode` attribute changes sensibly over time (normal → braking → normal)
- The `price_category` attribute reflects current electricity prices

{: .note }
It can take a few minutes after HA startup before all entities report valid states.
ASHP Flow Steer falls back to **safe mode** (passing through real outdoor temp) until all
required sensors are available. Temperature sensors that only report when their value
changes are accepted at the latest 5 minutes after HA has started.

### Step 5 — Optional: enable the sidebar panel

Go to **Settings → Devices & Services → ASHP Flow Steer → Configure** and turn on
**Show ASHP Flow Steer panel in the sidebar**. See [Dashboard Setup](DASHBOARD) for what
the panel shows.

---

## Manual Installation

If you prefer not to use HACS or the Marketplace:

1. Download the [latest release](https://github.com/JohanAlvedal/PumpSteer/releases) from GitHub.
2. Extract and copy the `custom_components/ashp_flow_steer/` folder to your HA
   `config/custom_components/` directory.
3. Restart Home Assistant.
4. Continue from Step 3 above.

---

## Updating ASHP Flow Steer

Update from HACS or the Marketplace when a new release is offered, then restart
Home Assistant. Settings and entity IDs are kept. Release-specific notes are in
the [Changelog](CHANGELOG).

---

## What ASHP Flow Steer creates

After setup, ASHP Flow Steer registers the following entities.

{: .note }
The entity IDs below are the ones created on a new installation. Installations first
set up with an older ASHP Flow Steer version keep their original entity IDs (for example
`number.ashp_flow_steer_house_inertia` for Brake Ramp Time). Check
**Settings → Devices & Services → ASHP Flow Steer** for the IDs in your installation.

### Sensors
| Entity | Description |
|---|---|
| `sensor.ashp_flow_steer` | The fake outdoor temperature plus control diagnostics such as mode, current price, brake factor and ThermalModel state |
| `sensor.ashp_flow_steer_thermal_outlook` | Forecast analysis: `preheat`, `precool` or `idle` |
| `sensor.ashp_flow_steer_indoor_temperature` | The validated indoor temperature ASHP Flow Steer uses for control (read-only) |
| `sensor.ashp_flow_steer_outdoor_temperature` | The validated real outdoor temperature ASHP Flow Steer uses for control (read-only) |
| `sensor.ashp_flow_steer_estimated_savings` | **Beta.** Estimated value of shifting heat between price periods; never affects control |

### Number sliders
| Entity | Description | Default |
|---|---|---|
| `number.ashp_flow_steer_target_temperature` | Desired indoor temperature | 21 °C |
| `number.ashp_flow_steer_summer_mode_threshold` | Outdoor temp at which summer mode activates | 17 °C |
| `number.ashp_flow_steer_saving_level` | Aggressiveness 0–5 | 3 |
| `number.ashp_flow_steer_brake_ramp_time` | Ramp duration (house inertia) | 2.0 |

### Switches
| Entity | Description | Default |
|---|---|---|
| `switch.ashp_flow_steer_preheat_boost` | Enable/disable preheat boost | On |
| `switch.ashp_flow_steer_notifications` | Enable/disable price notifications | On |
| `switch.ashp_flow_steer_holiday_mode` | Enable holiday mode (17 °C target) | Off |
| `switch.ashp_flow_steer_ohmigo_push` | Enable/disable Ohmigo push | On |
| `switch.ashp_flow_steer_ohmigo_relay_guard` | Optional Active/Bypass relay recovery guard; created only when a relay is configured | Off on first creation |

### Datetime helpers
| Entity | Description |
|---|---|
| `datetime.ashp_flow_steer_holiday_start` | Holiday start time (auto-activates holiday mode) |
| `datetime.ashp_flow_steer_holiday_end` | Holiday end time (auto-deactivates holiday mode) |
