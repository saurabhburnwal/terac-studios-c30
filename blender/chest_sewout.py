"""Digital sew-out preview, in millimetres, from the approved 80 × 28 mm chest art."""
import math
import os
import sys
from pathlib import Path

import bpy
import numpy as np
from mathutils import Vector

ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
from common import srgb
OUT=ROOT/'renders'/'studio'
OUT.mkdir(parents=True,exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene
sc.render.engine='CYCLES'
sc.cycles.samples=int(os.getenv('SAMPLES','34'))
sc.cycles.use_denoising=True
sc.render.resolution_x=int(os.getenv('RX','1700'))
sc.render.resolution_y=int(os.getenv('RY','1020'))
sc.render.resolution_percentage=100
sc.view_settings.view_transform='Standard'
sc.view_settings.look='None'
sc.view_settings.exposure=-.43

def surface(x,y):
    return 1.25*math.sin(x*.043+y*.022)+.72*math.cos(y*.078-.02*x)+.32*math.sin(x*.060-y*.105)

# Fine single-jersey knit. Each yarn has a pair of diagonal limbs and a rounded crown.
size=512
y,x=np.mgrid[0:size,0:size]/size
u=x*8;v=y*8
cell=u-np.floor(u)-.5
phase=2*np.pi*(v-1.20*abs(cell))
stitch=(.5+.5*np.cos(phase))**2.2
crowns=(.5+.5*np.cos(2*np.pi*u))**.45
grain=.045*np.sin(2*np.pi*(56*x+32*y))+.035*np.sin(2*np.pi*(32*x-72*y))
tile=np.clip(.13+.70*stitch*(.55+.45*crowns)+grain,0,1).astype('float32')
rgba=np.ones((size,size,4),dtype='float32');rgba[:,:,:3]=tile[:,:,None]
knit=bpy.data.images.new('Jersey knit relief',size,size,alpha=False,float_buffer=False)
knit.colorspace_settings.name='Non-Color';knit.pixels.foreach_set(rgba.ravel());knit.pack()

cotton=bpy.data.materials.new('Ecru brushed cotton · knit face');cotton.use_nodes=True
N=cotton.node_tree.nodes;L=cotton.node_tree.links; bs=N['Principled BSDF']
bs.inputs['Roughness'].default_value=.82;bs.inputs['Sheen Weight'].default_value=.36
tc=N.new('ShaderNodeTexCoord');scale=N.new('ShaderNodeVectorMath');scale.operation='MULTIPLY'
scale.inputs[1].default_value=(1/3.3,1/4.6,1);L.new(tc.outputs['Object'],scale.inputs[0])
tex=N.new('ShaderNodeTexImage');tex.image=knit;L.new(scale.outputs[0],tex.inputs['Vector'])
noise=N.new('ShaderNodeTexNoise');noise.inputs['Scale'].default_value=23;noise.inputs['Detail'].default_value=2
L.new(tc.outputs['Object'],noise.inputs['Vector'])
mix=N.new('ShaderNodeMixRGB');mix.inputs[0].default_value=.23;L.new(tex.outputs[0],mix.inputs[1]);L.new(noise.outputs['Fac'],mix.inputs[2])
bump=N.new('ShaderNodeBump');bump.inputs['Strength'].default_value=.57;bump.inputs['Distance'].default_value=.105
L.new(mix.outputs[0],bump.inputs['Height']);L.new(bump.outputs[0],bs.inputs['Normal'])
shade=N.new('ShaderNodeMixRGB');shade.inputs[1].default_value=srgb('#CDBFA4');shade.inputs[2].default_value=srgb('#ECDDC4')
L.new(mix.outputs[0],shade.inputs[0]);L.new(shade.outputs[0],bs.inputs['Base Color'])
nx=100;ny=60;verts=[];faces=[]
for j in range(ny+1):
    yy=(j/ny-.5)*145
    for i in range(nx+1):
        xx=(i/nx-.5)*210
        verts.append((xx,yy,surface(xx,yy)))
        if i<nx and j<ny:
            k=j*(nx+1)+i;faces.append((k,k+1,k+nx+2,k+nx+1))
me=bpy.data.meshes.new('Fleece swatch');me.from_pydata(verts,[],faces);me.update()
obj=bpy.data.objects.new('Fleece swatch',me);sc.collection.objects.link(obj)
me.materials.append(cotton)
for f in me.polygons:f.use_smooth=True

# Digitise the existing shape on angled satin stitch rows. The mask is never redrawn.
im=bpy.data.images.load(str(ROOT/'tex/A02_hoodie_chest_embroidery.png'))
w,h=im.size
pixels=np.empty(w*h*4,dtype='float32');im.pixels.foreach_get(pixels)
mask=pixels.reshape((h,w,4))[:,:,3]
thread=bpy.data.materials.new('Terac Blue · #0A06F7 embroidery thread');thread.use_nodes=True
N=thread.node_tree.nodes;L=thread.node_tree.links;bs=N['Principled BSDF']
bs.inputs['Base Color'].default_value=srgb('#0A06F7');bs.inputs['Roughness'].default_value=.4
bs.inputs['Sheen Weight'].default_value=.10
bs.inputs['Specular IOR Level'].default_value=.14
curve=bpy.data.curves.new('Satin stitch paths','CURVE');curve.dimensions='3D'
curve.bevel_depth=.108;curve.bevel_resolution=2;curve.resolution_u=1;curve.use_fill_caps=True
a=math.radians(58);ca,sa=math.cos(a),math.sin(a)
svals=np.arange(-48,48,.043)
for row,offset in enumerate(np.arange(-44,44,.177)):
    xx=svals*ca-offset*sa;yy=svals*sa+offset*ca
    ix=np.floor((xx/80+.5)*w).astype(int);iy=np.floor((yy/28+.5)*h).astype(int)
    inside=(ix>=0)&(ix<w)&(iy>=0)&(iy<h)
    inside[inside]=mask[iy[inside],ix[inside]]>.39
    inside &= (abs(xx)<37) & (abs(yy)<11)
    bounds=np.flatnonzero(np.diff(np.r_[False,inside,False]))
    for left,right in zip(bounds[::2],bounds[1::2]):
        start=svals[left];end=svals[right-1]
        if end-start<.085:continue
        spans=max(1,math.ceil((end-start)/4.1))
        for lo,hi in zip(np.linspace(start,end,spans+1)[:-1],np.linspace(start,end,spans+1)[1:]):
            spl=curve.splines.new('POLY');spl.points.add(4)
            for k,p in enumerate(spl.points):
                t=k/4;s=lo+(hi-lo)*t;x=s*ca-offset*sa;y=s*sa+offset*ca
                z=surface(x,y)+.070+(.173+.015*math.sin(row*1.9))*math.sin(math.pi*t)
                p.co=(x,y,z,1);p.radius=.73+.29*math.sin(math.pi*t)
# The 1.6 mm satin border runs across the original rectangle stroke.
# Its straight segments and quarter-round corners use the vector centreline.
boundary=[]
for edge_id in range(4):
    cx,cy,begin=[(36.7,10.7,0),(-36.7,10.7,90),(-36.7,-10.7,180),(36.7,-10.7,270)][edge_id]
    for t in np.linspace(0,1,24,endpoint=False):
        ang=math.radians(begin+90*t)
        boundary.append((cx+2.5*math.cos(ang),cy+2.5*math.sin(ang),math.cos(ang),math.sin(ang)))
    ang=math.radians(begin+90);dx,dy=math.cos(ang),math.sin(ang)
    tx,ty=-dy,dx; length=73.4 if edge_id%2==0 else 21.4
    for run in np.arange(0,length,.173):
        boundary.append((cx+2.5*dx+tx*run,cy+2.5*dy+ty*run,dx,dy))
for i,(xx,yy,dx,dy) in enumerate(boundary):
    spl=curve.splines.new('POLY');spl.points.add(4)
    for k,p in enumerate(spl.points):
        t=k/4; d=(t-.5)*1.6
        x=xx+dx*d-.12*dy*(t-.5);y=yy+dy*d+.12*dx*(t-.5)
        p.co=(x,y,surface(x,y)+.071+(.18+.012*math.sin(i*1.58))*math.sin(math.pi*t),1)
        p.radius=.76+.28*math.sin(math.pi*t)
o=bpy.data.objects.new('Satin embroidery · original CLAIMED lockup',curve);sc.collection.objects.link(o);curve.materials.append(thread)
world=bpy.data.worlds.new('Studio fill');world.use_nodes=True;sc.world=world
world.node_tree.nodes['Background'].inputs[0].default_value=(.84,.86,.89,1)
world.node_tree.nodes['Background'].inputs[1].default_value=.52
def light(name,loc,energy,sz):
    bpy.ops.object.light_add(type='AREA',location=loc)
    o=bpy.context.object;o.name=name;o.data.energy=energy;o.data.shape='DISK';o.data.size=sz
    o.rotation_euler=(-Vector(loc)).to_track_quat('-Z','Y').to_euler()
light('Window key',(-50,9,62),72000,48)
light('Bounce',(57,-29,64),18000,60)
bpy.ops.object.camera_add(location=(8,-36,115))
cam=bpy.context.object;cam.rotation_euler=(-cam.location).to_track_quat('-Z','Y').to_euler()
cam.data.type='ORTHO';cam.data.ortho_scale=99;cam.data.clip_end=400;sc.camera=cam
sc.render.filepath=str(OUT/'hoodie_chest_detail.png')
bpy.ops.file.pack_all()
bpy.ops.wm.save_as_mainfile(filepath=str(OUT/'hoodie_chest_detail.blend'))
bpy.ops.render.render(write_still=True)
