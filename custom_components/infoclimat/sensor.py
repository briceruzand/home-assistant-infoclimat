"""Platform for sensor integration."""
from homeassistant.components.sensor import (
    SensorDeviceClass,
    SensorEntity,
    SensorStateClass,
)
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity import DeviceInfo
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .const import DOMAIN, SENSOR_TYPES, CONF_STATION_ID
from .__init__ import InfoclimatDataUpdateCoordinator

async def async_setup_entry(
    hass: HomeAssistant, entry: ConfigEntry, async_add_entities: AddEntitiesCallback
) -> None:
    """Set up Infoclimat sensor platform."""
    coordinator: InfoclimatDataUpdateCoordinator = hass.data[DOMAIN][entry.entry_id]

    # Only add sensors that are present in the coordinator data to avoid creating unused sensors
    entities = []
    station_id = entry.data[CONF_STATION_ID]

    for sensor_key, (device_class, unit, state_class, icon) in SENSOR_TYPES.items():
        if sensor_key in coordinator.data:
            entities.append(
                InfoclimatSensor(
                    coordinator,
                    station_id=station_id,
                    sensor_key=sensor_key,
                    device_class=device_class,
                    unit=unit,
                    state_class=state_class,
                    icon=icon,
                )
            )

    async_add_entities(entities, update_before_add=True)


class InfoclimatSensor(CoordinatorEntity, SensorEntity):
    """Representation of an Infoclimat weather sensor."""

    def __init__(
        self,
        coordinator: InfoclimatDataUpdateCoordinator,
        station_id: str,
        sensor_key: str,
        device_class: str | None,
        unit: str,
        state_class: str,
        icon: str,
    ) -> None:
        """Initialize the sensor."""
        super().__init__(coordinator)
        self.station_id = station_id
        self.sensor_key = sensor_key
        self._attr_device_class = device_class
        self._attr_native_unit_of_measurement = unit
        self._attr_state_class = state_class
        self._attr_icon = icon

        # Unique ID & Entity Name
        self._attr_unique_id = f"infoclimat_{station_id}_{sensor_key}"
        
        # Format a friendly name
        friendly_key = sensor_key.replace("_", " ").title()
        self._attr_name = f"Infoclimat {station_id} {friendly_key}"

        # Device Info grouping all sensors under the same weather station
        self._attr_device_info = DeviceInfo(
            identifiers={(DOMAIN, station_id)},
            name=f"Station Infoclimat {station_id}",
            manufacturer="Infoclimat",
            model="StatIC Weather Station",
            configuration_url=f"https://www.infoclimat.fr/observations-meteo/temps-reel/station/{station_id}.html",
        )

    @property
    def native_value(self):
        """Return the state of the sensor."""
        return self.coordinator.data.get(self.sensor_key)
