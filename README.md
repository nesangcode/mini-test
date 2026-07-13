# Mini Tasks

Two small command-line programs written in **Python 3.10+** using only the Python standard library.

## Requirements

* Python 3.10 or newer
* An internet connection for Task 2
* A free OpenWeatherMap API key for Task 2

No third-party packages or `pip install` are required.

## Files

| File                    | Description                                                                                           |
| ----------------------- | ----------------------------------------------------------------------------------------------------- |
| `task1_numbers.py`      | Prints numbers from 100 to 1, skips primes, and applies Foo/Bar/FooBar substitutions.                 |
| `task2_weather.py`      | Prints one forecast temperature per day for five Jakarta calendar dates using the OpenWeatherMap API. |
| `test_task1_numbers.py` | Tests Task 1 logic and its complete output.                                                           |
| `test_task2_weather.py` | Tests Task 2 logic, validation, error handling, and HTTP behavior.                                    |
| `ss_task1_numbers.png` | Screenshot of Task 1 run output |
| `ss_task2_weather.png` | Screenshot of Task 2 run output |
---

## Task 1 — Foo / Bar / FooBar

The program:

1. Creates the numbers from 1 through 100.
2. Reverses their order.
3. Skips all prime numbers.
4. Replaces numbers divisible by 3 with `Foo`.
5. Replaces numbers divisible by 5 with `Bar`.
6. Replaces numbers divisible by both 3 and 5 with `FooBar`.
7. Prints the results horizontally as a comma-separated line.

Prime numbers are skipped before substitutions are applied. Therefore, prime numbers such as 3 and 5 are not printed as `Foo` or `Bar`.

### Run

```bash
python task1_numbers.py
```

### Expected output

```text
Bar, Foo, 98, Foo, Bar, 94, Foo, 92, 91, FooBar, 88, Foo, 86, Bar, Foo, 82, Foo, Bar, Foo, 77, 76, FooBar, 74, Foo, Bar, Foo, 68, Foo, Bar, 64, Foo, 62, FooBar, 58, Foo, 56, Bar, Foo, 52, Foo, Bar, 49, Foo, 46, FooBar, 44, Foo, Bar, Foo, 38, Foo, Bar, 34, Foo, 32, FooBar, 28, Foo, 26, Bar, Foo, 22, Foo, Bar, Foo, 16, FooBar, 14, Foo, Bar, Foo, 8, Foo, 4, 1
```

---

## Task 2 — Jakarta five-day forecast

The program uses OpenWeatherMap's free **5-day / 3-hour forecast** endpoint:

```text
/data/2.5/forecast
```

Because the API returns data in three-hour intervals, the program:

1. Requests the forecast using Jakarta's coordinates.
2. Converts each forecast timestamp to Jakarta local time.
3. Groups the entries by local calendar date.
4. Selects the entry closest to 12:00 noon for each date.
5. Prints one temperature for each of the first five available dates.

> **Assumption:** "Next 5 days" means the first five Jakarta calendar dates
> available in the API response. The current date counts as day one when
> forecast data is available for it. One forecast closest to noon is shown per
> date.

### Configure the API key

The API key is read from the `OPENWEATHER_API_KEY` environment variable and is never stored in the source code.

Create a free API key at:

https://home.openweathermap.org/api_keys

#### Linux or macOS

```bash
export OPENWEATHER_API_KEY="your_key_here"
python task2_weather.py
```

#### Windows PowerShell

```powershell
$env:OPENWEATHER_API_KEY = "your_key_here"
python task2_weather.py
```

#### Windows Command Prompt

```cmd
set OPENWEATHER_API_KEY=your_key_here
python task2_weather.py
```

### Example output

The dates and temperatures depend on the live forecast.

```text
Weather Forecast:
Mon, 13 Jul 2026: 30.18°C
Tue, 14 Jul 2026: 29.74°C
Wed, 15 Jul 2026: 30.42°C
Thu, 16 Jul 2026: 31.06°C
Fri, 17 Jul 2026: 30.51°C
```

> A newly created OpenWeatherMap API key may take several minutes to activate.
> If the API returns an `Invalid API key` error immediately after registration, retry later.

---

## Tests

Run the complete test suite with Python's standard-library test runner:

```bash
python -m unittest discover -v
```

The tests mock HTTP responses, so they do not require internet access or an API
key. No third-party test framework is needed.

---

## Error handling

`task2_weather.py` reports a clear error when:

* `OPENWEATHER_API_KEY` is not set.
* The API request cannot be completed.
* OpenWeatherMap returns an error response.
* The response does not contain enough usable forecast data.

## Security

* API keys are read from OS environment variables.
* No credentials or personal tokens are committed to the repository.
* `.gitignore` excludes `.env` and `.env.*` files.
