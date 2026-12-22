"""Unbranded vulcanised canvas low-top, built around a right-foot last in millimetres."""
from math import pi, sin, cos, sqrt, exp
import sys
from pathlib import Path
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).resolve().parent))
from studio import settings, sheet, mat, textile, strands, stitch, stage, render, color, MM, bpy

args=settings()
canvas=textile('Unbleached twelve ounce duck','E7DDC8','woven',(.62,.52),.108,.52)
canvas2=textile('Canvas facing','E1D5BB','woven',(.58,.52),.103,.5)
lining=textile('Cotton drill lining','CBC0A9','woven',(.58,.52),.085,.4)
footbed=textile('Cushioned sockliner','CBBEA4','jersey',(.63,.52),.07,.38)
rubber=mat('Ivory vulcanised rubber','E8E2D3',.66)
fox=mat('Foxing tape','E6E0D2',.69)
gum=mat('Natural rubber tread','A99778',.81)
sole_thread=mat('Natural stitch','F1E9D8',.77)
metal=mat('Antique nickel eyelets','B2AB98',.38,.81)
hole=mat('Eyelet shadow','544F45',.95)
cord=textile('Cotton shoelace','EFE6D3','woven',(.35,.32),.084,.65)

for material in (rubber,fox,gum):
    tree=material.node_tree
    tc=tree.nodes.new('ShaderNodeTexCoord')
    noise=tree.nodes.new('ShaderNodeTexNoise')
    noise.inputs['Scale'].default_value=5400;noise.inputs['Detail'].default_value=2.7
    tree.links.new(tc.outputs['Object'],noise.inputs['Vector'])
    bp=tree.nodes.new('ShaderNodeBump')
    bp.inputs['Strength'].default_value=.26;bp.inputs['Distance'].default_value=.065*MM
    tree.links.new(noise.outputs['Fac'],bp.inputs['Height'])
    tree.links.new(bp.outputs[0],tree.nodes['Principled BSDF'].inputs['Normal'])

def interp(vals,t,flat_start=False):
    # Shape-preserving cubic Hermite interpolation through a shoemaker's station table.
    xs,ys=zip(*vals);i=max(0,min(len(xs)-2,int(np.searchsorted(xs,t)-1)))
    dx=xs[i+1]-xs[i];p=max(0,min(1,(t-xs[i])/dx))
    def slope(j):
        if j==0:return 0 if flat_start else (ys[1]-ys[0])/(xs[1]-xs[0])
        if j==len(xs)-1:return (ys[-1]-ys[-2])/(xs[-1]-xs[-2])
        a=(ys[j]-ys[j-1])/(xs[j]-xs[j-1]);b=(ys[j+1]-ys[j])/(xs[j+1]-xs[j])
        return 0 if a*b<=0 else 2*a*b/(a+b)
    return ((2*p**3-3*p*p+1)*ys[i]+(p**3-2*p*p+p)*dx*slope(i)
            +(-2*p**3+3*p*p)*ys[i+1]+(p**3-p*p)*dx*slope(i+1))

def width(x):
    if x<-110:return 35.4*sqrt(max(0,1-((x+108)/31)**2))
    if x>99:return 46.15*sqrt(max(0,1-((x-99)/45.5)**2))
    return interp([(-110,35.32),(-84,37),(-56,35.7),(-29,36.4),(3,42),(37,47.7),(66,49.1),(99,46.15)],x)

def asym(x):return -3.8*exp(-((x-107)/49)**2)+2.6*exp(-((x+41)/43)**2)
def lift(x):return 1.0+8.3*max(0,(x-64)/81)**2+1.7*max(0,(-x-103)/36)**2
def base(x):return lift(x)+16.4
def perimeter(u,z,extra=0):
    a=2*pi*u;x=2.75-141.75*cos(a);sgn=1 if sin(a)>=0 else -1
    return Vector((x-extra*cos(a),asym(x)+sgn*width(x)+extra*sin(a),lift(x)+z))

def band(name,z0,z1,extra,m):
    return sheet(name,lambda u,v:perimeter(u,z0+(z1-z0)*v,extra+.35*sin(pi*v)),
                 230,7,m,lambda u,v:(u*640,v*(z1-z0)))

band('Thin warm rubber outsole',.12,3.2,1.2,gum)
band('Vulcanised foxing wall',2.9,16.65,1.05,fox)
for z,r,m in [(3.3,.40,rubber),(5.45,.24,fox),(15.55,.37,rubber),(16.6,.43,fox)]:
    strands('Pressed foxing bead',[[perimeter(k/500,z,1.33) for k in range(501)]],r,m)
sheet('Sealed top edge of the foxing',lambda u,v:perimeter(u,16.4,1.15).lerp(perimeter(u,15.8,-3.8),v),215,7,rubber)
sheet('Footbed',lambda u,v:perimeter(u,13.3,0).lerp(Vector((0,0,14.1)),v),
      160,26,footbed,lambda u,v:(u*530,v*51))
sheet('Undersole',lambda u,v:perimeter(u,.12,1.2).lerp(Vector((0,0,1)),v),
      140,10,gum)
# Fine mould ribs in the same rubber around the toe bumper.
def bumper(u,v):
    a=.318+u*.363
    return perimeter(a,3.35+v*12.4,1.47+.28*sin(pi*v))
sheet('Toe bumper rubber',bumper,140,10,rubber)
bumper_ribs=[]
for i in range(112):
    t=(i+.5)/112
    bumper_ribs.append([bumper(max(0,min(1,t+(v-.5)*.012)),v) for v in (.08,.35,.64,.94)])
strands('Diagonal mould impression at toe',bumper_ribs,.21,fox,1)

# Quarter panel loop goes around the heel, with a heel counter, a scalloped collar
# and two integral eyestays. The lining continues into the opening.
last=[(0,-139,0,-132,0,76),(.085,-135,17.4,-128,13.3,78),
      (.18,-120,32.5,-114,24.6,79),(.30,-99,36.2,-97,28.6,74),
      (.40,-76,36.6,-74,27.8,63),(.50,-52,35.6,-53,25.2,56.7),
      (.575,-35,36.0,-38,23.7,62),(.64,-19,37.8,-26,21.1,81),
      (.71,1,41.4,-14,19.8,82),(.80,27,46.6,5,19.3,70.6),
      (.90,52,48.6,26,18.5,57),(1.,75,48.5,48,17.4,46.5)]
def station(p,k):return interp([(v[0],v[k]) for v in last],p,flat_start=k in (1,3,5))
def quarter(t,v,offset=0):
    p=abs(t);s=1 if t>=0 else -1
    xb,yb,xt,yt,zt=[station(p,k) for k in range(1,6)]
    xb=xb*(1-v)+xt*v + 1.6*sin(pi*v)*max(0,(.30-p)/.30)*-1
    yy=yb*(1-v**1.66)+yt*v**1.66
    ripple=1.65*exp(-((p-.76+.09*v)/.043)**2)*sin(pi*v)**1.5
    ripple-=.91*exp(-((p-.79+.07*v)/.024)**2)*sin(pi*v)
    ripple+=.72*sin(p*22+v*5)*exp(-((p-.46)/.25)**2)*sin(pi*v)
    yy+=ripple
    yy+=(1.2+.75*sin(3.1*pi*p+.6)+.24*sin(v*5*pi+p*25))*sin(pi*v)*min(1,p/.09)
    a=min(1,p/.22)*pi/2
    xx=xb-offset*cos(a);y=asym(xb)+s*(yy+offset*sin(a))
    z=base(station(p,1))*(1-v)+zt*v+3.8*sin(pi*v)
    return Vector((xx,y,z+offset*.34*v))
qmap=lambda u,v:(u*235,v*66)
for s in (-1,1):
    sheet('Outer canvas quarter',lambda u,v:quarter(s*u,v),108,32,canvas,qmap)
    sheet('Lined collar',lambda u,v:quarter(s*u,v,-1.4),95,22,lining,qmap)
    def facing(u,v):
        # Reinforced eyestay tapers into the quarter.
        p=.605+.395*u
        lo=.63+.22*(1-u)**3
        return quarter(s*p,lo+(1-lo)*v,.63)
    sheet('Double canvas eyelet facing',facing,51,15,canvas2,lambda u,v:(u*92,v*15))
    for v in (.074,.24):
        stitch('Eyestay lockstitch',lambda t:facing(t,v),37,.19,sole_thread)
    edge=[quarter(s*k/200,1,.05) for k in range(201)]
    strands('Rolled collar binding',[edge],1.22,canvas2)
    stitch('Opening topstitch',lambda t:quarter(s*t,.945,.32),89,.21,sole_thread)
    for p in (.973,.987):
        stitch('Quarter front edge lockstitch',lambda t:quarter(s*p,.02+.96*t,.61),23,.2,sole_thread)

def crown_height(x):
    return interp([(-54,78),(-39,88),(-25,87),(-9,79),(10,65),(30,53),(51,43.5),
                   (74,37.2),(96,34.4),(115,31.9),(132,28.4),(144.5,26.7)],x)
def upper(x,b,delta=0):
    w=max(0,width(x)-1.4);a=b*pi/2
    y=asym(x)+w*sin(a)
    z=base(x)+(crown_height(x)-base(x))*max(0,cos(a))**.74
    z+=.75*sin(x*.093+.8*b)*exp(-((x-75)/22)**2)*(1-b*b)
    return Vector((x,y+delta*sin(a),z+delta*max(0,cos(a))))
def tongue(u,v):
    x=-51+195.43*v + 6.1*(2*u-1)**2*(1-v)**12
    b=2*u-1
    # The embossed tongue is a free fabric flap. Forward of the facing it becomes the vamp.
    taper=min(1,max(0,(x+28)/75))
    b*=.46+.54*(taper*taper*(3-2*taper))
    p=upper(x,b)
    p.z+=1.9*(1-taper)*cos(b*pi/2)
    return p
sheet('One-piece vamp and tongue',tongue,65,119,canvas,lambda u,v:(u*97,v*195),.85)
strands('Tongue rolled end',[[tongue(i/90,0) for i in range(91)]],.89,canvas2)
stitch('Tongue end topstitch',lambda t:tongue(t,.018),24,.19,sole_thread)
def toecap(u,v):
    b=2*u-1;x0=78-12*b*b+3*b
    x=x0+(144.47-x0)*v
    return upper(x,b,.89)
sheet('Moulded rubber toe cap',toecap,70,48,rubber,lambda u,v:(u*89,v*66),.68)
strands('Rolled edge of toe cap',[[toecap(i/160,0) for i in range(161)]],.63,fox)
# A heel overlay covers the back join. A small blue woven stamp wraps with the counter.
def counter(u,v):
    t=(u-.5)*(.37+.18*(1-v))
    return quarter(t,.015+.967*v,.88)
sheet('Shaped heel counter overlay',counter,65,36,canvas2,lambda u,v:(u*78,v*58))
for u in (.036,.084,.916,.964):
    stitch('Counter double needle',lambda t:counter(u,.015+.96*t),22,.21,sole_thread)
tagmat=textile('Heel tab twill','EDE6D7','woven',(.34,.31),.07,.42)
nt=tagmat.node_tree;n=nt.nodes;L=nt.links
uv=n.new('ShaderNodeUVMap');uv.uv_map='Artwork'
it=n.new('ShaderNodeTexImage');it.image=bpy.data.images.load(str(Path(__file__).resolve().parents[1]/'tex/A02_hoodie_chest_embroidery.png'));it.extension='CLIP';L.new(uv.outputs[0],it.inputs[0])
blue=n.new('ShaderNodeEmission');blue.inputs[0].default_value=color('0A06F7')
mix=n.new('ShaderNodeMixShader');L.new(it.outputs['Alpha'],mix.inputs[0]);L.new(n['Principled BSDF'].outputs[0],mix.inputs[1]);L.new(blue.outputs[0],mix.inputs[2]);L.new(mix.outputs[0],n['Material Output'].inputs[0])
def tag(u,v):return quarter((.5-u)*.245,.54+.29*v,1.55)
o=sheet('Woven heel stamp',tag,58,15,tagmat,lambda u,v:(u*45,v*17),.4)
ly=o.data.uv_layers.new(name='Artwork')
for lp in o.data.loops:
    j,i=divmod(lp.vertex_index,59)
    ly.data[lp.index].uv=((i/58-.095)/.81,(j/15-.18)/.64)
o.data.uv_layers.active_index=0
for v in (.10,.90):
    stitch('Heel label tacking',lambda t:tag(t,v),22,.18,sole_thread)
# Flat laces have a braided cross-section. Build actual grommet flanges and bores
# on the local tangent plane, then pass alternate laces over the central tongue.
def eye(p,s):
    v=.848;P=quarter(s*p,v,1.15)
    tangent=(quarter(s*(p+.001),v)-quarter(s*(p-.001),v)).normalized()
    up=(quarter(s*p,v+.002)-quarter(s*p,v-.002)).normalized()
    normal=tangent.cross(up).normalized()
    if normal.y*s<0:normal=-normal
    return P,tangent,normal.cross(tangent).normalized(),normal
stations=[.682,.739,.804,.867,.925,.980]
for s in (-1,1):
    for p in stations:
        P,A,B,N=eye(p,s)
        def rim(u,v):
            a=2*pi*u;b=2*pi*v
            return P+(A*cos(a)+B*sin(a))*(2.72+.60*cos(b))+N*(.48+.60*sin(b))
        sheet('Nickel eyelet flange',rim,28,9,metal)
        sheet('Dark socket',lambda u,v:P+(A*cos(2*pi*u)+B*sin(2*pi*u))*(2.62*v)+N*.18,26,3,hole)

def flat_lace(name,points):
    paths=np.array([tuple(p) for p in points])
    lens=np.r_[0,np.cumsum(np.linalg.norm(np.diff(paths,axis=0),axis=1))]
    tables=[list(zip(lens/lens[-1],paths[:,k])) for k in range(3)]
    def pt(t):return Vector(tuple(interp(tab,t) for tab in tables))
    def web(u,v):
        p=pt(v);axis=(pt(min(1,v+.002))-pt(max(0,v-.002))).normalized()
        across=axis.cross(Vector((0,0,1))).normalized()
        vertical=axis.cross(across).normalized()
        ang=2*pi*u
        return p+across*(2.28*cos(ang))+vertical*(.88*sin(ang))
    sheet(name,web,12,48,cord,lambda u,v:(u*11,v*lens[-1]))
# Conform every bar to the actual assembled shoe. Sampling the evaluated
# panels includes both the rolled tongue and the reinforced eyestays.
verts=[];polys=[]
for obj in bpy.context.scene.objects:
    if obj.type!='MESH':continue
    start=len(verts)
    verts.extend([v.co/MM for v in obj.data.vertices])
    polys.extend([tuple(start+i for i in f.vertices) for f in obj.data.polygons])
upper_tree=BVHTree.FromPolygons(verts,polys)
def surface_z(x,y):
    hit=upper_tree.ray_cast(Vector((x,y,140)),Vector((0,0,-1)),180)[0]
    return hit.z if hit is not None else 0
for row,p in enumerate(stations):
    P,_,_,N=eye(p,-1);Q,_,_,M=eye(p,1)
    pts=[]
    for t in np.linspace(0,1,37):
        at=P.lerp(Q,t)
        at.x+=(1.65*sin(t*pi)+(row%2-.5)*1.1*sin(2*pi*t))
        clearance=1.04+1.28*sin(pi*t)
        at.z=max(surface_z(at.x,at.y)+clearance,at.z+1.0)
        # Enter the grommet at each side with a short fold of tape.
        if t<.102:
            edge=P+N*.53
            at.z=edge.z+(at.z-edge.z)*min(1,t/.102)**.74
        if t>.898:
            edge=Q+M*.53
            at.z=edge.z+(at.z-edge.z)*min(1,(1-t)/.102)**.74
        pts.append(at)
    flat_lace('Threaded flat cotton bar',pts)
# Slightly loose tied bow sits behind the top eyelets, with two bound ends.
K=Vector((-31,1,91))
flat_lace('Wound centre of the knot',[K+Vector((-2.6,-2.8,0)),K+Vector((-2.1,-1.7,2.4)),K+Vector((1.8,.7,2.2)),K+Vector((2.3,2.6,.1)),K+Vector((2.5,2.9,-.5))])
for s in (-1,1):
    P,_,_,N=eye(stations[0],s)
    lead=[]
    for t in np.linspace(0,1,26):
        q=P.lerp(K+Vector((0,s,0)),t)
        q.x-=1.4*sin(pi*t)
        height=surface_z(q.x,q.y)+1.75
        q.z=max(q.z,height) if t>.08 else P.z+(max(q.z,height)-P.z)*t/.08
        lead.append(q)
    flat_lace('Top lead',lead)
    loop=[K, K+Vector((-5,s*9,2)), K+Vector((-13,s*20,5)), K+Vector((-21,s*22,4)),
          K+Vector((-23,s*17,2)), K+Vector((-14,s*11,1)), K+Vector((-5,s*5,-.1)),K+Vector((1,s,0))]
    flat_lace('Bow loop',loop)
    end=[K,K+Vector((-2,s*8,2)),K+Vector((1,s*19,-1)),K+Vector((4,s*27,-8)),
         K+Vector((7,s*32,-18)),K+Vector((10,s*33,-28))]
    flat_lace('Bound lace end',end)
    axis=(end[-1]-end[-2]).normalized()
    strands('Waxed aglet',[[end[-1]-axis*2.6,end[-1]+axis*3.5]],1.1,sole_thread)
if args.view=='shoes-side':
    stage((184,-437,198),(4,-1,36),363)
else:
    stage((-358,-143,183),(-17,0,39),299)
render()
