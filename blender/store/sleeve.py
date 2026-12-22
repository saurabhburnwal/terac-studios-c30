"""A02 brushed fleece sleeve, doubled rib wrist and woven cuff-seam label."""
import sys
import tempfile
import subprocess
from math import pi, sin, cos, exp, tanh
from pathlib import Path
import numpy as np
from mathutils import Vector
sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).resolve().parent))
from studio import settings, textile, mat, color, sheet, strands, stitch, stage, render, MM, bpy

args=settings()
fleece=textile('Brushed loopback cotton','E5D9C3','jersey',(.57,.49),.095,.52)
rib=textile('Cotton rib cuff','DFD2BA','rib',(.58,.48),.12,.55)
lining=textile('Inside rib knit','C9BBA1','rib',(.66,.52),.10,.46)
sew=mat('Unbleached cotton thread','D9CDB6',.86)
label=textile('Woven ecru label','F2EEE4','woven',(.26,.24),.049,.6)
tmp=tempfile.TemporaryDirectory(prefix='terac-woven-')
plate=Path(tmp.name)/'label.png'
subprocess.run(['/usr/bin/python3','-B',str(Path(__file__).with_name('label_plate.py')),str(plate)],check=True)
# Coverage uses a dedicated UV layer, while the damask itself is in millimetres.
nt=label.node_tree;n=nt.nodes;L=nt.links
uv=n.new('ShaderNodeUVMap');uv.uv_map='Label artwork'
ink=n.new('ShaderNodeTexImage');ink.image=bpy.data.images.load(str(plate));ink.image.colorspace_settings.name='Non-Color';L.new(uv.outputs[0],ink.inputs[0])
split=n.new('ShaderNodeSeparateColor');L.new(ink.outputs[0],split.inputs[0])
bs=n['Principled BSDF'];old=bs.inputs['Base Color'].links[0].from_socket
mix=n.new('ShaderNodeMixRGB');L.new(old,mix.inputs[1]);mix.inputs[2].default_value=color('252421');L.new(split.outputs[0],mix.inputs[0]);L.new(mix.outputs[0],bs.inputs['Base Color'])
blue=n.new('ShaderNodeEmission');blue.inputs[0].default_value=color('0A06F7')
blend=n.new('ShaderNodeMixShader');L.new(split.outputs[1],blend.inputs[0]);L.new(bs.outputs[0],blend.inputs[1]);L.new(blue.outputs[0],blend.inputs[2]);L.new(blend.outputs[0],n['Material Output'].inputs[0])


def sleeve(x,a,part='body',offset=0):
    if part=='body':
        distance=min(1,max(0,(12-x)/26))
        width=34+12*tanh((14-x)/56)+1.7*sin(x/39)
        height=18+8*tanh((13-x)/44)
        # Fleece eases into the narrower wrist. Compression folds turn around the cylinder.
        h=2.8*exp(-((x+23+11*sin(a+.6))/8)**2)-2.1*exp(-((x+11+12*sin(a+.6))/6)**2)
        h+=2.5*sin(3*a+x/30+.2*sin(x/14))*distance
        h+=4.1*exp(-((x+64-14*sin(a-.7))/15)**2)*cos(2*a+.4)
        h+=2.2*cos(10*a+x*.019)*exp(-((x-10)/20)**2)
        h-=2.4*exp(-((x-11)/1.8)**2)
        h *= 1-.58*exp(-((a+.58)/.69)**4)*exp(-((x+12)/38)**4)
        width+=h; height+=h*.62
        # Ease the last few millimetres into the rib circumference; the seam has
        # a continuous folded edge at every angle, including the underside.
        g=max(0,min(1,(x-4.0)/8.0))
        g=g*g*(3-2*g)
        wales=(.50+.50*cos(2*pi*(a/(2*pi)*124+.08*sin(12/18+2*a))))**1.12
        width=width*(1-g)+(32.4+.64*wales+.9*cos(3*a))*g
        height=height*(1-g)+(16.5+.54*wales+.80*sin(3*a))*g
    else:
        t=(x-12)/45
        width=32.4-2.5*t+1.0*sin(pi*t)
        height=16.5-2.2*t-.55*sin(pi*t)
        wales=(.50+.50*cos(2*pi*(a/(2*pi)*124+.08*sin(x/18+2*a))))**1.12
        width+=.64*wales+.9*cos(3*a+t);height+=.54*wales+.80*sin(3*a+.8*t)
        if part=='inside':width-=2.2;height-=2.1
    width+=offset;height+=offset
    center=18.4 if part!='body' else 18.4+max(0,height-17)*.79
    y=width*sin(a)+1.8*sin(x/44)
    z=center+height*cos(a)
    xx=x+(1.8*sin(a-.8)+.8*cos(3*a+.5))*exp(-((x-51)/24)**2)
    return Vector((xx,y,max(.7,z)))


sheet('Relaxed fleece forearm',lambda u,v:sleeve(-202+214*u,(v-.5)*2*pi),210,231,fleece,
      lambda u,v:(v*239,u*214))
sheet('Fine ribbed wrist',lambda u,v:sleeve(12+45*u,(v-.5)*2*pi,'cuff'),65,744,rib,
      lambda u,v:(v*173,u*45))
sheet('Visible inside of folded wrist',lambda u,v:sleeve(13+44*u,(v-.5)*2*pi,'inside'),36,370,lining,
      lambda u,v:(v*163,u*44))
def edge(u,v):
    a=(u-.5)*2*pi
    outer=sleeve(57,a,'cuff');inner=sleeve(57,a,'inside')
    return outer.lerp(inner,v)+Vector((1.05*sin(pi*v),0,0))
sheet('Rounded fold at wrist opening',edge,744,9,rib,lambda u,v:(u*171,v*3.1))
# Close the distant section of the sleeve in the deep shadow, beyond the doubled rib.
def cavity(u,v):
    p=sleeve(11,(u-.5)*2*pi,'inside')
    return (7-12*(1-v),p.y*v,18+(p.z-18)*v)
sheet('Unlit fleece farther up the sleeve',cavity,128,6,mat('Fleece cavity','796D58'),lambda u,v:(u*150,v*29))
def joining(u,v):
    a=(u-.5)*2*pi
    left=sleeve(10.2,a,'body',.24)
    right=sleeve(13.8,a,'cuff',.22)
    p=left.lerp(right,v);p.y+=.47*sin(pi*v)*sin(a);p.z+=.47*sin(pi*v)*cos(a)
    return p
sheet('Fold joining the sleeve to the rib',joining,450,8,fleece,lambda u,v:(u*171,v*4))
for x,r in [(10.7,.36),(12.0,.24),(13.8,.16)]:
    pts=[sleeve(x,i/420*2*pi-pi,'body' if x<=12 else 'cuff',.16) for i in range(421)]
    strands('Cuff joining seam',[pts],r,sew)
stitch('Coverstitch at wrist join',lambda t:sleeve(9.3,(t-.5)*2*pi,'body',.3),103,.16,sew)

def tag(u,v):
    x=-35+46*u+.24*sin(2*pi*v+.7)
    a=-.57+(v-.5)*.88 + .015*sin(2*pi*u)
    # The right selvage is caught in the join. A slight roll gives the left edge thickness.
    lift=.40+.60*sin(pi*u)*sin(pi*v)+.28*exp(-(u/.11)**2)+.2*cos(2*pi*v)*sin(pi*u)**2
    return sleeve(x,a,'body',lift)

tag_obj=sheet('Damask label caught at the cuff seam',tag,79,45,label,lambda u,v:(u*46,v*20),.23)
layer=tag_obj.data.uv_layers.new(name='Label artwork')
for lp in tag_obj.data.loops:
    j,i=divmod(lp.vertex_index,80);layer.data[lp.index].uv=(i/79,j/45)
tag_obj.data.uv_layers.active_index=0
for axis,t,count in [('u',.028,10),('u',.97,10),('v',.063,24),('v',.94,24)]:
    def line(s):
        u,v=(t,.045+.91*s) if axis=='u' else (.023+.95*s,t)
        pt=tag(u,v);pt.z+=.12;return pt
    stitch('Needle thread along the label selvage',line,count,.12,sew)
# Scattered short nap fibres break the grazing silhouette like the original brushed fleece.
rng=np.random.default_rng(771)
fibres=[]
for _ in range(8800):
    x=rng.uniform(-125,56);a=rng.uniform(-pi,pi)
    part='body' if x<=12 else 'cuff'
    p=sleeve(x,a,part,.045)
    if -36<x<12 and -.998<a<-.104:continue
    dl=rng.uniform(.16,.65);direction=Vector((rng.uniform(-.4,.4),sin(a),cos(a)))
    tangent=Vector((rng.uniform(-.7,.7),rng.uniform(-.25,.25),rng.uniform(-.25,.25)))
    fibres.append([p,p+(direction+tangent)*dl*.62,p+(direction*.66+tangent*1.26)*dl])
strands('Fleece nap',fibres,.012,sew,0)
stage((75,-140,183),(-1,-8,28),131,True)
render()
