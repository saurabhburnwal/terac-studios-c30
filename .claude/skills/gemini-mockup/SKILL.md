---
name: gemini-mockup
description: Make photoreal product and on-person mockups (hoodie, tee, tote, cap, stickers, laptop, poster, phone) for Terac deliverables with Gemini image generation (Nano Banana) plus an exact-artwork compositor, so the logo and Terac Blue are never redrawn by the model. Use when a vector or flat-illustration mockup reads as crude or clip-art, or when the user asks for a realistic mockup, a lifestyle shot or a model wearing the merch. Needs a Gemini API key.
---

# Gemini mockup: AI photo base, exact artwork

**Never let the model draw the brand.** Image models redraw logos and shift colours. That breaks the brief: the mark must stay unaltered and Terac Blue must stay exactly `#0A06F7`. So split the work:

1. **Gemini makes the blank base photo.** For example, a person in a plain ecru hoodie or a canvas tote on a café table, with no prints, logos or text.
2. **Your own PNG or SVG goes on top**, with a 4-point perspective warp and `multiply` blending, so folds and light show through the ink. The artwork pixels stay yours.

Scripts are in `.claude/skills/gemini-mockup/scripts/`. Rendering uses `.claude/skills/headless-render/scripts/render.sh`.

## Key setup (the user does this once)

Get a key from Google AI Studio (aistudio.google.com/apikey). Then use either:
- `~/.config/gemini/api_key`: the key on its first line, `chmod 600`. Scripts read it automatically. Recommended.
- `export GEMINI_API_KEY=...` in the shell before starting `claude`.

Never paste the key into chat, notes, a generator, or any file in the project or `submissions/`. If `--list` fails with 401 or 403, the key is wrong or the API isn't enabled.

## Workflow

```bash
G=/home/krypton/MCA/Hackathon/Terac/.claude/skills/gemini-mockup/scripts
H=/home/krypton/MCA/Hackathon/Terac/.claude/skills/headless-render/scripts
node $G/gemini-image.mjs --list                      # check key + model names
# 1. blank base (no text, no logos), 4:5 portrait or 3:2 landscape
node $G/gemini-image.mjs --aspect 4:5 --size 2K --out /tmp/base.png --prompt \
 "Editorial studio photo, waist-up, a person in a plain heavyweight ecru (#ECE5D3) hoodie, \
  front view, soft daylight, warm grey seamless backdrop, the chest and left sleeve fully \
  visible and unobstructed. Completely blank garment: no print, no logo, no text, no tags."
# 2. find placement corners: overlay a 100 px grid, render, read coordinates off the image
node $G/composite.mjs --photo /tmp/base.png --art merch/out/A02_hoodie_chest_embroidery.svg \
  --quad 0,0,1,0,1,1,0,1 --grid --out /tmp/grid.html && $H/render.sh /tmp/grid.html /tmp/grid.png W H
# 3. composite exact art (repeat --art/--quad per placement), then render at photo size
node $G/composite.mjs --photo /tmp/base.png --out /tmp/mock.html \
  --art merch/out/A02_hoodie_chest_embroidery.svg --quad x1,y1,x2,y2,x3,y3,x4,y4
$H/render.sh /tmp/mock.html merch/out/A02_mockup_photo.png W H
```

- Quad corners go top-left, top-right, bottom-right, bottom-left, in photo pixels. Keep real proportions: the 80 × 28 mm chest lockup should look about 1/7 of chest width. Sizes come from the board's mm specs.
- `--blend multiply` suits ink on light fabric. Use `--blend normal --opacity 1` for stickers, screens and anything glossy.
- Use `--image ref.png` to give Gemini a reference, such as the flat board for garment shape or colour. Still ask for a **blank** garment.
- To edit the base, for example "change the backdrop to a café, keep the person and the hoodie identical", pass the base back with `--image` and say what must stay unchanged.

## Rules

- Never use a Gemini output that contains the logo, Terac Blue or brand text drawn by the model. Composite them instead.
- No real people's likeness, no other companies' logos in the scene, no real expert names or payouts.
- Label AI-based mockups honestly in NOTES.md ("photographic base generated with Gemini; artwork composited exactly").
- Run `design-qa` on the result: brand-check the artwork, then look at the composite at full size.
- Every generation costs money and takes time, often 10–30 s each. Write a good prompt once, then reuse the base.
