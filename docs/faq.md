# FAQ

**Do I need Home Assistant?** No. The gauge has its own web page, and everything can be set
there. Home Assistant adds automations, voice, and a dashboard with longer history.

**Does it need the internet?** Only for the time of day (NTP), which the LED night hours, the
daily reset, and the logbook times use, and for checking for firmware updates. The web page,
the PIN, and Home Assistant all work on your local network. Without internet the gauge still
moves and logs changes, as "Time unknown".

**Is there an app or an account?** No. The gauge serves its own web page, and nothing goes
through a cloud service.

**Can it go back to OK every morning?** Yes: Settings > Daily reset. Pick the hour; midnight is
the default. See [firmware.md](firmware.md#daily-reset).

**Can I have one per child?** Yes, but give each its own name before flashing, and copy the Home
Assistant package and dashboard per gauge. See
[home-assistant.md](home-assistant.md#more-than-one-gauge).

**How much power does it use?** Well under a watt on average: the servo only draws while the
needle moves, and the LED is capped at 40% brightness. Any 5 V, 1 A USB supply is plenty.

**Can a child change it from their own tablet?** Not once a PIN is set: anyone on the network can
look, but changes need the PIN. Five wrong guesses lock changes for a minute.

**Can I share the gauge with family outside the house?** Not directly: the web page is only on
your local network, on purpose. Show the read-only `/view` page on a screen at home, or share a
photo. Do not put the gauge on the internet with port forwarding.

**Can I use a different ESP32 board?** Any classic ESP32 works with the firmware. The case fits a
38-pin DevKitC (56 x 29 mm); for other sizes change `board_l`, `board_w`, and `board_standoff` and
reprint the back panel. On a 30-pin board GPIO25/26/27 are still adjacent, but check your pinout.

**Can I use an SG90 instead of a TG9e?** Very likely: they share the SG90-class size. Print the
coupon first and calibrate the end pulses.

**Is there a version without the Whoville look?** `meter.py` also builds a vintage VU-meter look
(`variant=vu`) on the same internals, but it is not published or maintained here. See
[design.md](design.md).

**Can I change the lettering?** The dial lettering uses the Grinched font by Sharkshock (free for
personal use; not included). Point `font_whoville` at any other font to change it, then rebuild.

**Can I sell prints?** The models are CC BY-NC-SA 4.0: no commercial use. The Grinched font's own
license also needs a commercial license for goods for sale.

**Is this official?** No. It is an unofficial fan project, not affiliated with or endorsed by
Dr. Seuss Enterprises.
