#!/bin/sh
# Render every diagram in docs/diagrams/ in a light and a dark version:
#   *.mmd      Mermaid sources, rendered with the Mermaid CLI to <name>.svg and <name>-dark.svg
#   src/*.svg  hand-drawn SVGs whose dark colors sit in one @media (prefers-color-scheme: dark)
#              block; <name>.svg drops that block and <name>-dark.svg applies it unconditionally
# Needs mmdc (npm install -g @mermaid-js/mermaid-cli) and perl.
set -eu
D=$(cd "$(dirname "$0")/../docs/diagrams" && pwd)
for f in "$D"/*.mmd; do
  n=${f%.mmd}
  mmdc -q -i "$f" -o "$n.svg" -c "$D/theme-light.json" -b transparent
  mmdc -q -i "$f" -o "$n-dark.svg" -c "$D/theme-dark.json" -b transparent
  echo "rendered $(basename "$n")"
done
media='\@media \(prefers-color-scheme: dark\) \{((?:[^{}]|\{[^{}]*\})*)\}'
for f in "$D"/src/*.svg; do
  n=$D/$(basename "$f" .svg)
  grep -q '@media (prefers-color-scheme: dark)' "$f" || { echo "no dark block in $f" >&2; exit 1; }
  perl -0pe "s/$media//s" "$f" > "$n.svg"
  perl -0pe "s/$media/\$1/s" "$f" > "$n-dark.svg"
  echo "themed $(basename "$n")"
done
