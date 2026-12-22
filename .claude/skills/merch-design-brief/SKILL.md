---
name: merch-design-brief
description: Turn a Terac merch design (hoodie, tee, tote, cap, stickers, wildcard swag) into a vendor-ready production brief / tech pack PDF - garment spec, Pantone colour standards, one page per print or embroidery placement with exact artwork, mm size and position, method, size-run grading, labels and packaging, QC and approval steps. Use when the user asks for production specs, a vendor brief, a tech pack or quote-ready files, or to make Apparel & merch (A01–A05) submissions look production-ready.
---

# Merch design brief (tech pack)

Judges in the merch track look for designs that could ship tomorrow. A tech pack shows that: exact colours, sizes and positions, plus what a vendor needs to quote and sample. It works as an extra page set for the Merch PDF, or as `SAURABH_C30_<card>_techpack.pdf`.

Script: `.claude/skills/merch-design-brief/scripts/tech-pack.mjs`. Worked example: `examples/A02.json` (the hoodie).

## Make one

```bash
K=/home/krypton/MCA/Hackathon/Terac/.claude/skills/merch-design-brief
H=/home/krypton/MCA/Hackathon/Terac/.claude/skills/headless-render/scripts
cp $K/examples/A02.json $K/examples/A04.json        # start from the example, then edit facts
node $K/scripts/tech-pack.mjs $K/examples/A04.json /tmp/A04_tp.html
$H/render.sh /tmp/A04_tp.html merch/submit/SAURABH_C30_A04_techpack.pdf 1123 794 12000
pdftoppm -r 60 -png merch/submit/SAURABH_C30_A04_techpack.pdf /tmp/tp   # then Read the pages
```

The output is A4 landscape with these pages: overview (garment, colour standards, views), one page per placement, and production (size run, packaging, QC, approvals). Paths in the JSON are relative to the JSON file.

## Where the facts come from (never invent them)

Take every number from the item's generator and board. The comments and board text hold the specs.

| Card | Source | Key facts |
|---|---|---|
| A02 hoodie | `merch/gen-hoodie.mjs` | ecru 400 gsm; chest 80×28 mm embroidery; back 280×360 mm, 2 inks, top 260 mm below collar; sleeve 320×30 mm |
| A03 stickers | `merch/gen-stickers.mjs` | 9 stickers, 3 spot inks (Blue, Cream, Ink), white vinyl die-cut / kiss-cut |
| A04 tote + cap | `merch/gen-tote-cap.mjs` | tote 380×420 mm, 12 oz natural canvas, 2 inks; cap cream 6-panel, 70×26 mm Blue embroidery, TR-0001 back |
| A04 wildcard | `merch/gen-wildcard.mjs` | black canvas tote, Cream + Blue; front seal 300 mm; cap 60 mm woven patch |

If a fact isn't specified (fibre composition, ink system, thread brand), write "supplier to confirm". Don't guess a value that a vendor would rely on.

## Rules that must show up in every pack
- Terac Blue = **Pantone Blue 072 C** (`#0A06F7` on screen). Never substitute a nearby blue. Require a strike-off or sew-out.
- **3 spot colours max** per print. Bare garment counts as "no ink".
- Embroidery: a lockup must be **≥ 50 mm**, a mark alone **≥ 30 mm**. Flag strokes under 0.8 mm.
- Use the official mark only, scaled uniformly, with no shadow or outline. No other companies' logos on labels or trims.
- No real expert names, emails or payouts.
- Placement positions are measured from garment landmarks (high point of shoulder, centre front, back neck seam, shoulder seam), wearer's left or right, in mm.

## After building
Render, rasterize and look at every page. Text must stay inside its tables, and the art must be visible and the right way up. Then run `design-qa` `brand-check.mjs` on the artwork, and mention the tech pack in that card's NOTES.md entry.
