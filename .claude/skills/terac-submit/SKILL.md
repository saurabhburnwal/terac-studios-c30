---
name: terac-submit
description: Package and verify the Terac hackathon submission - one folder and one form response per track, NAME_CODE_CARD file names, NOTES.md with thinking and "what I'd do with more time" per card, PNG previews, overview PDF per track, MP4 playback check, and a deadline countdown. Use when the user asks to package, finalise, check or submit, and automatically from 7:00 PM IST onward.
---

# Terac submission: package and verify

The form closes at **8:00 PM IST sharp**. Design ends at 7:30. Start packaging by 7:15.

## 1. Check (repeat after every change)

```bash
node /home/krypton/MCA/Hackathon/Terac/.claude/skills/terac-submit/scripts/check-submission.mjs
# --dir submissions --name SAURABH --code C30 are the defaults
```

The checker covers:
- names `SAURABH_C30_<CARD>[_suffix].ext`, with each card in the right track (P, A, B or M)
- a `NOTES.md` that mentions every card and has a "more time" line for each
- a PNG next to every SVG, and real PNG bytes
- MP4 with h264 + yuv420p
- files over 25 MB, empty files, and an `@` or an amount in the notes (no real emails or payouts)
- minutes left until the deadline

Fix every FAIL. Decide each warn.

## 2. Package

- `submissions/SAURABH_C30_<Track>/` holds only final files. Work-in-progress stays in the track folders (`merch/`, `brand/`, …).
- Copy finals from `<track>/submit/` with `cp`, then re-run the checker. If two sessions both produce a file, check that the copy is the reviewed version (`ls -la --time-style=+%T`, then open it).
- Build one overview PDF per track (`SAURABH_C30_<Track>.pdf`): an HTML page with the boards in order, rendered by `headless-render/scripts/render.sh page.html out.pdf 1920 1080`. Judges skim, so the PDF is the pitch.
- Notes per card take 3–5 lines: the idea, the key decisions, how it follows the brand rules, and what you'd do with more time. Be plain and confident. Say it honestly if a mockup's photo base was AI-generated.

## 3. Submit (the user does this, Claude prepares it)

- **One form response per track.** Use "Submit another response" for each next track.
- For each track, give the user the paste-ready notes text, the list of files to upload in order (overview PDF, main board PNGs, mockups, MP4), and any links.
- Links must be "anyone with the link can view". Test one in a logged-out or incognito window.
- Never submit on the user's behalf without an explicit go-ahead. The form is outward-facing and can't be undone.

## 4. Final sanity pass (5 min)
- Run `design-qa` `brand-check.mjs` on the source SVGs. Expect 0 FAIL.
- Open each track's main PNG once at full size.
- Run the checker one last time. Expect 0 FAIL. Then tell the user it's ready, with time left.
