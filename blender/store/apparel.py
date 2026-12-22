"""Photographic panel rendering for the CLAIMED store. Run with /usr/bin/python3."""
from io import BytesIO
from pathlib import Path
from xml.etree import ElementTree as ET

import cairo
import cv2
import gi
gi.require_version('Rsvg', '2.0')
from gi.repository import Rsvg
import numpy as np
from matplotlib.tri import Triangulation, LinearTriInterpolator
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[2]
OUTPUT = ROOT / 'terac-studios-c30/merch/store/img'
BLUE = (10, 6, 247)
CREAM = (242, 238, 228)
PI = np.pi
sin, cos, exp = np.sin, np.cos, np.exp
clip = np.clip
# Brand rule: Geist only, never a mono face. Geist variable font converted from the open-licence woff2.
MONO = SANS = str(Path(__file__).with_name('fonts') / 'Geist-Variable.ttf')


def svg_mask(name, size, adapted=False):
    tree = ET.parse(ROOT/'merch/out'/name)
    if adapted:
        for elem in list(tree.getroot()):
            if elem.get('fill') == '#111111':
                tree.getroot().remove(elem)
            elif elem.get('fill', '').startswith('#'):
                elem.set('fill', '#F2EEE4')
    handle = Rsvg.Handle.new_from_data(ET.tostring(tree.getroot()))
    surface = cairo.ImageSurface(cairo.FORMAT_ARGB32, size, size)
    ctx = cairo.Context(surface)
    rect = Rsvg.Rectangle()
    rect.width = rect.height = size
    handle.render_document(ctx, rect)
    blob = BytesIO()
    surface.write_to_png(blob)
    return Image.open(blob).convert('RGBA')


def text_plate(words, font, size=90):
    face = ImageFont.truetype(font, size)
    try: face.set_variation_by_axes([600])
    except Exception: pass
    x0, y0, x1, y1 = face.getbbox(words)
    mask = Image.new('L', (x1-x0+12, y1-y0+12))
    ImageDraw.Draw(mask).text((6-x0, 6-y0), words, font=face, fill=255)
    return np.array(mask)


stamp = np.array(Image.open(ROOT/'blender/tex/A02_hoodie_chest_embroidery.png'))[:, :, 3].copy()
seal = np.array(svg_mask('A04W_cap_front_patch.svg', 720, True))[:, :, 3].copy()
rosette = np.array(svg_mask('A03_S01_claimed-seal.svg', 500))
rosette = ((rosette[:, :, 0] < 110) * rosette[:, :, 3]).astype('uint8')
neck_name = text_plate('TERAC', SANS)
neck_size = text_plate('DROP 01  /  M', MONO)
serial = text_plate('TR-0001', MONO)
motto = text_plate('Ground truth is a person.', SANS)


def tex(data, x, y, reflect=True):
    # cv2's fixed-point remap accepts two-dimensional maps.
    return cv2.remap(data, x.astype('float32'), y.astype('float32'), cv2.INTER_LINEAR,
                     borderMode=cv2.BORDER_REFLECT_101 if reflect else cv2.BORDER_CONSTANT)


def smooth(t):
    t = clip(t, 0, 1)
    return t*t*(3-2*t)


def ridge(q, width):
    return exp(-np.minimum(90, (q/width)**2))


def wave(t):
    return .52*sin(2*PI*t)+.29*sin(2*PI*2.13*t+.9)+.19*cos(2*PI*3.7*t+.7)


class Shot:
    def __init__(self, item, back, scale):
        self.item = item
        self.back = back
        self.black = item == 'tee-black'
        self.long = item == 'jumper'
        self.shirt = item == 'shirt'
        self.scale = scale
        self.W, self.H = round(800*scale), round(1000*scale)
        self.height = np.zeros((self.H,self.W), np.float32)
        self.rgb = np.zeros((self.H,self.W,3), np.uint8)
        self.ink = np.zeros_like(self.rgb)
        self.cover = np.zeros_like(self.height)
        self.rng = np.random.default_rng(207 if back else 108)
        self.tint = np.array((38,37,37) if self.black else
                             (231,226,215) if self.shirt else (223,213,194), dtype=np.float32)

    def panel(self, fn, material, nu=72, nv=55):
        # Invert a triangulated pattern into UVs, then shade the continuous surface at each pixel.
        vv, uu = np.mgrid[0:1:complex(0,nv),0:1:complex(0,nu)]
        x,y,_ = fn(uu,vv)
        x,y = np.broadcast_arrays(x,y)
        k = np.arange(nu*nv).reshape(nv,nu)[:-1,:-1].ravel()
        triangles = np.concatenate([np.stack([k,k+1,k+nu+1],1), np.stack([k,k+nu+1,k+nu],1)])
        orientation = (x.ravel()[triangles[:,1]]-x.ravel()[triangles[:,0]])*(y.ravel()[triangles[:,2]]-y.ravel()[triangles[:,0]])-(x.ravel()[triangles[:,2]]-x.ravel()[triangles[:,0]])*(y.ravel()[triangles[:,1]]-y.ravel()[triangles[:,0]])
        triangles = triangles[np.abs(orientation)>1.e-7].copy()
        neg = orientation[np.abs(orientation)>1.e-7]<0
        triangles[neg] = triangles[neg,::-1]
        tri = Triangulation(x.ravel(),y.ravel(),triangles)
        bounds = [max(0,int(np.floor(x.min()*self.scale))), min(self.W,int(np.ceil(x.max()*self.scale))+1),
                  max(0,int(np.floor(y.min()*self.scale))), min(self.H,int(np.ceil(y.max()*self.scale))+1)]
        l,r,t,b = bounds
        yy,xx = np.mgrid[t:b,l:r].astype('float32')/self.scale
        finder = tri.get_trifinder()(xx,yy)
        inside = finder>=0
        def coords(val):
            arr = LinearTriInterpolator(tri,val.ravel())._interpolate_multikeys(xx,yy,tri_index=finder)[0]
            return np.asarray(np.ma.filled(arr,0),dtype='float32')
        u,v = coords(uu),coords(vv)
        X,Y,z = fn(u,v)
        zu = fn(u+.00025,v)[2]-z
        zv = fn(u,v+.00025)[2]-z
        xu,yu,_ = fn(u+.00025,v)
        xv,yv,_ = fn(u,v+.00025)
        xu,yu,xv,yv = xu-X,yu-Y,xv-X,yv-Y
        det = xu*yv-yu*xv
        det = np.where(np.abs(det)<1e-9,1,det)
        gx,gy = (zu*yv-zv*yu)/det,(zv*xu-zu*xv)/det
        slope = (0.54*gx+0.32*gy)/np.sqrt(1+gx*gx+gy*gy)
        layers = material(u,v,X,Y)
        colors, amask, ink = layers[:3]
        if len(layers)>3:
            inside &= layers[3]
        colors = np.clip(colors*(1+0.43*slope[:,:,None]),0,255)
        if self.black:
            colors += (4*np.maximum(0,-gx)/np.sqrt(1+gx*gx))[:,:,None]
        visible = inside & (z>=self.height[t:b,l:r]-.06)
        self.height[t:b,l:r][visible]=z[visible]
        self.rgb[t:b,l:r][visible]=colors[visible].astype('uint8')
        self.cover[t:b,l:r][visible]=amask[visible] if np.ndim(amask) else amask
        self.ink[t:b,l:r][visible]=ink

    def overlay(self,u,v,img,cx,cy,w,h):
        pw=max(2,min(img.shape[1],round(w*self.scale*1.3)))
        ph=max(2,min(img.shape[0],round(h*self.scale*1.3)))
        plate=cv2.resize(img,(pw,ph),interpolation=cv2.INTER_AREA)
        return tex(plate, ((u-cx)/w+.5)*(pw-1), ((v-cy)/h+.5)*(ph-1), False)/255

    @staticmethod
    def sew(d, t, length, normal, weight):
        # Thread sits between needle holes, with a fine shadow below the crown.
        dist = d*normal
        phase = (t*length/2.5)%1
        thread = smooth(phase/.15)*smooth((.87-phase)/.19)
        return weight*(5.8*ridge(dist+.25,.43)*thread-6.4*ridge(dist-.42,.65)-4*ridge(dist,.68)*(1-thread))

    def button(self,cx,cy):
        # Dish, rolled rim, four bored holes and two crossing threads all follow the band.
        radius=4.65
        sx=self.scale
        l,r=int((cx-radius-2)*sx),int((cx+radius+2)*sx)+1
        t,b=int((cy-radius-2)*sx),int((cy+radius+2)*sx)+1
        Y,X=np.mgrid[t:b,l:r]/sx
        x,y=X-cx,Y-cy
        rad=np.hypot(x,y)/radius
        shape=rad<=1
        z=1.25+1.32*ridge(rad-.75,.16)+.65*(1-rad**2)
        shade=4.7*np.sin(x*1.9+y*.43)+6*(-x-y)/radius+11*ridge(rad-.75,.1)-13*ridge(rad-.95,.09)
        for i,j in ((-1,-1),(1,-1),(-1,1),(1,1)):
            shade-=115*ridge(np.hypot(x-1.18*i,y-1.22*j),.70)
        shade+=10*(ridge(y-x,.36)+ridge(y+x,.36))*(np.abs(x)<1.3)
        area=self.rgb[t:b,l:r]
        area[shape]=clip(np.array((220,215,201))+shade[shape,None],0,255).astype('uint8')
        # The slit is mostly covered by the shell button.
        slit=15*ridge(y,.57)*ridge(x-4.9,2.2)
        area[:]=clip(area.astype(float)-slit[:,:,None],0,255)
        self.height[t:b,l:r][shape]+=z[shape]

    def studio(self):
        # Directional visibility is sampled from the assembled depth field, including seams.
        h=self.height
        H,W=h.shape
        occ=np.zeros_like(h)
        for distance in (1.0,2.2,4.3,8.,13.,22.,34.):
            dx,dy=max(1,round(self.scale*distance*.86)),max(1,round(self.scale*distance*.52))
            ahead=np.roll(h,(dy,dx),axis=(0,1))
            occ=np.maximum(occ,clip((ahead-h-distance*.67)/(distance*.9+2),0,1))
        mask=h>0
        ambient=cv2.GaussianBlur(occ,(0,0),self.scale*2.4)
        wide=cv2.GaussianBlur(mask.astype('float32'),(0,0),self.scale*11.5)
        yy,xx=np.mgrid[:H,:W].astype('float32')
        bg=189+10*(1-xx/W)+3*cos(PI*yy/H)+3.2*sin(xx/W*PI+yy/H*1.3)
        bg-=31*ambient+20*wide
        bg+=self.rng.normal(0,.64,bg.shape)
        rgb=np.where(mask[:,:,None],self.rgb.astype('float32')*(1-.084*ambient[:,:,None]-.027*occ[:,:,None]),
                     bg[:,:,None]+np.array((3,1,-1)))
        # Apply sRGB production ink after studio exposure so the brand swatch is invariant.
        rgb=rgb*(1-self.cover[:,:,None])+self.ink*self.cover[:,:,None]
        return Image.fromarray(clip(rgb,0,255).astype('uint8'))
