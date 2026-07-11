import io
import json
import os
import unittest
import urllib.error
from contextlib import redirect_stderr, redirect_stdout
from datetime import date, datetime
from unittest.mock import MagicMock, patch

import task2_weather
from task2_weather import (
    ForecastError,
    best_noon_entry,
    fetch_forecast,
    format_forecast,
    get_api_key,
    group_by_day,
    select_daily_forecasts,
    validate_forecast_payload,
)


def make_entry(year: int, month: int, day: int, hour: int, temp: float) -> dict:
    local_dt = datetime(year, month, day, hour, tzinfo=task2_weather.JAKARTA_TZ)
    return {"dt": int(local_dt.timestamp()), "main": {"temp": temp}}


class ApiKeyTests(unittest.TestCase):
    def test_reads_and_strips_api_key(self) -> None:
        with patch.dict(os.environ, {"OPENWEATHER_API_KEY": "  secret  "}):
            self.assertEqual(get_api_key(), "secret")

    def test_missing_api_key_raises_clear_error(self) -> None:
        with patch.dict(os.environ, {}, clear=True):
            with self.assertRaisesRegex(ForecastError, "env var not set"):
                get_api_key()


class PayloadTests(unittest.TestCase):
    def test_validates_payload_and_entries(self) -> None:
        entry = make_entry(2026, 7, 13, 12, 30.5)
        self.assertEqual(validate_forecast_payload({"list": [entry]}), [entry])

    def test_rejects_invalid_payload_shapes(self) -> None:
        invalid_payloads = ([], {}, {"list": []}, {"list": ["bad entry"]})
        for payload in invalid_payloads:
            with self.subTest(payload=payload):
                with self.assertRaises(ForecastError):
                    validate_forecast_payload(payload)

    def test_rejects_entry_without_usable_temperature(self) -> None:
        entry = make_entry(2026, 7, 13, 12, 30.5)
        entry["main"] = {}
        with self.assertRaisesRegex(ForecastError, "index 0"):
            validate_forecast_payload({"list": [entry]})

    def test_rejects_entry_without_usable_timestamp(self) -> None:
        entry = make_entry(2026, 7, 13, 12, 30.5)
        entry["dt"] = "not a timestamp"
        with self.assertRaisesRegex(ForecastError, "index 0"):
            validate_forecast_payload({"list": [entry]})


class FetchTests(unittest.TestCase):
    def test_fetches_valid_json_with_coordinates(self) -> None:
        entry = make_entry(2026, 7, 13, 12, 30.5)
        response = MagicMock()
        response.read.return_value = json.dumps({"list": [entry]}).encode()
        response.__enter__.return_value = response

        with patch(
            "task2_weather.urllib.request.urlopen", return_value=response
        ) as urlopen:
            self.assertEqual(fetch_forecast(-6.2, 106.8, "key"), [entry])

        request = urlopen.call_args.args[0]
        self.assertIn("lat=-6.2", request.full_url)
        self.assertIn("lon=106.8", request.full_url)
        self.assertNotIn("q=", request.full_url)
        self.assertEqual(urlopen.call_args.kwargs["timeout"], 15)

    def test_rejects_non_json_response(self) -> None:
        response = MagicMock()
        response.read.return_value = b"not json"
        response.__enter__.return_value = response
        with patch("task2_weather.urllib.request.urlopen", return_value=response):
            with self.assertRaisesRegex(ForecastError, "non-JSON"):
                fetch_forecast(-6.2, 106.8, "key")

    def test_translates_http_error(self) -> None:
        error = urllib.error.HTTPError(
            "https://example.test",
            401,
            "Unauthorized",
            hdrs=None,
            fp=io.BytesIO(b'{"message":"Invalid API key"}'),
        )
        with patch("task2_weather.urllib.request.urlopen", side_effect=error):
            with self.assertRaisesRegex(ForecastError, "HTTP 401"):
                fetch_forecast(-6.2, 106.8, "key")

    def test_translates_network_error(self) -> None:
        error = urllib.error.URLError("offline")
        with patch("task2_weather.urllib.request.urlopen", side_effect=error):
            with self.assertRaisesRegex(ForecastError, "Network error"):
                fetch_forecast(-6.2, 106.8, "key")


class ForecastSelectionTests(unittest.TestCase):
    def test_groups_entries_using_jakarta_calendar_dates(self) -> None:
        before_midnight = {
            "dt": int(datetime.fromisoformat("2026-07-12T16:00:00+00:00").timestamp()),
            "main": {"temp": 29.0},
        }
        after_midnight = {
            "dt": int(datetime.fromisoformat("2026-07-12T17:00:00+00:00").timestamp()),
            "main": {"temp": 28.0},
        }

        grouped = group_by_day([after_midnight, before_midnight])

        self.assertEqual(
            set(grouped), {date(2026, 7, 12), date(2026, 7, 13)}
        )

    def test_selects_entry_closest_to_noon(self) -> None:
        entries = [
            make_entry(2026, 7, 13, 9, 29.0),
            make_entry(2026, 7, 13, 12, 31.0),
            make_entry(2026, 7, 13, 15, 30.0),
        ]
        self.assertIs(best_noon_entry(entries), entries[1])

    def test_sorts_dates_and_selects_exactly_five(self) -> None:
        entries = [
            make_entry(2026, 7, day, 12, float(day))
            for day in (18, 15, 13, 17, 14, 16)
        ]

        selected = select_daily_forecasts(entries)

        self.assertEqual(
            [format_forecast(entry) for entry in selected],
            [
                "Mon, 13 Jul 2026: 13.00°C",
                "Tue, 14 Jul 2026: 14.00°C",
                "Wed, 15 Jul 2026: 15.00°C",
                "Thu, 16 Jul 2026: 16.00°C",
                "Fri, 17 Jul 2026: 17.00°C",
            ],
        )

    def test_rejects_fewer_than_five_dates(self) -> None:
        entries = [
            make_entry(2026, 7, day, 12, 30.0) for day in range(13, 17)
        ]
        with self.assertRaisesRegex(ForecastError, "received 4"):
            select_daily_forecasts(entries)


class MainTests(unittest.TestCase):
    def test_missing_key_returns_failure_and_writes_to_stderr(self) -> None:
        error_output = io.StringIO()
        with patch.dict(os.environ, {}, clear=True), redirect_stderr(error_output):
            exit_code = task2_weather.main()

        self.assertEqual(exit_code, 1)
        self.assertIn("ERROR: OPENWEATHER_API_KEY", error_output.getvalue())

    def test_success_prints_heading_and_five_forecasts(self) -> None:
        entries = [
            make_entry(2026, 7, day, 12, 30.0 + day / 100)
            for day in range(13, 18)
        ]
        output = io.StringIO()
        with (
            patch("task2_weather.get_api_key", return_value="key"),
            patch("task2_weather.fetch_forecast", return_value=entries),
            redirect_stdout(output),
        ):
            exit_code = task2_weather.main()

        self.assertEqual(exit_code, 0)
        output_lines = output.getvalue().splitlines()
        self.assertEqual(output_lines[0], "Weather Forecast:")
        self.assertEqual(len(output_lines[1:]), 5)


if __name__ == "__main__":
    unittest.main()
