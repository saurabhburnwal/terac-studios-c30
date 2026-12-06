# Terac Drop 01 — canvas tote hanging from a wall peg. Cloth-simulated body, open top, gusset, flat straps.
import bpy, bmesh, math, os, sys
sys.path.insert(0, os.path.dirname(__file__))
from common import *

VIEW = os.environ.get("VIEW", "front")          # front | back | three
s = reset()
WALL = 0.16
studio(wall_y=WALL, key=260)

W, D, H = 0.38, 0.08, 0.42
HANG = 0.62                                       # top rim height above floor

# ---------- body: open box, subdivided ----------
bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 0, HANG - H / 2))
body = bpy.context.object; body.name = "ToteBody"
body.scale = (W, D, H); bpy.ops.object.transform_apply(scale=True)
bm = bmesh.new(); bm.from_mesh(body.data)
top = [f for f in bm.faces if f.normal.z > 0.9]; bmesh.ops.delete(bm, geom=top, context="FACES")
bm.to_mesh(body.data); bm.free()
bpy.ops.object.mode_set(mode="EDIT"); bpy.ops.mesh.select_all(action="SELECT")
bpy.ops.mesh.subdivide(number_cuts=34); bpy.ops.object.mode_set(mode="OBJECT")

# UVs + material slots: front print, back print, plain canvas
mf = fabric_material("ToteFront", "#ECE5D3", os.path.join(TEX, "A04_tote_front_print.png"), print_alpha_mix=True)
mb = fabric_material("ToteBack", "#ECE5D3", os.path.join(TEX, "A04_tote_back_print.png"), print_alpha_mix=True)
mp = fabric_material("ToteCanvas", "#ECE5D3")
for m in (mf, mb, mp): body.data.materials.append(m)
bm = bmesh.new(); bm.from_mesh(body.data); uv = bm.loops.layers.uv.active or bm.loops.layers.uv.new("UVMap")
z0 = min(v.co.z for v in bm.verts)                # bottom of the mesh, whatever space it is in
for f in bm.faces:
    n = f.normal
    if n.y < -0.9: f.material_index = 0
    elif n.y > 0.9: f.material_index = 1
    else: f.material_index = 2
    for l in f.loops:
        x, z = l.vert.co.x, l.vert.co.z
        K = 0.88                                    # print covers 88% of the panel, so the gusset folds never swallow letters
        if f.material_index == 0: l[uv].uv = (0.5 + ((x + W / 2) / W - 0.5) / K, 0.5 + ((z - z0) / H - 0.5) / K)
        elif f.material_index == 1: l[uv].uv = (0.5 + ((W / 2 - x) / W - 0.5) / K, 0.5 + ((z - z0) / H - 0.5) / K)
        else: l[uv].uv = (0.02, 0.02)
bm.to_mesh(body.data); bm.free()
for p in body.data.polygons: p.use_smooth = True

# pin: strap attachment patches on the rim (front + back), 30 mm wide at x = ±85 mm
pin = body.vertex_groups.new(name="pin")
for v in body.data.vertices:
    c = v.co
    if c.z > HANG - 0.006 and 0.088 < abs(c.x) < 0.118:
        pin.add([v.index], 1.0, "REPLACE")
    elif c.z > HANG - 0.006 and abs(c.y) > D / 2 - 0.002:      # hemmed rim between the straps stays fairly straight
        pin.add([v.index], 0.55, "REPLACE")
    elif c.z > HANG - 0.03 and 0.088 < abs(c.x) < 0.118:
        pin.add([v.index], 0.6, "REPLACE")

cl = body.modifiers.new("Cloth", "CLOTH"); cs = cl.settings
cs.quality = 8; cs.mass = 0.45; cs.air_damping = 2.0
cs.tension_stiffness = 40; cs.compression_stiffness = 40; cs.shear_stiffness = 20; cs.bending_stiffness = 9
cs.vertex_group_mass = "pin"; cs.shrink_min = 0.0
cl.collision_settings.use_self_collision = True; cl.collision_settings.self_distance_min = 0.0025
cl.collision_settings.distance_min = 0.003
cl.point_cache.frame_end = 70

# wall collision so the bag rests against it
for o in bpy.data.objects:
    if o.name == "Cyc":
        col = o.modifiers.new("Collision", "COLLISION"); o.collision.thickness_outer = 0.004

bake_cloth(body, 70)
sol = body.modifiers.new("Solid", "SOLIDIFY"); sol.thickness = 0.0016; sol.offset = 1
sub = body.modifiers.new("Sub", "SUBSURF"); sub.levels = 1; sub.render_levels = 2

# ---------- peg + straps ----------
bpy.ops.mesh.primitive_cylinder_add(radius=0.011, depth=0.11, location=(0, WALL - 0.055, HANG + 0.2), rotation=(math.radians(90), 0, 0))
peg = bpy.context.object
pm = bpy.data.materials.new("Oak"); pm.use_nodes = True
pb = pm.node_tree.nodes["Principled BSDF"]; pb.inputs["Base Color"].default_value = srgb("#B98A5A"); pb.inputs["Roughness"].default_value = 0.6
peg.data.materials.append(pm)
bpy.ops.object.shade_smooth()

# rectangular profile for flat webbing straps (28 x 2 mm)
bpy.ops.curve.primitive_bezier_circle_add(radius=1)
prof = bpy.context.object; prof.name = "StrapProfile"
pd = prof.data; pd.splines.clear(); sp = pd.splines.new("POLY"); sp.points.add(3)
for i, (a, b2) in enumerate([(-0.014, -0.001), (0.014, -0.001), (0.014, 0.001), (-0.014, 0.001)]): sp.points[i].co = (a, b2, 0, 1)
sp.use_cyclic_u = True
prof.hide_render = True; prof.hide_viewport = True

sm = fabric_material("Strap", "#E3DAC4", weave_scale=1400, bump=0.25)
# rim heights after the sim: read the pinned patches (they stay at HANG)
peg_pt = (0, WALL - 0.075, HANG + 0.205)
for side in (-1, 1):            # front (-y) and back (+y) straps
    for sx in (-1, 1):
        y = side * D / 2
        start = (sx * 0.103, y - side * 0.0005, HANG - 0.035)
        cd = bpy.data.curves.new("strap", "CURVE"); cd.dimensions = "3D"; cd.bevel_mode = "OBJECT"; cd.bevel_object = prof
        cd.twist_mode = "MINIMUM"; cd.use_fill_caps = True
        spl = cd.splines.new("BEZIER"); spl.bezier_points.add(2)
        pts = [start, (sx * 0.092, y * 1.1, HANG + 0.03), (sx * 0.012, peg_pt[1] - side * 0.004, peg_pt[2] + 0.012)]
        for i, p in enumerate(pts):
            bp_ = spl.bezier_points[i]; bp_.co = p; bp_.handle_left_type = bp_.handle_right_type = "AUTO"
        o = bpy.data.objects.new("Strap", cd); bpy.context.collection.objects.link(o); cd.materials.append(sm)
        # stitched box on the strap end
        bpy.ops.mesh.primitive_plane_add(size=1)

# ---------- camera ----------
if VIEW == "back":
    body.rotation_euler.z = math.pi
cam_loc = {"front": (0.36, -2.35, HANG + 0.02), "three": (-1.05, -2.05, HANG + 0.22), "back": (0.36, -2.35, HANG + 0.02)}[VIEW]
camera(cam_loc, (0, 0, HANG - 0.13), lens=72)
for o in list(bpy.data.objects):
    if o.type == "MESH" and o.name.startswith("Plane"): bpy.data.objects.remove(o)
render("tote_" + VIEW)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, "tote_" + VIEW + ".blend"))
