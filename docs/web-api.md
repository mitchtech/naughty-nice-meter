# Web API

The gauge's web page uses a small JSON API that anything on your network can call. Reading is
open; changing needs the web PIN once one is set.

Base URL: `http://nice-o-meter.local` (or the gauge's IP address).

<picture><source media="(prefers-color-scheme: dark)" srcset="diagrams/web-change-dark.svg"><img src="diagrams/web-change.svg" alt="A change from the web page: the HTTP task checks the lockout, PIN, and value, then defers the change to the main loop, which moves the needle, logs it, and saves the logbook" width="640"></picture>

## `GET /api/state`

Current state. Add `?full=1` to include the list of time zones.

```json
{
  "n": -3, "zone": "Naughty",
  "led": 20, "led_max": 40, "night_start": 22, "night_end": 7,
  "pulse_coal": 2300, "pulse_center": 1500, "pulse_super": 650,
  "reset_hour": 0, "daily_reset": false, "hold": false,
  "tz": "America/Los_Angeles", "clock": true, "epoch": 1795656425, "uptime": 31,
  "ha": true, "pin_set": false, "name": "Nice-O-Meter",
  "version": "2026.10.2", "release": "1.0.0"
}
```

| Field | Meaning |
|---|---|
| `n` | Niceness, -10 to +10 (`null` before it is known) |
| `zone` | Coal, Naughty, OK, Nice, or Super Nice |
| `led`, `led_max` | Status LED brightness and its cap, in percent |
| `night_start`, `night_end` | LED night hours, 0-23 (equal means no night mode) |
| `pulse_*` | Calibration pulse widths in microseconds |
| `daily_reset`, `reset_hour` | The daily reset to OK is on, and its hour, 0-23 |
| `hold` | Assembly hold is on |
| `tz` | Time zone (IANA name) |
| `clock`, `epoch` | The clock is set, and the current UTC time |
| `uptime` | Seconds since boot |
| `ha` | Home Assistant is connected |
| `pin_set` | A web PIN is set |
| `version`, `release` | ESPHome version and Nice-O-Meter release |

## `GET /api/log`

The logbook, oldest first, up to 200 entries:

```json
[{"t": 1795656393, "v": -3, "s": 2}, {"t": 1795656510, "v": -2, "s": 1}]
```

`t` is a UTC epoch (0 if the clock was never set), `v` is the niceness, and `s` is the source:
`0` Home Assistant or another API client, `1` the web page, `2` start-up, `3` the daily reset. Back-to-back restarts
with no change between them, such as the reboot every 15 minutes while the gauge waits for Wi-Fi
setup, are logged once.

## `POST /api/set`

Form-encoded (`application/x-www-form-urlencoded`) fields `pin`, `key`, and `value`.

| `key` | `value` |
|---|---|
| `niceness` | -10 to 10 |
| `nudge` | Amount to add, for example `1` or `-1` (clamped to -10..10) |
| `zone` | `Coal`, `Naughty`, `OK`, `Nice`, or `Super Nice` (sets -8, -4, 0, 4, or 8) |
| `led` | 0 to 40 |
| `night_start`, `night_end` | 0 to 23 |
| `daily_reset` | `1` or `0` |
| `reset_hour` | 0 to 23 |
| `tz` | One of the time zones from `/api/state?full=1` |
| `pulse_coal`, `pulse_center`, `pulse_super` | 500 to 2500 |
| `hold` | `1` or `0` |
| `pin` | New PIN (4-8 digits), or empty to remove it |

```sh
curl -d "pin=1234&key=nudge&value=1" http://nice-o-meter.local/api/set
```

| Status | Meaning |
|---|---|
| 200 | Accepted; the change applies within a moment |
| 400 | Unknown key or bad value |
| 401 | Missing or wrong PIN |
| 409 | Locked for a minute after five wrong PINs |

<picture><source media="(prefers-color-scheme: dark)" srcset="diagrams/pin-dark.svg"><img src="diagrams/pin.svg" alt="PIN states: no PIN, PIN set, and locked for a minute after five wrong PINs" width="380"></picture>

## `POST /update`

ESPHome's firmware upload (multipart, field `update`), guarded by the PIN as a query parameter:
`/update?pin=1234`. Refused with 401 when no PIN is set or the PIN is wrong, including on the
setup network.

## Pages

| Path | Page |
|---|---|
| `/` | The full web page |
| `/view` | Read-only gauge for displays |

While the setup network is up, every page is the Wi-Fi setup page, and the API is not served.

## Examples

Read the niceness and zone (needs `jq`):

```sh
curl -s http://nice-o-meter.local/api/state | jq '{n, zone}'
```

Nudge from a script, a cron job, or a Stream Deck button:

```sh
curl -fsS -d "pin=$NICE_PIN&key=nudge&value=1" http://nice-o-meter.local/api/set
```

Python, standard library only:

```python
import json, urllib.parse, urllib.request

GAUGE = "http://nice-o-meter.local"

def state():
    with urllib.request.urlopen(f"{GAUGE}/api/state") as r:
        return json.load(r)

def set_value(key, value, pin=""):
    data = urllib.parse.urlencode({"pin": pin, "key": key, "value": value}).encode()
    urllib.request.urlopen(f"{GAUGE}/api/set", data=data).close()  # raises on 400, 401, 409

set_value("zone", "Super Nice", pin="1234")
print(state()["zone"])
```

A change is applied on the gauge's next loop, so a read straight after a `200` can still show
the old value for a moment.

Home Assistant users do not need this API: the gauge's entities do the same through the
encrypted native API ([home-assistant.md](home-assistant.md)).
