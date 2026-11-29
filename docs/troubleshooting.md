# Troubleshooting

| Problem | Check |
|---|---|
| The browser flash page doesn't see the board | Use Chrome or Edge on a computer (not a phone), and a USB **data** cable. Some boards need the CP210x or CH340 USB driver. Hold BOOT while it connects if it still fails. |
| No "Nice-O-Meter Setup" Wi-Fi network | It appears when no Wi-Fi is saved, or the saved network can't be reached for about a minute, and only within 30 minutes of power-on (a gauge added to Home Assistant has no time limit). Unplug the gauge for a few seconds and plug it back in. |
| Home Assistant can't add the gauge ("provisioning closed") | Adding must happen within 30 minutes of power-on. Unplug the gauge, plug it back in, and add it again. |
| Still pulsing blue after Wi-Fi setup | The password was probably wrong, or the network is 5 GHz only (the gauge needs 2.4 GHz). Join "Nice-O-Meter Setup" again and retry. |
| `nice-o-meter.local` doesn't open | `.local` names don't cross subnets or VLANs, and some Android versions don't resolve them. Use the gauge's IP address from your router. |
| The LED stays off | Check night hours and brightness under Settings. The + wire must be on GPIO25; reversed, the LED doesn't light. |
| The LED pulses blue though the page works | Home Assistant connected earlier and is now disconnected. Restart Home Assistant or remove the gauge from it. |
| The needle jumps or the board resets when it moves | Move servo + to the 5V pin and add a 470 uF capacitor across the servo supply. |
| The needle hums | It shouldn't: the signal releases 1 s after each move. Check for a loose horn screw or a needle rubbing the face. |
| The needle points past the dial ends | Recalibrate the end pulses ([calibration.md](calibration.md)). Approach the ends in small steps. |
| The needle runs backward | Swap the Coal and Super Nice pulse values. |
| "Wrong PIN" and then "Too many wrong PINs" | Wait a minute. Forgot the PIN? Hold BOOT for 5 seconds, or change Web PIN in Home Assistant. |
| The time-in-zone chart or season chart in Home Assistant is empty | The package's sensors start recording when installed; the season chart fills in day by day. |
| The logbook says "Time unknown" | Those changes happened before the gauge reached internet time (NTP). Check that the gauge can reach the internet. |
| The needle went back to OK overnight | That is the daily reset (logbook source "Daily reset"). Turn it off or change the hour under Settings > Daily reset. |
| The daily reset didn't happen | It needs the clock (check that the logbook shows times, not "Time unknown"), the right time zone, and the gauge powered on at that hour. Nothing is logged when niceness was already 0. |
| Two gauges fight over `nice-o-meter.local` | Each kit gauge has the same name. Build each with its own `device_name`; see [home-assistant.md](home-assistant.md#more-than-one-gauge). |
| The web page shows "No PIN is set" | Nothing is wrong: the gauge is open until a PIN is chosen under Settings > PIN. |
