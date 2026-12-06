#!/usr/bin/env bash
# Find text that overflows its container in a rendered SVG: every <text> whose box
# leaves the canvas, or crosses the edge of the nearest enclosing <rect> it starts inside
# (cards, stamp frames, pills). Fonts load first (Geist via Google Fonts), so widths are real.
#
# usage: text-fit.sh <in.svg> <width> <height>
# out:   one line per problem, or "ok: N texts fit"
set -euo pipefail
in="$(realpath "$1")"; w="$2"; h="$3"
work="$(mktemp -d "${TMPDIR:-/tmp}/tf-XXXXXX")"; trap 'rm -rf "$work"' EXIT
cat > "$work/p.html" <<EOF
<!doctype html><html><head><meta charset="utf-8"><base href="file://$(dirname "$in")/">
<link href="https://fonts.googleapis.com/css2?family=Geist:wght@400;500;600;700;800&display=swap" rel="stylesheet">
<style>body{margin:0}svg{display:block}</style></head><body>
$(sed '1{/^<?xml/d}' "$in")
<script>
document.fonts.ready.then(()=>{
  const W=$w,H=$h,res=[],rects=[...document.querySelectorAll('svg rect')].map(r=>({el:r,b:r.getBoundingClientRect()})).filter(o=>o.b.width>20&&o.b.height>10&&o.b.width<W*0.98);
  const texts=[...document.querySelectorAll('svg text')];
  for(const t of texts){
    const b=t.getBoundingClientRect(); if(!b.width) continue;
    const s=(t.textContent||'').trim().slice(0,40);
    if(b.left<-1||b.top<-1||b.right>W+1||b.bottom>H+1){res.push('OFF-CANVAS  "'+s+'" box '+[b.left,b.top,b.right,b.bottom].map(Math.round));continue}
    // smallest rect that contains the text's start point
    const cx=b.left+2, cy=b.top+b.height/2;
    const host=rects.filter(o=>cx>=o.b.left&&cx<=o.b.right&&cy>=o.b.top&&cy<=o.b.bottom).sort((a,b2)=>a.b.width*a.b.height-b2.b.width*b2.b.height)[0];
    if(host&&(b.right>host.b.right+1||b.bottom>host.b.bottom+2)) res.push('OVERFLOW    "'+s+'" ends x='+Math.round(b.right)+' but its box ends x='+Math.round(host.b.right));
  }
  document.body.setAttribute('data-fit',JSON.stringify(res.length?res:['ok: '+texts.length+' texts fit']));
});
</script></body></html>
EOF
google-chrome --headless=new --no-sandbox --disable-gpu --user-data-dir="$work/profile" --window-size="$w,$h" \
  --virtual-time-budget=8000 --dump-dom "file://$work/p.html" 2>/dev/null \
  | grep -o 'data-fit="[^"]*"' | sed 's/^data-fit="//; s/"$//; s/&quot;/"/g' | node -e 'let s="";process.stdin.on("data",d=>s+=d).on("end",()=>{try{JSON.parse(s).forEach(l=>console.log(l))}catch{console.log("no result (render failed?)")}})'
