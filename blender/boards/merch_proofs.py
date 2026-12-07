"""Lay out the new render pages while preserving the other pages of the supplied Merch PDF."""
import argparse
import ctypes
import ctypes.util
import functools
from pathlib import Path
import subprocess

import cairo
import gi
gi.require_version('Rsvg','2.0')
from gi.repository import Rsvg

ROOT=Path(__file__).resolve().parents[2]
RENDER=ROOT/'blender/renders'
STUDIO=RENDER/'studio'
parser=argparse.ArgumentParser()
parser.add_argument('--source-pdf',type=Path,required=True)
parser.add_argument('--output',type=Path,required=True)
parser.add_argument('--font',type=Path)
parser.add_argument('--tech-dir',type=Path)
args=parser.parse_args()
dst=args.output;dst.mkdir(parents=True,exist_ok=True)
if args.font:
    fc=ctypes.CDLL(ctypes.util.find_library('fontconfig'))
    fc.FcConfigGetCurrent.restype=ctypes.c_void_p
    fc.FcConfigAppFontAddFile.argtypes=[ctypes.c_void_p,ctypes.c_char_p]
    fc.FcConfigAppFontAddFile(fc.FcConfigGetCurrent(),bytes(args.font))
paper=(.969,.964,.947);ink=(.063,.063,.060);muted=(.34,.34,.32)
blue=(10/255,6/255,247/255)
assets={
    'front':STUDIO/'hoodie_front.png','back':STUDIO/'hoodie_back.png',
    'fit':STUDIO/'lookbook_full.png','stitch':STUDIO/'hoodie_chest_detail.png',
    'tote':STUDIO/'tote_front.png','reverse':STUDIO/'tote_back.png','carry':STUDIO/'carry_full.png',
    'A02board':ROOT/'merch/out/A02_board_preview.png','A04board':ROOT/'merch/out/A04_board_preview.png',
    'cap':RENDER/'cap_three.png',
    'capface':RENDER/'cap_front.png','capdetail':RENDER/'cap_detail.png'}
@functools.lru_cache
def photo(key):
    path=assets[key]
    jpg=dst/(key+'.jpg')
    subprocess.run(['ffmpeg','-loglevel','error','-y','-i',str(path),'-frames:v','1','-q:v','2','-pix_fmt','yuvj444p',str(jpg)],check=True)
    src=cairo.ImageSurface.create_from_png(str(path))
    src.set_mime_data('image/jpeg',jpg.read_bytes())
    return src
def rect(c,x,y,w,h,color):
    c.set_source_rgb(*color);c.rectangle(x,y,w,h);c.fill()
def label(c,txt,x,y,size=14,bold=False,color=ink):
    c.select_font_face('Geist',cairo.FONT_SLANT_NORMAL,cairo.FONT_WEIGHT_BOLD if bold else cairo.FONT_WEIGHT_NORMAL)
    c.set_font_size(size);c.set_source_rgb(*color);c.move_to(x,y);c.show_text(txt)
def image(c,key,x,y,w,h,mode='cover',focus=(.5,.5),zoom=1):
    s=photo(key);sw,sh=s.get_width(),s.get_height()
    scale=(max if mode=='cover' else min)(w/sw,h/sh)*zoom
    c.save();c.rectangle(x,y,w,h);c.clip()
    ox=(w-sw*scale)*focus[0];oy=(h-sh*scale)*focus[1]
    c.translate(x+ox,y+oy);c.scale(scale,scale);c.set_source_surface(s,0,0);c.paint();c.restore()
def header(c,card,title):
    rect(c,0,0,1200,750,paper)
    mark=Rsvg.Handle.new_from_file(str(ROOT/'merch/brand/wordmark-light.svg'))
    box=Rsvg.Rectangle();box.x=40;box.y=22;box.width=72;box.height=23
    mark.render_document(c,box)
    label(c,card,930,39,13,False,muted)
    label(c,title,39,96,42,True)
def caption(c,title,caption,x,y):
    label(c,title,x,y,17,True);label(c,caption,x,y+22,12,False,muted)
def spread(c,page):
    if page==2:
        header(c,'A01   /   Terac Drop 01','The CLAIMED collection')
        image(c,'back',40,121,371,534,mode='contain')
        image(c,'tote',415,121,371,534,mode='contain')
        image(c,'cap',797,192,362,360,focus=(.5,.59))
        caption(c,'The certificate hoodie','Ecru fleece  /  chest stamp, back seal, sleeve serial',42,690)
        caption(c,'The expert passport','Natural canvas  /  six stamp slots',417,690)
        caption(c,'The first stamp','Cream twill  /  embroidered lockup',801,690)
    elif page==3:
        rect(c,0,0,1200,750,(0.906,0.902,0.882))
        image(c,'A02board',0,0,1200,750,'contain')
    elif page==4:
        header(c,'A02   /   CLAIMED hoodie','The chest stamp')
        image(c,'front',40,119,405,574,mode='contain')
        image(c,'stitch',475,179,685,386)
        caption(c,'Digital embroidery study','80 × 28 mm  /  satin border and filled lettering on the wearer’s left chest',475,608)
        label(c,'400 gsm ecru fleece',40,718,14,False,muted)
    elif page==5:
        header(c,'A02   /   CLAIMED hoodie','The back seal')
        image(c,'back',40,117,435,580,'contain')
        # Crop from the actual rear view so the print stays attached to its fabric.
        image(c,'back',509,151,651,436,focus=(.500,.418),zoom=1.92)
        caption(c,'Two spot inks on ecru','The hood clears the seal. Knock-outs expose the fleece beneath the blue.',509,626)
        label(c,'280 × 360 mm print area  /  size M',40,718,14,False,muted)
    elif page==6:
        rect(c,0,0,1200,750,paper)
        image(c,'fit',0,0,1200,695,mode='contain')
        label(c,'A02   /   On body',41,728,19,True)
        label(c,'Front and back  /  TR-0001 sleeve serial',735,728,15,False,muted)
    elif page==9:
        rect(c,0,0,1200,750,(0.906,0.902,0.882))
        image(c,'A04board',0,0,1200,750,'contain')
    elif page==10:
        header(c,'A04   /   Tote and cap','The passport and its first stamp')
        image(c,'carry',40,118,461,576,'cover',(.44,.62))
        image(c,'cap',525,118,632,400,focus=(.5,.60))
        image(c,'capdetail',525,530,632,163,focus=(.48,.50))
        label(c,'Expert passport tote',41,718,15,True)
        label(c,'CLAIMED cap  /  70 mm embroidery',526,718,15,True)
    elif page==11:
        header(c,'A04   /   Expert passport tote','Three stamps earned. Three to go.')
        image(c,'tote',40,119,432,569,'contain')
        image(c,'tote',500,148,659,468,focus=(.50,.56),zoom=1.35)
        caption(c,'Six stamp slots on natural 12 oz canvas','Three stamped (01, 04, 05) and three left blank for future studies',501,650)
        label(c,'380 × 420 mm tote',40,717,14,False,muted)
    elif page==12:
        header(c,'A04   /   Expert passport tote','The reverse')
        image(c,'reverse',40,119,432,569,'contain')
        image(c,'reverse',500,148,659,468,focus=(.55,.61),zoom=1.22)
        caption(c,'Two inks on natural canvas','Terac Blue headline  /  Ink wordmark and edition details',501,650)
        label(c,'380 × 420 mm tote',40,717,14,False,muted)
    elif page==13:
        header(c,'A04   /   CLAIMED cap','The first stamp')
        image(c,'capface',40,129,521,470,focus=(.5,.59))
        image(c,'capdetail',576,129,584,470,focus=(.5,.55))
        caption(c,'Six-panel cotton twill','Cream base with a centred front lockup',42,647)
        caption(c,'CLAIMED embroidery','Terac Blue thread  /  70 mm wide',578,647)
pages=[2,3,4,5,6,9,10,11,12,13]
for i in pages:
    name=dst/f'page-{i:02}'
    pdf=cairo.PDFSurface(str(name.with_suffix('.pdf')),1200,750)
    c=cairo.Context(pdf);spread(c,i);c.show_page();pdf.finish()
    pix=cairo.ImageSurface(cairo.FORMAT_RGB24,1920,1200)
    c=cairo.Context(pix);c.scale(1.6,1.6);spread(c,i);pix.write_to_png(str(name.with_suffix('.png')))
src_pages=int(subprocess.check_output(['mutool','show',str(args.source_pdf),'trailer/Root/Pages/Count']).decode().strip())
argslist=['mutool','merge','-o',str(dst/'SAURABH_C30_Merch.pdf'),'-O','compress,garbage=deduplicate']
for i in range(1,src_pages+1):
    if src_pages==16 and i==14:
        continue
    argslist.extend([str(dst/f'page-{i:02}.pdf'),'1'] if i in pages else [str(args.source_pdf),str(i)])
subprocess.run(argslist,check=True)

# The supplier measurements occupy the left column of page one. Replace only the
# visual reference panel, preserving the vector production pages and their text.
if args.tech_dir:
    for code,photos in {
        'A02':[('A02board','Design board and placements'),('fit','Full-length fit visualization'),('front','Front and left sleeve'),('back','Back seal')],
        'A04':[('A04board','Design board and placements'),('reverse','Reverse print'),('tote','Expert passport front'),('cap','Cap embroidery')]
    }.items():
        plate=dst/(code+'-plate.pdf')
        pdf=cairo.PDFSurface(str(plate),841.91998,594.95996)
        c=cairo.Context(pdf)
        rect(c,430,72,379,385,(247/255,246/255,242/255))
        for index,(key,name) in enumerate(photos):
            x=435+(index%2)*189;y=77+(index//2)*192
            rect(c,x,y,177,164,(.91,.905,.89))
            image(c,key,x,y,177,164,'contain')
            label(c,name,x,y+176,7.6,False,muted)
        c.show_page();pdf.finish()
        subprocess.run(['mutool','run',str(Path(__file__).with_name('replace_tech_views.js')),
            str(args.tech_dir/(code+'.pdf')),str(plate),str(dst/('SAURABH_C30_'+code+'_techpack.pdf'))],check=True)
