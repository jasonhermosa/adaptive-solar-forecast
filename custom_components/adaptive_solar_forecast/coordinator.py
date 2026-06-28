"""Forecast coordinator."""

from __future__ import annotations

from collections import defaultdict
from datetime import timedelta
import logging
from statistics import median
from typing import Any

from homeassistant.components.recorder.statistics import statistics_during_period
from homeassistant.const import ATTR_ENTITY_ID
from homeassistant.core import HomeAssistant
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed
from homeassistant.util import dt as dt_util

from .const import (
    CONF_HISTORY_DAYS,
    CONF_HOME_LOAD_ENTITY,
    CONF_SOLAR_POWER_ENTITY,
    CONF_WEATHER_ENTITY,
)

_LOGGER = logging.getLogger(__name__)


class AdaptiveSolarForecastCoordinator(DataUpdateCoordinator[dict[str, Any]]):
    """Build a weather-adjusted solar forecast from local history."""

    def __init__(self, hass: HomeAssistant, entry) -> None:
        """Initialize the coordinator."""
        self.entry = entry
        super().__init__(
            hass,
            _LOGGER,
            name="Adaptive solar forecast",
            update_interval=timedelta(minutes=30),
            always_update=False,
        )

    async def _async_update_data(self) -> dict[str, Any]:
        now = dt_util.now()
        start = dt_util.utcnow() - timedelta(
            days=self.entry.data[CONF_HISTORY_DAYS]
        )
        statistic_ids = {
            self.entry.data[CONF_SOLAR_POWER_ENTITY],
            self.entry.data[CONF_HOME_LOAD_ENTITY],
        }
        history = await self.hass.async_add_executor_job(
            statistics_during_period,
            self.hass,
            start,
            dt_util.utcnow(),
            statistic_ids,
            "hour",
            None,
            {"mean"},
        )
        solar_entity = self.entry.data[CONF_SOLAR_POWER_ENTITY]
        load_entity = self.entry.data[CONF_HOME_LOAD_ENTITY]
        if solar_entity not in history:
            raise UpdateFailed("Solar power statistics are unavailable")

        response = await self.hass.services.async_call(
            "weather",
            "get_forecasts",
            {
                ATTR_ENTITY_ID: self.entry.data[CONF_WEATHER_ENTITY],
                "type": "hourly",
            },
            blocking=True,
            return_response=True,
        )
        forecasts = response.get(self.entry.data[CONF_WEATHER_ENTITY], {}).get(
            "forecast", []
        )
        if not forecasts:
            raise UpdateFailed("Hourly weather forecast is unavailable")

        sun_state = self.hass.states.get("sun.sun")
        next_rising = (
            dt_util.parse_datetime(sun_state.attributes.get("next_rising"))
            if sun_state
            else None
        )
        next_setting = (
            dt_util.parse_datetime(sun_state.attributes.get("next_setting"))
            if sun_state
            else None
        )

        solar_by_hour: dict[int, list[float]] = defaultdict(list)
        load_by_hour: dict[int, list[float]] = defaultdict(list)
        for row in history[solar_entity]:
            if row.get("mean") is not None:
                start_value = row["start"]
                start_time = (
                    dt_util.utc_from_timestamp(start_value)
                    if isinstance(start_value, (int, float))
                    else start_value
                )
                solar_by_hour[dt_util.as_local(start_time).hour].append(
                    max(0.0, row["mean"])
                )
        for row in history.get(load_entity, []):
            if row.get("mean") is not None:
                start_value = row["start"]
                start_time = (
                    dt_util.utc_from_timestamp(start_value)
                    if isinstance(start_value, (int, float))
                    else start_value
                )
                load_by_hour[dt_util.as_local(start_time).hour].append(
                    max(0.0, row["mean"])
                )

        hourly: list[dict[str, Any]] = []
        for item in forecasts[:48]:
            when = dt_util.parse_datetime(item["datetime"])
            if when is None:
                continue
            local = dt_util.as_local(when)
            baseline_values = solar_by_hour.get(local.hour, [])
            load_values = load_by_hour.get(local.hour, [])
            baseline = (
                0.65 * median(baseline_values)
                + 0.35 * (sum(baseline_values) / len(baseline_values))
                if baseline_values
                else 0.0
            )
            expected_load = median(load_values) if load_values else 1.0
            cloud = min(100.0, max(0.0, float(item.get("cloud_coverage", 50))))
            uv = max(0.0, float(item.get("uv_index", 0)))

            weather_factor = max(0.12, 1.0 - 0.0085 * cloud)
            daylight = uv > 0.05
            if next_rising and next_setting and sun_state:
                if sun_state.state == "below_horizon":
                    daylight = next_rising <= when < next_setting
                else:
                    daylight = when < next_setting or when >= next_rising
            if not daylight or uv <= 0.05:
                weather_factor = 0.0
            solar_kw = max(0.0, baseline * weather_factor)
            surplus_kw = max(0.0, solar_kw - expected_load)
            hourly.append(
                {
                    "start": local.isoformat(),
                    "solar_kw": round(solar_kw, 2),
                    "home_load_kw": round(expected_load, 2),
                    "surplus_kw": round(surplus_kw, 2),
                    "solar_kwh": round(solar_kw, 2),
                    "surplus_kwh": round(surplus_kw, 2),
                    "cloud_coverage": round(cloud),
                    "uv_index": round(uv, 1),
                }
            )

        sample_days = min(
            self.entry.data[CONF_HISTORY_DAYS], len(history[solar_entity]) // 24
        )
        confidence = (
            "high" if sample_days >= 12 else "medium" if sample_days >= 7 else "low"
        )
        return {
            "generated_at": now.isoformat(),
            "hourly": hourly,
            "forecast_solar_kwh_24h": round(
                sum(row["solar_kwh"] for row in hourly[:24]), 1
            ),
            "forecast_surplus_kwh_24h": round(
                sum(row["surplus_kwh"] for row in hourly[:24]), 1
            ),
            "confidence": confidence,
            "history_days": sample_days,
            "model": "hourly-history-weather-sun-v1",
        }
