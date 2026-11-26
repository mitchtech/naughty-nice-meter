#!/bin/sh
# Render every docs/diagrams/*.mmd to <name>.svg (light) and <name>-dark.svg with the Mermaid CLI.
# Needs mmdc: npm install -g @mermaid-js/mermaid-cli
set -eu
D=$(cd "$(dirname "$0")/../docs/diagrams" && pwd)
for f in "$D"/*.mmd; do
  n=${f%.mmd}
  mmdc -q -i "$f" -o "$n.svg" -c "$D/theme-light.json" -b transparent
  mmdc -q -i "$f" -o "$n-dark.svg" -c "$D/theme-dark.json" -b transparent
  echo "rendered $(basename "$n")"
done
