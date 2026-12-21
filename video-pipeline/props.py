"""Small story props for shots: "props": [{"type": NAME, "at": [x, y, z], ...options}].
Types: dining, plate, broccoli, pea, carrot, cake, lamp, dog, pancakes, bell, paperboat, letter, cafe, boxes, text, hat, tree, lighthouse."""
import bpy, math, random
from avatar import box, mat, R

def ball(loc, r, col, scale=(1, 1, 1), rough=0.4, emit=0):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=r, location=loc, segments=24, ring_count=14)
    o = bpy.context.object; o.scale = scale; bpy.ops.object.shade_smooth(); o.data.materials.append(mat(col, rough, emit)); return o

def cyl(loc, r, h, col, rough=0.5, emit=0, r2=None, bevel=0.05):
    bpy.ops.mesh.primitive_cone_add(radius1=r, radius2=r if r2 is None else r2, depth=h, location=loc, vertices=40)
    o = bpy.context.object
    if bevel:
        m = o.modifiers.new("b", 'BEVEL'); m.width = bevel; m.segments = 3; m.limit_method = 'ANGLE'
    o.data.materials.append(mat(col, rough, emit)); return o

def mesh(verts, faces, col, rough=0.7):
    me = bpy.data.meshes.new("m"); me.from_pydata(verts, [], faces); o = bpy.data.objects.new("m", me)
    bpy.context.scene.collection.objects.link(o); me.materials.append(mat(col, rough)); return o

def text(at, s="CAFE", size=1.0, col='ffffff', emit=0, **k):
    cu = bpy.data.curves.new("t", 'FONT'); cu.body = s; cu.size = size; cu.extrude = 0.05; cu.align_x = 'CENTER'; cu.align_y = 'CENTER'
    o = bpy.data.objects.new("t", cu); o.location = at; o.rotation_euler = (R(90), 0, 0)
    bpy.context.scene.collection.objects.link(o); cu.materials.append(mat(col, 0.5, emit)); return o

def broccoli(at, s=1.0, **k):
    x, y, z = at
    cyl((x, y, z + 0.35 * s), 0.18 * s, 0.7 * s, '9ccc65', r2=0.24 * s)
    for dx, dy, dz, r in ((0, 0, 1.0, .42), (-.35, 0, .8, .3), (.35, .05, .8, .3), (0, -.3, .8, .28), (0, .3, .82, .28), (.2, -.2, 1.05, .26), (-.2, -.15, 1.08, .26)):
        ball((x + dx * s, y + dy * s, z + dz * s), r * s, '2e9e3f', rough=0.9)

def pea(at, r=0.14, **k): ball((at[0], at[1], at[2] + r), r, '6fd13c')

def carrot(at, s=1.0, **k):
    x, y, z = at
    o = cyl((x, y, z + 0.14 * s), 0.16 * s, 0.9 * s, 'ff7a1a', r2=0.03 * s, bevel=0); o.rotation_euler = (0, R(90), R(25))
    ball((x - 0.42 * s, y - 0.2 * s, z + 0.16 * s), 0.14 * s, '43a047')

def plate(at, food="veg", **k):
    x, y, z = at
    cyl((x, y, z + 0.05), 0.78, 0.1, 'ffffff', 0.25); cyl((x, y, z + 0.11), 0.55, 0.03, 'e3f2fd', 0.25)
    z += 0.12
    if food == "veg":
        broccoli((x - 0.25, y + 0.1, z), 0.55); carrot((x + 0.25, y - 0.15, z), 0.6)
        for i in range(6): pea((x + 0.1 + 0.16 * (i % 3), y + 0.2 + 0.15 * (i // 3), z), 0.08)
    elif food == "carrots":
        for i in range(4): carrot((x - 0.1 + 0.1 * (i % 2), y - 0.3 + 0.2 * i, z + 0.08 * (i % 2)), 0.8)
    elif food == "cake": box("cake", (0.6, 0.6, 0.5), (x, y, z + 0.25), 'f8bbd0', 0.08)

def dining(at, w=10, xs=(), food="veg", cloth='ef5b5b', **k):
    """Table in front of people seated at y 0.2 (pose sit, z 0.1); xs = where the plates go."""
    x, y, z = at
    box("table", (w, 2.8, 0.3), (x, y - 2.2, 2.75), 'b07a45', 0.08); box("runner", (w * 0.96, 0.9, 0.04), (x, y - 2.0, 2.92), cloth, 0.01)
    for s in (-1, 1): box("leg", (0.4, 0.4, 2.6), (x + s * (w / 2 - 0.5), y - 2.2, 1.3), '8d5a2b', 0.05)
    box("bench", (w, 1.6, 0.4), (x, y + 0.2, 1.75), '8d5a2b', 0.08)
    for px in xs: plate((px, y - 1.75, 2.92), food)

def cake(at, s=1.0, **k):
    x, y, z = at
    cyl((x, y, z + 0.06), 1.0 * s, 0.1, 'ffffff', 0.25); cyl((x, y, z + 0.45 * s), 0.8 * s, 0.7 * s, 'f48fb1', bevel=0.12); cyl((x, y, z + 0.85 * s), 0.78 * s, 0.16 * s, 'fff8e1', bevel=0.07)
    for i in range(6):
        a = i * math.pi / 3; ball((x + math.cos(a) * 0.55 * s, y + math.sin(a) * 0.55 * s, z + 1.0 * s), 0.12 * s, 'e53935')

def lamp(at, **k):
    x, y, z = at
    cyl((x, y, z + 3), 0.05, 6, '333333', bevel=0); cyl((x, y, z + 0.4), 1.5, 0.9, 'ffb703', r2=0.5); ball((x, y, z), 0.5, 'fff6c8', emit=30)
    bpy.ops.object.light_add(type='SPOT', location=(x, y - 0.5, z)); l = bpy.context.object
    l.data.energy = 2500; l.data.spot_size = R(75); l.data.color = (1, 0.9, 0.6); l.rotation_euler = (0, 0, 0)
    bpy.ops.object.light_add(type='POINT', location=(x, y - 5, z - 2.6)); q = bpy.context.object; q.data.energy = 450; q.data.color = (1, 0.88, 0.6)

def dog(at, hat=True, col='c68642', **k):
    x, y, z = at
    box("b", (1.3, 2.0, 1.1), (x, y + 0.6, z + 1.35), col, 0.2); box("h", (1.2, 1.0, 1.05), (x, y - 0.7, z + 2.35), col, 0.22)
    box("s", (0.62, 0.5, 0.45), (x, y - 1.3, z + 2.12), 'f3dcc0', 0.12); ball((x, y - 1.57, z + 2.27), 0.13, '111111')
    for s in (-1, 1):
        box("ear", (0.28, 0.4, 0.8), (x + s * 0.7, y - 0.65, z + 2.35), '7a4a22', 0.1)
        ball((x + s * 0.27, y - 1.2, z + 2.55), 0.11, '111111'); ball((x + s * 0.24, y - 1.3, z + 2.6), 0.035, 'ffffff')
        for dy in (-0.1, 1.3): box("l", (0.38, 0.38, 0.9), (x + s * 0.42, y + dy, z + 0.45), col, 0.1)
    t = box("tail", (0.25, 0.25, 0.9), (x, y + 1.7, z + 2.1), col, 0.1)
    if hat:
        box("rib", (1.25, 1.1, 0.3), (x, y - 0.65, z + 2.95), 'fff3e0', 0.1); box("hat", (1.05, 0.95, 0.6), (x, y - 0.65, z + 3.3), 'e63946', 0.22); ball((x, y - 0.65, z + 3.75), 0.24, 'fff3e0', rough=1)

def pancakes(at, n=5, r=0.9, seed=3, **k):
    x, y, z = at; rnd = random.Random(seed); h = 0.24 * r / 0.9
    cyl((x, y, z + 0.05), r * 1.35, 0.1, 'ffffff', 0.25); z += 0.1
    for i in range(n):
        ox, oy = rnd.uniform(-.06, .06) * r, rnd.uniform(-.06, .06) * r
        cyl((x + ox, y + oy, z + h * (i + 0.5)), r, h * 0.95, 'e0a050', bevel=h * 0.4); cyl((x + ox, y + oy, z + h * (i + 0.97)), r * 0.86, 0.03, 'b8712c', bevel=0)
    top = z + h * n
    cyl((x, y, top + 0.04), r * 0.7, 0.05, '8a4310', 0.1, bevel=0.02); box("butter", (r * 0.45, r * 0.45, r * 0.2), (x, y, top + 0.05 + r * 0.1), 'ffe45c', 0.04)
    for a, d in ((-1.9, 4), (-1.2, 7), (-0.6, 3), (-2.6, 5)):
        d = min(d, n); box("syr", (r * 0.14, 0.05, h * d), (x + math.cos(a) * r * 1.02, y + math.sin(a) * r * 1.02, top - h * d / 2), '8a4310', 0.02, rough=0.1)

def bell(at, s=1.0, **k):
    x, y, z = at
    cyl((x, y, z), 0.5 * s, 0.7 * s, 'ffc928', 0.18, 0.25, r2=0.24 * s, bevel=0.08 * s); ball((x, y, z + 0.35 * s), 0.25 * s, 'ffc928', rough=0.18, emit=0.25)
    cyl((x, y, z - 0.36 * s), 0.6 * s, 0.1 * s, 'ffc928', 0.18, 0.25); ball((x, y, z - 0.5 * s), 0.14 * s, '8a5a00'); cyl((x, y, z + 0.75 * s), 0.05 * s, 0.5 * s, '444444', bevel=0)

def paperboat(at, s=1.0, rz=0, col='ffffff', **k):
    v = [(-1.1, 0, .75), (1.1, 0, .75), (-.55, -.28, 0), (.55, -.28, 0), (-.55, .28, 0), (.55, .28, 0), (0, -.42, .55), (0, .42, .55)]
    o = mesh(v, [(0, 2, 6), (6, 2, 3), (6, 3, 1), (0, 7, 4), (7, 5, 4), (7, 1, 5), (2, 4, 5, 3), (0, 4, 2), (1, 3, 5)], col)
    p = mesh([(-.6, 0, .4), (.6, 0, .4), (0, -.16, 1.35), (0, .16, 1.35), (0, -.3, .4), (0, .3, .4)], [(0, 4, 2), (4, 1, 2), (0, 3, 5), (5, 3, 1), (0, 2, 3), (1, 3, 2)], 'e8eef7')
    for q in (o, p): q.location = at; q.scale = (s, s, s); q.rotation_euler = (0, 0, R(rz))

def letter(at, s=1.0, lines=("You can tell me.", "I'll still be here."), fs=0.36, **k):
    x, y, z = at
    box("pg", (3.4 * s, 0.06, 2.2 * s), (x, y, z), 'fffdf5', 0.01)
    for i, t in enumerate(lines): text((x, y - 0.06, z + (len(lines) - 1) * 0.28 * s - i * 0.56 * s), t, fs * s, '27408b')

def cafe(at, open=False, sign="CAFE", **k):
    """Little shop front facing the camera, 13 wide."""
    x, y, z = at; wall = 'ffe0b2' if open else '9a8f86'; trim = 'e63946' if open else '6b5f5a'; glass = 'ffd98a' if open else '5d6468'
    box("w", (13, 2, 10), (x, y + 1, 5), wall, 0.05); box("roof", (13.6, 3, 0.5), (x, y + 0.8, 10.2), trim, 0.1)
    box("win", (6, 0.2, 4.2), (x - 2.6, y - 0.08, 4.0), glass, 0.02, rough=0.25, emit=1.2 if open else 0); box("sill", (6.6, 0.6, 0.3), (x - 2.6, y - 0.2, 1.75), trim, 0.05)
    for dx in (-5.7, -2.6, 0.5): box("bar", (0.2, 0.3, 4.4), (x + dx, y - 0.15, 4.0), 'ffffff' if open else '7d746e', 0.02)
    box("door", (2.8, 0.3, 6.4), (x + 3.7, y - 0.1, 3.2), '2a9d8f' if open else '5a5450', 0.05); box("dg", (1.8, 0.2, 2.6), (x + 3.7, y - 0.25, 4.4), glass, 0.02, rough=0.25, emit=1.2 if open else 0)
    ball((x + 2.7, y - 0.4, 3.0), 0.16, 'ffc928'); bell((x + 3.7, y - 0.7, 7.3), 0.8)
    for i in range(9): box("aw", (1.45, 1.8, 0.25), (x - 5.8 + i * 1.45, y - 0.9, 8.1), ('ffffff', trim)[i % 2] if open else ('a59a92', trim)[i % 2], 0.05)
    text((x, y - 0.15, 9.1), sign, 1.3, 'b71c1c' if open else '3a332f')

def boxes(at, **k):
    x, y, z = at
    for dx, dy, dz, s in ((0, 0, 0, 2.2), (2.3, .3, 0, 1.9), (.4, 0, 2.2, 1.7)):
        box("bx", (s, s, s), (x + dx, y + dy, z + dz + s / 2), 'c99a5b', 0.04); box("tp", (s * .22, s + .02, s + .02), (x + dx, y + dy, z + dz + s / 2), 'ead7b0', 0.02)

def hat(at, col='e63946', h=1.6, **k):
    x, y, z = at
    box("rib", (1.5, 1.42, 0.38), (x, y, z), 'fff3e0', 0.14); box("bn", (1.36, 1.3, h), (x, y, z + 0.1 + h / 2), col, 0.3, rough=0.95); ball((x, y, z + 0.2 + h), 0.3, 'fff3e0', rough=1)

def tree(at, s=1.5, **k):
    x, y, z = at
    box("trunk", (1.1 * s, 1.1 * s, 6 * s), (x, y, 3 * s), '7a4a2a', 0.15)
    for dx, dz, r, dp in ((0, 7.5, 5, 4.4), (-2.4, 6.4, 3.6, 3.6), (2.4, 6.6, 3.6, 3.7)): box("leaf", (r * s, dp * s, r * 0.8 * s), (x + dx * s, y, dz * s), '3fae4a', 0.6)

def lighthouse(at, s=1.0, **k):
    x, y, z = at
    for i in range(5): cyl((x, y, z + (2 + 4 * i) * s), (2.6 - 0.25 * i) * s, 4 * s, ('ffffff', 'd62828')[i % 2], r2=(2.35 - 0.25 * i) * s, bevel=0)
    ball((x, y, z + 21.5 * s), 1.3 * s, 'fff3b0', emit=25); cyl((x, y, z + 23.4 * s), 1.7 * s, 1.6 * s, 'd62828', r2=0.1, bevel=0)

ALL = dict(lighthouse=lighthouse, hat=hat, tree=tree, dining=dining, plate=plate, broccoli=broccoli, pea=pea, carrot=carrot, cake=cake, lamp=lamp, dog=dog, pancakes=pancakes, bell=bell,
           paperboat=paperboat, letter=letter, cafe=cafe, boxes=boxes, text=text)

def add(props):
    for p in props: ALL[p["type"]](p.get("at", [0, 0, 0]), **{k: v for k, v in p.items() if k not in ("type", "at")})
