#!/usr/bin/env bash
# Render an SVG or HTML file to PNG (or PDF) with the system google-chrome, headless.
# Each call uses its own throwaway Chrome profile, so it never collides with the
# Playwright MCP browser or with another Claude session ("Browser is already in use").
#
# usage: render.sh <in.svg|in.html> <out.png|out.pdf> <width> <height> [budget_ms]
#   - SVG input is wrapped in a page that loads Geist (500-800) from Google Fonts.
#   - Relative hrefs inside the SVG/HTML resolve against the input file's folder.
#   - budget_ms: virtual time Chrome waits for fonts, images, animations (default 8000).
#   - WebGL (three.js) works: SwiftShader software GL is enabled.
set -euo pipefail
in="$(realpath "$1")"; out="$(realpath -m "$2")"; w="$3"; h="$4"; budget="${5:-8000}"
command -v google-chrome >/dev/null || { echo "google-chrome not found" >&2; exit 2; }
work="$(mktemp -d "${TMPDIR:-/tmp}/hr-XXXXXX")"; trap 'rm -rf "$work"' EXIT
dir="$(dirname "$in")"

case "$in" in
  *.svg)
    page="$work/page.html"
    { printf '<!doctype html><html><head><meta charset="utf-8"><base href="file://%s/">' "$dir"
      echo '<link href="https://fonts.googleapis.com/css2?family=Geist:wght@400;500;600;700;800&display=swap" rel="stylesheet">'
      printf '<style>html,body{margin:0;overflow:hidden;width:%spx;height:%spx}svg{display:block;width:%spx;height:%spx}</style></head><body>' "$w" "$h" "$w" "$h"
      sed '1{/^<?xml/d}' "$in"
      echo '</body></html>'; } > "$page"
    url="file://$page" ;;
  *.html|*.htm) url="file://$in" ;;
  *) echo "input must be .svg or .html" >&2; exit 2 ;;
esac

flags=(--headless=new --no-sandbox --disable-gpu --hide-scrollbars --no-first-run
       --user-data-dir="$work/profile" --use-angle=swiftshader --enable-unsafe-swiftshader
       --virtual-time-budget="$budget" --window-size="$w,$h" --force-device-scale-factor=1)
case "$out" in
  *.pdf) flags+=(--no-pdf-header-footer --print-to-pdf="$out") ;;
  *)     flags+=(--screenshot="$out") ;;
esac
google-chrome "${flags[@]}" "$url" 2>&1 | grep -v -i -E "dbus|fontconfig|NSS|crypto|gpu|GL|sandbox" || true
[ -s "$out" ] && echo "ok $out" || { echo "render failed: $out" >&2; exit 1; }
