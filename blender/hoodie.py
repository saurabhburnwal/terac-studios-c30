# Terac Drop 01 — hoodie flat-lay. Pressure-cloth fleece body, hollow hood, rib hem/cuffs, pocket, drawcords,
# exact print/embroidery decals shrink-wrapped onto the simulated fabric.
import bpy, bmesh, math, os, sys
from mathutils import Vector
sys.path.insert(0, os.path.dirname(__file__))
from common import *

VIEW = os.environ.get("VIEW", "front")          # front | back
s = reset()
studio(wall_y=1.6, key=150, size=1.0)
ECRU = "#ECE5D3"

def outline_obj(name, pts2d, z, h, voxel):
    """Closed prism from a 2D outline, remeshed to an even quad grid, ready for pressure cloth."""
    bm = bmesh.new()
    vs = [bm.verts.new((x, y, z)) for x, y in pts2d]
    f = bm.faces.new(vs)
    r = bmesh.ops.extrude_face_region(bm, geom=[f])
    for v in [e for e in r["geom"] if isinstance(e, bmesh.types.BMVert)]: v.co.z += h
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(o)
    rm = o.modifiers.new("Remesh", "REMESH"); rm.mode = "VOXEL"; rm.voxel_size = voxel; rm.adaptivity = 0
    bpy.context.view_layer.objects.active = o; o.select_set(True)
    bpy.ops.object.modifier_apply(modifier="Remesh")
    for p in o.data.polygons: p.use_smooth = True
    return o

def mirror(half):                               # half from bottom-centre clockwise to top-centre -> full loop
    return half + [(-x, y) for x, y in reversed(half[1:-1])]

def smooth_loop(pts, n=6):
    """Chaikin smoothing so the outline has no hard corners."""
    for _ in range(n):
        q = []
        for i in range(len(pts)):
            a, b = pts[i], pts[(i + 1) % len(pts)]
            q += [(0.75 * a[0] + 0.25 * b[0], 0.75 * a[1] + 0.25 * b[1]), (0.25 * a[0] + 0.75 * b[0], 0.25 * a[1] + 0.75 * b[1])]
        pts = q
    return pts

# ---------- body + sleeves + rib hem/cuffs as one garment shell ----------
half = [(0, -0.43), (0.255, -0.43), (0.284, -0.418), (0.29, -0.39), (0.29, -0.06), (0.47, -0.34), (0.555, -0.27),
        (0.28, 0.29), (0.11, 0.34), (0, 0.32)]
body_pts = smooth_loop(mirror(half), 3)
body = outline_obj("Hoodie", body_pts, 0.012, 0.03, 0.009)

# hood: lies flat above the neckline, hollow opening (annulus) with the hood lining visible through it
hood_out = smooth_loop([(0, 0.27), (0.13, 0.29), (0.19, 0.40), (0.17, 0.55), (0.08, 0.63), (0, 0.645), (-0.08, 0.63), (-0.17, 0.55), (-0.19, 0.40), (-0.13, 0.29)], 4)
hood = outline_obj("Hood", hood_out, 0.008, 0.024, 0.009)
# cut the face opening through the top layer only: boolean with an ellipse cylinder
bpy.ops.mesh.primitive_cylinder_add(vertices=96, radius=1, depth=0.03, location=(0, 0.425, 0.035))
hole = bpy.context.object; hole.scale = (0.098, 0.125, 1)
lining = None

for o in (body, hood):
    cl = o.modifiers.new("Cloth", "CLOTH"); c = cl.settings
    c.quality = 6; c.mass = 0.35; c.air_damping = 3
    c.tension_stiffness = 14; c.compression_stiffness = 14; c.shear_stiffness = 7; c.bending_stiffness = 0.7
    c.use_pressure = True; c.uniform_pressure_force = 1.0; c.shrink_min = 0.03
    cl.collision_settings.distance_min = 0.002
    cl.point_cache.frame_end = 45
cyc = bpy.data.objects["Cyc"]; cyc.modifiers.new("Collision", "COLLISION"); cyc.collision.thickness_outer = 0.002
hood.location.z -= 0.004

bpy.ops.object.effector_add(type="TURBULENCE", location=(0, 0.05, 0.28))
tf = bpy.context.object; tf.field.strength = 22; tf.field.size = 0.16; tf.field.flow = 0.0
tf.field.keyframe_insert("strength", frame=1); tf.field.strength = 0; tf.field.keyframe_insert("strength", frame=20)
s.frame_set(1)
for f in range(1, 46): s.frame_set(f)
for o in (body, hood):
    bpy.context.view_layer.objects.active = o
    for x in bpy.context.selected_objects: x.select_set(False)
    o.select_set(True); bpy.ops.object.modifier_apply(modifier="Cloth")

# hollow hood opening
bo = hood.modifiers.new("Hole", "BOOLEAN"); bo.object = hole; bo.operation = "DIFFERENCE"; bo.solver = "EXACT"
bpy.context.view_layer.objects.active = hood; bpy.ops.object.modifier_apply(modifier="Hole"); hole.hide_render = True; hole.hide_viewport = True
# lining seen through the opening (inside of the hood, slightly darker, in shadow)
bpy.ops.mesh.primitive_circle_add(vertices=96, radius=1, fill_type="NGON", location=(0, 0.425, 0.012))
lining = bpy.context.object; lining.scale = (0.1, 0.127, 1)

# ---------- materials ----------
fleece = fabric_material("Fleece", ECRU, weave_scale=700, bump=0.12, rough=0.95, sheen=0.6)
rib = fabric_material("Rib", ECRU, weave_scale=700, bump=0.12, rough=0.95, sheen=0.5)
w = rib.node_tree.nodes.new("ShaderNodeTexWave"); w.wave_type = "BANDS"; w.bands_direction = "X"; w.inputs["Scale"].default_value = 160
bump = [n for n in rib.node_tree.nodes if n.type == "BUMP"][0]
rib.node_tree.links.new(rib.node_tree.nodes["Texture Coordinate"].outputs["Object"], w.inputs["Vector"])
rib.node_tree.links.new(w.outputs["Fac"], bump.inputs["Height"]); bump.inputs["Strength"].default_value = 0.6
inner = fabric_material("Lining", "#CFC6B1", weave_scale=700, bump=0.1, rough=0.97, sheen=0.4)
_N = inner.node_tree.nodes; _L = inner.node_tree.links
_g = _N.new("ShaderNodeTexGradient"); _g.gradient_type = "QUADRATIC_SPHERE"
_tc = [n for n in _N if n.type == "TEX_COORD"][0]
_mp = _N.new("ShaderNodeMapping"); _mp.inputs["Scale"].default_value = (0.8, 0.8, 0.8)
_L.new(_tc.outputs["Object"], _mp.inputs["Vector"]); _L.new(_mp.outputs["Vector"], _g.inputs["Vector"])
_cr = _N.new("ShaderNodeValToRGB"); _cr.color_ramp.elements[0].color = (0.16, 0.14, 0.11, 1); _cr.color_ramp.elements[1].color = (1, 1, 1, 1)
_cr.color_ramp.elements[0].position = 0.0; _cr.color_ramp.elements[1].position = 0.75
_L.new(_g.outputs["Fac"], _cr.inputs["Fac"])
_mx = _N.new("ShaderNodeMix"); _mx.data_type = "RGBA"; _mx.blend_type = "MULTIPLY"; _mx.inputs["Factor"].default_value = 1.0
_hsv = [n for n in _N if n.type == "HUE_SAT"][0]
_L.new(_hsv.outputs["Color"], _mx.inputs[6]); _L.new(_cr.outputs["Color"], _mx.inputs[7]); _L.new(_mx.outputs[2], _N["Principled BSDF"].inputs["Base Color"])
for o in (body, hood): o.data.materials.append(fleece); o.data.materials.append(rib)
lining.data.materials.append(inner)
U = Vector((0.275, -0.56)).normalized(); SH = Vector((0.28, 0.29)); RIBL = 0.60
for p in body.data.polygons:                    # rib hem + cuffs by position
    c = p.center; xs = abs(c.x)
    if c.y < -0.372 and xs < 0.33: p.material_index = 1
    elif xs > 0.33 and (Vector((xs, c.y)) - SH).dot(U) > RIBL: p.material_index = 1

def folds(o, big, small):
    # streaky, directional wrinkles: texture coordinates come from stretched, rotated empties
    def emp(name, sx, sy, rot):
        e = bpy.data.objects.new(name, None); bpy.context.collection.objects.link(e)
        e.scale = (sx, sy, 1); e.rotation_euler.z = math.radians(rot); return e
    for nm, scale, strength, sx, sy, rot, depth in (("A", 0.11, big, 1.0, 0.28, 18, 2), ("B", 0.09, big * 0.7, 1.0, 0.3, -52, 2), ("C", 0.03, small, 1.0, 0.5, 70, 3)):
        tx = bpy.data.textures.new("Fold" + nm, "CLOUDS"); tx.noise_scale = scale; tx.noise_depth = depth
        tx.noise_basis = "IMPROVED_PERLIN"; tx.noise_type = "SOFT_NOISE"; tx.intensity = 0.8; tx.contrast = 0.6
        d = o.modifiers.new("Fold" + nm, "DISPLACE"); d.texture = tx; d.strength = strength; d.mid_level = 0.5
        d.texture_coords = "OBJECT"; d.texture_coords_object = emp("FoldMap" + nm + o.name, sx, sy, rot)
folds(body, 0.0042, 0.0011); folds(hood, 0.003, 0.0009)

sub = body.modifiers.new("Sub", "SUBSURF"); sub.levels = 1; sub.render_levels = 2
hood.modifiers.new("Sub", "SUBSURF").render_levels = 2

# ---------- shrink-wrapped decals (exact artwork) ----------
def decal(name, img, cx, cy, wdt, hgt, rot=0.0, target=body, z_off=0.0006, emb=False):
    bpy.ops.mesh.primitive_grid_add(x_subdivisions=40, y_subdivisions=max(4, int(40 * hgt / wdt)), size=1, location=(cx, cy, 0.25))
    d = bpy.context.object; d.name = name; d.scale = (wdt, hgt, 1); d.rotation_euler.z = rot
    bpy.ops.object.transform_apply(scale=True)
    sw = d.modifiers.new("Wrap", "SHRINKWRAP"); sw.target = target; sw.wrap_method = "PROJECT"; sw.use_negative_direction = True
    sw.use_project_z = True; sw.offset = z_off
    m = bpy.data.materials.new(name); m.use_nodes = True; m.blend_method = "HASHED"
    N = m.node_tree.nodes; L = m.node_tree.links; b = N["Principled BSDF"]
    it = N.new("ShaderNodeTexImage"); it.image = image(os.path.join(TEX, img)); it.extension = "CLIP"
    L.new(it.outputs["Color"], b.inputs["Base Color"]); L.new(it.outputs["Alpha"], b.inputs["Alpha"])
    b.inputs["Roughness"].default_value = 0.5 if emb else 0.9
    if emb:
        bp = N.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = 0.8; L.new(it.outputs["Alpha"], bp.inputs["Height"]); L.new(bp.outputs["Normal"], b.inputs["Normal"])
    d.data.materials.append(m)
    for p in d.data.polygons: p.use_smooth = True
    return d

if VIEW == "front":
    decal("Chest", "A02_hoodie_chest_embroidery.png", 0.135, 0.17, 0.08, 0.028, emb=True)
    a = math.atan2(-0.56, 0.275)                                   # sleeve centreline, shoulder -> cuff (wearer's left = viewer's right)
    decal("Sleeve", "A02_hoodie_sleeve_print_key.png", 0.3075, 0.046, 0.31, 0.03, rot=a)
    # kangaroo pocket: shrink-wrapped panel with thickness
    bm = bmesh.new(); pp = smooth_loop([(-0.20, -0.34), (0.20, -0.34), (0.15, -0.09), (-0.15, -0.09)], 3)
    f = bm.faces.new([bm.verts.new((x, y, 0.25)) for x, y in pp]); bmesh.ops.triangulate(bm, faces=[f])
    me = bpy.data.meshes.new("Pocket"); bm.to_mesh(me); bm.free()
    pk = bpy.data.objects.new("Pocket", me); bpy.context.collection.objects.link(pk)
    r = pk.modifiers.new("Remesh", "REMESH"); r.mode = "VOXEL"; r.voxel_size = 0.006
    sw = pk.modifiers.new("Wrap", "SHRINKWRAP"); sw.target = body; sw.wrap_method = "PROJECT"; sw.use_negative_direction = True; sw.use_project_z = True; sw.offset = 0.0015
    so = pk.modifiers.new("Solid", "SOLIDIFY"); so.thickness = 0.004
    pk.modifiers.new("Bevel", "BEVEL").width = 0.0012
    pk.data.materials.append(fleece)
    for p in pk.data.polygons: p.use_smooth = True
    # drawcords
    cord = bpy.data.materials.new("Cord"); cord.use_nodes = True
    cb = cord.node_tree.nodes["Principled BSDF"]; cb.inputs["Base Color"].default_value = srgb("#E4DCC8"); cb.inputs["Roughness"].default_value = 0.8
    for sx in (-1, 1):
        cd = bpy.data.curves.new("cord", "CURVE"); cd.dimensions = "3D"; cd.bevel_depth = 0.0035; cd.bevel_resolution = 4
        sp = cd.splines.new("BEZIER"); sp.bezier_points.add(3)
        for i, (x, y) in enumerate([(sx * 0.035, 0.31), (sx * 0.042, 0.22), (sx * 0.032, 0.13), (sx * 0.05, 0.06)]):
            bp_ = sp.bezier_points[i]; bp_.co = (x, y, 0.06); bp_.handle_left_type = bp_.handle_right_type = "AUTO"
        co = bpy.data.objects.new("Cord", cd); bpy.context.collection.objects.link(co); cd.materials.append(cord)
        sw = co.modifiers.new("Wrap", "SHRINKWRAP"); sw.target = body; sw.wrap_method = "PROJECT"; sw.use_negative_direction = True; sw.use_project_z = True; sw.offset = 0.004
else:
    decal("Back", "A02_hoodie_back_print_key.png", 0.0, -0.095, 0.28, 0.36)
    a = math.atan2(-0.56, -0.275)
    decal("SleeveB", "A02_hoodie_sleeve_print_key.png", -0.3075, 0.046, 0.31, 0.03, rot=a)
    lining.hide_render = True
    # back view: hood seen from behind has no opening; cover it with a solid hood back panel
    hb = outline_obj("HoodBack", [(x * 0.985, y) for x, y in hood_out], 0.034, 0.002, 0.008)
    hb.data.materials.append(fleece)
    sw = hb.modifiers.new("Wrap", "SHRINKWRAP"); sw.target = hood; sw.wrap_method = "PROJECT"; sw.use_negative_direction = True; sw.use_project_z = True; sw.offset = 0.0008

thread = bpy.data.materials.new("HThread"); thread.use_nodes = True
tb = thread.node_tree.nodes["Principled BSDF"]; tb.inputs["Base Color"].default_value = srgb("#D8CFBA"); tb.inputs["Roughness"].default_value = 0.7
def seam(pts, target=body):
    dense = []
    for (x0, y0), (x1, y1) in zip(pts[:-1], pts[1:]):
        n = max(2, int(math.hypot(x1 - x0, y1 - y0) / 0.004))
        dense += [(x0 + (x1 - x0) * i / n, y0 + (y1 - y0) * i / n) for i in range(n)]
    dense.append(pts[-1])
    dg = bpy.context.evaluated_depsgraph_get(); dg.update()
    runs, cur = [], []
    for x, y in dense:
        hit, loc, nor, idx, ob, mat = bpy.context.scene.ray_cast(dg, Vector((x, y, 1.0)), Vector((0, 0, -1)))
        if hit and ob.name == target.name: cur.append(loc + nor * 0.0012)
        elif cur: runs.append(cur); cur = []
    if cur: runs.append(cur)
    for run in runs:
        if len(run) < 3: continue
        cd = bpy.data.curves.new("seam", "CURVE"); cd.dimensions = "3D"; cd.bevel_depth = 0.0007; cd.bevel_resolution = 1
        sp = cd.splines.new("POLY"); sp.points.add(len(run) - 1)
        for i, v in enumerate(run): sp.points[i].co = (v.x, v.y, v.z, 1)
        o = bpy.data.objects.new("Seam", cd); bpy.context.collection.objects.link(o); cd.materials.append(thread)
for sx in (-1, 1):
    seam([(sx * 0.21, 0.325), (sx * 0.245, 0.20), (sx * 0.265, 0.06), (sx * 0.27, -0.05)])          # armhole / drop-shoulder seam
    seam([(sx * 0.521, -0.2018), (sx * 0.4295, -0.277)])                                           # cuff rib seam
seam([(-0.285, -0.372), (0.285, -0.372)])                                                         # hem top-stitch
if VIEW == "back":
    seam([(0.0, 0.34), (0.0, 0.628)], target=hb)                                                  # hood centre-back seam

# overhead flat-lay camera, slight tilt
if os.environ.get("DETAIL"):
    camera((0.30, -0.42, 0.78), (0.08, 0.17, 0.0), lens=75)
    render("hoodie_" + VIEW + "_detail")
else:
    camera((0.05, -0.55, 2.35), (0, 0.06, 0.0), lens=52)
    render("hoodie_" + VIEW)
if not os.environ.get("DETAIL"): bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, "hoodie_" + VIEW + ".blend"))
