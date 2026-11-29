# Media plan

What still needs to be shot, and where each piece goes once it exists. Renders, screenshots, and
diagrams are generated (see [docs/README.md](../docs/README.md#images)); photos and video are not.

## Videos

| Slot | Content | Length | Placeholder now |
|---|---|---|---|
| `demo` | The real gauge on a shelf. A phone taps Nicer a few times: the needle steps up and the LED turns green. Then a zone button for Coal: the needle swings across and the LED turns red. End on the read-only `/view` on a TV. | 30-45 s, 16:9, no talking needed | `docs/diagrams/video-demo.svg` |
| `home_assistant` | The Home Assistant dashboard beside the gauge. Tap a nudge button, the gauge moves. Trigger an automation (for example a "room tidy" toggle), the gauge moves. Show the Setup view and the daily reset switch. | 45-60 s, 16:9 | `docs/diagrams/video-home-assistant.svg` |

Shooting notes:

- Light the dial evenly from the front; the LED lens reads best slightly dimmed (20%).
- Hide personal names, the Home Assistant sidebar user, and any addresses in the browser bar.
- Export H.264 MP4, 1080p, under 100 MB (GitHub's attachment limit is 100 MB for paid plans and
  10 MB for free; upload to YouTube if larger).

## Where each video goes

| Place | What to change |
|---|---|
| `README.md` | Replace the `<picture>` under the `VIDEO:` comment with the video's user-attachments URL on its own line (drag the MP4 into a GitHub editor to get one), or a linked YouTube thumbnail. |
| `docs/home-assistant.md` | Same, for `home_assistant`. |
| `site/index.html` | Each `.video-slot` has a commented `<video>` or `<iframe>`; uncomment it and fill in the source. |
| `publish/listing.yaml` | Set `videos.demo` and `videos.home_assistant`. |
| Listings | Printables and MakerWorld take a YouTube link; Thingiverse and Cults3D take images only, so the GIF stays there. |

## Photos

The listing sites rank listings with real photos above renders. Wanted, in order:

1. Hero: the finished gauge, three-quarter view, plain background, needle on NICE, LED on.
2. Front, straight on (for the cover crop on sites that use 4:3 and 1:1).
3. The 5 printed plates laid out before assembly.
4. Inside: back panel with servo, ESP32, and wiring.
5. In use: on a shelf or mantel, with holiday decorations.
6. The web page on a phone next to the gauge.

Save them as `docs/images/photo-*.jpg` (about 2000 px wide, under 1 MB each), then list them first
under `images:` in `listing.yaml`, and use the hero photo on the site and in the README.
