# Terac hoodie, rebuilt from scratch: oversized fleece hoodie cloth-simulated on an invisible A-pose mannequin.
# Construction: torso + two tubular sleeves + hood bulb are fused into ONE shell (voxel union), opened at hem / cuffs /
# hood face opening, pinned at the neck ring, gathered at rib zones (cloth shrink), then simulated under gravity.
# All wrinkles come from the sim (gravity, tension, compression). Output: blender/clay/hoodie_base.blend
import bpy, bmesh, math, os, sys
from mathutils import Vector, Matrix, Quaternion
from mathutils.kdtree import KDTree
sys.path.insert(0, os.path.dirname(__file__))
from common import ROOT, srgb

VOX = float(os.environ.get("VOX", "0.012"))
FRAMES = int(os.environ.get("FRAMES", "80"))
OUTD = os.path.join(ROOT, "clay"); os.makedirs(OUTD, exist_ok=True)

bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene

# ------------------------------------------------------------------ geometry helpers
def frame_of(axis, hint=Vector((1, 0, 0))):
    axis = axis.normalized(); u = hint - axis * hint.dot(axis)
    if u.length < 1e-5: u = Vector((0, 1, 0)) - axis * axis.y
    u.normalize(); return u, axis.cross(u)

def loft(name, rings, n=56, caps=(True, True)):
    """rings: list of (center Vector, axis Vector, rx, ry). Closed solid, outward normals."""
    bm = bmesh.new(); rows = []
    for c, ax, rx, ry in rings:
        u, v = frame_of(ax)
        rows.append([bm.verts.new(c + u * rx * math.cos(2 * math.pi * i / n) + v * ry * math.sin(2 * math.pi * i / n)) for i in range(n)])
    for a, b in zip(rows[:-1], rows[1:]):
        for j in range(n): bm.faces.new((a[j], a[(j + 1) % n], b[(j + 1) % n], b[j]))
    if caps[0]: bm.faces.new(rows[0][::-1])
    if caps[1]: bm.faces.new(rows[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me); sc.collection.objects.link(o); return o

def chaikin(pts, it=2):
    for _ in range(it):
        q = [pts[0]]
        for a, b in zip(pts[:-1], pts[1:]): q += [a * 0.75 + b * 0.25, a * 0.25 + b * 0.75]
        q.append(pts[-1]); pts = q
    return pts

def limb(name, way, radii, samples=34, n=48, it=2, caps=(True, True)):
    """Tube along waypoints with per-waypoint radius (smoothed)."""
    P = [Vector(w) for w in way]; R = list(radii)
    # pack radius into the 4th component through a parallel Chaikin on radii
    pts = [Vector((p.x, p.y, p.z, r)) for p, r in zip(P, R)]
    for _ in range(it):
        q = [pts[0]]
        for a, b in zip(pts[:-1], pts[1:]): q += [a * 0.75 + b * 0.25, a * 0.25 + b * 0.75]
        q.append(pts[-1]); pts = q
    # resample uniformly by arc length
    L = [0.0]
    for a, b in zip(pts[:-1], pts[1:]): L.append(L[-1] + (b.xyz - a.xyz).length)
    rings = []
    for k in range(samples):
        t = L[-1] * k / (samples - 1)
        i = max(1, next((i for i, l in enumerate(L) if l >= t), len(L) - 1)); f = (t - L[i - 1]) / max(1e-9, L[i] - L[i - 1])
        p = pts[i - 1].lerp(pts[i], f)
        a = pts[min(i + 1, len(pts) - 1)].xyz - pts[max(i - 2, 0)].xyz
        rings.append((p.xyz, a, p.w, p.w))
    return loft(name, rings, n, caps), rings

def mirror_x(way): return [(-x, y, z) for x, y, z in way]

# ------------------------------------------------------------------ mannequin (A-pose, hip length, neck, arms, hands)
JR, ER, WR = (0.215, 0.0, 0.50), (0.345, -0.035, 0.235), (0.455, -0.13, -0.005)
d_fore = (Vector(WR) - Vector(ER)).normalized()
HAND = tuple(Vector(WR) + d_fore * 0.13)
Z = Vector((0, 0, 1))
tor_rings = [(Vector((0, 0, z)), Z, rx, ry) for z, rx, ry in
             [(-0.40, .172, .116), (-0.30, .172, .114), (-0.10, .163, .108), (0.0, .160, .105), (0.15, .172, .113), (0.30, .187, .120),
              (0.42, .205, .118), (0.50, .205, .108), (0.545, .165, .090), (0.585, .095, .068), (0.60, .060, .056)]]
man = [loft("m_torso", tor_rings, 48)]
neck = loft("m_neck", [(Vector((0, 0, z)), Z, .052, .052) for z in (0.55, 0.62, 0.70, 0.76)], 32); man.append(neck)
bpy.ops.mesh.primitive_uv_sphere_add(segments=40, ring_count=24, radius=1, location=(0, 0.02, 0.80))
head = bpy.context.object; head.scale = (0.086, 0.104, 0.116); bpy.ops.object.transform_apply(location=True, scale=True); man.append(head)
for sx in (1, -1):
    way = [JR, ER, WR, HAND]; way = way if sx == 1 else mirror_x(way)
    man.append(limb("m_arm", way, [0.056, 0.046, 0.033, 0.034], 30, 32)[0])
for o in man: o.select_set(True)
bpy.context.view_layer.objects.active = man[0]; bpy.ops.object.join()
mannequin = bpy.context.object; mannequin.name = "Mannequin"
mannequin.data.remesh_voxel_size = 0.012; bpy.ops.object.voxel_remesh()
for p in mannequin.data.polygons: p.use_smooth = True
bpy.ops.object.modifier_add(type="COLLISION")
mannequin.collision.thickness_outer = 0.006; mannequin.collision.cloth_friction = 18.0; mannequin.collision.use_culling = False
mannequin.hide_render = True

# ------------------------------------------------------------------ garment (oversized), built from the same plan with ease
G_HEM = -0.36
g_tor = [(Vector((0, 0, z)), Z, rx, ry) for z, rx, ry in
         [(G_HEM, .224, .146), (-0.20, .236, .152), (0.10, .242, .154), (0.34, .246, .150), (0.46, .238, .136),
          (0.54, .205, .116), (0.585, .150, .098), (0.62, .105, .080)]]
garm = [loft("g_torso", g_tor, 64)]
CUFF_LEN = 0.085
END = Vector(WR) + d_fore * 0.075
sleeves, sl_rings = [], []
for sx in (1, -1):
    way = [(0.12, 0.0, 0.50), (0.235, -0.005, 0.465), ER, WR, tuple(END)]
    way = way if sx == 1 else mirror_x(way)
    o, rings = limb("g_sleeve", way, [0.098, 0.094, 0.082, 0.060, 0.053], 44, 56)
    garm.append(o); sleeves.append(o); sl_rings.append(rings)
bpy.ops.mesh.primitive_uv_sphere_add(segments=64, ring_count=40, radius=1, location=(0, 0.07, 0.735))
hood = bpy.context.object; hood.scale = (0.170, 0.200, 0.190); hood.rotation_euler.x = math.radians(-12)
bpy.ops.object.transform_apply(location=True, rotation=True, scale=True); garm.append(hood)
bpy.ops.object.select_all(action="DESELECT")
for o in garm: o.select_set(True)
bpy.context.view_layer.objects.active = garm[0]; bpy.ops.object.join()
G = bpy.context.object; G.name = "Hoodie"
G.data.remesh_voxel_size = VOX; bpy.ops.object.voxel_remesh()
print("SHELL faces", len(G.data.polygons), flush=True)

# ------------------------------------------------------------------ open the shell: hem, cuffs, hood face opening
bm = bmesh.new(); bm.from_mesh(G.data); bm.faces.ensure_lookup_table(); kill = []
ends = [END, Vector((-END.x, END.y, END.z))]
for f in bm.faces:
    c = f.calc_center_median(); n = f.normal
    if c.z < G_HEM + 0.012 and n.z < -0.5: kill.append(f); continue                      # hem
    if any((c - e).dot(d_fore if e.x > 0 else Vector((-d_fore.x, d_fore.y, d_fore.z))) > -0.010 and (c - e).length < 0.09 for e in ends): kill.append(f); continue   # cuffs
    if c.y < -0.02 and c.z > 0.66 and n.y < -0.25 and (c.z - 0.785) ** 2 / 0.13 ** 2 + (c.x / 0.108) ** 2 < 1.0: kill.append(f)   # hood opening
bmesh.ops.delete(bm, geom=kill, context="FACES")
bm.verts.ensure_lookup_table()
bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context="VERTS")
bm.to_mesh(G.data); bm.free()
for p in G.data.polygons: p.use_smooth = True
rest = [v.co.copy() for v in G.data.vertices]

# ------------------------------------------------------------------ vertex groups: pin (neck ring), rib (shrink zones)
pin = G.vertex_groups.new(name="pin"); rib = G.vertex_groups.new(name="rib"); hb = G.vertex_groups.new(name="hoodbend")
rib_hem, rib_cuff = set(), {1: set(), -1: set()}
for v in G.data.vertices:
    c = v.co
    if 0.575 < c.z < 0.650 and math.hypot(c.x, c.y / 0.9) < 0.108: pin.add([v.index], 1.0, "REPLACE")
    if c.z > 0.60: hb.add([v.index], 1.0, "REPLACE")
    if c.z < G_HEM + 0.085 and abs(c.x) < 0.30 and c.z < 0.2: rib.add([v.index], 1.0, "REPLACE"); rib_hem.add(v.index)
    for sx in (1, -1):
        e = END if sx == 1 else Vector((-END.x, END.y, END.z)); dd = d_fore if sx == 1 else Vector((-d_fore.x, d_fore.y, d_fore.z))
        s = (e - c).dot(dd)
        if 0.0 <= s <= CUFF_LEN and (c - e).length < 0.14 and c.x * sx > 0.25 and c.z < 0.1: rib.add([v.index], 1.0, "REPLACE"); rib_cuff[sx].add(v.index)

# ------------------------------------------------------------------ cloth
cl = G.modifiers.new("Cloth", "CLOTH"); cs = cl.settings
cs.quality = 10; cs.mass = 0.3; cs.air_damping = 3.0
cs.tension_stiffness = 35; cs.compression_stiffness = 35; cs.shear_stiffness = 22; cs.bending_stiffness = 9
cs.tension_damping = 22; cs.compression_damping = 22; cs.shear_damping = 22; cs.bending_damping = 6
cs.vertex_group_mass = "pin"; cs.pin_stiffness = 1.0
cs.vertex_group_bending = "hoodbend"; cs.bending_stiffness_max = 30
cs.vertex_group_shrink = "rib"; cs.shrink_min = 0.22
cl.collision_settings.use_collision = True; cl.collision_settings.collision_quality = 3
cl.collision_settings.distance_min = 0.006; cl.collision_settings.use_self_collision = True
cl.collision_settings.self_distance_min = 0.008; cl.collision_settings.self_friction = 8.0
cl.point_cache.frame_start = 1; cl.point_cache.frame_end = FRAMES
sc.frame_start, sc.frame_end = 1, FRAMES
bpy.context.view_layer.objects.active = G; G.select_set(True)
import time; t0 = time.time()
for f in range(1, FRAMES + 1):
    sc.frame_set(f)
    if f % 10 == 0: print("SIMFRAME", f, round(time.time() - t0), "s", flush=True)
bpy.ops.object.modifier_apply(modifier="Cloth")
G.vertex_groups.active = G.vertex_groups["rib"]

# ------------------------------------------------------------------ post-sim construction details
dg = bpy.context.evaluated_depsgraph_get()
me = G.data; me.calc_loop_triangles()
vn = {v.index: v.normal.copy() for v in me.vertices}

def nearest_idx(p, tree): return tree.find(p)[1]
rtree = KDTree(len(rest)); [rtree.insert(c, i) for i, c in enumerate(rest)]; rtree.balance()

thread = bpy.data.materials.new("SeamThread"); thread.use_nodes = True
tb = thread.node_tree.nodes["Principled BSDF"]; tb.inputs["Base Color"].default_value = (0.55, 0.54, 0.51, 1); tb.inputs["Roughness"].default_value = 0.8

def seam(points, closed=False, lift=0.0022, smooth=3, radius=0.0011):
    idx = []
    for p in points:
        i = nearest_idx(Vector(p), rtree)
        if not idx or idx[-1] != i: idx.append(i)
    pos = [me.vertices[i].co + vn[i] * lift for i in idx]
    for _ in range(smooth):
        pos = [pos[0]] + [(pos[k - 1] + pos[k] * 2 + pos[k + 1]) / 4 for k in range(1, len(pos) - 1)] + [pos[-1]] if not closed else \
              [(pos[k - 1] + pos[k] * 2 + pos[(k + 1) % len(pos)]) / 4 for k in range(len(pos))]
    cd = bpy.data.curves.new("seam", "CURVE"); cd.dimensions = "3D"; cd.bevel_depth = radius; cd.bevel_resolution = 1
    sp = cd.splines.new("POLY"); sp.points.add(len(pos) - 1); sp.use_cyclic_u = closed
    for k, v in enumerate(pos): sp.points[k].co = (v.x, v.y, v.z, 1)
    o = bpy.data.objects.new("Seam", cd); sc.collection.objects.link(o); cd.materials.append(thread); return o

def circle(c, axis, r, n=64):
    u, v = frame_of(axis); return [c + u * r * math.cos(2 * math.pi * k / n) + v * r * math.sin(2 * math.pi * k / n) for k in range(n)]

for sx in (1, -1):
    X = lambda p: (p[0] * sx, p[1], p[2])
    # side seam, shoulder seam, armhole ring, hem/cuff rib boundaries
    seam([X((0.246, 0.0, z)) for z in [-0.34 + 0.0125 * k for k in range(0, 52)]], lift=0.002)
    seam([X((0.10 + 0.012 * k, -0.01, 0.600 - 0.0036 * k * 1.0)) for k in range(0, 10)] + [X((0.215, -0.01, 0.52))], lift=0.0022)
    ax = Vector(ER) - Vector(JR); ax = ax if sx == 1 else Vector((-ax.x, ax.y, ax.z))
    c = Vector((0.205 * sx, -0.005, 0.462))
    seam([X(tuple(p)) for p in [Vector((p.x * sx, p.y, p.z)) for p in circle(Vector((0.205, -0.005, 0.462)), Vector((ax.x * sx, ax.y, ax.z)), 0.094, 72)]], closed=True)
    e = END if sx == 1 else Vector((-END.x, END.y, END.z)); dd = d_fore if sx == 1 else Vector((-d_fore.x, d_fore.y, d_fore.z))
    seam(circle(e - dd * CUFF_LEN, dd, 0.056, 56), closed=True, lift=0.003)
seam([(0.236 * math.cos(2 * math.pi * k / 90), 0.148 * math.sin(2 * math.pi * k / 90), G_HEM + 0.085) for k in range(90)], closed=True, lift=0.003)
# hood centre-back seam: over the crown of the hood bulb (rest pose x = 0)
seam([(0.0, 0.07 + 0.200 * math.sin(math.radians(a)), 0.735 + 0.190 * math.cos(math.radians(a))) for a in range(-60, 150, 4)], lift=0.0025)

# kangaroo pocket: front faces inside a trapezoid, lifted off the fabric, edges raised at the slanted hand openings
bm = bmesh.new(); bm.from_mesh(me); bm.faces.ensure_lookup_table(); keep = []
zlo, zhi = G_HEM + 0.12, 0.015
for f in bm.faces:
    c = f.calc_center_median(); n = f.normal
    if n.y < -0.3:
        rc = Vector(rest[f.verts[0].index])
        t = (rc.z - zlo) / (zhi - zlo)
        if zlo < rc.z < zhi and abs(rc.x) < 0.150 - 0.055 * t and rc.y < -0.07: keep.append(f)
geom = set(keep)
for f in bm.faces:
    if f not in geom: pass
bmesh.ops.delete(bm, geom=[f for f in bm.faces if f not in geom], context="FACES")
bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context="VERTS")
bm.verts.ensure_lookup_table()
bm.normal_update()
bd = {v for e in bm.edges if e.is_boundary for v in e.verts}
for v in bm.verts:
    off = 0.0042 + (0.0026 if v in bd else 0.0)
    v.co += v.normal * off
pm = bpy.data.meshes.new("Pocket"); bm.to_mesh(pm); bm.free()
pocket = bpy.data.objects.new("Pocket", pm); sc.collection.objects.link(pocket)
for p in pm.polygons: p.use_smooth = True
so = pocket.modifiers.new("Solid", "SOLIDIFY"); so.thickness = 0.005; so.offset = 1
pocket.modifiers.new("Bevel", "BEVEL").width = 0.0012
pocket.modifiers.new("Sub", "SUBSURF").render_levels = 1

# garment thickness: fleece body thin, rib zones thicker (sewn-on rib band reads at the boundary)
so = G.modifiers.new("Solid", "SOLIDIFY"); so.thickness = 0.008; so.offset = -1; so.vertex_group = "rib"; so.thickness_vertex_group = 0.42
G.modifiers.new("Sub", "SUBSURF").render_levels = 1

# remember rib faces for materials in the render script
rg = [[p.index for p in me.polygons if all(v in rib_hem for v in p.vertices)],
      [p.index for p in me.polygons if all(v in rib_cuff[1] for v in p.vertices)],
      [p.index for p in me.polygons if all(v in rib_cuff[-1] for v in p.vertices)]]
G["rib_hem"] = rg[0]; G["rib_cuff_r"] = rg[1]; G["rib_cuff_l"] = rg[2]
G["cuff_end_r"] = list(END); G["cuff_end_l"] = [-END.x, END.y, END.z]; G["fore"] = list(d_fore)

bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUTD, "hoodie_base.blend"))
print("BASEDONE", len(me.vertices), "verts", round(time.time() - t0), "s")
