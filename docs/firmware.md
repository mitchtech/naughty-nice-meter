# Firmware

The Nice-O-Meter runs [ESPHome](https://esphome.io) with one custom component, `nice_web`, that
serves the gauge's own web page. It works with no other software, and with Home Assistant if you
have it. Both can be used at the same time: the gauge holds the state, and a change from either
side shows up on the other within a second or two.

## Flashing

### From the browser (easiest)

1. Plug the ESP32 into your computer with a USB data cable.
2. Open the [project site](https://mitchtech.github.io/naughty-nice-meter/) in Chrome or Edge on a
   computer and click **Install**.
3. When it finishes, choose your Wi-Fi network and enter its password in the same dialog.

### From ESPHome

```sh
git clone https://github.com/mitchtech/naughty-nice-meter
cd naughty-nice-meter
esphome run firmware/nice-o-meter.yaml -s nice_web_source ../components
```

Or adopt it from the ESPHome dashboard once it is on your network: the firmware announces
itself and links back to this repository.

### Your own config

To add your own Wi-Fi, API key, and OTA password (as the author does), include `core.yaml` as a
package and supply the rest:

```yaml
substitutions:
  timezone: America/Los_Angeles
packages:
  gauge: github://mitchtech/naughty-nice-meter/firmware/core.yaml@v1.0.0
esphome:
  name: nice-o-meter
  friendly_name: Nice-O-Meter
esp32:
  board: esp32dev
  framework:
    type: esp-idf
logger:
api:
  encryption:
    key: !secret nice_o_meter_api_key
ota:
  - platform: esphome
    password: !secret ota_password
wifi:
  ssid: !secret wifi_ssid
  password: !secret wifi_password
  ap: {}
captive_portal:
```

`core.yaml` documents its substitutions (pins, time zone, night hours, initial PIN).

## First boot and Wi-Fi

If no Wi-Fi is set, the gauge opens a **Nice-O-Meter Setup** network. Join it from a phone; a
setup page opens (or browse to `192.168.4.1`). Pick your network, enter its password, and tap
**Connect**. The page then says where to find the gauge (`http://nice-o-meter.local`), and the
setup network closes as the gauge joins your Wi-Fi. The status LED pulses blue until it is
connected, then shows the zone color.

<picture><source media="(prefers-color-scheme: dark)" srcset="images/setup-wifi-dark.png"><img src="images/setup-wifi.png" alt="Choosing a network" width="300"></picture>
<picture><source media="(prefers-color-scheme: dark)" srcset="images/setup-joining-dark.png"><img src="images/setup-joining.png" alt="After Connect" width="300"></picture>

Setup is open for **30 minutes after the gauge is powered on**. That window also covers adding the
gauge to Home Assistant, and it closes early once both are done. Missed it? Unplug the gauge for a
few seconds and plug it back in.

| First boot | Setup window |
|---|---|
| <picture><source media="(prefers-color-scheme: dark)" srcset="diagrams/first-boot-dark.svg"><img src="diagrams/first-boot.svg" alt="First boot: Wi-Fi from the browser over USB or from the setup network, then the web page and Home Assistant" width="360"></picture> | <picture><source media="(prefers-color-scheme: dark)" srcset="diagrams/setup-window-dark.svg"><img src="diagrams/setup-window.svg" alt="Setup window: open at power-on, closed after 30 minutes or once Wi-Fi and the Home Assistant key are both set, reopened by unplugging" width="360"></picture> |

## The web page

Browse to `http://nice-o-meter.local/` (or the gauge's IP address; `.local` names do not cross
between subnets or VLANs).

| Part | What it does |
|---|---|
| Gauge | The needle, zone, a message for the zone, and a countdown to Christmas |
| Adjust | Naughtier -1 / Nicer +1, a slider from -10 to +10, and one button per zone |
| Last 7 days | A chart of niceness over the week, drawn from the logbook |
| Logbook | The last changes, with when and where each came from (Web, Home Assistant, a restart, or the daily reset) |
| Settings | LED brightness, night hours, time zone, daily reset, calibration, PIN, and firmware upload |
| `/view` | The gauge alone, with no controls: for a TV, a tablet on the wall, or sharing |

<picture><source media="(prefers-color-scheme: dark)" srcset="images/web-ui-desktop-dark.png"><img src="images/web-ui-desktop.png" alt="Web page: gauge, adjust controls, 7-day chart, logbook, and settings"></picture>

The page follows the device's light or dark mode. Settings, with every section open:

<picture><source media="(prefers-color-scheme: dark)" srcset="images/web-ui-settings-dark.png"><img src="images/web-ui-settings.png" alt="Settings: status LED and time, daily reset, calibration, PIN, and firmware update" width="360"></picture>

### The PIN

Anyone on your network can **view** the gauge. **Changing** anything needs the web PIN (4 to 8
digits), which is checked on the device.

- Until a PIN is set, the gauge is open and the page says so. Set one under Settings > PIN.
- Five wrong PINs lock changes for one minute.
- Forgot it? Hold the board's **BOOT** button for 5 seconds, or change the **Web PIN** entity in
  Home Assistant.
- The PIN travels over plain HTTP on your local network, so it keeps children honest rather than
  stopping a determined attacker.

<picture><source media="(prefers-color-scheme: dark)" srcset="diagrams/pin-dark.svg"><img src="diagrams/pin.svg" alt="PIN states: no PIN, PIN set, and locked for a minute after five wrong PINs" width="420"></picture>

### Firmware upload from the page

Settings > Firmware update accepts an `.ota.bin` file from a release. It needs a PIN. With Home
Assistant, the **Firmware update** entity offers new releases directly.

### Network firmware updates

The kit accepts ESPHome's own network updates (port 3232) **without a password**, so anyone on
your network with ESPHome can flash the gauge. The PIN guards only the web page's upload. A
password cannot ship in a public firmware, because every gauge would share it. To close this,
flash [your own config](#your-own-config) with an OTA password; after that, update with ESPHome.

The **Nice-O-Meter Setup** network is open (it has no password). It appears during the setup
window after power-on, and on a gauge added to Home Assistant also whenever home Wi-Fi is down
for a minute, which is ESPHome's standard fallback. Someone in range could use it to point the
gauge at a different Wi-Fi network, but firmware uploads there still need the web PIN, and with
no PIN set they are refused.

## Status LED

| LED | Meaning |
|---|---|
| Zone color (red, orange, warm white, light green, green) | Connected and showing the current zone |
| Slow blue pulse | Wi-Fi is down, or Home Assistant disconnected after having connected |
| Off | Night hours, or brightness set to 0 |

Night hours default to 22:00 to 07:00 and are set under Settings > Status LED and time. Set the
start and end to the same hour to keep the LED on all night. The clock comes from internet time
(NTP), so night hours work without Home Assistant; pick your time zone in the same place.

<picture><source media="(prefers-color-scheme: dark)" srcset="diagrams/led-states-dark.svg"><img src="diagrams/led-states.svg" alt="LED states: blue pulse while Wi-Fi is down, zone color when connected, off at night" width="380"></picture>

## Daily reset

Turn on Settings > Daily reset > **Reset to OK every day** to send the needle back to 0 (OK) once a
day. It happens when the gauge's clock reaches the chosen hour, midnight by default, in the
selected time zone, and the logbook shows it as "Daily reset". It is off until you turn it on. The
gauge has to be on, with the time set, at that hour: a gauge that is unplugged then skips that
day's reset. Pick an hour other than 2:00 where clocks change for daylight saving time.

The hour is also a Home Assistant entity, so an automation can move it, for example later at
weekends. If niceness is already 0 at that hour, nothing is logged.

<picture><source media="(prefers-color-scheme: dark)" srcset="diagrams/daily-reset-dark.svg"><img src="diagrams/daily-reset.svg" alt="Daily reset: every half second, if it is on, the clock is set, and it is the reset hour on the hour, set niceness to 0 once and log it" width="420"></picture>

## Home Assistant

See [home-assistant.md](home-assistant.md). In short: Home Assistant discovers the gauge, and
every setting on the web page is also an entity.

## Saved state

Niceness, calibration, brightness, night hours, time zone, daily reset and its hour, PIN, and the
logbook are stored in flash and survive restarts and updates. The logbook keeps the last 200 changes. It is saved every
5 minutes and before a restart or update, so pulling the plug can lose the last few minutes of
entries.

Each logbook entry records the new niceness, the time, and where the change came from:

<picture><source media="(prefers-color-scheme: dark)" srcset="diagrams/data-flow-dark.svg"><img src="diagrams/data-flow.svg" alt="Data flow: the web page, Home Assistant, start-up, and the daily reset set the niceness, which drives the servo, zone, LED, and logbook; the logbook is saved to flash" width="520"></picture>

## Pins

See [wiring.md](wiring.md). Defaults: servo on GPIO13, LED on GPIO25 (+), GPIO26 (data), and
GPIO27 (-). Change them with the `servo_pin`, `led_pin`, `led_power_pin`, and `led_ground_pin`
substitutions.
