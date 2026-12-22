---
name: headless-render
description: Render SVG or HTML to PNG, PDF or MP4 with the system google-chrome in headless mode, using a throwaway profile per call, and measure element bounding boxes. Use whenever a design file needs a preview PNG, a print PDF, a video export or a pixel-exact spacing check, and especially when the Playwright MCP browser is locked by another session ("Browser is already in use") or Claude in Chrome is unavailable.
---

# Headless render

The Playwright MCP browser is shared by every Claude session on this machine. If one session holds it, the others get `Browser is already in use`. That blocked the Terac sessions several times. These scripts call `google-chrome` directly with a fresh `--user-data-dir` each time, so any number of sessions can render in parallel. They need no browser lock and no permission changes.

Scripts live in `.claude/skills/headless-render/scripts/`, relative to the project root `/home/krypton/MCA/Hackathon/Terac`.

## PNG or PDF from SVG or HTML

```bash
S=/home/krypton/MCA/Hackathon/Terac/.claude/skills/headless-render/scripts
$S/render.sh merch/out/A02_board_hoodie.svg /tmp/a02.png 2300 1500
$S/render.sh product/board.html /tmp/p09.pdf 1920 1080
```

- An SVG gets wrapped in a page that loads Geist 400–800 from Google Fonts. It needs network access. Without it the text falls back to Inter or Helvetica and widths change, so check a render before trusting text fit.
- Width and height must equal the SVG viewBox size, or the image gets cropped or padded.
- Relative `href`s resolve against the input file's folder.
- WebGL works through SwiftShader, which covers the three.js scenes in `3d/`. Give heavy scenes a budget such as `20000` as the 5th argument.
- Always look at the PNG with the Read tool before shipping it.

## Measure spacing (numbers, not eyeballing)

```bash
$S/measure.sh merch/out/A02_mockup_on-person.svg 'g[filter="url(#fig)"]' 2000 1400
# [{"i":0,...,"x":83,"r":709,...},{"i":1,...,"x":791,"r":1417,...}]  -> gaps 83 / 82 / 83
```

Use this whenever a reviewer gives pixel rules, for example "≥ 80 px to the frame edge and to each other". Report the measured numbers. Boxes cover geometry only and leave out drop-shadow blur.

## MP4 from an HTML animation

```bash
$S/frames.sh motion/index.html /tmp/m03.mp4 1920 1080 6 30 4   # page, out, w, h, seconds, fps, jobs
```

The page must draw a deterministic frame for `?t=<seconds>`, with all animation paused and seeked to that time. Output is H.264 `yuv420p` with `+faststart`, which plays everywhere, including the submission form preview. `ffprobe` prints codec, size and frame count at the end.

## Gotchas

- Do not change permission settings, or ask another session to, in order to get a browser. These scripts make that unnecessary.
- A `--virtual-time-budget` that is too short loses fonts or late images. If text looks wrong, raise it.
- Chrome writes NSS, dbus and GPU noise to stderr. The scripts filter it out. A real failure prints `render failed`.
