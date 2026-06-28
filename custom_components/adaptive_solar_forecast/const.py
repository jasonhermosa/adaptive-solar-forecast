"""Constants for Adaptive Solar Forecast."""

DOMAIN = "adaptive_solar_forecast"

CONF_SOLAR_POWER_ENTITY = "solar_power_entity"
CONF_HOME_LOAD_ENTITY = "home_load_entity"
CONF_WEATHER_ENTITY = "weather_entity"
CONF_HISTORY_DAYS = "history_days"

DEFAULT_SOLAR_POWER_ENTITY = "sensor.solar_power"
DEFAULT_HOME_LOAD_ENTITY = "sensor.home_load_power"
DEFAULT_WEATHER_ENTITY = "weather.home"
DEFAULT_HISTORY_DAYS = 14
