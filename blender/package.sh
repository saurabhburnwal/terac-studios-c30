#!/bin/bash
# Package the Blender tote + cap renders into submissions/SAURABH_C30_Merch (replaces only the A04 three.js *_3d_* tote/cap files).
set -e
T=/home/krypton/MCA/Terac; R=$T/blender/renders; BD=$T/blender/boards; M=$T/submissions/SAURABH_C30_Merch; N=SAURABH_C30
mkdir -p $BD
crop() { timeout 60 ffmpeg -nostdin -loglevel error -y -i "$1" -vf "crop=$2:$3:$4:$5" -frames:v 1 "$6"; }
crop $R/tote_front.png 1100 1250 250 330 $BD/tote_front_c.png
crop $R/tote_back.png  1100 1250 250 330 $BD/tote_back_c.png
crop $R/tote_three.png 1100 1250 250 330 $BD/tote_three_c.png
cp $R/cap_three.png $BD/cap_three_c.png; cp $R/cap_front.png $BD/cap_front_c.png; cp $R/cap_detail.png $BD/cap_detail_c.png
cp $BD/tote_front_c.png $M/${N}_A04_3d_tote_front.png
cp $BD/tote_back_c.png  $M/${N}_A04_3d_tote_back.png
cp $BD/cap_three_c.png  $M/${N}_A04_3d_cap.png
cp $BD/tote_three_c.png $M/${N}_A04_blender_tote_three.png
cp $BD/cap_front_c.png  $M/${N}_A04_blender_cap_front.png
cp $BD/cap_detail_c.png $M/${N}_A04_blender_cap_detail.png
cp $BD/board_pair.png   $M/${N}_A04_3d_tote-and-cap.png
echo "files swapped"
