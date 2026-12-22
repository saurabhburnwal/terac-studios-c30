"""Create the two-colour woven-label separations in a temporary render directory."""
import sys
from pathlib import Path
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
GEIST=str(Path(__file__).with_name('fonts')/'Geist-Variable.ttf')  # brand: Geist only, no mono

out=Path(sys.argv[1])
w,h=1410,600
text=Image.new('L',(w,h))
d=ImageDraw.Draw(text)
def write(word,font,size,x,y):
    face=ImageFont.truetype(font,size)
    try: face.set_variation_by_axes([600])
    except Exception: pass
    d.text((x,y),word,font=face,anchor='lm',fill=255,stroke_width=0)
write('UNCLAIMED',GEIST,172,115,250)
write('TR-0001',GEIST,72,123,407)
border=Image.new('L',(w,h))
ImageDraw.Draw(border).rounded_rectangle((56,57,w-56,h-57),18,outline=255,width=13)
# RGB stores ink coverage, with separate red and green channels for the two yarn colours.
Image.merge('RGB',(text,border,Image.new('L',(w,h)))).save(out)
