# Clay renders of the baked mannequin hoodie: front / back / side / three-quarter. The garment rotates, the camera and lights stay.
import bpy, math, os, sys
from mathutils import Vector, Quaternion
sys.path.insert(0, os.path.dirname(__file__))
from common import ROOT, srgb, studio, camera

OUTD = os.path.join(ROOT, "clay")
bpy.ops.wm.open_mainfile(filepath=os.path.join(OUTD, os.environ.get("BASE", "hoodie_base.blend")))
sc = bpy.context.scene
G = bpy.data.objects["Hoodie"]; pocket = bpy.data.objects["Pocket"]
seams = [o for o in bpy.data.objects if o.name.startswith("Seam")]
bpy.data.objects["Mannequin"].hide_render = True; bpy.data.objects["Mannequin"].hide_viewport = True

# ---- render setup
sc.render.engine = "CYCLES"
prefs = bpy.context.preferences.addons["cycles"].preferences
prefs.compute_device_type = "OPTIX"; prefs.get_devices()
for d in prefs.devices: d.use = (d.type == "OPTIX")
sc.cycles.device = "GPU"; sc.cycles.samples = int(os.environ.get("SAMPLES", "64")); sc.cycles.use_denoising = True
sc.render.resolution_x = int(os.environ.get("RX", "1100")); sc.render.resolution_y = int(os.environ.get("RY", "1400"))
sc.view_settings.view_transform = "Standard"; sc.view_settings.exposure = float(os.environ.get("EXPO", "-0.9"))
studio(wall_y=1.25, key=170, size=1.0)
for o in bpy.data.objects:
    if o.type == "LIGHT": o.visible_camera = False
bpy.data.objects["Cyc"].scale.x = 4.0

# ---- rig: parent everything to an empty so the garment can turn on its own axis, lifted off the floor
rig = bpy.data.objects.new("Rig", None); sc.collection.objects.link(rig)
for o in [G, pocket] + seams: o.parent = rig
rig.location = (0, 0, 0.78)

# ---- clay materials (one colour; ribs get a ridge bump so they read as rib knit)
def clay(name, ridges=None):
    m = bpy.data.materials.new(name); m.use_nodes = True
    N = m.node_tree.nodes; L = m.node_tree.links; b = N["Principled BSDF"]
    b.inputs["Base Color"].default_value = srgb("#C8C3B8"); b.inputs["Roughness"].default_value = 0.88
    b.inputs["Sheen Weight"].default_value = 0.25; b.inputs["Sheen Roughness"].default_value = 0.7
    if ridges:
        mapping_loc, mapping_rot, N_R = ridges
        tc = N.new("ShaderNodeTexCoord"); mp = N.new("ShaderNodeMapping"); mp.vector_type = "POINT"
        mp.inputs["Location"].default_value = mapping_loc; mp.inputs["Rotation"].default_value = mapping_rot
        L.new(tc.outputs["Object"], mp.inputs["Vector"])
        sep = N.new("ShaderNodeSeparateXYZ"); L.new(mp.outputs["Vector"], sep.inputs["Vector"])
        at = N.new("ShaderNodeMath"); at.operation = "ARCTAN2"; L.new(sep.outputs["Y"], at.inputs[0]); L.new(sep.outputs["X"], at.inputs[1])
        mu = N.new("ShaderNodeMath"); mu.operation = "MULTIPLY"; mu.inputs[1].default_value = N_R; L.new(at.outputs[0], mu.inputs[0])
        si = N.new("ShaderNodeMath"); si.operation = "SINE"; L.new(mu.outputs[0], si.inputs[0])
        bp = N.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = 0.8; bp.inputs["Distance"].default_value = 0.0016
        L.new(si.outputs[0], bp.inputs["Height"]); L.new(bp.outputs["Normal"], b.inputs["Normal"])
    return m

def mapping_for(axis, center):
    q = Vector(axis).normalized().rotation_difference(Vector((0, 0, 1)))
    R = q.to_matrix(); loc = -(R @ Vector(center)); return tuple(loc), tuple(q.to_euler("XYZ")), None

fore = Vector(G["fore"]); er = Vector(G["cuff_end_r"]); el = Vector(G["cuff_end_l"])
G.data.materials.append(clay("Clay"))
G.data.materials.append(clay("ClayHem", ((0, 0, 0), (0, 0, 0), 240)))
lr = mapping_for(fore, er - fore * 0.04); G.data.materials.append(clay("ClayCuffR", (lr[0], lr[1], 64)))
fl = Vector((-fore.x, fore.y, fore.z)); ll = mapping_for(fl, el - fl * 0.04); G.data.materials.append(clay("ClayCuffL", (ll[0], ll[1], 64)))
for p in G.data.polygons: p.material_index = 0
for i in G["rib_hem"]: G.data.polygons[i].material_index = 1
for i in G["rib_cuff_r"]: G.data.polygons[i].material_index = 2
for i in G["rib_cuff_l"]: G.data.polygons[i].material_index = 3
pocket.data.materials.append(clay("ClayPocket"))
cm = bpy.data.materials.new("Thread"); cm.use_nodes = True
cm.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = srgb("#B3AEA3"); cm.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.85
for o in seams:
    o.data.materials.clear(); o.data.materials.append(cm)

# ---- camera
camera((0.0, -3.1, 0.98 + 0.0), (0.0, 0.0, 0.98), lens=62)
views = {"front": 0, "back": 180, "side": -90, "three": 35}
which = os.environ.get("VIEWS", "front,back,side,three").split(",")
for name in which:
    rig.rotation_euler.z = math.radians(views[name])
    sc.render.filepath = os.path.join(OUTD, f"{os.environ.get('PREFIX', 'clay')}_{name}.png")
    bpy.ops.render.render(write_still=True)
    print("RENDERED", name, flush=True)
