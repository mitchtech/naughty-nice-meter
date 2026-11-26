#!/bin/sh
# Rebuild every small Whoville print file from cad/meter.py.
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

# Small Whoville: 75% of the full-size design, 48 mm needle, 118 mm face.
SMALL="--set variant=whoville --set needle_len=48.0 --set face_w=118.0 --set font_whoville=$FONT"

# shellcheck disable=SC2086  # the option strings are meant to split
uv run "$PP" "$METER" $SMALL --set usb_exit=back --set status_led=true -o "$OUT/whoville-small" --slice
# shellcheck disable=SC2086
uv run "$PP" "$METER" $SMALL --set group=face -o "$OUT/whoville-small-face" --slice
uv run "$HW/cad/multicolor.py" whoville --src whoville-small --root "$OUT" --slice

# print_part.py records absolute project paths in report.json; keep them relative to $OUT so a
# rebuild does not publish the builder's directory layout.
find "$OUT/whoville-small" "$OUT/whoville-small-face" -name report.json -exec \
  perl -pi -e 's{"\Q'"$OUT"'\E/}{"}g' {} +
