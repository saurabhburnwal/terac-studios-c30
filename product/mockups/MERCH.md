# CLAIMED Goods · Merch page handoff

Give the black Ground Truth tote a place beside the ecru hoodie in the first photograph. Show the matching black cap in the collection index, then bring the pair together in the A05 showcase. This lets someone recognise the Wildcard, follow it from the opening screen, and inspect its construction by the same route as the other three products.

[A. Desktop opening](merch-desktop.png) · [B. Full desktop page](merch-full-page.png) · [C. Mobile opening](merch-mobile.png)

## 1. Shared shell

Reuse the header and footer supplied by `/shell.js`. On desktop, keep the official wordmark, Studios 01, All work, Product, Brand, **Merch** (current), Motion, 3D renders and Submission index. At 390 px the header collapses to the wordmark and Studios 01 on the left and the **Merch** menu on the right. Set the active link to `aria-current="page"`. The wordmark and All work return to `/`.

At the foot, keep **Previous track · Brand** → `/brand/`, **All work** → `/` and **Next track · Motion** → `/motion/`. Preserve the design concept / demo data line and the link to `/gallery.html`. Keep material and production information in the Merch content above that shared footer.

## 2. A01 · Collection cover

Set **CLAIMED GOODS** in uppercase Sofia Sans Extra Condensed 800, Terac Blue. Place a small **Terac Studios / Apparel & objects** and **Drop 01** on the rule above. The short introduction reads **“An expert passport you can wear, peel and carry.”** The outlined **Explore the collection ↓** goes to `#collection`.

Build one framed studio lineup from four existing product images. At 1440 px it is one row with four equal windows, a 1 px ink outline, 12 px outer radius and a caption strip. Use a single responsive picture with separately focusable HTML caption links. The sequence is the same everywhere.

| Position | Image to use | What must survive the crop |
|---|---|---|
| A02 Hoodie | `img/a02-studio-body.jpg` | Rear three-quarter scene, hood and blue back seal on the worn garment |
| A03 Stickers | `img/a03-mockup.jpg` | A cluster on the laptop lid with recognisable die-cut edges |
| A04 Tote and cap | `img/a04-carry.jpg` | A hand on the handles and the passport slots on the canvas |
| A05 Wildcard | `merch/out/A04W_3d_tote_front.png` in the source repo | Black canvas, full scalloped Ground Truth seal, legible centre |

Caption the image **“A01 / Collection lineup”** and **“Four editions · Up to three colours per piece.”** A01 is the collection plate. A02–A05 are the four product destinations. The existing `img/a01-lineup.jpg` is useful in the overview PDF, but its three core samples leave out the sticker pack and Wildcard.

At 390 px, art-direct the lineup into a single two-by-two image. Pin each product’s ID and name to the lower-left of its own quadrant. Make the whole quadrant a link to its matching chapter. All four names and products must be visible before the first scroll. Give the picture one descriptive alt and give each link its product name.

## 3. About the drop

Use a short three-column spread with **About the drop / ON THE RECORD.** at left, the text in the middle and a close-up of the Wildcard reverse at right. Use the words printed on the object as the detail photo. On mobile, set the title above text and image.

> Every expert starts with an unclaimed pass. This is the moment it gets stamped.
>
> The black Wildcard carries the thought behind the whole drop. Ground truth is a person.

**Read the drop notes ↗** opens the 15-page collection PDF. For the image use `merch/out/A04W_3d_tote_back.png`. Keep all four words of the reverse print inside the mobile crop. This introduces the idea behind A05 before the product grid.

## 4. The collection · Four equal entries

Use four columns at desktop and a two-column grid on mobile. A single focusable card contains one photograph, its ID, its name, one concrete spec and a corner arrow. Keep the entire card clickable. Use a visible blue focus ring, a thin neutral border and equal media and caption heights. Each link moves focus to the relevant heading and leaves a fragment in the URL. Browser Back should restore the index position.

| Link and title | Single index image | Spec beneath the title |
|---|---|---|
| `#a02` · Hoodie | `img/a02-front.jpg` | 400 gsm ecru fleece |
| `#a03` · Stickers | `img/a03-mockup.jpg` | 9 kiss-cut vinyl stamps |
| `#a04` · Tote and cap | `img/a04-carry.jpg` | 12 oz natural canvas |
| `#a05` · Wildcard | `merch/out/A04W_3d_cap.png` | 60 mm woven patch |

The section heading is **THE COLLECTION** with the instruction **“Choose a piece to see the details ↓”**. The page gives no sales ranking. The oval, arrows, focus behaviour and photo scale carry the reference pin’s editorial treatment across all four goods.

## 5. Four product showcases

Use one reusable full-width section for A02–A05. At 1440 px each is 1328 px wide and 576 px tall in the comp. Place the outlined ID and large heading on the left of the top row, with one story to the right. Below it, allocate 821 × 400 px to the hero. Use two equal, captioned detail frames next to it, followed by three aligned spec rows and a file link. For the two paired products the hero is a single framed photograph pair. Both members should be identifiable at a glance. Give each asset a full-size view with product- and placement-specific alt text.

Below 700 px, stack the title, story, hero, two-up details, specs and link. Scale the image frames together and let the text flow with zoom. The measured equal heights concern the default desktop comp. At larger text settings let content determine height. Offset each anchor by the sticky header height and 16 px. Respect reduced-motion settings when moving to a chapter.

| Product | One-line story | Hero | Two detail views |
|---|---|---|---|
| **A02 · Hoodie** | The certificate you wear, from the stamp on your chest to the serial on your sleeve. | `img/a02-studio-body.jpg`, both models with the front and back in the same shot | **Chest embroidery** from `img/a02-embroidery.jpg` and **Back seal** from `img/a02-back.jpg` |
| **A03 · Stickers** | Peel a stamp from the sheet and give a little of what you know a place to live. | `img/a03-mockup.jpg`, all nine pieces on the laptop lid | **Verified Expert seal** and **Ground Truth seal**, two distinct crops of `img/a03.jpg`. Keep the full cut edges visible. |
| **A04 · Tote and cap** | Three stamps on the tote, three spaces to fill and the first stamp stitched onto your cap. | `img/a04-carry.jpg` and `img/a04-cap.jpg` in one frame | **Passport print** from `img/a04-tote-front.jpg` and **Cap embroidery** from `img/a04-cap-detail.jpg` |
| **A05 · Wildcard** | Ground truth is a person. The seal from the sticker sheet finds its way onto black canvas and twill. | `merch/out/A04W_3d_tote_front.png` and `merch/out/A04W_3d_cap.png` in the same paired frame used for A04 | **Reverse print** from `merch/out/A04W_3d_tote_back.png` and **Woven cap patch** cropped from the cap render. Keep the cream scallop edge in the crop. |

### Production callouts

Use these dimensions when captioning full-size views and preparing the three short spec rows. Physical dimensions come from the vendor packs for A02, A04 and A05. The sticker artwork uses a unitless SVG viewBox.

| Product | Material and dimensions | Inks and threads |
|---|---|---|
| A02 | 400 gsm ecru fleece. Chest embroidery **80 × 28 mm**. Size M back **280 × 360 mm** and left sleeve **320 × 30 mm**. The pack gives grading for XS–XXL. | Terac Blue 072 C and Ink on the garment. One matching blue thread for the chest. Bare ecru supplies the light areas. |
| A03 | Nine stamps on white kiss-cut vinyl. **210 × 148 mm · proposed sheet proof** is a design target for the sheet as a whole. Confirm the dieline, cut spacing and final size with the printer before quoting. | Three spots, Terac Blue, Cream and Ink. White is the vinyl substrate. |
| A04 | Natural 12 oz canvas tote **380 × 420 mm**. Front passport area **314 × 361 mm**. Cream twill cap embroidery **70 × 21.5 mm** at the artwork’s true aspect ratio. | Tote uses Terac Blue and Ink. Cap uses one matching blue thread and one blue under-brim print. |
| A05 | Black 12 oz tote **380 × 420 mm**. Front seal **300 mm** across in a **314 × 346 mm** print area. Black twill cap has a **60 mm** woven patch. | Tote uses Cream and Terac Blue, with blue over a cream underbase. Patch uses three threads, Ink, Cream and Terac Blue. The black canvas is the base. |

## 6. Production files and public links

Finish with **Production files / AT THE STUDIO.** Expose the overview and each product’s artwork or pack in one list. Repeat the corresponding item link immediately after each product’s specs. **See studio renders →** leads to `/3d/renders.html`. Label JPG and PDF links explicitly in the file list.

| Visible file | Public path for the build | File status |
|---|---|---|
| Collection overview · 15-page PDF | `/merch/SAURABH_C30_Merch.pdf` | Present in the site tree |
| Hoodie tech pack · PDF | `/merch/submit/SAURABH_C30_A02_techpack.pdf` | Copy from `merch/submit/` in the source repo |
| Sticker artwork · full sheet JPG | `/merch/img/a03.jpg` | Present in the site tree. This is the supplied A03 artwork. |
| Tote and cap tech pack · PDF | `/merch/submit/SAURABH_C30_A04_techpack.pdf` | Copy from `merch/submit/` in the source repo |
| Wildcard tech pack · PDF | `/merch/submit/SAURABH_C30_A05_techpack.pdf` | Copy from `merch/submit/` in the source repo |

Publish the three `merch/out/A04W_3d_*.png` Wildcard renders or optimised derivatives with the site. The `A04W` prefix is the original asset filename for the submitted A05 design. The deployed-tree image fallback is `img/a05.jpg` for front and reverse and `img/a05-mockup.jpg` for the cap. Crop individual panels out of those boards if needed. Keep production boards and small embedded figures in the files area.

## 7. Build and acceptance

1. Prepare the four hero crops at desktop and mobile sizes, the three standalone Wildcard assets and the public file copies. Keep embedded lettering, the sample TR-0001 serial and official artwork intact. Public-facing facts are counts of designs, inks and placements. The existing studio photography bases are AI-assisted renders.
2. Build the shell, cover, About block, four-card index and shared product section. Use Cream `#F7F6F2`, stone `#E7E6E1`, Ink `#111111` and exact Terac Blue `#0A06F7`. Use Geist for navigation, copy, cards, IDs and specs. Reserve Sofia Sans Extra Condensed for the large editorial headings. Use the official flat wordmark at its native aspect ratio. Preserve the source art’s ink separations.
3. Test the four links from the lineup and the four from the index at 390 and 1440 px. Confirm A05 gets the same tile dimensions, hero area, image count and file-link placement as A02–A04. Check each download directly. On touch keep targets at least 44 px. On keyboard, show focus on the full card, return focus after closing a full-size view, and preserve the current reading position.
