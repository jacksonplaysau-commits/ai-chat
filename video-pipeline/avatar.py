import bpy, math, json, sys, random
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view

R = math.radians
OUT = "/home/claude/vid/shots"

def hexc(h, a=1):
    h = h.lstrip('#'); c = [int(h[i:i+2], 16) / 255 for i in (0, 2, 4)]
    return [x ** 2.2 for x in c] + [a]

MATS = {}
def mat(col, rough=0.55, emit=0):
    k = (col, rough, emit)
    if k in MATS: return MATS[k]
    m = bpy.data.materials.new(col); m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = hexc(col); b.inputs["Roughness"].default_value = rough
    if emit:
        b.inputs["Emission Color"].default_value = hexc(col); b.inputs["Emission Strength"].default_value = emit
    MATS[k] = m; return m

def box(name, size, loc, col, bevel=0.08, parent=None, rough=0.55, emit=0):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc)
    o = bpy.context.object; o.name = name; o.scale = size
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)  # keep the origin at the box, so later rotations pivot in place
    if bevel:
        mdf = o.modifiers.new("b", 'BEVEL'); mdf.width = bevel; mdf.segments = 3
    bpy.ops.object.shade_smooth()
    o.data.materials.append(mat(col, rough, emit))
    if parent: o.parent = parent; o.matrix_parent_inverse = parent.matrix_world.inverted()
    return o

def sphere(loc, r, col, parent, scale=(1, 1, 1)):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=r, location=loc, segments=16, ring_count=8)
    o = bpy.context.object; o.scale = scale; bpy.ops.object.shade_smooth()
    o.data.materials.append(mat(col, 0.3)); o.parent = parent; o.matrix_parent_inverse = parent.matrix_world.inverted()
    return o

def empty(name, loc, parent=None):
    bpy.ops.object.empty_add(location=loc); e = bpy.context.object; e.name = name
    if parent: e.parent = parent; e.matrix_parent_inverse = parent.matrix_world.inverted()
    return e

SKIN = 'f3c98b'

def avatar(name, x, y, rotz, outfit, face='neutral', pose='idle', z=0):
    """Blocky R15-style original avatar. Feet at z=0, ~5.2 units tall."""
    root = empty(name, (0, 0, 0))
    shirt, pants, hair, shoes = outfit['shirt'], outfit['pants'], outfit['hair'], outfit.get('shoes', '222222')
    # legs (pivot at hip)
    legs = {}
    for side in (-1, 1):
        hip = empty(f"{name}_hip{side}", (side * 0.5, 0, 2.0), root)
        box("leg", (0.9, 0.9, 1.6), (side * 0.5, 0, 1.2), pants, parent=hip)
        box("shoe", (0.94, 1.0, 0.4), (side * 0.5, -0.03, 0.2), shoes, parent=hip)
        legs[side] = hip
    torso = box(f"{name}_torso", (2.0, 1.0, 2.0), (0, 0, 3.0), shirt, parent=root)
    box("belt", (2.02, 1.02, 0.25), (0, 0, 2.1), pants, 0.05, parent=root)
    arms = {}
    for side in (-1, 1):
        sh = empty(f"{name}_sh{side}", (side * 1.5, 0, 3.75), root)
        box("arm", (0.95, 0.95, 1.5), (side * 1.5, 0, 3.15), shirt, parent=sh)
        box("hand", (0.9, 0.9, 0.55), (side * 1.5, 0, 2.15), SKIN, parent=sh)
        arms[side] = sh
    neck = empty(f"{name}_neck", (0, 0, 4.0), root)
    head = box(f"{name}_head", (1.25, 1.2, 1.2), (0, 0, 4.7), SKIN, 0.25, parent=neck)
    # hair
    style = outfit.get('style', 'flat')
    box("hair", (1.38, 1.3, 0.45), (0, 0.05, 5.32), hair, 0.18, parent=neck)
    if style in ('long', 'pony'):
        box("hairback", (1.36, 0.4, 1.1), (0, 0.5, 4.8), hair, 0.15, parent=neck)
    if outfit.get('locks'):  # long hair that also shows from the front
        for side in (-1, 1): box("lock", (0.24, 0.9, 1.55), (side * 0.72, 0.12, 4.65), hair, 0.1, parent=neck)
    if style == 'spike':
        for i in range(-1, 2):
            box("spk", (0.35, 0.35, 0.5), (i * 0.4, 0.1, 5.6), hair, 0.1, parent=neck).rotation_euler = (0, R(i * 15), 0)
    if outfit.get('cap'):
        box("cap", (1.4, 1.35, 0.35), (0, 0, 5.4), outfit['cap'], 0.12, parent=neck)
        box("brim", (1.3, 0.6, 0.12), (0, -0.85, 5.25), outfit['cap'], 0.05, parent=neck)
    if outfit.get('beanie'):  # woolly hat; beanie_h = height (tall ones hide a badge)
        bh = outfit.get('beanie_h', 0.8); bc = outfit['beanie']
        box("rib", (1.5, 1.42, 0.38), (0, 0, 5.3), 'fff3e0', 0.14, parent=neck)
        box("beanie", (1.36, 1.3, bh), (0, 0, 5.4 + bh / 2), bc, 0.3, parent=neck, rough=0.95)
        sphere((0, 0, 5.5 + bh), 0.3, 'fff3e0', neck)
    # face (front is -Y)
    fy = -0.61
    ey = 4.82
    eh = 0.26 if face != 'shock' else 0.32
    for side in (-1, 1):
        sphere((side * 0.25, fy, ey), 0.1, '111111', neck, (0.75, 0.3, eh / 0.1 * 0.5))
        sphere((side * 0.22, fy - 0.01, ey + 0.08), 0.035, 'ffffff', neck, (1, 0.4, 1))
    def arcdots(cx, cz, r, a0, a1, n=9, rad=0.045):
        for i in range(n):
            a = R(a0 + (a1 - a0) * i / (n - 1))
            sphere((cx + math.cos(a) * r, fy, cz + math.sin(a) * r), rad, '3a1a1a', neck, (1, 0.5, 1))
    if face == 'happy':
        arcdots(0, 4.6, 0.26, 205, 335, 22, 0.05)
    elif face == 'sad':
        arcdots(0, 4.3, 0.22, 35, 145, 18, 0.05)
        for side in (-1, 1):
            b = box("brow", (0.28, 0.05, 0.06), (side * 0.25, fy, 5.05), '3a2a1a', 0.01, parent=neck); b.rotation_euler = (0, R(side * 18), 0)
    elif face == 'shock':
        sphere((0, fy, 4.42), 0.13, '3a1a1a', neck, (1, 0.4, 1.3))
        for side in (-1, 1):
            box("brow", (0.28, 0.05, 0.06), (side * 0.25, fy, 5.12), '3a2a1a', 0.01, parent=neck)
    else:
        box("mouth", (0.3, 0.05, 0.06), (0, fy, 4.45), '3a1a1a', 0.01, parent=neck)
    # pose
    P = {
        'idle': dict(),
        'walk': dict(arm={-1: 30, 1: -30}, leg={-1: -28, 1: 28}),
        'wave': dict(arm={1: 0, -1: 0}, armz={1: 0}, armx_up={1: 160}),
        'cheer': dict(armx_up={1: 165, -1: 165}),
        'pose': dict(armx_up={1: 140}, arm={-1: -10}, tilt=8),
        'sad': dict(head=14, arm={-1: 4, 1: 4}),
        'shock': dict(armx_up={1: 70, -1: 70}, lean=-6),
        'point': dict(arm={1: 85}),
        'sit': dict(leg={-1: -90, 1: -90}, arm={-1: -35, 1: -35}),
        'sitsad': dict(leg={-1: -90, 1: -90}, arm={-1: -20, 1: -20}, head=16),
        'goalie': dict(armx_up={1: 125, -1: 125}, leg={-1: -10, 1: 10}),
        'run': dict(arm={-1: 55, 1: -55}, leg={-1: -45, 1: 45}, lean=8),
        'hands_hips': dict(roll={1: 10, -1: -10}, tilt=-6),
    }[pose]
    for s, a in P.get('arm', {}).items(): arms[s].rotation_euler[0] = R(a)
    for s, a in P.get('armx_up', {}).items():
        arms[s].rotation_euler[0] = R(a); arms[s].rotation_euler[1] = R(s * 12 if a > 120 else 0)
    for s, a in P.get('roll', {}).items(): arms[s].rotation_euler[1] = R(a)
    for s, a in P.get('leg', {}).items(): legs[s].rotation_euler[0] = R(a)
    if 'head' in P: neck.rotation_euler[0] = R(P['head'])
    if 'tilt' in P: neck.rotation_euler[1] = R(P['tilt'])
    if 'lean' in P: root.rotation_euler[0] = R(P['lean'])
    root.location = (x, y, z); root.rotation_euler[2] = R(rotz)
    return root, head

def town(dusk):
    random.seed(7)
    bpy.ops.mesh.primitive_plane_add(size=400, location=(0, 0, 0))
    g = bpy.context.object; g.data.materials.append(mat('6cc24a' if dusk < 0.5 else '3d7a3a', 0.9))
    box("road", (400, 14, 0.1), (0, 6, 0.05), '6e7079', 0, rough=0.8)
    for i in range(-30, 30):
        box("line", (2.5, 0.35, 0.12), (i * 6, 6, 0.08), 'f2f2f2', 0)
    box("walk", (400, 5, 0.3), (0, -2, 0.15), '9a978f', 0.02)
    cols = ['ef5b5b', 'ffd166', '06d6a0', '7aa6ff', 'f78fb3', 'b388ff', 'ff9f45']
    for i in range(-8, 9):
        x = i * 12; w = random.uniform(8, 10.5); h = random.uniform(9, 16); col = cols[i % 7]
        box("house", (w, 9, h), (x, 22, h / 2), col, 0.3)
        box("roof", (w + 1, 10, 1.0), (x, 22, h + 0.5), '4a4a5a', 0.2)
        for r in range(int(h // 4)):
            for cc in (-1, 1):
                lit = dusk > 0.3 and random.random() < 0.6
                box("win", (1.8, 0.3, 2.2), (x + cc * w * 0.25, 17.45, 3 + r * 4), 'ffd27a' if lit else 'bfe4ff', 0.05,
                    rough=0.1, emit=6 if lit else 0)
        box("door", (1.8, 0.3, 3.2), (x, 17.45, 1.6), '5a3a2a', 0.05)
    for i in range(-6, 7):
        x = i * 14 + 7
        box("pole", (0.35, 0.35, 9), (x, 1.5, 4.5), '2d2d38', 0.05)
        box("lamp", (1.4, 2.2, 0.7), (x, 1.5, 9.2), 'ffe9a8', 0.1, emit=25 if dusk > 0.3 else 0)
        # trees
        box("trunk", (0.8, 0.8, 3), (x + 4, 14, 1.5), '7a4a2a', 0.1)
        box("leaves", (3.5, 3.5, 3.5), (x + 4, 14, 4.5), '3fae4a', 0.4)

def lighting(dusk):
    w = bpy.data.worlds.new("w"); bpy.context.scene.world = w; w.use_nodes = True
    nt = w.node_tree; bg = nt.nodes["Background"]
    sky = nt.nodes.new("ShaderNodeTexSky")
    try:
        sky.sky_type = 'NISHITA'
    except Exception:
        pass
    try:
        sky.sun_elevation = R(lerp(40, 4, dusk)); sky.sun_rotation = R(200)
    except Exception: pass
    nt.links.new(sky.outputs[0], bg.inputs[0]); bg.inputs[1].default_value = lerp(0.12, 0.06, dusk)
    bpy.ops.object.light_add(type='SUN', location=(0, 0, 20))
    sun = bpy.context.object; sun.rotation_euler = (R(lerp(50, 80, dusk)), R(15), R(-35))
    sun.data.energy = lerp(2.6, 1.2, dusk); sun.data.angle = R(8)
    sun.data.color = (1, lerp(0.95, 0.62, dusk), lerp(0.88, 0.45, dusk))
    if dusk > 0.6:
        bpy.ops.object.light_add(type='AREA', location=(0, -12, 10)); f = bpy.context.object
        f.data.energy = 300; f.data.size = 10; f.data.color = (0.6, 0.7, 1); f.rotation_euler = (R(50), 0, 0)
    else:
        bpy.ops.object.light_add(type='AREA', location=(0, -14, 8)); f = bpy.context.object
        f.data.energy = 150; f.data.size = 12; f.rotation_euler = (R(60), 0, 0)

def lerp(a, b, t): return a + (b - a) * t

def camera(loc, target, lens=40):
    bpy.ops.object.camera_add(location=loc); cam = bpy.context.object
    d = Vector(target) - Vector(loc); cam.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
    cam.data.lens = lens; bpy.context.scene.camera = cam
    return cam

OUT_ME = dict(shirt='2f7bff', pants='1d2b4f', hair='3a2414', style='flat', shoes='ffffff')
OUT_NEW = dict(shirt='ff8a1f', pants='3b3b3b', hair='111111', style='spike', shoes='222222')
POP = [dict(shirt='ff3d8b', pants='f2f2f2', hair='f5d142', style='long', shoes='ff3d8b'),
       dict(shirt='6c4cff', pants='222222', hair='e6e6e6', style='spike', cap='ffd400', shoes='ffd400'),
       dict(shirt='17c3a4', pants='ffffff', hair='8b4a1c', style='pony', shoes='ffffff')]
random.seed(3)
CROWD = [dict(shirt=random.choice(['e84a4a', '4ac06b', 'f0c22e', '5aa7e8', 'c86bd8', 'e8874a']),
              pants=random.choice(['2b2b2b', '3a4a6b', '5a3a2a']), hair=random.choice(['111111', '5a3a1a', 'd9a441']),
              style=random.choice(['flat', 'spike', 'long']), cap=random.choice([None, None, 'd62828', '1d3557'])) for _ in range(7)]

# shot: dusk, characters [(key, outfit, x, y, rotz, face, pose)], cam (loc, target, lens)
SHOTS = {
 0: (0.0, [('c%d' % i, CROWD[i], -8 + i * 3.2, -1 - (i % 2) * 2.2, [-20, 15, -5, 30, -25, 10][i], 'neutral', ['walk', 'idle', 'walk', 'idle', 'walk', 'idle'][i]) for i in range(6)],
     ((0, -22, 5.5), (0, 0, 3.2), 32)),
 1: (0.0, [('c2', CROWD[2], 0, 0, 0, 'happy', 'hands_hips')], ((0, -9, 4.4), (0, 0, 4.2), 45)),
 2: (0.0, [('p%d' % i, POP[i], -4.4 + i * 4.4, (i == 1) * -0.8, [-18, 0, 18][i], 'happy', ['pose', 'hands_hips', 'pose'][i]) for i in range(3)],
     ((0, -17, 3.6), (0, 0, 3.4), 34)),
 3: (0.35, [('me', OUT_ME, 0, 0, 0, 'sad', 'sad')], ((0.8, -8.5, 4.0), (0, 0, 3.9), 45)),
 4: (0.4, [('me', OUT_ME, 0, 0, 0, 'sad', 'sad')] + [('c%d' % i, CROWD[i], [-5.5, 4.5, 8][i - 3], [-2.5, 1.5, -3][i - 3], 90 if i % 2 else -90, 'neutral', 'walk') for i in range(3, 6)],
     ((0, -16, 4.5), (0, 0, 3.2), 35)),
 5: (0.4, [('me', OUT_ME, -3.5, 0, 40, 'neutral', 'idle'), ('new', OUT_NEW, 3.8, 0.2, -90, 'neutral', 'walk')],
     ((0, -15, 4.2), (0, 0, 3.2), 38)),
 6: (0.4, [('new', OUT_NEW, 0, 0, -10, 'sad', 'sad')], ((-0.6, -8.5, 4.0), (0, 0, 3.9), 45)),
 7: (0.3, [('me', OUT_ME, -2.4, 0, 45, 'happy', 'wave'), ('new', OUT_NEW, 2.4, 0, -45, 'neutral', 'idle')],
     ((0, -12, 4.0), (0, 0, 3.4), 40)),
 8: (0.25, [('me', OUT_ME, -2.4, 0, 25, 'happy', 'cheer'), ('new', OUT_NEW, 2.4, 0, -25, 'happy', 'cheer')],
     ((0, -12.5, 4.0), (0, 0, 3.6), 40)),
 9: (0.85, [('me', OUT_ME, -2.4, 0, 10, 'shock', 'shock'), ('new', OUT_NEW, 2.4, 0, -10, 'shock', 'shock')],
     ((0, -11, 2.6), (0, 0, 3.8), 38)),
 10: (0.9, [('p%d' % i, POP[i], -4.4 + i * 4.4, 0, [-15, 0, 15][i], 'shock', 'shock') for i in range(3)],
      ((0, -16, 3.0), (0, 0, 3.6), 34)),
 11: (0.9, [('p%d' % i, POP[i], -4.4 + i * 4.4, 0, [-15, 0, 15][i], 'sad', 'sad') for i in range(3)],
      ((0, -17, 4.5), (0, 0, 3.0), 34)),
 12: (0.65, [('me', OUT_ME, -2.2, 0, 30, 'happy', 'idle'), ('new', OUT_NEW, 2.2, 0, -30, 'happy', 'idle')],
      ((0, -8.8, 4.3), (0, 0, 4.0), 40)),
 13: (0.6, [('me', OUT_ME, -2.4, 0, 10, 'happy', 'cheer'), ('new', OUT_NEW, 2.4, 0, -10, 'happy', 'cheer')]
      + [('c%d' % i, CROWD[i], [-7, 7, -10, 10][i], 4 + (i % 2), [30, -30, 20, -20][i], 'happy', 'idle') for i in range(4)],
      ((0, -17, 3.2), (0, 0, 4.2), 34)),
}

def build(n, res=(1080, 1920), samples=48):
    import os
    if os.environ.get('LOW'): res = (270, 480)
    bpy.ops.wm.read_factory_settings(use_empty=True); MATS.clear()
    dusk, chars, (cl, ct, lens) = SHOTS[n]
    town(dusk); lighting(dusk)
    heads = {}
    for key, outfit, x, y, rz, face, pose in chars:
        _, head = avatar(key, x, y, rz, outfit, face, pose)
        heads[key] = head
    cam = camera(cl, ct, lens)
    s = bpy.context.scene
    s.render.resolution_x, s.render.resolution_y = res
    s.render.engine = 'CYCLES'; s.cycles.samples = samples; s.cycles.use_denoising = True
    s.cycles.device = 'CPU'; s.render.film_transparent = False
    s.view_settings.view_transform = 'Standard'; s.view_settings.look = 'None'
    s.cycles.max_bounces = 4
    bpy.context.view_layer.update()
    pos = {}
    for k, h in heads.items():
        top = h.matrix_world @ Vector((0, 0, 0.6)) + Vector((0, 0, 0.9))
        v = world_to_camera_view(s, cam, top)
        pos[k] = [v.x * 1080, (1 - v.y) * 1920]
    s.render.filepath = f"{OUT}/shot{n:02d}.png"
    bpy.ops.render.render(write_still=True)
    return pos

if __name__ == '__main__':
    import os, time
    os.makedirs(OUT, exist_ok=True)
    args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
    samples = int(os.environ.get('SAMPLES', 48))
    allpos = json.load(open(f"{OUT}/heads.json")) if os.path.exists(f"{OUT}/heads.json") else {}
    for a in args:
        t = time.time()
        allpos[a] = build(int(a), samples=samples)
        json.dump(allpos, open(f"{OUT}/heads.json", "w"), indent=1)
        print("shot", a, round(time.time() - t, 1), "s", flush=True)
