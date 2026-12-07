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
            if VIEW == "back" and sa == math.pi and h0 * HZ < 0.019 and h1 * HZ > 0.011:
                continue                                      # rear serial covers this row of stitches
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
elif VIEW == "back":
    # All rear trim uses millimetres, measured horizontally from the rear seam.
    # Sample the evaluated outer panel so the thread follows even the seam groove.
    def panel_point(u, z, relief=0):
        hit, point, normal, _ = panel.ray_cast((-u / 1000, 0.15, z / 1000), (0, -1, 0))
        if not hit:
            raise ValueError(f"Rear panel missing at {u}, {z} mm")
        return point + normal * (relief / 1000)

    def thread_curves(name, material, radius):
        data = bpy.data.curves.new(name, "CURVE")
        data.dimensions = "3D"
        data.bevel_depth = radius / 1000
        data.bevel_resolution = 2
        obj = bpy.data.objects.new(name, data)
        bpy.context.collection.objects.link(obj)
        obj.parent = crown
        data.materials.append(material)
        return data

    def strand(data, points, closed=False):
        spline = data.splines.new("POLY")
        spline.points.add(len(points) - 1)
        for vertex, point in zip(spline.points, points):
            vertex.co = (*point, 1)
        spline.use_cyclic_u = closed

    # Use the font outlines as a satin-stitch pattern. Crossing pairs preserve
    # counters in the R and zeros. Each strand arches slightly between needle holes.
    bpy.ops.object.text_add()
    template = bpy.context.object
    template.data.body = "TR-0001"
    font_path = "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf"
    if os.path.isfile(font_path):
        template.data.font = bpy.data.fonts.load(font_path)
    template.data.space_character = 1.08
    bpy.ops.object.convert(target="MESH")
    glyphs = bmesh.new()
    glyphs.from_mesh(template.data)
    width, height, _ = template.dimensions
    xmin, ymin, _ = template.bound_box[0]
    slope = 0.65
    def scan_coords(vertex):
        u = ((vertex.co.x - xmin) / width - 0.5) * 45
        z = ((vertex.co.y - ymin) / height - 0.5) * 6 + 12
        return u, z - slope * u

    outline = [tuple(scan_coords(v) for v in e.verts) for e in glyphs.edges if e.is_boundary]
    glyphs.free()
    bpy.data.objects.remove(template, do_unlink=True)
    silk = bpy.data.materials.new("Terac Blue satin floss")
    silk.use_nodes = True
    yarn = silk.node_tree.nodes["Principled BSDF"]
    yarn.inputs["Base Color"].default_value = srgb("#0A06F7")
    yarn.inputs["Roughness"].default_value = 0.38
    yarn.inputs["Sheen Weight"].default_value = 0.18
    yarn.inputs["Anisotropic"].default_value = 0.42
    satin = thread_curves("TR-0001 • satin stitches", silk, 0.108)
    panel = crown.evaluated_get(bpy.context.evaluated_depsgraph_get())
    level = min(t for edge in outline for _, t in edge) + 0.085
    end = max(t for edge in outline for _, t in edge)
    while level < end:
        cuts = sorted(u + (v - u) * (level - t) / (w - t)
                      for (u, t), (v, w) in outline if min(t, w) <= level < max(t, w))
        for left, right in zip(cuts[::2], cuts[1::2]):
            points = []
            for j in range(9):
                fraction = j / 8
                u = left + (right - left) * fraction
                points.append(panel_point(u, level + slope * u, 0.025 + 0.13 * math.sin(math.pi * fraction)))
            strand(satin, points)
        level += 0.205

    # A doubled twill tab passes through a low-profile brushed nickel slider.
    # Keep the band taut over the centre seam, then taper it into the side panels.
    def strap_point(u, z, relief):
        y = RY * math.sqrt(1 - (u / (1000 * RX)) ** 2 - (z / (1000 * HZ)) ** 2)
        normal = Vector((-u / (1000 * RX ** 2), y / RY ** 2, z / (1000 * HZ ** 2))).normalized()
        return Vector((-u / 1000, y, z / 1000)) + normal * (relief / 1000)

    def band_depth(u):
        taper = min(1, (40 - abs(u)) / 4)
        return 1.8 * taper - 0.30 + 0.7 * math.exp(-((u - 25) / 2.5) ** 2)

    verts, faces = [], []
    for i in range(81):
        u = i - 40
        for z, bulge in ((1.1, 0), (1.5, 0.22), (4.5, 0.35), (7.5, 0.22), (7.9, 0)):
            verts.append(strap_point(u, z, band_depth(u) + bulge))
        if i:
            for j in range(4):
                k = i * 5 + j
                faces.append((k - 5, k, k + 1, k - 4))
    band_mesh = bpy.data.meshes.new("Folded twill")
    band_mesh.from_pydata(verts, [], faces)
    band_mesh.update()
    band = bpy.data.objects.new("Cream adjustment strap", band_mesh)
    bpy.context.collection.objects.link(band)
    band.parent = crown
    band_mesh.materials.append(bpy.data.materials["BillTwill"])
    for face in band_mesh.polygons:
        face.use_smooth = True
    fold = band.modifiers.new("Folded edge", "SOLIDIFY")
    fold.thickness = 0.00065
    edge = band.modifiers.new("Soft selvage", "BEVEL")
    edge.width = 0.0002
    edge.segments = 3
    topstitch = thread_curves("Strap edge stitching", thread, 0.12)
    for z in (2.0, 7.0):
        for i in range(-19, 19):
            strand(topstitch, [strap_point(u, z, band_depth(u) + 0.25) for u in (2*i, 2*i + 1.35)])

    nickel = bpy.data.materials.new("Brushed nickel")
    nickel.use_nodes = True
    metal = nickel.node_tree.nodes["Principled BSDF"]
    metal.inputs["Base Color"].default_value = srgb("#9B9486")
    metal.inputs["Metallic"].default_value = 0.92
    metal.inputs["Roughness"].default_value = 0.32
    frame = thread_curves("Adjustment slider", nickel, 0.63)
    corners = []
    for cx, cz, start in ((28.4, 7.5, 0), (21.6, 7.5, 90), (21.6, 1.5, 180), (28.4, 1.5, 270)):
        for j in range(9):
            theta = math.radians(start + j * 90 / 8)
            corners.append(strap_point(cx + 1.1 * math.cos(theta), cz + 1.1 * math.sin(theta), 2.05))
    strand(frame, corners, closed=True)
    strand(frame, [strap_point(25, z, 1.65) for z in (0.4, 8.6)])

    # Rest the assembled cap on its rear rim and the two low points of the bill.
    # Rotate about the rim as one rigid object so all trim stays registered.
    rear_contact = crown.location + Vector((0, RY, 0))
    pose = (Matrix.Translation((0, RY, 0)) @ Matrix.Rotation(math.radians(-4), 4, "X")
            @ Matrix.Translation(-rear_contact))
    focus = pose @ (crown.location + panel_point(0, 12))
    for part in (crown, bill, st, btn, *(o for o in bpy.data.objects if o.name.startswith("Torus"))):
        part.matrix_world = pose @ part.matrix_world

    target = Vector((0, -0.024, 0.029))
    azimuth, elevation = map(math.radians, (35, 25))
    direction = Vector((-math.sin(azimuth) * math.cos(elevation),
                        math.cos(azimuth) * math.cos(elevation), math.sin(elevation)))
    cam = camera(target + direction * 0.695, target, lens=85)
    cam.data.dof.focus_distance = (cam.location - focus).dot(direction)
    cam.data.dof.aperture_fstop = 22
else:
    camera((0.0, -0.75, 0.22), (0, -0.03, 0.05), lens=85)
render("cap_" + VIEW)
if VIEW != "back":
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, "cap_" + VIEW + ".blend"))
