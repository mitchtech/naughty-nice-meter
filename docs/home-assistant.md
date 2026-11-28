# Home Assistant

The gauge works without Home Assistant. With it, every control and setting becomes an entity,
the gauge can be nudged from automations and voice, and a stand-alone dashboard adds charts,
a scoreboard, and a logbook.

## 1. Add the gauge

Once the gauge is on your Wi-Fi, Home Assistant discovers it: **Settings > Devices & services**
shows "Nice-O-Meter discovered". Click **Add**. Home Assistant sets an encryption key on the gauge
as it adopts it, so from then on only Home Assistant (and ESPHome with that key) can talk to its
API.

Add it within **30 minutes of powering on the gauge**: after that the gauge stops accepting a
new key until it is unplugged and plugged back in (Home Assistant reports "provisioning closed").

If it is not discovered, add the **ESPHome** integration manually with the gauge's address
(`nice-o-meter.local` or its IP address).

Keep the device name **Nice-O-Meter** so the entity IDs match the package and dashboard below.

### Entities from the gauge

| Entity | What it does |
|---|---|
| `number.nice_o_meter_niceness` | Niceness, -10 to +10 |
| `select.nice_o_meter_zone` | Zone; choosing one sets -8, -4, 0, +4, or +8 |
| `switch.nice_o_meter_assembly_hold` | Parks the servo at center for fitting the needle |
| `number.nice_o_meter_pulse_at_center`, `..._pulse_at_coal_end`, `..._pulse_at_super_nice_end` | Calibration |
| `number.nice_o_meter_status_led_brightness` | LED brightness, 0-40% |
| `number.nice_o_meter_led_night_start_hour`, `..._led_night_end_hour` | LED night hours |
| `select.nice_o_meter_time_zone` | Time zone for the night hours and the daily reset |
| `switch.nice_o_meter_daily_reset_to_ok`, `number.nice_o_meter_daily_reset_hour` | Resets niceness to 0 every day at that hour (off by default) |
| `text.nice_o_meter_web_pin` | PIN for changes made on the gauge's web page |
| `update.nice_o_meter_firmware_update` | Installs new releases |
| `sensor.nice_o_meter_wi_fi_signal`, `..._uptime`, `..._firmware_version`, `..._ip_address` | Diagnostics |
| `button.nice_o_meter_restart` | Restart |

The web PIN entity's state is the PIN itself. Home Assistant hides it in the entity's input box,
but anyone who can read states in Home Assistant (history, the developer tools, the REST API) can
see it. Changes from Home Assistant never need the PIN.

## 2. Install the package

[`home-assistant/packages/nice_o_meter.yaml`](../home-assistant/packages/nice_o_meter.yaml) adds:

- `script.nice_o_meter_nudge`: move the needle by a number of steps, clamped to -10..+10. Use
  it from buttons, automations, or voice.
- `counter.nice_o_meter_nicer_nudges` and `counter.nice_o_meter_naughtier_nudges`: season
  tallies of nudges made through the script.
- `sensor.nice_o_meter_niceness_score`: the niceness with long-term statistics, for the season
  chart.
- `sensor.nice_o_meter_<zone>_hours_7d`: hours spent in each zone over the last week.

To install it:

1. If you don't use packages yet, add this to `configuration.yaml`:

   ```yaml
   homeassistant:
     packages: !include_dir_named packages
   ```

2. Copy `nice_o_meter.yaml` into the `packages` folder next to `configuration.yaml`.
3. Restart Home Assistant.

## 3. Add the dashboard

[`home-assistant/dashboards/nice-o-meter.yaml`](../home-assistant/dashboards/nice-o-meter.yaml)
needs [apexcharts-card](https://github.com/RomRider/apexcharts-card) from HACS. Everything else
is built in.

1. **Settings > Dashboards > Add dashboard > New dashboard from scratch.** Name it Nice-O-Meter.
2. Open it, then **Edit > three-dot menu > Raw configuration editor**, paste the file, and save.

It has two views:

- **Gauge:**
  - the needle gauge, a message for the zone, and a Christmas countdown
  - Adjust controls
  - 24-hour and 7-day charts, a zone timeline, and a season chart (daily low, average, and high)
  - time in each zone, the 7-day high and low, and the nudge counts
  - a logbook
- **Setup:** calibration, LED and time settings, the web PIN, firmware update, diagnostics, a
  nudge-count reset, and a setup logbook.

To limit who sees the Adjust controls or the Setup view, uncomment the `visibility` and `visible`
blocks in the file and list the user IDs.

## Automations

Nudge on a schedule, from a button, or by voice:

```yaml
automation:
  - alias: Nicer after tidying up
    triggers:
      - trigger: state
        entity_id: input_boolean.room_tidy
        to: "on"
    actions:
      - action: script.nice_o_meter_nudge
        data:
          delta: 1
```

Set a value directly with `number.set_value` on `number.nice_o_meter_niceness`, or a zone with
`select.select_option` on `select.nice_o_meter_zone`.

## Home Assistant and the web page together

Both work at once: the gauge holds the state, so a change from either one shows up on the other.
The gauge's logbook tags each change as coming from the web page or from Home Assistant. Nudge
counts are kept by Home Assistant, so they only count nudges made through the script.

Sharing the Home Assistant dashboard is not a safe way to show the gauge publicly. Any user who
can log in to Home Assistant can call services, whatever the dashboard hides. Use the gauge's
read-only `/view` page instead.
