# Terac Drop 01 canvas tote, freestanding: cloth-simulated open-top bag with gusset volume, hollow interior,
# real fabric thickness, and flat webbing straps standing with their wide face to the camera.
import bpy, bmesh, math, os, sys
from mathutils import Vector
sys.path.insert(0, os.path.dirname(__file__))
from common import *

VIEW = os.environ.get("VIEW", "three")          # three | front | back
s = reset()
studio(wall_y=1.1, key=300, size=1.0)
for o in bpy.data.objects:
    if o.type == "LIGHT": o.visible_camera = False
W, D, H = 0.38, 0.12, 0.42

# ---------- body: closed box, top face removed (open tote), bottom sits on the floor ----------
bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 0, H / 2 + 0.004))
body = bpy.context.object; body.name = "ToteBody"
body.scale = (W, D, H); bpy.ops.object.transform_apply(scale=True)
bm = bmesh.new(); bm.from_mesh(body.data)
bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.normal.z > 0.9], context="FACES")
bm.to_mesh(body.data); bm.free()
bpy.ops.object.mode_set(mode="EDIT"); bpy.ops.mesh.select_all(action="SELECT")
bpy.ops.mesh.subdivide(number_cuts=36); bpy.ops.object.mode_set(mode="OBJECT")

mf = fabric_material("ToteFront", "#ECE5D3", os.path.join(TEX, "A04_tote_front_print.png"), print_alpha_mix=True)
mb = fabric_material("ToteBack", "#ECE5D3", os.path.join(TEX, "A04_tote_back_print.png"), print_alpha_mix=True)
mp = fabric_material("ToteCanvas", "#ECE5D3")
for m in (mf, mb, mp): body.data.materials.append(m)
bm = bmesh.new(); bm.from_mesh(body.data); uv = bm.loops.layers.uv.active or bm.loops.layers.uv.new("UVMap")
zmin = min(v.co.z for v in bm.verts); K = 0.88
for f in bm.faces:
    n = f.normal
    f.material_index = 0 if n.y < -0.9 else (1 if n.y > 0.9 else 2)
    for l in f.loops:
        x, z = l.vert.co.x, l.vert.co.z
        if f.material_index == 0: l[uv].uv = (0.5 + ((x + W / 2) / W - 0.5) / K, 0.5 + ((z - zmin) / H - 0.5) / K)
        elif f.material_index == 1: l[uv].uv = (0.5 + ((W / 2 - x) / W - 0.5) / K, 0.5 + ((z - zmin) / H - 0.5) / K)
        else: l[uv].uv = (0.02, 0.02)
bm.to_mesh(body.data); bm.free()
for p in body.data.polygons: p.use_smooth = True

# ---------- invisible contents (so the bag stands with volume) and the floor ----------
bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 0, 0.17))
fill = bpy.context.object; fill.scale = (W * 0.80, D * 0.70, 0.30)
bpy.ops.object.transform_apply(scale=True); fill.modifiers.new("Bev", "BEVEL").width = 0.03
bpy.ops.object.modifier_add(type="COLLISION"); fill.collision.thickness_outer = 0.003; fill.collision.cloth_friction = 6; fill.hide_render = True
cyc = bpy.data.objects["Cyc"]; cyc.modifiers.new("Collision", "COLLISION"); cyc.collision.thickness_outer = 0.002; cyc.collision.cloth_friction = 6

# ---------- cloth: heavy 12 oz canvas ----------
cl = body.modifiers.new("Cloth", "CLOTH"); cs = cl.settings
cs.quality = 8; cs.mass = 0.35; cs.air_damping = 2.5
cs.tension_stiffness = 60; cs.compression_stiffness = 60; cs.shear_stiffness = 30; cs.bending_stiffness = 6
cs.tension_damping = 15; cs.compression_damping = 15; cs.shear_damping = 15; cs.bending_damping = 3
cl.collision_settings.use_collision = True; cl.collision_settings.distance_min = 0.004
cl.collision_settings.use_self_collision = True; cl.collision_settings.self_distance_min = 0.004
cl.point_cache.frame_end = 70
# a stiff hemmed rim keeps the opening from collapsing completely: modest bending boost at the top
rim = body.vertex_groups.new(name="rim")
for v in body.data.vertices:
    if v.co.z > H - 0.03: rim.add([v.index], 1.0, "REPLACE")
cs.vertex_group_bending = "rim"; cs.bending_stiffness_max = 20
bake_cloth(body, 70)
sol = body.modifiers.new("Solid", "SOLIDIFY"); sol.thickness = 0.0022; sol.offset = 0
body.modifiers.new("Sub", "SUBSURF").render_levels = 2

# ---------- flat webbing straps: wide face toward the camera, standing handles ----------
def strap(side, sx0, sx1):
    y0 = side * (D / 2 + 0.0012); n = 40; rim_z = H + 0.004
    pts = []
    for i in range(n + 1):
        t = i / n; ang = math.pi * t
        x = (sx0 + sx1) / 2 + math.cos(math.pi - ang) * (sx1 - sx0) / 2 * -1 * -1 if False else None
    # arc in the xz plane, leaning outward in y
    path = []
    for i in range(n + 1):
        t = i / n
        x = sx0 + (sx1 - sx0) * t
        z = rim_z - 0.045 + (0.045 + 0.205) * math.sin(math.pi * t) ** 0.9 if 0.05 < t < 0.95 else rim_z - 0.045 + (0.045 + 0.205) * math.sin(math.pi * t) ** 0.9
        y = y0 + side * 0.075 * math.sin(math.pi * t) ** 1.5
        path.append(Vector((x, y, z)))
    bm = bmesh.new(); rows = []
    for i, p in enumerate(path):
        a = path[min(i + 1, n)] - path[max(i - 1, 0)]; a.normalize()
        wd = Vector((0, 1, 0)); wd = (wd - a * wd.dot(a)).normalized()     # width direction: toward the camera (y)
        nm = a.cross(wd).normalized()
        w, tk = 0.014, 0.0016
        rows.append([bm.verts.new(p + wd * sx + nm * sy) for sx, sy in ((-w, -tk), (w, -tk), (w, tk), (-w, tk))])
    for r0, r1 in zip(rows[:-1], rows[1:]):
        for j in range(4): bm.faces.new((r0[j], r0[(j + 1) % 4], r1[(j + 1) % 4], r1[j]))
    bm.faces.new(rows[0][::-1]); bm.faces.new(rows[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new("Strap"); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new("Strap", me); bpy.context.collection.objects.link(o)
    for p in me.polygons: p.use_smooth = True
    me.materials.append(sm)
    o.modifiers.new("Bev", "BEVEL").width = 0.0005; o.modifiers.new("Sub", "SUBSURF").render_levels = 1
    return o
sm = fabric_material("Strap", "#E3DAC4", weave_scale=1400, bump=0.25)
for side in (-1, 1): strap(side, -0.092, 0.092)

# ---------- camera ----------
cam = {"three": ((0.62, -1.5, 0.78), (0, 0, 0.27), 75), "front": ((0.0, -1.75, 0.45), (0, 0, 0.26), 80), "back": ((-0.55, 1.45, 0.62), (0, 0, 0.27), 75)}[VIEW]
if VIEW == "back": bpy.data.objects["Cyc"].rotation_euler.z = math.pi; bpy.data.objects["Cyc"].location.y = 0
camera(cam[0], cam[1], lens=cam[2])
render("tote2_" + VIEW)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, "tote2_" + VIEW + ".blend"))
