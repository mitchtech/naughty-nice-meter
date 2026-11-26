# FAQ

**Do I need Home Assistant?** No. The gauge has its own web page, and everything can be set
there. Home Assistant adds automations, voice, and a dashboard with longer history.

**Can I share the gauge with family outside the house?** Not directly: the web page is only on
your local network, on purpose. Show the read-only `/view` page on a screen at home, or share a
photo. Do not put the gauge on the internet with port forwarding.

**Can I use a different ESP32 board?** Any classic ESP32 works with the firmware. The case fits a
38-pin DevKitC (56 x 29 mm); for other sizes change `board_l`, `board_w`, and `board_standoff` and
reprint the back panel. On a 30-pin board GPIO25/26/27 are still adjacent, but check your pinout.

**Can I use an SG90 instead of a TG9e?** Very likely: they share the SG90-class size. Print the
coupon first and calibrate the end pulses.

**Can I change the lettering?** The dial lettering uses the Grinched font by Sharkshock (free for
personal use; not included). Point `font_whoville` at any other font to change it, then rebuild.

**Can I sell prints?** The models are CC BY-NC-SA 4.0: no commercial use. The Grinched font's own
license also needs a commercial license for goods for sale.

**Is this official?** No. It is an unofficial fan project, not affiliated with or endorsed by
Dr. Seuss Enterprises.
