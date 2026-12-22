# Shared Blender helpers: studio, camera, fabric materials, render settings.
import bpy, math, os
from mathutils import Vector

ROOT = "/home/krypton/MCA/Hackathon/Terac/blender"
TEX = os.path.join(ROOT, "tex")
OUT = os.path.join(ROOT, "renders")
os.makedirs(OUT, exist_ok=True)

def srgb(h):
    h = h.lstrip("#"); c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple(((x / 12.92) if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4) for x in c) + (1.0,)

def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s = bpy.context.scene
    s.render.engine = "CYCLES"
    s.cycles.device = "CPU"
    try:
        prefs = bpy.context.preferences.addons["cycles"].preferences
        for t in ("OPTIX", "CUDA", "HIP", "ONEAPI"):
            try:
                prefs.compute_device_type = t; prefs.get_devices()
                if any(d.type == t for d in prefs.devices):
                    for d in prefs.devices: d.use = (d.type == t)
                    s.cycles.device = "GPU"; break
            except Exception: pass
    except Exception: pass
    s.cycles.samples = int(os.environ.get("SAMPLES", "96"))
    s.cycles.use_denoising = True
    s.render.resolution_x = int(os.environ.get("RX", "1600")); s.render.resolution_y = int(os.environ.get("RY", "1200"))
    s.view_settings.view_transform = "Standard"; s.view_settings.look = "None"; s.view_settings.exposure = float(os.environ.get("EXPO", "-1.6"))
    s.render.film_transparent = False
    s.frame_start, s.frame_end = 1, 60
    return s

def studio(bg="#E7E6E1", key=650, size=1.0, wall_y=1.0):
    s = bpy.context.scene
    w = bpy.data.worlds.new("W"); s.world = w; w.use_nodes = True
    w.node_tree.nodes["Background"].inputs[0].default_value = srgb("#EDEBE6"); w.node_tree.nodes["Background"].inputs[1].default_value = 0.12
    # seamless cyc: floor + curved wall
    bpy.ops.mesh.primitive_plane_add(size=1)
    cyc = bpy.context.object; cyc.name = "Cyc"
    me = cyc.data
    import bmesh
    bm = bmesh.new()
    prof = []
    R = 0.6 * size
    for i in range(0, 13):
        a = (i / 12) * (math.pi / 2)
        prof.append((0, -R * math.cos(a) + R + 1.2 * size - R, R - R * math.sin(a) + 0))  # placeholder
    # simple: floor from y=-3 to y=1.2, then quarter arc up, then wall to z=4
    pts = [(-4 * size, 0)]
    yb = wall_y - R
    for i in range(0, 17):
        a = (i / 16) * (math.pi / 2)
        pts.append((yb + R * math.sin(a), R - R * math.cos(a)))
    pts.append((yb + R, 4 * size))
    bm.clear()
    rows = []
    for x in (-5 * size, 5 * size):
        rows.append([bm.verts.new((x, y, z)) for (y, z) in pts])
    for i in range(len(pts) - 1):
        bm.faces.new((rows[0][i], rows[1][i], rows[1][i + 1], rows[0][i + 1]))
    bm.to_mesh(me); bm.free()
    for p in me.polygons: p.use_smooth = True
    m = bpy.data.materials.new("Cyc"); m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]; b.inputs["Base Color"].default_value = srgb(bg); b.inputs["Roughness"].default_value = 0.95
    me.materials.append(m)
    # lights: big soft key, fill, rim
    def area(name, loc, rot, energy, sz, col=(1, 1, 1)):
        bpy.ops.object.light_add(type="AREA", location=loc)
        l = bpy.context.object; l.name = name; l.data.energy = energy; l.data.size = sz; l.data.color = col
        l.rotation_euler = rot; return l
    area("Key", (-1.6 * size, -1.4 * size, 2.0 * size), (math.radians(52), 0, math.radians(-48)), key * size * size, 2.2 * size)
    area("Fill", (1.8 * size, -1.6 * size, 1.0 * size), (math.radians(70), 0, math.radians(48)), key * 0.35 * size * size, 2.5 * size, (1, 0.97, 0.93))
    area("Rim", (0.6 * size, 1.6 * size, 1.8 * size), (math.radians(-55), 0, math.radians(160)), key * 0.45 * size * size, 1.5 * size)

def camera(loc, target, lens=70):
    bpy.ops.object.camera_add(location=loc)
    cam = bpy.context.object; cam.data.lens = lens
    d = Vector(target) - Vector(loc); cam.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()
    bpy.context.scene.camera = cam
    cam.data.dof.use_dof = True; cam.data.dof.focus_distance = d.length; cam.data.dof.aperture_fstop = 5.6
    return cam

def image(path):
    return bpy.data.images.load(path, check_existing=True)

def fabric_material(name, base_hex, print_img=None, weave_scale=900, bump=0.18, rough=0.88, sheen=0.35, print_alpha_mix=False):
    """Woven-fabric PBR: base colour (or a print image), procedural weave bump, sheen."""
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree; N = nt.nodes; L = nt.links
    b = N["Principled BSDF"]
    b.inputs["Roughness"].default_value = rough
    b.inputs["Sheen Weight"].default_value = sheen; b.inputs["Sheen Roughness"].default_value = 0.6
    tc = N.new("ShaderNodeTexCoord")
    base = N.new("ShaderNodeRGB"); base.outputs[0].default_value = srgb(base_hex)
    col_out = base.outputs[0]
    if print_img:
        it = N.new("ShaderNodeTexImage"); it.image = image(print_img); it.extension = "CLIP"; it.interpolation = "Cubic"
        L.new(tc.outputs["UV"], it.inputs["Vector"])
        if print_alpha_mix:
            mix = N.new("ShaderNodeMix"); mix.data_type = "RGBA"
            L.new(it.outputs["Alpha"], mix.inputs["Factor"]); L.new(base.outputs[0], mix.inputs[6]); L.new(it.outputs["Color"], mix.inputs[7])
            col_out = mix.outputs[2]
        else:
            col_out = it.outputs["Color"]
    # weave: two perpendicular wave textures + fine noise, in object space so prints and weave stay independent
    w1 = N.new("ShaderNodeTexWave"); w1.wave_type = "BANDS"; w1.bands_direction = "X"; w1.inputs["Scale"].default_value = weave_scale
    w2 = N.new("ShaderNodeTexWave"); w2.wave_type = "BANDS"; w2.bands_direction = "Y"; w2.inputs["Scale"].default_value = weave_scale
    nz = N.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = weave_scale * 0.4; nz.inputs["Detail"].default_value = 4
    for t in (w1, w2, nz): L.new(tc.outputs["Object"], t.inputs["Vector"])
    m1 = N.new("ShaderNodeMath"); m1.operation = "MULTIPLY"; L.new(w1.outputs["Fac"], m1.inputs[0]); L.new(w2.outputs["Fac"], m1.inputs[1])
    m2 = N.new("ShaderNodeMix"); m2.data_type = "FLOAT"; m2.inputs["Factor"].default_value = 0.35
    L.new(m1.outputs[0], m2.inputs[2]); L.new(nz.outputs["Fac"], m2.inputs[3])
    bp = N.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = bump; bp.inputs["Distance"].default_value = 0.0004
    L.new(m2.outputs[0], bp.inputs["Height"]); L.new(bp.outputs["Normal"], b.inputs["Normal"])
    # subtle colour variation from the weave
    hsv = N.new("ShaderNodeHueSaturation"); hsv.inputs["Value"].default_value = 1.0
    vm = N.new("ShaderNodeMapRange"); vm.inputs["To Min"].default_value = 0.94; vm.inputs["To Max"].default_value = 1.02
    L.new(m2.outputs[0], vm.inputs["Value"]); L.new(vm.outputs["Result"], hsv.inputs["Value"]); L.new(col_out, hsv.inputs["Color"])
    L.new(hsv.outputs["Color"], b.inputs["Base Color"])
    return m

def bake_cloth(obj, frames):
    s = bpy.context.scene
    for f in range(1, frames + 1):
        s.frame_set(f)
    # freeze the simulated shape
    bpy.context.view_layer.objects.active = obj
    for o in bpy.context.selected_objects: o.select_set(False)
    obj.select_set(True)
    for mod in list(obj.modifiers):
        if mod.type == "CLOTH":
            bpy.ops.object.modifier_apply(modifier=mod.name)
            break

def render(name):
    s = bpy.context.scene
    s.render.filepath = os.path.join(OUT, name + ".png")
    bpy.ops.render.render(write_still=True)
    print("RENDERED", s.render.filepath)
