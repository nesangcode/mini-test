import json
import os
import sys
import urllib.error
import urllib.parse
import urllib.request
from datetime import date, datetime, timedelta, timezone
from math import isfinite
from typing import Any, cast

ForecastEntry = dict[str, Any]

JAKARTA_TZ = timezone(timedelta(hours=7))  # GMT+7

API_ENDPOINT = "https://api.openweathermap.org/data/2.5/forecast"
JAKARTA_LATITUDE = -6.2088
JAKARTA_LONGITUDE = 106.8456
UNITS = "metric"  # Celsius
FORECAST_DAYS = 5


class ForecastError(Exception):
    """An expected error while retrieving or processing forecast data."""


def get_api_key() -> str:
    key = os.environ.get("OPENWEATHER_API_KEY", "").strip()
    if not key:
        raise ForecastError(
            "OPENWEATHER_API_KEY env var not set.\n"
            "Get a key at https://home.openweathermap.org/api_keys and "
            "export it as OPENWEATHER_API_KEY before running this script."
        )
    return key


def fetch_forecast(
    latitude: float, longitude: float, api_key: str
) -> list[ForecastEntry]:
    params = {
        "lat": latitude,
        "lon": longitude,
        "appid": api_key,
        "units": UNITS,
        # Five days with one forecast every three hours.
        "cnt": 40,
    }
    url = API_ENDPOINT + "?" + urllib.parse.urlencode(params)

    req = urllib.request.Request(url, headers={"Accept": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=15) as response:
            body = response.read().decode("utf-8", "replace")
    except urllib.error.HTTPError as exc:
        details = exc.read().decode("utf-8", "replace").strip()
        suffix = f": {details}" if details else ""
        raise ForecastError(
            f"HTTP {exc.code} from OpenWeatherMap: "
            f"{exc.reason}{suffix}"
        ) from exc
    except urllib.error.URLError as exc:
        raise ForecastError(
            f"Network error contacting OpenWeatherMap: {exc.reason}"
        ) from exc

    try:
        payload = json.loads(body)
    except json.JSONDecodeError as exc:
        raise ForecastError("OpenWeatherMap returned a non-JSON response.") from exc

    return validate_forecast_payload(payload)


def validate_forecast_payload(payload: object) -> list[ForecastEntry]:
    """Return validated forecast entries from an OpenWeatherMap payload."""
    if not isinstance(payload, dict):
        raise ForecastError("Unexpected API response: expected a JSON object.")

    entries = payload.get("list")
    if not isinstance(entries, list) or not entries:
        raise ForecastError("Unexpected API response: no forecast entries found.")

    validated: list[ForecastEntry] = []
    for index, entry in enumerate(entries):
        if not isinstance(entry, dict):
            raise ForecastError(f"Invalid forecast entry at index {index}.")
        _entry_values(entry, index=index)
        validated.append(cast(ForecastEntry, entry))
    return validated


def _entry_values(
    entry: ForecastEntry, *, index: int | None = None
) -> tuple[datetime, float]:
    """Extract and validate the local datetime and temperature of an entry."""
    location = f" at index {index}" if index is not None else ""
    timestamp = entry.get("dt")
    main_data = entry.get("main")
    temperature = main_data.get("temp") if isinstance(main_data, dict) else None

    numeric_timestamp = isinstance(timestamp, (int, float)) and not isinstance(
        timestamp, bool
    )
    numeric_temperature = isinstance(temperature, (int, float)) and not isinstance(
        temperature, bool
    )
    if not numeric_timestamp or not numeric_temperature:
        raise ForecastError(f"Invalid forecast entry{location}.")

    timestamp_value = float(timestamp)
    temperature_value = float(temperature)
    if not isfinite(timestamp_value) or not isfinite(temperature_value):
        raise ForecastError(f"Invalid forecast entry{location}.")

    try:
        local_dt = datetime.fromtimestamp(timestamp_value, tz=JAKARTA_TZ)
    except (OSError, OverflowError, ValueError) as exc:
        raise ForecastError(f"Invalid forecast timestamp{location}.") from exc
    return local_dt, temperature_value


def best_noon_entry(day_entries: list[ForecastEntry]) -> ForecastEntry:
    """Pick the 3-hour entry closest to 12:00 noon local time for one day."""
    if not day_entries:
        raise ForecastError("Cannot select a forecast from an empty day.")

    def distance_from_noon(entry: ForecastEntry) -> float:
        local_dt, _ = _entry_values(entry)
        noon = local_dt.replace(hour=12, minute=0, second=0, microsecond=0)
        return abs((local_dt - noon).total_seconds())

    return min(day_entries, key=distance_from_noon)


def group_by_day(entries: list[ForecastEntry]) -> dict[date, list[ForecastEntry]]:
    """Group forecast entries by Jakarta calendar date."""
    grouped: dict[date, list[ForecastEntry]] = {}
    for entry in entries:
        local_dt, _ = _entry_values(entry)
        grouped.setdefault(local_dt.date(), []).append(entry)
    return grouped


def select_daily_forecasts(
    entries: list[ForecastEntry], days: int = FORECAST_DAYS
) -> list[ForecastEntry]:
    """Select the closest-to-noon forecast for the first requested dates."""
    if days < 1:
        raise ValueError("days must be at least 1")

    grouped = group_by_day(entries)
    day_keys = sorted(grouped)
    if len(day_keys) < days:
        raise ForecastError(
            f"Expected at least {days} Jakarta forecast dates, "
            f"but received {len(day_keys)}."
        )
    return [best_noon_entry(grouped[day]) for day in day_keys[:days]]


def format_forecast(entry: ForecastEntry) -> str:
    """Format one validated forecast entry for command-line output."""
    local_dt, temperature = _entry_values(entry)
    return f"{local_dt.strftime('%a, %d %b %Y')}: {temperature:.2f}°C"


def main() -> int:
    try:
        api_key = get_api_key()
        entries = fetch_forecast(
            JAKARTA_LATITUDE, JAKARTA_LONGITUDE, api_key
        )
        forecasts = select_daily_forecasts(entries)
    except ForecastError as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1

    print("Weather Forecast:")
    for forecast in forecasts:
        print(format_forecast(forecast))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
