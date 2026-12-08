> **ASHP Flow Steer** is a modified version of [PumpSteer](https://github.com/JohanAlvedal/PumpSteer) by Johan Alvedal (changed December 2026: flow temperature setpoint mode and a new name). Same license, see [LICENSE](LICENSE).

# 🔥 ASHP Flow Steer – Smart Heat Pump Optimization

ASHP Flow Steer is a Home Assistant custom integration that optimizes your heat pump by dynamically adjusting the **virtual outdoor temperature**.

It reduces energy costs during peak price hours while maintaining indoor comfort through intelligent PI-control.

<a href="https://www.buymeacoffee.com/alvjo" target="_blank">
  <img src="https://cdn.buymeacoffee.com/buttons/v2/default-yellow.png" alt="Buy Me A Coffee" style="height: 40px !important;width: 200px !important;">
</a>

---

## 📘 Documentation

Full documentation is available at **[johanalvedal.github.io/PumpSteer](https://johanalvedal.github.io/PumpSteer/)**

### 🚀 Getting Started

[![Open your Home Assistant instance and open ASHP Flow Steer in HACS / the Marketplace.](https://my.home-assistant.io/badges/hacs_repository.svg)](https://my.home-assistant.io/redirect/hacs_repository/?owner=JohanAlvedal&repository=ASHP Flow Steer&category=integration)

ASHP Flow Steer installs from HACS (Home Assistant 2026.10 or older) or the built-in Marketplace (**Settings** → **Marketplace**, Home Assistant 2026.11 or newer).

* **[Installation Guide](https://johanalvedal.github.io/PumpSteer/INSTALLATION)** – Step-by-step setup.
* **[Configuration](https://johanalvedal.github.io/PumpSteer/Configuration)** – Detailed explanation of all integration settings.
* **[Dashboard Setup](https://johanalvedal.github.io/PumpSteer/DASHBOARD)** – The built-in sidebar panel and the provided Lovelace templates.

### 🧠 Deep Dive
* **[System Architecture](https://johanalvedal.github.io/PumpSteer/ARCHITECTURE)** – How the PI-control and state machine works.
* **[Tuning Guide](https://johanalvedal.github.io/PumpSteer/TUNING)** – How to optimize Inertia and Aggressiveness for your home.
* **[Design Decisions](https://johanalvedal.github.io/PumpSteer/DECISIONS)** – The reasoning behind the control strategies.

### 🛠 Support & Future
* **[Troubleshooting](https://johanalvedal.github.io/PumpSteer/TROUBLESHOOTING)** – Common issues and how to fix them.
* **[Changelog](https://johanalvedal.github.io/PumpSteer/CHANGELOG)** – Version history and updates.
* **[Roadmap](https://johanalvedal.github.io/PumpSteer/ROADMAP)** – Planned features and future development.

---

## 🔧 How it works

ASHP Flow Steer calculates a **virtual outdoor temperature** based on electricity prices, indoor temperature, and weather forecasts.

It pushes this value to hardware (like an **Ohmigo** device) connected to your heat pump's outdoor sensor input, or to another Home Assistant target through the optional Generic Output System (for example Modbus or MQTT). The heat pump "sees" a different temperature and adjusts its performance accordingly — fully local, without cloud APIs.

An optional sidebar panel shows the current decision, the price plan for the next 24 hours and comfort history.

---

If your heat pump accepts a flow temperature setpoint, ASHP Flow Steer can write that instead of a fake outdoor temperature. See [Flow setpoint mode](docs/FLOW_SETPOINT.md).

## ⚠️ Disclaimer

You use this integration at your own risk. Heating is a critical system in your home. Incorrect settings may lead to discomfort or potential damage. Always monitor your system behavior closely after installation.

---

## 🔗 Links
- 📖 [Documentation](https://johanalvedal.github.io/PumpSteer/)
- 🐞 [Report a Bug / Feature Request](https://github.com/JohanAlvedal/PumpSteer/issues)
- 📝 License: AGPL-3.0
- © Johan Älvedal
