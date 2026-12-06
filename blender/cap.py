# Terac Drop 01 — structured 6-panel cap. Seamed crown, curved bill, stitch geometry, eyelets, raised embroidery.
import bpy, bmesh, math, os, sys
from mathutils import Vector, Matrix
sys.path.insert(0, os.path.dirname(__file__))
from common import *

VIEW = os.environ.get("VIEW", "three")
s = reset()
studio(wall_y=0.9, key=165, size=0.5)

RX, RY, HZ = 0.094, 0.104, 0.098            # crown half-width, half-depth, height
SEAMS = [i * math.pi / 3 for i in range(6)]  # azimuths from the front (front centre seam at 0)
CREAM = "#F2EEE4"

def az(x, y):                                # azimuth measured from the front (-Y), clockwise seen from above
    return math.atan2(x / RX, -y / RY)

def seam_dist(a):
    return min(abs(((a - sa + math.pi) % (2 * math.pi)) - math.pi) for sa in SEAMS)

# ---------- crown ----------
bpy.ops.mesh.primitive_uv_sphere_add(segments=144, ring_count=72, radius=1)
crown = bpy.context.object; crown.name = "Crown"
bm = bmesh.new(); bm.from_mesh(crown.data)
bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.z < -1e-4], context="VERTS")
for v in bm.verts:
    x, y, z = v.co
    a = math.atan2(x, -y)
    front = max(0.0, math.cos(a))                     # 1 at the front, 0 at the sides/back
    zz = z * HZ * (1 + 0.10 * front) * (1 - 0.06 * z * z)  # taller structured front, slightly flatter top
    r = 1 - 0.035 * math.exp(-(seam_dist(math.atan2(x / 1, -y / 1)) / 0.035) ** 2) * min(1, z * 3)  # sewn seam grooves
    v.co = Vector((x * RX * r, y * RY * r, zz))
bm.to_mesh(crown.data); bm.free()
for p in crown.data.polygons: p.use_smooth = True

# embroidery UVs: planar projection on the front panels only (70 mm lockup, image covers 127 x 55.6 mm)
EW, EH, ZC = 0.127, 0.0556, 0.052
bm = bmesh.new(); bm.from_mesh(crown.data); uv = bm.loops.layers.uv.active or bm.loops.layers.uv.new("UVMap")
for f in bm.faces:
    c = f.calc_center_median()
    for l in f.loops:
        x, y, z = l.vert.co
        l[uv].uv = ((x / EW) + 0.5, (z - ZC) / EH + 0.5) if (c.y < -0.03 and c.z < 0.088) else (5.0, 5.0)
bm.to_mesh(crown.data); bm.free()

cm = fabric_material("CapTwill", CREAM, os.path.join(TEX, "A04_cap_front_embroidery.png"), weave_scale=1900, bump=0.22, rough=0.82, sheen=0.3, print_alpha_mix=True)
N = cm.node_tree.nodes; L = cm.node_tree.links
img = [n for n in N if n.type == "TEX_IMAGE"][0]; bsdf = N["Principled BSDF"]; b1 = [n for n in N if n.type == "BUMP"][0]
b2 = N.new("ShaderNodeBump"); b2.inputs["Strength"].default_value = 0.55; b2.inputs["Distance"].default_value = 0.001
_w = N.new("ShaderNodeTexWave"); _w.wave_type = "BANDS"; _w.bands_direction = "DIAGONAL"; _w.inputs["Scale"].default_value = 520; _w.inputs["Distortion"].default_value = 1.2
_tc = [n for n in N if n.type == "TEX_COORD"][0]; L.new(_tc.outputs["Object"], _w.inputs["Vector"])
_wr = N.new("ShaderNodeMapRange"); _wr.inputs["To Min"].default_value = 0.8; _wr.inputs["To Max"].default_value = 1.0; L.new(_w.outputs["Fac"], _wr.inputs["Value"])
_m = N.new("ShaderNodeMath"); _m.operation = "MULTIPLY"; L.new(img.outputs["Alpha"], _m.inputs[0]); L.new(_wr.outputs["Result"], _m.inputs[1])
L.new(_m.outputs[0], b2.inputs["Height"]); L.new(b1.outputs["Normal"], b2.inputs["Normal"]); L.new(b2.outputs["Normal"], bsdf.inputs["Normal"])
rmix = N.new("ShaderNodeMapRange"); rmix.inputs["To Min"].default_value = 0.82; rmix.inputs["To Max"].default_value = 0.62   # thread is glossier
L.new(img.outputs["Alpha"], rmix.inputs["Value"]); L.new(rmix.outputs["Result"], bsdf.inputs["Roughness"])
crown.data.materials.append(cm)
sol = crown.modifiers.new("Solid", "SOLIDIFY"); sol.thickness = 0.0022; sol.offset = -1
crown.modifiers.new("Sub", "SUBSURF").levels = 1

# ---------- bill ----------
A0, NA, NT = 1.22, 120, 28
def rim(a): return Vector((RX * math.sin(a), -RY * math.cos(a), 0.0))
def bill_pt(a, t):
    k = math.cos(a / A0 * math.pi / 2) ** 0.55
    L_ = 0.078 * k
    p = rim(a) + Vector((math.sin(a) * 0.35, -1, 0)).normalized() * (L_ * t)
    u = t * k                                                          # 0 at the rim .. 1 at the bill tip, scaled by local bill length
    p.z = -0.006 * u - 2.6 * (p.x ** 2) * u * (0.4 + 0.6 * u)          # pre-curved: sides bend down
    return p
bm = bmesh.new(); rows = []
for i in range(NA + 1):
    a = -A0 + 2 * A0 * i / NA
    rows.append([bm.verts.new(bill_pt(a, j / NT)) for j in range(NT + 1)])
for i in range(NA):
    for j in range(NT):
        bm.faces.new((rows[i][j], rows[i + 1][j], rows[i + 1][j + 1], rows[i][j + 1]))
me = bpy.data.meshes.new("Bill"); bm.to_mesh(me); bm.free()
bill = bpy.data.objects.new("Bill", me); bpy.context.collection.objects.link(bill)
for p in me.polygons: p.use_smooth = True
bill.data.materials.append(fabric_material("BillTwill", CREAM, weave_scale=1900, bump=0.22, rough=0.82, sheen=0.3))
sb = bill.modifiers.new("Solid", "SOLIDIFY"); sb.thickness = 0.0045; sb.offset = 0
sbv = bill.modifiers.new("Bevel", "BEVEL"); sbv.width = 0.0016; sbv.segments = 3
bill.modifiers.new("Sub", "SUBSURF").levels = 1

# ---------- stitches as geometry (one mesh) ----------
thread = bpy.data.materials.new("Thread"); thread.use_nodes = True
tb = thread.node_tree.nodes["Principled BSDF"]; tb.inputs["Base Color"].default_value = srgb("#E4DDCD"); tb.inputs["Roughness"].default_value = 0.55
sbm = bmesh.new()
def stitch(p, q, w=0.00055):
    d = q - p; ln = d.length
    if ln < 1e-6: return
    mid = (p + q) / 2
    m = bmesh.ops.create_cube(sbm, size=1)
    zaxis = d.normalized(); up = Vector((0, 0, 1)) if abs(zaxis.z) < 0.9 else Vector((1, 0, 0))
    xaxis = up.cross(zaxis).normalized(); yaxis = zaxis.cross(xaxis)
    R = Matrix((xaxis, yaxis, zaxis)).transposed().to_4x4()
    bmesh.ops.transform(sbm, matrix=Matrix.Translation(mid) @ R @ Matrix.Diagonal((w * 2, w * 1.2, ln * 0.78, 1)), verts=m["verts"])
def crown_point(a, h, inset=0.0011):
    # point on the crown surface at azimuth a and height fraction h (0 rim .. 1 top), nudged outward
    zr = math.asin(min(0.999, h)); x0, y0 = math.sin(a) * math.cos(zr), -math.cos(a) * math.cos(zr)
    front = max(0.0, math.cos(math.atan2(x0, -y0)))
    z = math.sin(zr) * HZ * (1 + 0.10 * front) * (1 - 0.06 * math.sin(zr) ** 2)
    return Vector((x0 * (RX + inset), y0 * (RY + inset), z + inset * math.sin(zr)))
for sa in SEAMS:
    for off in (-0.045, 0.045):
        hs = [k / 60 for k in range(2, 56)]
        for h0, h1 in zip(hs[::2], hs[1::2]):
            if sa == 0 and 0.12 < h0 < 0.9: continue          # embroidery covers the front seam stitching
            stitch(crown_point(sa + off * (1 - h0 * 0.8), h0), crown_point(sa + off * (1 - h1 * 0.8), h1))
for t in (0.16, 0.31, 0.46, 0.61, 0.76, 0.9):
    pts = [bill_pt(-A0 * 0.97 + 2 * A0 * 0.97 * i / 120, t) + Vector((0, 0, 0.0028)) for i in range(121)]
    for i in range(0, 120, 2):
        if abs(pts[i].x) < RX * 0.97: stitch(pts[i], pts[i + 1])
sme = bpy.data.meshes.new("Stitches"); sbm.to_mesh(sme); sbm.free()
st = bpy.data.objects.new("Stitches", sme); bpy.context.collection.objects.link(st); sme.materials.append(thread)

# ---------- eyelets + button ----------
for sa in SEAMS:
    a = sa + math.pi / 6
    p = crown_point(a, 0.72, 0.0)
    n = Vector((p.x / RX ** 2, p.y / RY ** 2, p.z / HZ ** 2)).normalized()
    bpy.ops.mesh.primitive_torus_add(major_radius=0.0028, minor_radius=0.0009, location=p + n * 0.0012)
    e = bpy.context.object; e.rotation_euler = n.to_track_quat("Z", "Y").to_euler(); e.data.materials.append(thread)
    bpy.ops.object.shade_smooth()
bpy.ops.mesh.primitive_uv_sphere_add(radius=0.0085, location=(0, 0, HZ * 1.0 - 0.001))
btn = bpy.context.object; btn.scale.z = 0.45; btn.data.materials.append(bpy.data.materials["BillTwill"]); bpy.ops.object.shade_smooth()

# sit the cap on the floor (bill tips touch down slightly)
for o in (crown, bill, st, btn) + tuple(x for x in bpy.data.objects if x.name.startswith("Torus")):
    o.location.z += 0.022

if VIEW == "three":
    camera((-0.42, -0.62, 0.34), (0, -0.035, 0.05), lens=85)
elif VIEW == "side":
    camera((-1.05, -0.2, 0.24), (0, -0.03, 0.055), lens=85)
elif VIEW == "detail":
    camera((-0.2, -0.36, 0.2), (0.0, -0.09, 0.075), lens=95)
else:
    camera((0.0, -0.75, 0.22), (0, -0.03, 0.05), lens=85)
render("cap_" + VIEW)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, "cap_" + VIEW + ".blend"))
