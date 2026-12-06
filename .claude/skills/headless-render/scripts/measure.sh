#!/usr/bin/env bash
# Print the on-page bounding boxes of elements matching a CSS selector, as JSON.
# Use it to verify spacing and margins with numbers instead of eyeballing a PNG.
#
# usage: measure.sh <in.svg|in.html> '<css selector>' [width] [height]
# out:   [{"i":0,"tag":"g","id":"","x":83,"y":238,"w":626,"h":914,"r":709,"b":1152}, ...]
# Example: measure.sh out/board.svg 'g[filter="url(#fig)"]' 2000 1400
# Note: boxes are geometry only (filters such as drop shadows are not included).
set -euo pipefail
in="$(realpath "$1")"; sel="$2"; w="${3:-2000}"; h="${4:-1400}"
work="$(mktemp -d "${TMPDIR:-/tmp}/hm-XXXXXX")"; trap 'rm -rf "$work"' EXIT
selj="$(node -e 'process.stdout.write(JSON.stringify(process.argv[1]))' "$sel")"
script="<script>addEventListener('load',()=>{const r=[...document.querySelectorAll($selj)].map((e,i)=>{const b=e.getBoundingClientRect();return{i,tag:e.tagName,id:e.id||'',x:Math.round(b.left),y:Math.round(b.top),w:Math.round(b.width),h:Math.round(b.height),r:Math.round(b.right),b:Math.round(b.bottom)}});document.body.setAttribute('data-measure',JSON.stringify(r))})</script>"
case "$in" in
  *.svg) { printf '<!doctype html><html><head><base href="file://%s/"><style>body{margin:0}svg{display:block}</style></head><body>' "$(dirname "$in")"; sed '1{/^<?xml/d}' "$in"; echo "$script</body></html>"; } > "$work/p.html" ;;
  *) sed "s#</body>#$script</body>#" "$in" > "$work/p.html" ;;
esac
google-chrome --headless=new --no-sandbox --disable-gpu --user-data-dir="$work/profile" \
  --window-size="$w,$h" --virtual-time-budget=4000 --dump-dom "file://$work/p.html" 2>/dev/null \
  | grep -o "data-measure=\"[^\"]*\"" | sed 's/^data-measure="//; s/"$//; s/&quot;/"/g'
