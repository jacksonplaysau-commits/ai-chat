import bpy, math, json, sys, os, time, random
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view
sys.path.insert(0, os.path.dirname(__file__))
import avatar as S
from avatar import box, mat, avatar, camera, R, lerp, hexc

ME, LEO = S.OUT_ME, S.OUT_NEW
JAY = dict(shirt='6c4cff', pants='222222', hair='e6e6e6', style='spike', cap='ffd400', shoes='ffd400')
COOL = [S.POP[0], S.POP[2]]
CR = S.CROWD

def world_light(strength, col=(1, 1, 1)):
    w = bpy.data.worlds.new("w"); bpy.context.scene.world = w; w.use_nodes = True
    bg = w.node_tree.nodes["Background"]; bg.inputs[0].default_value = (*col, 1); bg.inputs[1].default_value = strength

def area(loc, rot, energy, size, col=(1, 1, 1)):
    bpy.ops.object.light_add(type='AREA', location=loc); l = bpy.context.object
    l.rotation_euler = tuple(R(a) for a in rot); l.data.energy = energy; l.data.size = size; l.data.color = col
    return l

def plane(size, loc, col, rough=0.6, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_plane_add(size=size, location=loc); p = bpy.context.object
    p.rotation_euler = tuple(R(a) for a in rot); p.data.materials.append(mat(col, rough)); return p

def set_street(dusk):
    S.town(dusk); S.lighting(dusk)

def set_school(dark=0.0):
    plane(80, (0, 0, 0), 'd8d4cc', 0.25)
    box("wall", (60, 1, 14), (0, 6.5, 7), 'e9e4d8', 0.05)
    cols = ['2f6fd6', '2f6fd6', 'd63b3b']
    for i in range(-14, 15):
        box("locker", (1.45, 1.0, 6.2), (i * 1.55, 5.6, 3.3), cols[(i // 6) % 3] if i % 9 else '2f6fd6', 0.04, rough=0.35)
        box("vent", (0.8, 0.05, 0.12), (i * 1.55, 5.08, 5.6), '1d2b4f', 0.0)
        box("vent", (0.8, 0.05, 0.12), (i * 1.55, 5.08, 5.3), '1d2b4f', 0.0)
    box("trim", (60, 1.2, 0.5), (0, 5.6, 0.25), '3a3a44', 0.02)
    for i in range(-3, 4):
        box("ceil", (5, 1.0, 0.2), (i * 8, 0, 12), 'ffffff', 0.02, emit=8 * (1 - dark))
    world_light(lerp(0.25, 0.05, dark))
    area((0, -6, 11), (30, 0, 0), lerp(1400, 250, dark), 18, (1, 0.97, 0.9))

def set_cafe(chars_table=True):
    plane(80, (0, 0, 0), 'c7b9a3', 0.3)
    box("wall", (60, 1, 14), (0, 9, 7), 'f3d9a4', 0.05)
    for i in range(-4, 5):
        box("win", (4, 0.3, 5), (i * 6.5, 8.45, 7), 'bfe4ff', 0.05, emit=3)
    box("banner", (10, 0.2, 1.6), (0, 8.4, 11.5), 'e63946', 0.05)
    # table (in front of seated chars at y=0, table at y=-2.2)
    box("table", (16, 3.2, 0.3), (0, -2.0, 2.75), 'ffffff', 0.08, rough=0.3)
    for lx in (-7, 7):
        box("tleg", (0.4, 0.4, 2.6), (lx, -2.0, 1.3), '9a9aa5', 0.05)
    box("bench", (16, 1.6, 0.4), (0, 0.2, 1.75), '2f6fd6', 0.08)
    for k, x in enumerate((-5, -1.6, 1.6, 5)):
        box("tray", (1.8, 1.3, 0.15), (x, -1.6, 2.98), ['ff8a1f', '06d6a0', 'f78fb3', 'ffd166'][k], 0.04)
        box("food", (0.7, 0.6, 0.35), (x - 0.3, -1.6, 3.2), 'f4a261', 0.1)
    box("table2", (12, 3, 0.3), (0, 5.5, 2.75), 'ffffff', 0.08)
    world_light(0.3)
    area((0, -10, 12), (40, 0, 0), 1500, 20, (1, 0.96, 0.88))

def set_bedroom(night):
    plane(60, (0, 0, 0), 'a0703f', 0.45)
    box("wall", (30, 1, 14), (0, 5, 7), '5b7fd6' if not night else '33427a', 0.05)
    box("wallL", (1, 30, 14), (-9, 0, 7), '6a8be0' if not night else '2c3a6e', 0.05)
    box("bed", (6, 4, 1.6), (-4.5, 2.5, 0.8), 'ffffff', 0.25)
    box("blanket", (6.1, 3.2, 0.4), (-4.5, 2.1, 1.7), 'ff8a1f', 0.2)
    box("pillow", (2.4, 1.2, 0.6), (-6, 3.6, 2.0), 'f2f2f2', 0.3)
    box("window", (4, 0.3, 4), (2.5, 4.45, 7), '0b1640' if night else 'bfe4ff', 0.05, emit=0.6 if night else 4)
    box("frame", (4.4, 0.2, 0.3), (2.5, 4.4, 7), 'ffffff', 0.02)
    box("frame2", (0.3, 0.2, 4.4), (2.5, 4.4, 7), 'ffffff', 0.02)
    box("moon", (0.8, 0.1, 0.8), (3.6, 4.25, 8.1), 'fff3b0', 0.2, emit=8 if night else 0)
    box("poster", (2.2, 0.1, 3), (-3, 4.45, 7.5), 'ffd166', 0.02)
    box("desk", (3.5, 2, 0.25), (6.5, 3.2, 3.0), '7a4a2a', 0.05)
    box("lamp", (0.7, 0.7, 1), (7.4, 3.4, 3.6), 'ffe08a', 0.1, emit=12 if night else 2)
    if night:
        world_light(0.02, (0.4, 0.5, 1))
        area((2.5, 0, 8), (70, 0, 0), 120, 6, (0.5, 0.6, 1))
        bpy.ops.object.light_add(type='POINT', location=(7.2, 2, 4.5)); l = bpy.context.object; l.data.energy = 250; l.data.color = (1, 0.8, 0.5)
    else:
        world_light(0.3); area((0, -9, 9), (45, 0, 0), 1100, 14, (1, 0.96, 0.9))

def set_mirror():
    set_bedroom(False)
    box("mframe", (3.2, 0.3, 5.2), (0, 4.4, 3.6), 'ffffff', 0.08)
    m = box("mirror", (2.8, 0.1, 4.8), (0, 4.25, 3.6), 'ffffff', 0.0)
    mm = bpy.data.materials.new("mir"); mm.use_nodes = True
    b = mm.node_tree.nodes["Principled BSDF"]; b.inputs["Metallic"].default_value = 1; b.inputs["Roughness"].default_value = 0.02
    m.data.materials[0] = mm

def set_field():
    plane(300, (0, 0, 0), '4caf50', 0.9)
    for i in range(-12, 13):
        box("stripe", (4, 300, 0.02), (i * 8, 0, 0.01), '43a047', 0)
    box("line", (60, 0.3, 0.03), (0, 3, 0.03), 'ffffff', 0)
    box("postL", (0.4, 0.4, 7), (-6, 4, 3.5), 'ffffff', 0.08); box("postR", (0.4, 0.4, 7), (6, 4, 3.5), 'ffffff', 0.08)
    box("bar", (12.4, 0.4, 0.4), (0, 4, 7), 'ffffff', 0.08)
    for i in range(-6, 7):
        box("net", (0.06, 0.06, 7), (i, 6, 3.5), 'dddddd', 0)
    for z in range(1, 8):
        box("netz", (12, 0.06, 0.06), (0, 6, z), 'dddddd', 0)
    box("ball", (1, 1, 1), (2.5, -3, 0.5), 'ffffff', 0.35)
    for i in range(-5, 6):
        box("stand", (6, 4, 3 + (i % 2)), (i * 7, 30, 1.5), '1d3557', 0.1)
    S.lighting(0.1)

def set_treehouse(night):
    plane(300, (0, 0, 0), '5cb85c' if not night else '23452e', 0.9)
    box("trunk", (2.6, 2.6, 16), (0, 3, 8), '7a4a2a', 0.2)
    for (x, y, z, s) in ((0, 4, 18, 9), (-4, 5, 16, 6), (4, 4, 16.5, 6), (0, 7, 20, 6)):
        box("leaf", (s, s, s * 0.8), (x, y, z), '3fae4a' if not night else '1f5a2a', 0.6)
    box("deck", (9, 7, 0.5), (0, 1.5, 7.75), 'b07a45', 0.08)
    box("wallB", (9, 0.4, 6.6), (0, 4.8, 11.3), 'c48a52', 0.05)
    box("roof", (10, 8, 0.5), (0, 1.5, 14.9), 'e63946', 0.1)
    box("rail", (9, 0.3, 0.3), (0, -1.9, 9.2), 'c48a52', 0.05)
    for x in (-4.3, -1.5, 1.5, 4.3):
        box("rp", (0.3, 0.3, 1.4), (x, -1.9, 8.6), 'c48a52', 0.05)
        box("post", (0.5, 0.5, 7.2), (x if abs(x) > 4 else 99, 4.6, 11.3), 'b07a45', 0.05)
    box("sign", (2.6, 0.2, 1.0), (2.6, 4.55, 13.4), 'ffd166', 0.05)
    for z in range(1, 8):
        box("rung", (1.6, 0.3, 0.25), (-3.4, 4.2, z), 'b07a45', 0.05)
    for i in range(-5, 6):
        box("bush", (3, 3, 2.4), (i * 9 + 3, 14, 1.2), '3fae4a' if not night else '1f5a2a', 0.5)
    if night:
        for k, (x, y) in enumerate(((-1.5, 2), (-0.6, 1.2), (-1.4, 0.2), (-0.5, -0.6))):
            box("foot", (0.45, 0.8, 0.04), (x, y, 8.02), '3a2414', 0.05)
        S.lighting(0.95)
        bpy.ops.object.light_add(type='POINT', location=(1, 0, 10.5)); l = bpy.context.object; l.data.energy = 600; l.data.color = (1, 0.75, 0.4)
    else:
        S.lighting(0.15)


SETS = dict(street=set_street, school=set_school, cafe=set_cafe, bedroom=set_bedroom, mirror=set_mirror, field=set_field, treehouse=set_treehouse)
from places import PLACES
SETS.update(PLACES)
OUTFITS = dict(ME=ME, LEO=LEO, JAY=JAY, COOL0=COOL[0], COOL1=COOL[1], **{f"CROWD{i}": c for i, c in enumerate(CR)})

def outfit(o):
    if isinstance(o, str): return OUTFITS[o]
    base = OUTFITS.get(o.get("base", ""), {})
    return {**base, **{k: v for k, v in o.items() if k != "base"}}

def build(shot, path, res, samples):
    bpy.ops.wm.read_factory_settings(use_empty=True); S.MATS.clear()
    SETS[shot["set"]](*shot.get("args", []))
    roots = {}
    for c in shot.get("chars", []):
        r, _ = avatar(c["key"], c.get("x", 0), c.get("y", 0), c.get("rz", 0), outfit(c["outfit"]),
                      c.get("face", "neutral"), c.get("pose", "idle"), c.get("z", 0))
        roots[c["key"]] = r
    if shot.get("props"):
        import props; props.add(shot["props"])
    tops = {c["key"]: c.get("badge_z", 6.1) for c in shot.get("chars", [])}  # badge_z: raise a badge (e.g. above a hat)
    cs = shot["cam"]
    if isinstance(cs, dict):
        from angles import cam_for
        cs = cam_for(cs)
    cl, ct, lens = cs
    cam = camera(cl, ct, lens)
    s = bpy.context.scene
    s.render.resolution_x, s.render.resolution_y = res
    s.render.engine = 'CYCLES'; s.cycles.samples = samples; s.cycles.use_denoising = True
    s.cycles.device = 'CPU'; s.cycles.max_bounces = 4
    if os.environ.get("GPU"):  # e.g. GPU=HIP (AMD), GPU=CUDA or OPTIX (NVIDIA), GPU=METAL (Mac)
        prefs = bpy.context.preferences.addons['cycles'].preferences
        prefs.compute_device_type = os.environ["GPU"]; prefs.get_devices()
        for d in prefs.devices: d.use = True
        s.cycles.device = 'GPU'
    s.view_settings.view_transform = 'Standard'; s.view_settings.look = 'None'; s.view_settings.exposure = shot.get("exposure", 0)  # e.g. -0.8 keeps outdoor colours from washing out
    bpy.context.view_layer.update()
    pos = {}
    for k, r in roots.items():
        top = r.matrix_world @ Vector((0, 0, tops[k]))
        v = world_to_camera_view(s, cam, top)
        pos[k] = [v.x * 1080, (1 - v.y) * 1920, (cam.matrix_world.translation - top).length]
    s.render.filepath = path
    if res[0] > 0 and not os.environ.get("NORENDER"): bpy.ops.render.render(write_still=True)
    return pos

if __name__ == "__main__":
    # usage: python3 sets.py story.json outdir [--low] [shot indices...]
    story = json.load(open(sys.argv[1])); out = sys.argv[2]
    rest = sys.argv[3:]; low = "--low" in rest
    idx = [int(x) for x in rest if x != "--low"] or list(range(len(story["shots"])))
    res, smp = ((216, 384), 6) if low else ((864, 1536), int(os.environ.get("SAMPLES", 20)))
    os.makedirs(out, exist_ok=True)
    jf = f"{out}/heads.json"
    for i in idx:
        t = time.time()
        pos = build(story["shots"][i], f"{out}/s{i:02d}.png", res, smp)
        allp = json.load(open(jf)) if os.path.exists(jf) else {}
        allp[str(i)] = pos; json.dump(allp, open(jf, "w"), indent=1)
        print("shot", i, round(time.time() - t, 1), flush=True)
