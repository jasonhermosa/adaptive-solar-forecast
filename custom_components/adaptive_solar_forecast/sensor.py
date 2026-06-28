"""Sensors for Adaptive Solar Forecast."""

from typing import Any

from homeassistant.components.sensor import (
    SensorDeviceClass,
    SensorEntity,
    SensorStateClass,
)
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import UnitOfEnergy
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .const import DOMAIN


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddConfigEntryEntitiesCallback,
) -> None:
    """Set up forecast sensors."""
    coordinator = hass.data[DOMAIN][entry.entry_id]
    async_add_entities(
        [
            SolarForecastEnergySensor(coordinator, entry),
            SolarForecastSurplusSensor(coordinator, entry),
        ]
    )


class SolarForecastEnergySensor(CoordinatorEntity, SensorEntity):
    """Total predicted solar energy."""

    _attr_has_entity_name = True
    _attr_name = "Solar forecast next 24 hours"
    _attr_device_class = SensorDeviceClass.ENERGY
    _attr_native_unit_of_measurement = UnitOfEnergy.KILO_WATT_HOUR
    _attr_state_class = SensorStateClass.MEASUREMENT

    def __init__(self, coordinator, entry: ConfigEntry) -> None:
        super().__init__(coordinator)
        self._attr_unique_id = f"{entry.entry_id}_solar_24h"

    @property
    def native_value(self) -> float:
        return self.coordinator.data["forecast_solar_kwh_24h"]

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        return {
            "generated_at": self.coordinator.data["generated_at"],
            "confidence": self.coordinator.data["confidence"],
            "history_days": self.coordinator.data["history_days"],
            "model": self.coordinator.data["model"],
            "hourly": self.coordinator.data["hourly"],
        }


class SolarForecastSurplusSensor(CoordinatorEntity, SensorEntity):
    """Predicted solar energy available after expected home load."""

    _attr_has_entity_name = True
    _attr_name = "Solar surplus forecast next 24 hours"
    _attr_device_class = SensorDeviceClass.ENERGY
    _attr_native_unit_of_measurement = UnitOfEnergy.KILO_WATT_HOUR
    _attr_state_class = SensorStateClass.MEASUREMENT

    def __init__(self, coordinator, entry: ConfigEntry) -> None:
        super().__init__(coordinator)
        self._attr_unique_id = f"{entry.entry_id}_surplus_24h"

    @property
    def native_value(self) -> float:
        return self.coordinator.data["forecast_surplus_kwh_24h"]

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        return {
            "generated_at": self.coordinator.data["generated_at"],
            "confidence": self.coordinator.data["confidence"],
            "hourly": self.coordinator.data["hourly"],
        }
