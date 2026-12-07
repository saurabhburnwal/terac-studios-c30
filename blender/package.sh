#!/usr/bin/env bash
# Rebuild the eight Merch presentation pages and the two supplier reference panels.
set -euo pipefail
root="$(cd "$(dirname "$0")/.." && pwd)"
cd "$root"
merch="submissions/SAURABH_C30_Merch"
name="SAURABH_C30"
deck="$merch/${name}_Merch.pdf"
stage="$(mktemp -d)"
trap 'rm -rf "$stage"' EXIT
pages="$(pdfinfo "$deck" | awk '/^Pages:/{print $2}')"
if [[ "$pages" != 15 && "$pages" != 16 ]]; then
  echo "The source deck has $pages pages. Check the page map before rebuilding." >&2
  exit 1
fi
font_args=()
if [[ -n "${GEIST_FONT:-}" ]]; then font_args=(--font "$GEIST_FONT"); fi
/usr/bin/python3 blender/boards/merch_proofs.py --source-pdf "$deck" --output "$stage" --tech-dir merch/techpack "${font_args[@]}"
for target in Merch A02_techpack A04_techpack; do
  pdfinfo "$stage/${name}_${target}.pdf" >/dev/null
done
# Keep the established names used by the gallery, the vendor references and the submission.
copy_view() {
  local source="$1" output="$2" submission="$3"
  install -m 664 "$source" "merch/out/$output"
  install -m 664 "$source" "terac-studios-c30/merch/out/$output"
  install -m 664 "$source" "$merch/${name}_$submission"
}
studio=blender/renders/studio
copy_view "$stage/page-02.png" A01_3d_lineup.png A01_3d_lineup.png
copy_view "$studio/hoodie_front.png" A02_3d_hoodie_front.png A02_3d_front.png
copy_view "$studio/hoodie_back.png" A02_3d_hoodie_back.png A02_3d_back.png
copy_view "$studio/lookbook_full.png" A02_studio_on_body.png A02_studio_on_body.png
copy_view "$studio/hoodie_chest_detail.png" A02_embroidery_detail.png A02_embroidery_detail.png
copy_view "$studio/tote_front.png" A04_3d_tote_front.png A04_3d_tote_front.png
copy_view "$studio/tote_back.png" A04_3d_tote_back.png A04_3d_tote_back.png
copy_view "$studio/carry_full.png" A04_studio_carry.png A04_studio_carry.png
copy_view blender/renders/cap_three.png A04_3d_cap.png A04_3d_cap.png
copy_view blender/renders/cap_detail.png A04_cap_detail.png A04_cap_detail.png
copy_view blender/renders/cap_front.png A04_cap_front.png A04_cap_front.png
copy_view blender/renders/cap_back.png A04_cap_back.png A04_cap_back.png
copy_view "$stage/page-10.png" A04_3d_tote-and-cap.png A04_3d_tote-and-cap.png
for id in A02 A04; do
  for target in "$merch/${name}_${id}_techpack.pdf" "merch/submit/${name}_${id}_techpack.pdf" "merch/techpack/$id.pdf"; do
    install -m 664 "$stage/${name}_${id}_techpack.pdf" "$target"
  done
done
# Use a same-directory rename for the combined file a participant may be viewing.
install -m 664 "$stage/${name}_Merch.pdf" "$deck.new"
mv -f "$deck.new" "$deck"
