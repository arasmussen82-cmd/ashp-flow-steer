"""Constants for ASHP Flow Steer."""

DOMAIN = "ashp_flow_steer"
OHMIGO_RELAY_ENTITY = "ohmigo_relay_entity"

# Dashboard panel and savings estimate (optional, observational only).
SHOW_PANEL_OPTION = "show_panel"
SAVINGS_KWH_OPTION = "savings_kwh_per_c_hour"

# Price-notification preferences (optional; legacy defaults stay unchanged).
NOTIFICATION_LEVEL_OPTION = "notification_level"
NOTIFICATION_COOLDOWN_OPTION = "notification_cooldown_minutes"
NOTIFICATION_LEVEL_ALL = "all"
NOTIFICATION_LEVEL_BRAKING_ONLY = "braking_only"
NOTIFICATION_LEVEL_OFF = "off"
NOTIFICATION_LEVELS = frozenset(
    {NOTIFICATION_LEVEL_ALL, NOTIFICATION_LEVEL_BRAKING_ONLY, NOTIFICATION_LEVEL_OFF}
)
NOTIFICATION_COOLDOWN_CHOICES = (0, 30, 60, 120)

# Output mode: what ASHP Flow Steer writes to the heat pump.
OUTPUT_MODE_OPTION = "output_mode"
OUTPUT_MODE_FAKE_OUTDOOR = "fake_outdoor"
OUTPUT_MODE_FLOW = "flow_setpoint"
FLOW_ENTITY_OPTION = "flow_setpoint_entity"
HEAT_CURVE_OPTION = "heat_curve"
FLOW_MIN_OPTION = "flow_min_c"
FLOW_MAX_OPTION = "flow_max_c"
FLOW_INTERVAL_OPTION = "flow_interval_minutes"
