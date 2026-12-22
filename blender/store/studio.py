"""Local Cycles studio for the sleeve detail and the vulcanised canvas shoe. Units are mm."""
import argparse
import os
import sys
from math import pi, sin, cos, sqrt
from pathlib import Path
import bpy
import numpy as np
from mathutils import Vector

ROOT=Path(__file__).resolve().parents[2]
DEST=ROOT/'terac-studios-c30/merch/store/img'
MM=.001


def linear(c):
    c=c/255
    return c/12.92 if c<=.04045 else ((c+.055)/1.055)**2.4


def color(h):
    return tuple(linear(int(h[i:i+2],16)) for i in (0,2,4))+(1,)


def settings():
    ap=argparse.ArgumentParser()
    ap.add_argument('view',choices=['shoes-side','shoes-back','hoodie-sleeve-tag'])
    ap.add_argument('--output',type=Path,default=DEST)
    ap.add_argument('--preview',action='store_true')
    ap.add_argument('--samples',type=int,default=36)
    args=ap.parse_args(sys.argv[sys.argv.index('--')+1:])
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc=bpy.context.scene
    sc.render.engine='CYCLES'
    sc.cycles.samples=8 if args.preview else args.samples
    sc.cycles.use_denoising=True
    sc.cycles.adaptive_threshold=.035 if args.preview else .018
    sc.render.resolution_x,sc.render.resolution_y=1600,1200
    sc.render.resolution_percentage=40 if args.preview else 100
    sc.render.image_settings.file_format='JPEG'
    sc.render.image_settings.quality=90
    sc.view_settings.view_transform='Standard'
    sc.view_settings.look='None'
    args.output.mkdir(exist_ok=True,parents=True)
    sc.render.filepath=str(args.output/(args.view+'.jpg'))
    world=bpy.data.worlds.new('Neutral bounce');sc.world=world;world.use_nodes=True
    world.node_tree.nodes['Background'].inputs[0].default_value=(.8,.79,.77,1)
    world.node_tree.nodes['Background'].inputs[1].default_value=.45
    return args


def mat(name,base,rough=.8,metal=0):
    m=bpy.data.materials.new(name);m.use_nodes=True
    bs=m.node_tree.nodes['Principled BSDF']
    bs.inputs['Base Color'].default_value=color(base)
    bs.inputs['Roughness'].default_value=rough
    bs.inputs['Metallic'].default_value=metal
    return m


def textile(name,base,kind='jersey',repeat=(.7,.65),depth=.06,strength=.36):
    m=mat(name,base,.86)
    n=m.node_tree.nodes;L=m.node_tree.links
    bs=n['Principled BSDF'];bs.inputs['Sheen Weight'].default_value=.19
    # One tile contains 12 stitches in each direction. The weave changes phase
    # across courses, so the filaments interlock instead of forming a checkerboard.
    N=384
    y,x=np.mgrid[:N,:N]/N
    u=x*12+.06*np.sin(2*pi*(2*x+y));v=y*12+.05*np.cos(2*pi*(3*y-x))
    side=np.abs((u%1)-.5)
    if kind in ('jersey','rib'):
        h=.52+.30*np.cos(2*pi*(v-1.31*side))*(.49+.51*np.sin(pi*(u%1))**.8)
        h+=.16*np.cos(2*pi*(u-.5))+.052*np.cos(2*pi*(u*4-v*2))
    else:
        parity=np.cos(pi*u)*np.cos(pi*v)
        yarnx=.5+.5*np.cos(2*pi*u);yarny=.5+.5*np.cos(2*pi*v)
        h=.2+.68*((.5+.5*parity)*yarnx+(.5-.5*parity)*yarny)
        h+=.068*np.cos(2*pi*(u*3+v*2))
    h+=.034*np.random.default_rng(340).normal(size=h.shape)
    h+=.041*np.sin(2*pi*(3*x+2*y))+.030*np.sin(2*pi*(5*y-2*x))
    arr=np.ones((N,N,4),'float32');arr[:,:,:3]=np.clip(h,0,1)[:,:,None]
    im=bpy.data.images.new(name+' yarn relief',N,N);im.colorspace_settings.name='Non-Color'
    im.pixels.foreach_set(arr.ravel())
    uv=n.new('ShaderNodeTexCoord');sc=n.new('ShaderNodeVectorMath');sc.operation='MULTIPLY'
    sc.inputs[1].default_value=(1/(12*repeat[0]),1/(12*repeat[1]),1)
    L.new(uv.outputs['UV'],sc.inputs[0])
    it=n.new('ShaderNodeTexImage');it.image=im;it.interpolation='Cubic';L.new(sc.outputs[0],it.inputs[0])
    bump=n.new('ShaderNodeBump');bump.inputs['Distance'].default_value=depth*MM
    bump.inputs['Strength'].default_value=strength;L.new(it.outputs[0],bump.inputs['Height']);L.new(bump.outputs[0],bs.inputs['Normal'])
    mix=n.new('ShaderNodeMixRGB')
    c=color(base);mix.inputs[1].default_value=tuple(e*.75 for e in c[:3])+(1,)
    mix.inputs[2].default_value=tuple(min(1,e*1.12) for e in c[:3])+(1,)
    L.new(it.outputs[0],mix.inputs[0])
    fleck=n.new('ShaderNodeTexNoise');fleck.inputs['Scale'].default_value=6900
    fleck.inputs['Detail'].default_value=2.8;fleck.inputs['Roughness'].default_value=.76
    L.new(uv.outputs['Object'],fleck.inputs[0])
    variation=n.new('ShaderNodeMixRGB');variation.blend_type='MULTIPLY'
    variation.inputs[0].default_value=.135
    L.new(mix.outputs[0],variation.inputs[1]);L.new(fleck.outputs['Fac'],variation.inputs[2])
    L.new(variation.outputs[0],bs.inputs['Base Color'])
    return m


def sheet(name,fn,nu,nv,material,uv=lambda u,v:(u,v),thickness=0):
    verts=[];uvs=[];faces=[]
    for j in range(nv+1):
        v=j/nv
        for i in range(nu+1):
            u=i/nu
            verts.append(tuple(q*MM for q in fn(u,v)));uvs.append(uv(u,v))
            if i<nu and j<nv:
                k=j*(nu+1)+i;faces.append((k,k+1,k+nu+2,k+nu+1))
    mesh=bpy.data.meshes.new(name);mesh.from_pydata(verts,[],faces);mesh.update()
    obj=bpy.data.objects.new(name,mesh);bpy.context.collection.objects.link(obj);mesh.materials.append(material)
    layer=mesh.uv_layers.new(name='Millimetre fabric coordinates')
    for poly in mesh.polygons:
        poly.use_smooth=True
        for ix in poly.loop_indices: layer.data[ix].uv=uvs[mesh.loops[ix].vertex_index]
    if thickness:
        mod=obj.modifiers.new('Folded material thickness','SOLIDIFY');mod.thickness=thickness*MM
    return obj


def strands(name, paths, radius, material, resolution=2):
    c=bpy.data.curves.new(name,'CURVE');c.dimensions='3D';c.resolution_u=2
    c.bevel_depth=radius*MM;c.bevel_resolution=resolution;c.use_fill_caps=True
    ob=bpy.data.objects.new(name,c);bpy.context.collection.objects.link(ob);c.materials.append(material)
    for pts in paths:
        spline=c.splines.new('POLY');spline.points.add(len(pts)-1)
        for vertex,p in zip(spline.points,pts):vertex.co=(*(q*MM for q in p),1)
    return ob


def stitch(name,fn,count,radius,material):
    paths=[]
    for i in range(count):
        path=[]
        for j in range(5):
            a=j/4;pt=Vector(fn((i+.10+.78*a)/count))
            pt.z+=radius*.9*sin(pi*a);path.append(pt)
        paths.append(path)
    return strands(name,paths,radius,material)


def softbox(name,pos,target,power,size,tint):
    d=bpy.data.lights.new(name,'AREA');d.energy=power*.206;d.shape='DISK';d.size=size*MM;d.color=tint
    o=bpy.data.objects.new(name,d);bpy.context.collection.objects.link(o)
    o.location=Vector(pos)*MM
    o.rotation_euler=(Vector(target)*MM-o.location).to_track_quat('-Z','Y').to_euler()


def stage(pos,target,span,macro=False):
    floor=mat('Warm grey seamless','B9B6B2')
    bpy.ops.mesh.primitive_plane_add(size=20000*MM)
    bpy.context.object.data.materials.append(floor)
    softbox('Silk key',(-240,-220,380),(0,0,0),4.25,290,(1,.975,.95))
    softbox('Bounce card',(210,-130,260),(0,0,0),1.35,260,(.95,.975,1))
    if not macro:
        softbox('Backdrop silk',(0,820,850),(0,300,0),14.5,1450,(1,.99,.98))
    softbox('Rim silk',(70,230,290),(0,0,0),2.05,220,(1,.985,.94))
    d=bpy.data.cameras.new('Product lens');o=bpy.data.objects.new('Product lens',d);bpy.context.collection.objects.link(o)
    o.location=Vector(pos)*MM;g=Vector(target)*MM-o.location
    o.rotation_euler=g.to_track_quat('-Z','Y').to_euler()
    d.type='PERSP';d.lens=g.length/(span*MM)*36;d.clip_start=.002
    if macro:
        d.dof.use_dof=True;d.dof.focus_distance=g.length;d.dof.aperture_fstop=22
    bpy.context.scene.camera=o
    return o


def render():
    bpy.ops.render.render(write_still=True)
