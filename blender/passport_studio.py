"""Two-panel passport tote, modelled in metres against the A04 flat-tote specification."""
import math
import os
import sys
from pathlib import Path

import bpy
from mathutils import Vector

sys.path.insert(0, str(Path(__file__).parent))
from common import camera, fabric_material, reset, studio
from math import sin, cos, pi, exp, sqrt

ROOT = Path(__file__).resolve().parent
OUT = ROOT / 'renders' / 'passport'
OUT.mkdir(parents=True, exist_ok=True)
scene = reset()
studio(bg="#BEBAB5", key=165, wall_y=1.2)
scene.view_settings.exposure = -0.85
scene.cycles.samples = int(os.getenv('SAMPLES', '28'))
scene.render.resolution_x = int(os.getenv('RX', '1380'))
scene.render.resolution_y = int(os.getenv('RY', '1520'))
scene.render.resolution_percentage = 100
for obj in bpy.data.objects:
    if obj.type == 'LIGHT':
        obj.visible_camera = False
cloth = fabric_material('Undyed natural canvas', '#ECE5D3', weave_scale=900, bump=.21)
edge = fabric_material('Folded edge', '#DED4BE', weave_scale=1200, bump=.19)
stitch = fabric_material('Natural cotton thread', '#CEBEA5', weave_scale=1800, bump=.14)
webbing = fabric_material('Flat cotton handle', '#E7DEC9', weave_scale=1200, bump=.26)
front = fabric_material('Passport / printed face', '#ECE5D3', str(ROOT/'tex/A04_tote_front_print.png'))
back = fabric_material('Manifesto / printed face', '#ECE5D3', str(ROOT/'tex/A04_tote_back_print.png'))
items = []

def mesh(name, verts, faces, material, uv=None):
    data=bpy.data.meshes.new(name)
    data.from_pydata(verts, [], faces)
    data.update()
    obj=bpy.data.objects.new(name,data)
    bpy.context.collection.objects.link(obj)
    data.materials.append(material)
    if uv:
        layer=data.uv_layers.new(name='Print registration')
        for poly in data.polygons:
            for idx in poly.loop_indices:
                layer.data[idx].uv=uv[data.loops[idx].vertex_index]
    for poly in data.polygons:
        poly.use_smooth=True
    items.append(obj)
    return obj

def line(name, points, radius, material, cyclic=False):
    curve=bpy.data.curves.new(name,'CURVE')
    curve.dimensions='3D'
    curve.bevel_depth=radius
    curve.bevel_resolution=2
    spl=curve.splines.new('POLY')
    spl.points.add(len(points)-1)
    for p,v in zip(spl.points,points):
        p.co=(*v,1.0)
    spl.use_cyclic_u=cyclic
    obj=bpy.data.objects.new(name,curve)
    bpy.context.collection.objects.link(obj)
    curve.materials.append(material)
    items.append(obj)
    return obj

def body(u,v,side):
    # Two continuous panels meet at the side seams. The bulge comes from the contents.
    t=abs(u)
    skirt=1-.035*exp(-v/.035)-.04*v+.012*sin(v*pi)
    x=.19*u*skirt+.004*sin(pi*v)*(.6+.4*u)
    rim=.42-.014*(1-u*u)+.004*sin(4*u+.35*side)
    z=.005+v*rim+.010*t**8*exp(-v/.065)+.002*sin(5*u+side)*exp(-v/.06)
    belly=(.033 + .029*sin(pi*v)**.75 + .011*exp(-((v-.12)/.16)**2))
    taper=max(0,1-t**3)**.72
    waves=.006*sin(9*u+1.2*v+side)*(.24+.76*t)
    creases=.009*exp(-((v-(.12+.115*(1-u)))/.035)**2)*t**2
    creases-=.003*exp(-((v-(.19+.15*(1-u)))/.046)**2)*t
    y=.004*sin(5*v+.6)+.002*u+side*taper*(belly+waves+creases)
    return Vector((x,y,z))

nx,nz=96,70
for side,mat in [(-1,front),(1,back)]:
    verts=[]; uvs=[]; faces=[]
    for j in range(nz+1):
        v=j/nz
        for i in range(nx+1):
            u=2*i/nx-1
            verts.append(body(u,v,side))
            uvs.append(((1-side*u)/2,v))
    for j in range(nz):
        for i in range(nx):
            k=j*(nx+1)+i
            face=(k,k+1,k+nx+2,k+nx+1)
            faces.append(face if side==-1 else face[::-1])
    panel=mesh('Face / passport' if side==-1 else 'Face / manifesto',verts,faces,mat,uvs)
    solid=panel.modifiers.new('Canvas thickness','SOLIDIFY')
    solid.thickness=.0011; solid.offset=-1
    def raised(u,v,depth):
        return body(u,v,side)+Vector((0,side*depth,0))
    for v in (1,.957,.949):
        line('Folded top hem', [raised(i/65-1,v,.00055) for i in range(131)], .00085 if v==1 else .00026,edge if v==1 else stitch)
    for u in (-.986,.986):
        line('Panel topstitch',[raised(u,j/75,.0004) for j in range(76)],.00037,stitch)

    def handle(t):
        a=pi*t
        # Near-vertical at the attachments with a curve and slight asymmetry at the crown.
        u=-.51*cos(a)
        x=.185*u + .010*sin(a)**2 * (1 if side==-1 else -1)
        height=(.222 if side==-1 else .238)*sin(a)
        z=.383 + height
        y=raised(u, min(1,(z-.005)/.407),.0020).y
        y+=side*(.012*sin(a)+.006*sin(2*a)) + (.011 if side==1 else -.004)*sin(a)**2
        return Vector((x,y,z))
    n=96
    rows=[]; faces=[]; hems=[[],[]]
    for i in range(n+1):
        t=i/n
        p=handle(t)
        tangent=(handle(min(1,t+.001))-handle(max(0,t-.001))).normalized()
        wide=Vector((tangent.z,0,-tangent.x)).normalized()
        # The strap turns a little over the mouth; its face is broad at each reinforced tab.
        tilt=.48*sin(pi*t)**4*side
        wide=(wide*cos(tilt)+Vector((0,sin(tilt),0))).normalized()
        for j in range(5):
            d=(j/4-.5)*.026
            rows.append(p+wide*d+Vector((0,side*.00045*cos(pi*d/.026),0)))
        for j,sgn in enumerate((-1,1)):
            hems[j].append(p+wide*(sgn*.0106)+Vector((0,side*.00065,0)))
        if i<n:
            for j in range(4):
                k=5*i+j
                faces.append((k,k+1,k+6,k+5))
    strap=mesh('Cotton handle',rows,faces,webbing)
    solid=strap.modifiers.new('Double folded webbing','SOLIDIFY'); solid.thickness=.0018
    bevel=strap.modifiers.new('Soft fold','BEVEL'); bevel.width=.00065; bevel.segments=3
    for points in hems: line('Webbing edge stitch',points,.00024,stitch)
    for anchor in (-.51,.51):
        # Box-X reinforcement is sewn into the handle at each end.
        x0=.185*anchor
        points=[]
        for dx,z in [(-.009,.386),(.009,.386),(.009,.399),(-.009,.399),(-.009,.386),(.009,.399)]:
            u=(x0+dx)/.183
            points.append(Vector((x0+dx,raised(u,(z-.005)/.407,.0042).y,z)))
        line('Reinforcement',points,.00030,stitch)
        line('Cross stitch',[points[1],points[3]],.00030,stitch)

# A sewn, softly collapsed floor closes the cavity while keeping the two-panel construction.
verts=[];faces=[]
for i in range(nx+1):
    u=2*i/nx-1
    verts.extend([body(u,0,-1),body(u,0,1)])
    if i<nx:
        j=2*i; faces.append((j,j+1,j+3,j+2))
mesh('Sewn base',verts,faces,cloth)

rig=bpy.data.objects.new('Bag turntable',None)
scene.collection.objects.link(rig)
for obj in items: obj.parent=rig
cam=camera((0,-2.1,.77),(0,0,.305),lens=70)
cam.data.type='ORTHO'; cam.data.ortho_scale=.735; cam.data.dof.use_dof=False
views={'front':8,'three':-39,'back':164}
if os.getenv('SAVE_SCENE','1')=='1':
    bpy.ops.file.pack_all()
    bpy.ops.wm.save_as_mainfile(filepath=str(OUT/'passport.blend'))
for name in os.getenv('VIEWS','front,three,back').split(','):
    rig.rotation_euler.z=math.radians(views[name])
    scene.render.filepath=str(OUT/(os.getenv('PREFIX','')+name+'.png'))
    bpy.ops.render.render(write_still=True)
    print('Saved tote '+name,flush=True)
