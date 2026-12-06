"""Render registered garment artwork onto studio bases with Blender UV surfaces.

The base photos are generated visualizations. The original production artwork is
sampled in its own UV coordinates, while a second UV layer samples local fabric.
"""
import math
import os
from pathlib import Path

import bpy
from mathutils import Vector

ROOT=Path(__file__).resolve().parent
OUT=ROOT/'renders'/'studio'
OUT.mkdir(exist_ok=True,parents=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene
scene.render.engine='CYCLES'
scene.cycles.samples=3
scene.cycles.use_denoising=False
scene.render.resolution_percentage=100
scene.render.image_settings.file_format='PNG'
scene.view_settings.view_transform='Standard'
scene.view_settings.look='None'
scene.render.film_transparent=False
width,height=1536,1024

def file_image(path):
    return bpy.data.images.load(str(path),check_existing=True)

def tex(nodes,links,img,uvname):
    uv=nodes.new('ShaderNodeUVMap'); uv.uv_map=uvname
    node=nodes.new('ShaderNodeTexImage'); node.image=img; node.extension='EXTEND'
    node.interpolation='Linear'
    links.new(uv.outputs[0],node.inputs['Vector'])
    return node

def surface_material(name,photo,art=None,key=False,embroidery=False):
    m=bpy.data.materials.new(name); m.use_nodes=True
    n=m.node_tree.nodes; n.clear(); L=m.node_tree.links
    out=n.new('ShaderNodeOutputMaterial'); shader=n.new('ShaderNodeEmission')
    L.new(shader.outputs[0],out.inputs['Surface'])
    fabric=tex(n,L,photo,'Studio')
    if not art:
        L.new(fabric.outputs['Color'],shader.inputs['Color'])
        return m
    ink=tex(n,L,file_image(ROOT/'tex'/art),'Artwork')
    # Let the fleece or canvas fibre and the underlying fold lighting carry across the inks.
    mono=n.new('ShaderNodeRGBToBW'); L.new(fabric.outputs['Color'],mono.inputs[0])
    shade=n.new('ShaderNodeMapRange'); L.new(mono.outputs[0],shade.inputs['Value'])
    for k,v in [('From Min',.19),('From Max',.86),('To Min',.50),('To Max',1.16)]:
        shade.inputs[k].default_value=v
    mult=n.new('ShaderNodeMixRGB'); mult.blend_type='MULTIPLY';mult.inputs[0].default_value=1
    L.new(ink.outputs['Color'],mult.inputs[1]);L.new(shade.outputs[0],mult.inputs[2])
    mask=ink.outputs['Alpha']
    if key:
        rgb=n.new('ShaderNodeSeparateColor'); L.new(ink.outputs['Color'],rgb.inputs[0])
        alpha=n.new('ShaderNodeMapRange')
        for k,v in [('From Min',.005),('From Max',.8388),('To Min',1.),('To Max',0.)]:
            alpha.inputs[k].default_value=v
        L.new(rgb.outputs[0],alpha.inputs[0]); mask=alpha.outputs[0]
    mix=n.new('ShaderNodeMixRGB')
    L.new(mask,mix.inputs[0]);L.new(fabric.outputs['Color'],mix.inputs[1]);L.new(mult.outputs[0],mix.inputs[2])
    L.new(mix.outputs[0],shader.inputs['Color'])
    return m

def patch(name,photo,fn,art=None,key=False,nx=28,ny=28):
    verts=[];faces=[];au=[];su=[]
    for j in range(ny+1):
        v=j/ny
        for i in range(nx+1):
            u=i/nx; x,y=fn(u,v)
            verts.append((x/1000,-y/1000, .001 if art else 0))
            su.append((x/width,1-y/height));au.append((u,1-v))
    for j in range(ny):
        for i in range(nx):
            k=j*(nx+1)+i;faces.append((k,k+nx+1,k+nx+2,k+1))
    mesh=bpy.data.meshes.new(name);mesh.from_pydata(verts,[],faces);mesh.update()
    for title,uv in [('Artwork',au),('Studio',su)]:
        layer=mesh.uv_layers.new(name=title)
        for poly in mesh.polygons:
            for idx in poly.loop_indices: layer.data[idx].uv=uv[mesh.loops[idx].vertex_index]
    obj=bpy.data.objects.new(name,mesh);scene.collection.objects.link(obj)
    mesh.materials.append(surface_material(name,photo,art,key))
    return obj

def rectangle(x,y,w,h,tilt=0,warp=0):
    return lambda u,v:(x+w*u+warp*math.sin(math.pi*v),y+h*v+tilt*(u-.5)+warp*.65*math.sin(math.pi*u))
def sleeve(start,end,thick,bend):
    dx,dy=end[0]-start[0],end[1]-start[1];length=math.hypot(dx,dy)
    def f(u,v):
        # Original art reads from shoulder to cuff. Cross-sleeve width tapers with the forearm.
        d=(v-.5)*thick*(1-.18*u)
        return (start[0]+u*dx-d*dy/length+bend*math.sin(math.pi*u),
                start[1]+u*dy+d*dx/length+1.2*math.sin(2*math.pi*u))
    return f
def quad(corners,wrap):
    lt,rt,rb,lb=corners
    def f(u,v):
        t=Vector(lt).lerp(Vector(rt),u)
        b=Vector(lb).lerp(Vector(rb),u)
        p=t.lerp(b,v)
        p.y+=wrap*math.sin(math.pi*u)*(.90-.35*v)
        p.x+=2.4*math.sin(pi*v+u)*math.sin(pi*u)
        return p
    return f

from math import pi
garment=os.getenv('ITEM','hoodie')
bases={'hoodie':'fleece-base.png','tote':'canvas-base.png','lookbook':'on-body-base.png','carry':'carry-base.png'}
photo=file_image(ROOT/'studio'/bases[garment])
width,height=photo.size
patch('Studio base',photo,rectangle(0,0,width,height),nx=1,ny=1)
if garment=='hoodie':
    patch('Wearer left chest embroidery',photo,rectangle(468,319,67,23.45,-1.5,.35),'A02_hoodie_chest_embroidery.png')
    patch('Certificate back',photo,rectangle(1035,381,231,297,-1.5,1.1),'A02_hoodie_back_print_key.png')
    patch('Front left sleeve',photo,sleeve((645,386),(691,647),23,2.8),'A02_hoodie_sleeve_print_key.png')
    patch('Rear left sleeve',photo,sleeve((863,384),(817,645),21,-1.2),'A02_hoodie_sleeve_print_key.png')
elif garment=='lookbook':
    patch('Left chest',photo,rectangle(492,260,33,11.55,-1,.25),'A02_hoodie_chest_embroidery.png')
    patch('Back certificate',photo,rectangle(1003,285,115,148,-1.5,.65),'A02_hoodie_back_print_key.png')
    patch('Front outer left sleeve',photo,sleeve((574,306),(591,433),10.5,1.9),'A02_hoodie_sleeve_print_key.png')
    patch('Rear outer left sleeve',photo,sleeve((915,296),(911,422),10.2,-2.7),'A02_hoodie_sleeve_print_key.png')
elif garment=='carry':
    patch('Passport in use',photo,quad([(41,610),(536,616),(546,1200),(24,1199)],5.5),'A04_tote_front_print.png',True)
else:
    patch('Passport artwork',photo,quad([(151,387),(663,389),(661,947),(153,940)],3.1),'A04_tote_front_print.png',True)
    patch('Manifesto artwork',photo,quad([(894,385),(1356,365),(1380,908),(914,958)],6),'A04_tote_back_print.png',True)

bpy.ops.object.camera_add(location=(.768,-.512,2))
cam=bpy.context.object;cam.rotation_euler=(0,0,0);cam.data.type='ORTHO';cam.data.clip_start=.01
scene.camera=cam
bpy.ops.file.pack_all()
def frame(l,t,w,h,rx,ry):
    cam.location.x=(l+w/2)/1000;cam.location.y=-(t+h/2)/1000
    cam.data.ortho_scale=max(w,h)/1000;cam.data.sensor_fit='AUTO'
    scene.render.resolution_x=rx;scene.render.resolution_y=ry
frame(0,0,width,height,width,height)
bpy.ops.wm.save_as_mainfile(filepath=str(OUT/(garment+'.blend')))
views=[('front',(0,0,768,1024,1152,1536)),('back',(768,0,768,1024,1152,1536)),('pair',(0,0,1536,1024,1920,1280))]
if garment in ('lookbook','carry'):
    views=[('full',(0,0,width,height,width,height))]
for name,box in views:
    frame(*box)
    scene.render.filepath=str(OUT/(garment+'_'+name+'.png'))
    bpy.ops.render.render(write_still=True)
