# Wiring

The Nice-O-Meter needs no soldering: the servo and the status LED plug straight onto the ESP32
dev board's male header pins with their own connectors or female dupont jumpers. One USB cable
powers everything.

<picture><source media="(prefers-color-scheme: dark)" srcset="diagrams/wiring-dark.svg"><img src="diagrams/wiring.svg" alt="Wiring: servo signal to GPIO13, + to 3V3, - to GND; LED + to GPIO25, data to GPIO26, - to GPIO27"></picture>

## Parts

| Part | Notes |
|---|---|
| ESP32 dev board | Classic ESP32 (ESP32-D0WD), 4 MB flash, **38-pin DevKitC layout**, male headers, up to 56 x 29 mm. Tested on an ESP32-D0WDQ6-V3 board. |
| Turnigy TG9e micro servo | 9 g analog servo, SG90 class, stock single-arm horn |
| WS2812 / NeoPixel breakout | One LED, up to 10 mm across, with a 3-pin plug ordered **+, DIN, -** |
| USB cable | 5 V, 1 A or more. A data cable lets you flash with the case closed. |

## Pin map

| Function | Header pin | Notes |
|---|---|---|
| Servo signal | **GPIO13** | LEDC PWM at 50 Hz |
| Servo + | **3V3** | Tested working. See "Servo power" below for 5 V. |
| Servo - | **GND** | |
| LED + | **GPIO25** | Driven high by the firmware |
| LED DIN | **GPIO26** | WS2812 data |
| LED - | **GPIO27** | Driven low by the firmware |

GPIO25, 26, and 27 sit next to each other on the left header of a 38-pin DevKitC (between GPIO33
and GPIO14), so the LED's 3-pin plug fits straight on with no splitter. **The + wire must go on
GPIO25.** The plug fits either way round, and reversed it drives the LED backward.

None of these pins is an ESP32 strapping pin (0, 2, 5, 12, 15), so nothing here can stop the board
from booting. GPIO0 is only read, as the BOOT button (hold 5 seconds to clear the web PIN).

### Why the LED runs from GPIO pins

Powering one LED from GPIOs keeps the wiring to a single plug. The firmware sets 40 mA drive
strength on the two power pins and caps LED brightness at 40%, because a WS2812 at full white
draws more than a GPIO should source or sink. Running it at 3.3 V also avoids the data-level
problem a 5 V WS2812 has with 3.3 V logic.

## Servo power

The TG9e is rated for 4.8 to 6 V. On the 3V3 pin it is slower and weaker, but the needle is
light and it works; this is the tested setup.

For more torque, move the servo + wire to the **5V / VIN** pin (USB power). The 3.3 V signal on
GPIO13 still drives it. If the board resets when the needle moves, add a capacitor of about
470 uF across the servo supply, close to the servo.

## Board placement in the case

- Foam-taped to the back panel between guide rails, above the upper servo fin, component side
  toward the panel, header pins pointing forward. There is about 30 mm of depth for pins and plugs.
- The USB end points toward the right wall (seen from the front), with about 40 mm of room for
  the plug. The cable runs down inside the case and out through the round hole low in the back
  panel, just right of the servo.
- The LED wires run up and over the dial face through the groove under the roof.

## Dial geometry (for firmware changes)

<picture><source media="(prefers-color-scheme: dark)" srcset="diagrams/dial-dark.svg"><img src="diagrams/dial.svg" alt="Dial: niceness -10 to +10 maps to -80 to +80 degrees, 8 degrees per step; zone boundaries at plus or minus 2 and 6; the needle clears about 84 degrees" width="560"></picture>

| Zone | Needle angle | Niceness |
|---|---|---|
| COAL | -80 to -48 degrees | -10 to -7 |
| NAUGHTY | -48 to -16 degrees | -6 to -3 |
| OK | -16 to +16 degrees | -2 to +2 |
| NICE | +16 to +48 degrees | +3 to +6 |
| SUPER NICE | +48 to +80 degrees | +7 to +10 |

Angle 0 is straight up, and positive is clockwise seen from the front. Each step of 1 in niceness
is one 8 degree tick. The needle clears the case to about +/-84 degrees and there are no end
stops, so the firmware clamps every move.
