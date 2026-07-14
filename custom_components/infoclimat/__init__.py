"""The Infoclimat integration."""
from datetime import datetime, timedelta
import urllib.parse
import async_timeout

from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.aiohttp_client import async_get_clientsession
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed
import homeassistant.util.dt as dt_util

from .const import DOMAIN, LOGGER, DEFAULT_SCAN_INTERVAL, CONF_TOKEN, CONF_STATION_ID

PLATFORMS = ["sensor"]

async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    """Set up Infoclimat from a config entry."""
    coordinator = InfoclimatDataUpdateCoordinator(
        hass,
        token=entry.data[CONF_TOKEN],
        station_id=entry.data[CONF_STATION_ID],
    )

    await coordinator.async_config_entry_first_refresh()

    hass.data.setdefault(DOMAIN, {})[entry.entry_id] = coordinator

    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    return True

async def async_unload_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    """Unload a config entry."""
    unload_ok = await hass.config_entries.async_unload_platforms(entry, PLATFORMS)
    if unload_ok:
        hass.data[DOMAIN].pop(entry.entry_id)
    return unload_ok


class InfoclimatDataUpdateCoordinator(DataUpdateCoordinator):
    """Class to manage fetching Infoclimat data."""

    def __init__(self, hass: HomeAssistant, token: str, station_id: str) -> None:
        """Initialize."""
        super().__init__(
            hass,
            LOGGER,
            name=f"Infoclimat {station_id}",
            update_interval=DEFAULT_SCAN_INTERVAL,
        )
        self.token = token
        self.station_id = station_id
        self.session = async_get_clientsession(hass)

    async def _async_update_data(self):
        """Fetch data from Infoclimat API."""
        # Query yesterday and today to ensure we always have data (especially around midnight)
        now_local = dt_util.now()
        yesterday = now_local - timedelta(days=1)
        
        start_str = yesterday.strftime("%Y-%m-%d")
        end_str = now_local.strftime("%Y-%m-%d")

        url = (
            "https://www.infoclimat.fr/opendata/?"
            "method=get&format=json&"
            f"stations[]={urllib.parse.quote(self.station_id)}&"
            f"start={start_str}&end={end_str}&"
            f"token={urllib.parse.quote(self.token)}"
        )

        try:
            async with async_timeout.timeout(15):
                response = await self.session.get(url)
                if response.status != 200:
                    raise UpdateFailed(f"Error fetching data from Infoclimat: HTTP status {response.status}")
                
                text_response = await response.text()
                if "Could not authenticate" in text_response:
                    raise UpdateFailed("Infoclimat authentication failed. Please check your token.")
                
                data = await response.json()
        except Exception as err:
            raise UpdateFailed(f"Communication error with Infoclimat API: {err}") from err

        if not isinstance(data, dict):
            raise UpdateFailed("Invalid response format received from Infoclimat")

        # Parse observations keys (date-time strings in the format YYYY-MM-DD HH:MM:SS)
        obs_keys = []
        for key in data.keys():
            try:
                # Validate key is a valid timestamp
                datetime.strptime(key, "%Y-%m-%d %H:%M:%S")
                obs_keys.append(key)
            except ValueError:
                continue

        if not obs_keys:
            raise UpdateFailed(f"No observations found in response for station {self.station_id}")

        # Sort chronologically to get the latest observation
        obs_keys.sort()
        latest_key = obs_keys[-1]
        latest_obs = data[latest_key]

        LOGGER.debug("Latest Infoclimat observation for %s is from %s: %s", self.station_id, latest_key, latest_obs)

        # Parse and sanitize fields dynamically
        parsed_data = {}

        # 1. Temperature (Kelvin -> Celsius conversion)
        temp_val = self._get_nested(latest_obs, "temperature", ["2m", "sol"])
        if temp_val is not None:
            val = float(temp_val)
            if val > 200:  # Convert Kelvin to Celsius
                val = val - 273.15
            parsed_data["temperature"] = round(val, 1)

        # 2. Humidity
        humi_val = self._get_nested(latest_obs, "humidite", ["2m"])
        if humi_val is not None:
            parsed_data["humidite"] = int(humi_val)

        # 3. Pressure (Pa -> hPa conversion)
        pres_val = self._get_nested(latest_obs, "pression", ["niveau_de_la_mer"])
        if pres_val is not None:
            val = float(pres_val)
            if val > 5000:  # Convert Pa to hPa
                val = val / 100.0
            parsed_data["pression"] = round(val, 1)

        # 4. Wind speed (m/s -> km/h conversion)
        wind_val = self._get_nested(latest_obs, "vent_moyen", ["10m"])
        if wind_val is not None:
            val = float(wind_val)
            parsed_data["vent_moyen"] = round(val * 3.6, 1)

        # 5. Wind gusts (m/s -> km/h conversion)
        gusts_val = self._get_nested(latest_obs, "vent_rafales", ["10m"])
        if gusts_val is not None:
            val = float(gusts_val)
            parsed_data["vent_rafales"] = round(val * 3.6, 1)

        # 6. Wind direction
        dir_val = self._get_nested(latest_obs, "vent_direction", ["10m", "direction_vent", "direction"])
        if dir_val is not None:
            parsed_data["direction_vent"] = int(dir_val)

        # 7. Rain cumulative (mm)
        rain_val = self._get_nested(latest_obs, "pluie", ["cumul", "total", "3h", "1h", "24h"])
        if rain_val is not None:
            parsed_data["pluie_cumul"] = round(float(rain_val), 1)

        # 8. Rain intensity (mm/h)
        rain_int = self._get_nested(latest_obs, "pluie_intensite", ["intensite", "directe"])
        if rain_int is not None:
            parsed_data["pluie_intensite"] = round(float(rain_int), 1)
        elif rain_val is not None:
            # Fallback if intensity is not present but rain is 0
            parsed_data["pluie_intensite"] = 0.0

        # 9. Solar radiation (W/m²)
        solar_val = self._get_nested(latest_obs, "radiation_solaire", ["solaire", "sol", "rayonnement", "glob", "irradiance"])
        if solar_val is not None:
            parsed_data["rayonnement_solaire"] = round(float(solar_val), 1)

        return parsed_data

    def _get_nested(self, obs: dict, primary_key: str, subkeys: list) -> float:
        """Helper to get nested values from JSON response."""
        # Check if the primary key exists
        if primary_key not in obs:
            # Try keys that contain the primary key
            fallback_key = next((k for k in obs.keys() if primary_key in k), None)
            if fallback_key:
                primary_key = fallback_key
            else:
                return None

        val = obs[primary_key]
        if isinstance(val, dict):
            # Try specified subkeys
            for sk in subkeys:
                if sk in val:
                    return val[sk]
            # If subkeys not found, take the first value
            if val:
                return next(iter(val.values()))
            return None
        
        return val
