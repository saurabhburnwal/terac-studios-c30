---
name: verify
description: How to run and verify the Terac Studios static site (terac-studios-c30) locally in headless Chrome and what to drive. Use when verifying changes to product/index.html, merch/index.html, shell.js or any site page.
---

# Verify the Terac Studios site

Static site, no build. Source of truth for the product page is `product/index.html`, copied to `terac-studios-c30/product/index.html` (keep them identical: `diff -q`). Deploy folder is `terac-studios-c30/`.

## Launch
```bash
cd terac-studios-c30 && python3 -m http.server 8793 --bind 127.0.0.1   # background it; pick a free port (ss -ltn), other sessions use 8765/8766
```
Serve over http, not file://: `/shell.js` (shared header/footer) is an absolute path and does not load from file://.

## Drive
No Playwright MCP needed. Start `google-chrome --headless=new --remote-debugging-port=PORT --user-data-dir=$(mktemp -d) --no-sandbox`, open the first page target's `webSocketDebuggerUrl` and use CDP: `Page.navigate`, `Runtime.evaluate`, `Input.dispatchMouseEvent/KeyEvent`, `Page.captureScreenshot`. Use a fresh port per run.
- Headless reports `hover: none`; the hover tilt and dot field are gated on `(hover: hover) and (pointer: fine)`. Override with `Page.addScriptToEvaluateOnNewDocument` patching `matchMedia`.
- Test widths 1440 and 390. Check `document.documentElement.scrollWidth` against the width.
- Elements mid scroll-reveal have `transform: scale(.975)`, so `getBoundingClientRect` sizes are about 2.5% small until revealed. Scroll the page first before comparing sizes.

## Flows worth driving
- Product `/product/`: landing, Claim your profile, 3 claim steps, Go to my pass, study, screener, result, In review, Simulate study approval, Earnings, Cash out, receipt, Profile, Download my pass. Query params `?screen=home|opps|study|assess|earn|profile&state=...` jump to screens. `window.__alive` exposes the lanyard and dot field.
- Toast position on desktop and mobile (must not cover the journey bar).
- Merch `/merch/`: lineup and card anchors, equal A02 to A05 sections, 5 file links (200 + PDF magic), Tab then Enter on a card moves focus to the chapter heading.
- Shell on all 7 routes: `/`, `/product/`, `/brand/`, `/merch/`, `/motion/`, `/3d/renders.html`, `/gallery.html`; `/motion/?render` must have no shell.
- Deploy is `npx vercel@latest deploy --prod --yes` from `terac-studios-c30/`; compare `md5sum` of live vs local after.
