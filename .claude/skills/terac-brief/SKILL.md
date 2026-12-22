---
name: terac-brief
description: The Terac Studios 01 design hackathon brief (Bengaluru, 6 Dec 2026) - tracks and cards, brand rules, deadlines, submission format, participant code, chosen concepts and where every track's files live. Load at the start of any Terac hackathon task, before designing, reviewing or handing work to another session, so rules aren't re-derived or lost between sessions.
---

# Terac Studios 01: brief and project state

Participant **SAURABH**, code **C30**. Prizes are $250 per track, $1,000 total, judged by Terac's SF team. No official rubric was published. Organiser signals: real Terac work, and "how you choose tells us a lot about how you think".

## Deadlines (IST, today)
- **Design ends 7:30 PM. The form closes at 8:00 PM sharp.** Stop polishing around 7:15 and leave the last 30 min for packaging and submitting.

## Tracks and cards
- **Product** P01–P12: homepage hero, join flow, researcher pages, expert dashboard, payouts, open opportunities, assessments and AI interview, expert stories, mobile pass, study setup, homepage rework, sign-up rework.
- **Apparel & merch** A01–A05: Drop 01, hoodie, sticker pack, tote and cap, wildcard swag.
- **Brand** B01–B06: announcement kit, feature launch posts, blog cover system, customer story template, deck templates, graphic style kit.
- **Motion** M01–M06: micro-interactions, empty or onboarding animations, animated logo and loader, release clip, 3D brand piece, video posts rework.

Resources: artifact https://claude.ai/artifact/RUSb2XUBwHpaAQ9nDSjEPF (forms and links), Figma https://www.figma.com/design/gs29CodlU2VUEtHxapBgNY/Terac-Studios (view only, so copy into your own file). Help desk: https://meet.google.com/keg-xyqk-yzz

## Brand rules (the same for every piece)
- **Terac Blue `#0A06F7` is locked**, which is Pantone Blue 072 C. Logo, fonts, whites and darks are open, and the logo may even be revamped.
- **Never use Geist Mono.** Use Geist.
- Official mark: `merch/brand/logo.svg` (viewBox 139 × 146). Never stretch it. No shadows, glows or gradients on it, and never place it on low contrast.
- Merch: screen print with spot inks, **3 colours max**. Embroidery: a lockup must be **at least 50 mm**, a mark alone **at least 30 mm**. Give print sizes in mm.
- No other companies' logos. No real expert names, emails or payouts.

## Concept already chosen (keep it consistent)
- **Drop 01, "CLAIMED"**: every expert ID starts stamped UNCLAIMED, and the drop is the moment that changes. The pieces are an expert passport and stamps (seal, rubber stamp, postage, certificate), each carrying a TR- serial. Line: "Everyone is an expert in something. Now it's on record." It uses the 420K+ experts claim.
- Palette: Terac Blue, Ink `#111111`, Cream `#F7F6F2`, Canvas/Ecru `#ECE5D3`, board background `#E7E6E1`.
- User decisions (see memory): the GROUND TRUTH black sticker is the wildcard direction, and the M03 logo dots emerge from near the centre, not the screen edge.

## Where things live (`/home/krypton/MCA/Hackathon/Terac`)
| Track | Work folder | Generators | Final files |
|---|---|---|---|
| Merch | `merch/` | `gen-drop.mjs` A01, `gen-hoodie.mjs` A02, `gen-stickers.mjs` A03, `gen-tote-cap.mjs` A04, `gen-wildcard.mjs` A05 | `merch/submit/`, then `submissions/SAURABH_C30_Merch/` |
| Brand | `brand/` (`gen.html`, `out/`) | B03 covers, B06 style kit | `submissions/SAURABH_C30_Brand/` |
| Product | `product/` (`index.html`, `board.html`) | P09 mobile pass | `submissions/SAURABH_C30_Product/` |
| Motion | `motion/` (`index.html`, `export/`) | M03 animated logo | `submissions/SAURABH_C30_Motion/` |
| 3D | `3d/` (three.js) | renders for merch | used in Merch |

Overview pages: `overview.html`, `gallery.html`.

## Submission format (from the brief)
- One form response per track ("Submit another response").
- File names: `NAME_CODE_CARD`, for example `SAURABH_C30_A02`. Suffixes like `_mockup` are fine.
- Links must be "anyone with the link can view". Uploading files works too, or do both.
- Add a few lines per card on your thinking and what you'd do with more time. These live in each track's `NOTES.md`.
- Use the `terac-submit` skill to package and verify.

## Related skills
`headless-render` (PNG/PDF/MP4 without the shared browser), `design-qa` (quality gate), `gemini-mockup` (photoreal mockups), `merch-design-brief` (vendor tech packs), `hackathon-coord` (multi-session work), `terac-submit` (final check).
