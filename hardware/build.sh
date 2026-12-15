#!/bin/sh
# Rebuild every Whoville print file from cad/meter.py.
#
# Needs: uv (https://docs.astral.sh/uv/), and Bambu Studio for the .3mf projects and slicing.
# The dial lettering uses the "Grinched" font by Sharkshock (free for personal use,
# https://www.sharkshock.net). It is not included here; download it, then point GRINCHED_FONT
# at the .otf file if it is not in the default location below.
#
#   hardware/build.sh            build, slice to verify, and write the multicolor project
#   OUT=/tmp/nice hardware/build.sh   build somewhere else (for comparing against the committed files)
set -eu

HW=$(cd "$(dirname "$0")" && pwd)
OUT=${OUT:-$HW}
FONT=${GRINCHED_FONT:-$HOME/Library/Fonts/GrinchedRegular.otf}
PP="$HW/tools/print_part.py"
METER="$HW/cad/meter.py"

if [ ! -f "$FONT" ]; then
  echo "Grinched font not found at $FONT; set GRINCHED_FONT=/path/to/GrinchedRegular.otf" >&2
  exit 1
fi

# meter.py expands "~", so pass a home-relative path: params.json records it, and an absolute
# path would put the builder's user name into the published files.
case "$FONT" in "$HOME"/*) FONT="~${FONT#"$HOME"}" ;; esac

# The Whoville meter: 48 mm needle, 118 mm face (about 75% of the original design scale).
WHO="--set variant=whoville --set needle_len=48.0 --set face_w=118.0 --set font_whoville=$FONT"

# shellcheck disable=SC2086  # the option strings are meant to split
# Status LED centered in the green upper-left corner: equal distance (14.7 mm) to the left edge,
# the housing top, and the candy-stripe band.
uv run "$PP" "$METER" $WHO --set usb_exit=back --set status_led=true --set led_in=8.05 --set led_drop=10.67 \
  -o "$OUT/whoville" --slice
# shellcheck disable=SC2086
uv run "$PP" "$METER" $WHO --set group=face -o "$OUT/whoville-face" --slice
# Optional stand: the house upright in a low snow shoe, instead of tilted back in the snowdrift tray.
# shellcheck disable=SC2086
uv run "$PP" "$METER" $WHO --set group=stand --set stand_style=flat -o "$OUT/whoville-stand-flat" --slice
uv run "$HW/cad/multicolor.py" whoville --root "$OUT" --slice

# print_part.py records absolute project paths in report.json; keep them relative to $OUT so a
# rebuild does not publish the builder's directory layout.
find "$OUT/whoville" "$OUT/whoville-face" "$OUT/whoville-stand-flat" -name report.json -exec \
  perl -pi -e 's{"\Q'"$OUT"'\E/}{"}g' {} +
