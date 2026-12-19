# 20 extra places for In This Town videos. Each is place(t=0, p=0):
#   t: 0 day, 1 dusk/evening, 2 night (indoor: lights low, lamps on)
#   p: colour palette 0-2
# Characters stand in the clear zone x -8..8, y -3..2 (z 0), facing the camera at -y.
# Scenery fills the back (+y) and the sides; a low back row at y -26 so reverse shots aren't empty.
import bpy, random
import avatar as S
from avatar import box, mat, R, lerp

DUSK = (0.1, 0.6, 0.95)
PAL = [['ef5b5b', 'ffd166', '06d6a0', '7aa6ff', 'f78fb3'],
       ['2a9d8f', 'e9c46a', 'f4a261', 'e76f51', '264653'],
       ['b388ff', '80deea', 'ffab91', 'c5e1a5', 'fff59d']]

def plane(size, loc, col, rough=0.6):
    bpy.ops.mesh.primitive_plane_add(size=size, location=loc); p = bpy.context.object
    p.data.materials.append(mat(col, rough)); return p

def world(strength, col=(1, 1, 1)):
    w = bpy.data.worlds.new("w"); bpy.context.scene.world = w; w.use_nodes = True
    bg = w.node_tree.nodes["Background"]; bg.inputs[0].default_value = (*col, 1); bg.inputs[1].default_value = strength

def area(loc, rot, energy, size, col=(1, 1, 1)):
    bpy.ops.object.light_add(type='AREA', location=loc); l = bpy.context.object
    l.rotation_euler = tuple(R(a) for a in rot); l.data.energy = energy; l.data.size = size; l.data.color = col

def point(loc, energy, col=(1, 0.8, 0.5)):
    bpy.ops.object.light_add(type='POINT', location=loc); l = bpy.context.object; l.data.energy = energy; l.data.color = col

def outdoor(t):
    S.lighting(DUSK[t])

def indoor(t, warm=(1, 0.96, 0.9)):
    if t == 2:
        world(0.02, (0.4, 0.5, 1)); area((0, -8, 11), (45, 0, 0), 220, 14, (0.55, 0.65, 1))
    else:
        world(0.3 if t == 0 else 0.15); area((0, -10, 12), (42, 0, 0), 1400 if t == 0 else 700, 20, warm if t == 0 else (1, 0.8, 0.6))

def tree(x, y, s=1.0, night=False, col='3fae4a'):
    box("trunk", (0.9 * s, 0.9 * s, 3.5 * s), (x, y, 1.75 * s), '7a4a2a', 0.1)
    box("leaf", (4 * s, 4 * s, 4 * s), (x, y, 5.2 * s), '1f5a2a' if night else col, 0.5)

def lamp(x, y, on):
    box("pole", (0.3, 0.3, 8), (x, y, 4), '2d2d38', 0)
    box("lamp", (1.2, 1.2, 0.6), (x, y, 8.2), 'ffe9a8', 0.1, emit=25 if on else 0)
    if on: point((x, y - 1, 7.5), 400)

def backrow(col, h=4, night=False):
    for i in range(-6, 7):
        box("back", (6, 3, h + (i % 3)), (i * 8, -26, (h + (i % 3)) / 2), col, 0.1)

# ---------- outdoor ----------
def park(t=0, p=0):
    n = t == 2; c = PAL[p]
    plane(300, (0, 0, 0), '4caf50' if not n else '24502b', 0.9)
    box("path", (300, 6, 0.06), (0, -0.5, 0.03), 'd9c7a3', 0)
    random.seed(11)
    for i in range(-7, 8):
        tree(i * 7 + random.uniform(-1, 1), 12 + random.uniform(0, 8), random.uniform(0.9, 1.4), n)
    for x in (-10, 10):
        box("bench", (4, 1.2, 0.3), (x, 4, 1.2), c[0], 0.05); box("back", (4, 0.2, 1.2), (x, 4.6, 1.9), c[0], 0.05)
    box("fountain", (5, 5, 1.2), (0, 9, 0.6), 'cfcfcf', 0.2); box("water", (4.2, 4.2, 0.2), (0, 9, 1.2), '7ec8ff', 0, rough=0.05)
    box("spout", (0.8, 0.8, 3), (0, 9, 2.5), 'cfcfcf', 0.1)
    for x in (-16, 16): lamp(x, 3, t > 0)
    for i in range(-5, 6): tree(i * 9, -28, 1.2, n)
    outdoor(t)

def beach(t=0, p=0):
    n = t == 2; c = PAL[p]
    plane(300, (0, 0, 0), 'f2d49b', 0.95)
    box("sea", (300, 200, 0.2), (0, 110, 0.05), '1e88e5' if not n else '0d2b52', 0, rough=0.1)
    box("foam", (300, 1.2, 0.08), (0, 9.6, 0.12), 'ffffff', 0)
    for i, x in enumerate((-12, -4, 6, 14)):
        box("pole", (0.2, 0.2, 5), (x, 4 + i % 2 * 2, 2.5), 'ffffff', 0)
        box("umb", (4.5, 4.5, 0.6), (x, 4 + i % 2 * 2, 5), c[i % 5], 0.3)
        box("towel", (2, 4, 0.05), (x + 2, 3 + i % 2 * 2, 0.03), c[(i + 2) % 5], 0)
    box("castle", (2, 2, 1.4), (9.5, -2, 0.7), 'e0b97a', 0.1); box("tower", (0.8, 0.8, 1), (9.5, -2, 1.9), 'e0b97a', 0.1)
    for i in range(-5, 6):
        box("palm", (0.6, 0.6, 9), (i * 10, -28, 4.5), '8d6e63', 0); box("fronds", (5, 5, 1.2), (i * 10, -28, 9), '43a047', 0.3)
    outdoor(t)

def playground(t=0, p=0):
    n = t == 2; c = PAL[p]
    plane(300, (0, 0, 0), '8bc34a' if not n else '2f4f24', 0.9)
    box("mat", (34, 14, 0.06), (0, 7, 0.03), 'e57373', 0)
    box("slideT", (3, 3, 5), (-10, 8, 2.5), c[1], 0.1); box("slide", (2.2, 7, 0.3), (-10, 3.5, 2.6), c[0], 0.1).rotation_euler = (R(-35), 0, 0)
    for x in (4, 12):
        box("swpost", (0.35, 0.35, 7), (x, 8, 3.5), c[3], 0)
    box("swbar", (8.6, 0.4, 0.4), (8, 8, 7), c[3], 0)
    for x in (6.2, 9.8):
        box("rope", (0.08, 0.08, 4.2), (x, 8, 4.9), '444444', 0); box("seat", (1.4, 0.6, 0.15), (x, 8, 2.8), c[4], 0)
    box("sandpit", (6, 6, 0.4), (0, 12, 0.2), 'f2d49b', 0.1)
    box("fence", (80, 0.2, 1.4), (0, 16, 0.7), 'ffffff', 0)
    for i in range(-6, 7): tree(i * 8, 22, 1.2, n)
    for x in (-18, 18): lamp(x, 2, t > 0)
    backrow('8d6e63', 3)
    outdoor(t)

def funfair(t=0, p=0):
    c = PAL[p]; on = t > 0
    plane(300, (0, 0, 0), 'a1887f', 0.9)
    bpy.ops.mesh.primitive_torus_add(major_radius=9, minor_radius=0.35, location=(-6, 24, 12)); w = bpy.context.object
    w.rotation_euler = (R(90), 0, 0); w.data.materials.append(mat('eeeeee', 0.4, 4 if on else 0))
    for k in range(8):
        import math
        a = k * math.pi / 4
        box("cab", (1.6, 1.6, 1.6), (-6 + 9 * math.cos(a), 23.5, 12 + 9 * math.sin(a)), c[k % 5], 0.2, emit=2 if on else 0)
    box("leg", (0.6, 0.6, 13), (-9, 24, 6), '9e9e9e', 0).rotation_euler = (0, R(-15), 0)
    box("leg2", (0.6, 0.6, 13), (-3, 24, 6), '9e9e9e', 0).rotation_euler = (0, R(15), 0)
    for i, x in enumerate((-14, -6, 6, 14)):
        box("stall", (5, 3.5, 3.5), (x, 9, 1.75), 'ffffff', 0.1)
        box("awning", (5.6, 4, 0.5), (x, 8.6, 3.8), c[i % 5], 0.2, emit=1.5 if on else 0)
        box("sign", (3, 0.2, 0.9), (x, 7, 4.6), c[(i + 2) % 5], 0.05, emit=6 if on else 0)
    for i in range(-10, 11):
        box("bulb", (0.3, 0.3, 0.3), (i * 1.8, 5, 6.5 + abs(i) * 0.08), 'fff59d', 0, emit=20 if on else 0)
    if on: point((0, 2, 8), 800, (1, 0.7, 0.4))
    backrow('5d4037', 4)
    outdoor(t)

def snowstreet(t=0, p=0):
    n = t == 2; c = PAL[p]; random.seed(5)
    plane(300, (0, 0, 0), 'f5f7fb', 0.8)
    box("road", (300, 8, 0.06), (0, 7, 0.03), 'b0bec5', 0)
    for i in range(-6, 7):
        x = i * 11; h = random.uniform(8, 12)
        box("house", (9, 8, h), (x, 18, h / 2), c[i % 5], 0.2)
        box("snowroof", (10, 9, 1.2), (x, 18, h + 0.6), 'ffffff', 0.4)
        box("win", (2, 0.3, 2), (x, 13.9, 4), 'ffd27a' if t else 'bfe4ff', 0.05, emit=6 if t else 0)
    box("snowman", (2, 2, 2), (11, 3, 1), 'ffffff', 0.9); box("snowman2", (1.4, 1.4, 1.4), (11, 3, 2.6), 'ffffff', 0.6)
    box("nose", (0.2, 0.6, 0.2), (11, 2.2, 2.7), 'ff7043', 0)
    for i in range(-5, 6): tree(i * 9 + 4, 26, 1.3, n, 'e8f5e9')
    for x in (-15, 15): lamp(x, 3, t > 0)
    for i in range(-6, 7): tree(i * 8, -28, 1.1, n, 'e8f5e9')
    outdoor(t)

def forest(t=0, p=0):
    n = t == 2; random.seed(3)
    plane(300, (0, 0, 0), '5d8a3a' if not n else '1f3318', 0.95)
    box("trail", (6, 60, 0.05), (0, 20, 0.03), '8d6e63', 0)
    for _ in range(60):
        x = random.uniform(-40, 40); y = random.uniform(5, 50)
        if abs(x) < 6 and y < 10: continue
        tree(x, y, random.uniform(1, 1.8), n, random.choice(['2e7d32', '388e3c', '43a047']))
    for _ in range(20):
        x = random.uniform(-40, 40); tree(x, random.uniform(-40, -22), 1.5, n, '2e7d32')
    box("log", (5, 1, 1), (-9, 3, 0.5), '6d4c41', 0.3); box("mush", (0.8, 0.8, 0.5), (8, 1, 0.7), 'e53935', 0.3)
    if n: point((0, 0, 9), 150, (0.6, 0.7, 1))
    outdoor(t)

def rooftop(t=0, p=0):
    c = PAL[p]; random.seed(9); lit = t > 0
    plane(40, (0, 4, 0), '78909c', 0.8)
    box("ledge", (40, 0.6, 1.2), (0, 14, 0.6), '607d8b', 0.05)
    box("tank", (3, 3, 4), (-12, 9, 2), 'b0bec5', 0.3); box("ac", (3, 2, 1.5), (12, 8, 0.75), 'cfd8dc', 0.1)
    for i in range(-14, 15):
        h = random.uniform(10, 45); x = i * 7; y = random.uniform(40, 90)
        box("tower", (6, 6, h), (x, y, h / 2 - 20), random.choice(['37474f', '455a64', '546e7a', c[i % 5]]), 0)
        for z in range(0, int(h), 5):
            if random.random() < (0.55 if lit else 0.2):
                box("w", (1.5, 0.2, 1.5), (x + random.uniform(-2, 2), y - 3.05, z - 18), 'ffd27a', 0, emit=8 if lit else 0)
    box("door", (3, 3, 4), (0, -24, 2), '546e7a', 0.05)
    plane(300, (0, 0, -20), '263238', 0.9)
    outdoor(t)

def station(t=0, p=0):
    c = PAL[p]
    plane(300, (0, 0, 0), 'bdbdbd', 0.7)
    box("edge", (300, 1, 0.08), (0, 5, 0.04), 'ffeb3b', 0)
    box("track", (300, 6, 0.3), (0, 9, -1.2), '5d4037', 0)
    box("train", (60, 5, 7), (-8, 9.5, 3.5), c[0], 0.3)
    for i in range(-6, 6):
        box("twin", (3, 0.2, 2), (i * 5 - 6, 6.9, 4.5), 'bfe4ff' if t == 0 else 'ffe082', 0.05, emit=0 if t == 0 else 5)
    box("roof", (300, 20, 0.5), (0, 4, 13), '9e9e9e', 0)
    for i in range(-5, 6): box("pillar", (0.6, 0.6, 13), (i * 10 + 5, 3, 6.5), '757575', 0)
    box("sign", (6, 0.3, 1.4), (10, 1, 9), '1565c0', 0.05, emit=0 if t == 0 else 2); box("clock", (1.6, 0.3, 1.6), (-10, 1, 9.5), 'ffffff', 0.4)
    box("bench", (4, 1.2, 0.3), (14, -1.5, 1.2), c[1], 0.05)
    for i in range(-6, 7): box("wall", (8, 1, 6), (i * 8, -26, 3), 'a1887f', 0)
    if t: point((0, 0, 11), 600)
    outdoor(t)

def pool(t=0, p=0):
    c = PAL[p]
    plane(300, (0, 0, 0), 'eceff1', 0.4)
    box("water", (30, 14, 0.3), (0, 11, -0.1), '29b6f6' if t < 2 else '0277bd', 0, rough=0.05, emit=0 if t < 2 else 1.5)
    for i in range(-3, 4): box("lane", (30, 0.2, 0.32), (0, 6 + i * 2 + 5, 0), c[i % 5], 0)
    box("board", (1.2, 5, 0.3), (12, 6, 3), 'ffffff', 0.05); box("ladder", (0.3, 0.3, 3), (12, 8.5, 1.5), 'b0bec5', 0)
    box("wall", (60, 1, 14), (0, 22, 7), '80cbc4', 0.05)
    for i in range(-4, 5): box("win", (4, 0.3, 5), (i * 6.5, 21.4, 8), 'bfe4ff', 0.05, emit=3 if t == 0 else 0)
    box("float", (1.6, 1.6, 0.5), (-5, 12, 0.3), c[0], 0.5)
    backrow('b0bec5', 3)
    indoor(t)

def harbour(t=0, p=0):
    c = PAL[p]; n = t == 2
    plane(300, (0, 0, 0), '8d6e63', 0.8)
    box("sea", (300, 200, 0.2), (0, 108, -0.6), '1565c0' if not n else '0d1b3d', 0, rough=0.1)
    for i, x in enumerate((-14, -2, 12)):
        box("hull", (8, 3, 2), (x, 14, 0.3), c[i], 0.4); box("cabin", (3, 2.4, 2), (x - 1, 14, 2.3), 'ffffff', 0.1)
        box("mast", (0.2, 0.2, 7), (x + 2, 14, 4.5), 'eeeeee', 0)
    box("lh", (3, 3, 14), (22, 30, 7), 'ffffff', 0.2); box("lhs", (3.1, 3.1, 2), (22, 30, 4), 'e53935', 0.2)
    box("lhs2", (3.1, 3.1, 2), (22, 30, 10), 'e53935', 0.2); box("light", (2, 2, 1.6), (22, 30, 14.8), 'fff59d', 0.3, emit=40 if t else 2)
    for x in (-10, 10): box("bollard", (0.8, 0.8, 1), (x, 6, 0.5), '424242', 0.2)
    box("crates", (2, 2, 2), (-12, 2, 1), 'a1887f', 0.05); box("crate2", (1.6, 1.6, 1.6), (-12, 2, 2.8), 'bcaaa4', 0.05)
    for x in (-18, 18): lamp(x, 3, t > 0)
    backrow('6d4c41', 5)
    outdoor(t)

# ---------- indoor ----------
def room(floor, wall, side=True):
    plane(80, (0, 0, 0), floor, 0.4)
    box("wall", (60, 1, 16), (0, 10, 8), wall, 0)
    if side:
        box("wallL", (1, 60, 16), (-20, -10, 8), wall, 0); box("wallR", (1, 60, 16), (20, -10, 8), wall, 0)
    box("wallF", (60, 1, 16), (0, -32, 8), wall, 0)

def library(t=0, p=0):
    c = PAL[p]; random.seed(4)
    room('8d6e63', 'efebe9')
    for x in range(-18, 19, 6):
        box("shelf", (5, 1.5, 9), (x, 8.8, 4.5), '6d4c41', 0)
        for z in (1.2, 3.2, 5.2, 7.2):
            bx = x - 2.2
            while bx < x + 2.1:
                w = random.uniform(0.25, 0.45)
                box("book", (w, 1.0, random.uniform(1.2, 1.7)), (bx + w / 2, 8.3, z + 0.7), random.choice(c), 0); bx += w + 0.03
    box("table", (8, 3, 0.3), (0, 4, 2.8), 'a1887f', 0.05); box("lamp", (0.8, 0.8, 1.2), (2, 4, 3.5), 'ffe082', 0.1, emit=10 if t else 2)
    for x in (-15, 15): box("shelfS", (1.5, 12, 9), (x, -12, 4.5), '6d4c41', 0)
    if t: point((2, 3, 5), 250)
    indoor(t)

def bus(t=0, p=0):
    c = PAL[p]
    plane(80, (0, 0, 0), '616161', 0.6)
    box("wallB", (60, 1, 10), (0, 6, 5), 'eceff1', 0)
    for i in range(-5, 6):
        box("win", (4.2, 0.3, 3), (i * 5, 5.4, 6.5), '90caf9' if t == 0 else ('ff8a65' if t == 1 else '1a237e'), 0.05, emit=3 if t < 2 else 0.5)
        box("seat", (3.6, 2, 1.2), (i * 5, 4, 1.8), c[0], 0.2); box("seatB", (3.6, 0.5, 2.6), (i * 5, 4.8, 2.8), c[0], 0.2)
    box("ceil", (60, 16, 0.4), (0, -2, 10), 'f5f5f5', 0)
    box("rail", (60, 0.2, 0.2), (0, 0, 8.8), 'bdbdbd', 0)
    for i in range(-5, 6): box("pole", (0.2, 0.2, 9), (i * 5 + 2.5, 1.5, 4.5), 'ffca28', 0)
    box("wallF", (60, 1, 10), (0, -30, 5), 'eceff1', 0)
    for i in range(-5, 6): box("seatF", (3.6, 2, 1.2), (i * 5, -28, 1.8), c[0], 0.2)
    box("ceilF", (60, 30, 0.4), (0, -20, 10), 'f5f5f5', 0)
    indoor(t)

def classroom(t=0, p=0):
    c = PAL[p]
    room('c8a27a', 'fff8e1')
    box("board", (16, 0.3, 6), (0, 9.4, 7), '2e7d32', 0.05); box("chalk", (5, 0.1, 0.4), (-3, 9.2, 8), 'ffffff', 0)
    box("clock", (1.5, 0.2, 1.5), (12, 9.4, 11), 'ffffff', 0.4)
    for x in (-12, -6, 6, 12):
        for y in (4,):
            box("desk", (3.4, 2.2, 0.25), (x, y, 2.6), 'bcaaa4', 0.05); box("chair", (1.6, 1.6, 0.25), (x, y + 2, 1.5), c[(x // 6) % 5], 0.05)
    box("tdesk", (6, 2.6, 2.4), (-14, 6, 1.2), '8d6e63', 0.05)
    for i in range(-3, 4): box("poster", (2.4, 0.1, 3), (i * 4.5, -31.4, 8), c[i % 5], 0)
    for x in range(-15, 16, 6): box("deskF", (3.4, 2.2, 2.6), (x, -14, 1.3), 'bcaaa4', 0.05)
    indoor(t)

def supermarket(t=0, p=0):
    c = PAL[p]; random.seed(8)
    room('eeeeee', 'ffffff')
    for row, y in enumerate((6, 14)):
        for x in range(-18, 19, 3):
            box("shelf", (3, 1.6, 6), (x, y, 3), '90a4ae', 0)
            for z in (1, 2.6, 4.2):
                box("goods", (2.6, 1.2, 1.2), (x, y - 0.3, z + 0.6), random.choice(c), 0.05)
    box("sign", (8, 0.3, 1.6), (0, 4, 10), c[3], 0.05, emit=2)
    box("cart", (2.4, 3.4, 1.8), (10, 1, 1.9), 'b0bec5', 0.1)
    for x in range(-15, 16, 6): box("till", (4, 2, 3), (x, -14, 1.5), '546e7a', 0.05)
    for i in range(-3, 4): box("light", (5, 1, 0.2), (i * 8, 4, 15), 'ffffff', 0, emit=6 if t < 2 else 1)
    indoor(t, (0.95, 1, 1))

def hospital(t=0, p=0):
    c = PAL[p]
    room('cfd8dc', 'e3f2fd')
    box("stripe", (60, 0.2, 1), (0, 9.4, 3), c[3], 0)
    for x in (-12, 0, 12):
        box("door", (3.5, 0.3, 7), (x, 9.4, 3.5), 'b3e5fc', 0.05); box("num", (1.2, 0.2, 0.6), (x, 9.2, 7.8), 'ffffff', 0)
    box("bed", (3, 7, 1.6), (15, 2, 1.6), 'ffffff', 0.2); box("chairs", (6, 1.6, 1.8), (-12, 4, 0.9), c[0], 0.1)
    box("plant", (1.2, 1.2, 3), (-6, 7.5, 1.5), '43a047', 0.4)
    for i in range(-3, 4): box("light", (5, 1, 0.2), (i * 8, 2, 15), 'ffffff', 0, emit=6 if t < 2 else 1)
    for x in range(-12, 13, 12): box("doorF", (3.5, 0.3, 7), (x, -31.4, 3.5), 'b3e5fc', 0.05)
    indoor(t, (0.95, 1, 1))

def kitchen(t=0, p=0):
    c = PAL[p]
    room('eceff1', 'fffde7')
    box("counter", (24, 3, 3.4), (0, 8, 1.7), c[1], 0.05); box("top", (24.4, 3.2, 0.3), (0, 8, 3.5), 'fafafa', 0.02)
    box("cupb", (24, 2, 4), (0, 8.8, 10), c[1], 0.05); box("fridge", (4, 3, 9), (15, 8, 4.5), 'e0e0e0', 0.1)
    box("oven", (3.4, 0.2, 2.4), (-6, 6.45, 1.8), '424242', 0.05); box("pot", (1.2, 1.2, 1), (-6, 8, 4.1), 'ef5350', 0.2)
    box("win", (6, 0.3, 4), (5, 9.4, 7), 'bfe4ff' if t == 0 else '1a237e', 0.05, emit=3 if t == 0 else 0.5)
    box("table", (6, 4, 0.3), (-10, 2, 2.8), 'a1887f', 0.05)
    box("tableF", (8, 4, 2.8), (0, -14, 1.4), 'a1887f', 0.05)
    if t: point((0, 4, 9), 300)
    indoor(t)

def livingroom(t=0, p=0):
    c = PAL[p]
    room('a1887f', c[4])
    box("sofa", (10, 3, 1.6), (0, 7.5, 0.8), c[0], 0.3); box("sofaB", (10, 1, 3), (0, 9, 1.8), c[0], 0.3)
    box("tv", (6, 0.3, 3.4), (0, -30.9, 5), '212121', 0.05, emit=0)
    box("screen", (5.6, 0.1, 3), (0, -30.7, 5), '4fc3f7', 0.02, emit=4)
    box("rug", (12, 8, 0.05), (0, 1, 0.03), c[2], 0)
    box("lamp", (1, 1, 6), (-9, 8, 3), '9e9e9e', 0.05); box("shade", (2, 2, 1.4), (-9, 8, 6.6), 'fff3e0', 0.2, emit=10 if t else 1)
    box("frame", (3, 0.2, 2.2), (6, 9.4, 8), c[3], 0.05); box("win", (5, 0.3, 4), (-3, 9.4, 8), 'bfe4ff' if t == 0 else '1a237e', 0.05, emit=3 if t == 0 else 0.5)
    if t: point((-9, 6, 6), 350)
    indoor(t)

def cinema(t=0, p=0):
    c = PAL[p]
    plane(80, (0, 0, 0), '4e342e', 0.8)
    box("screen", (34, 0.3, 14), (0, 24, 10), 'e3f2fd', 0, emit=4 if t < 2 else 1.5)
    box("curtL", (4, 1, 16), (-19, 23, 8), 'c62828', 0.2); box("curtR", (4, 1, 16), (19, 23, 8), 'c62828', 0.2)
    for r in range(4):
        for x in range(-16, 17, 3):
            if abs(x) < 9 and r == 0: continue
            box("seat", (2.6, 2, 1.6), (x, 8 + r * 3.5, 0.8 + r * 0.4), c[0] if p else 'b71c1c', 0.3)
    for r in range(4):
        for x in range(-16, 17, 3): box("seatF", (2.6, 2, 2.6), (x, -12 - r * 3.5, 1.3 + r * 0.6), 'b71c1c', 0.3)
    world(0.02); area((0, 20, 10), (-90, 0, 0), 600 if t < 2 else 250, 30, (0.85, 0.9, 1)); area((0, -12, 9), (55, 0, 0), 350 if t < 2 else 150, 10, (1, 0.85, 0.7))

def museum(t=0, p=0):
    c = PAL[p]
    room('d7ccc8', 'fafafa')
    for i, x in enumerate((-12, -5, 5, 12)):
        box("frame", (4.4, 0.3, 3.4), (x, 9.4, 7), 'c9a227', 0.05); box("art", (3.8, 0.2, 2.8), (x, 9.1, 7), c[i % 5], 0)
    box("ped", (2, 2, 3), (-9, 4, 1.5), 'eeeeee', 0.05); box("statue", (1.2, 1.2, 2.4), (-9, 4, 4.2), 'bdbdbd', 0.4)
    box("ped2", (2, 2, 3), (9, 4, 1.5), 'eeeeee', 0.05); box("gem", (1, 1, 1), (9, 4, 3.6), '4dd0e1', 0.3, emit=3)
    box("rope", (16, 0.15, 0.15), (0, 6, 2.6), 'b71c1c', 0)
    box("dino", (2, 9, 2), (0, -27, 6), 'eeeeee', 0.4); box("dinoH", (2, 3, 2.5), (0, -22, 8), 'eeeeee', 0.4)
    for i in range(-3, 4): box("light", (2, 2, 0.4), (i * 7, 6, 15), 'ffffff', 0, emit=6 if t < 2 else 0.8)
    indoor(t)

def gym(t=0, p=0):
    c = PAL[p]
    room('d7a86e', 'eceff1')
    box("line", (40, 0.2, 0.02), (0, 3, 0.01), 'ffffff', 0); box("circle", (6, 6, 0.02), (0, 3, 0.01), c[0], 0)
    box("hoopB", (4, 0.3, 3), (0, 9.3, 11), 'ffffff', 0.05); box("hoop", (1.8, 1.8, 0.15), (0, 8.2, 9.6), 'ff5722', 0.3)
    for x in (-14, 14): box("bleach", (8, 4, 3), (x, 7, 1.5), c[3], 0.05)
    box("ball", (1, 1, 1), (5, -1, 0.5), 'ff7043', 0.45)
    box("banner", (8, 0.2, 2), (-12, 9.4, 12), c[1], 0)
    for x in range(-15, 16, 10): box("bleachF", (8, 4, 3), (x, -20, 1.5), c[3], 0.05)
    for i in range(-3, 4): box("light", (5, 1, 0.2), (i * 8, 3, 15), 'ffffff', 0, emit=6 if t < 2 else 1)
    indoor(t)

PLACES = dict(park=park, beach=beach, playground=playground, funfair=funfair, snowstreet=snowstreet, forest=forest,
              rooftop=rooftop, station=station, pool=pool, harbour=harbour, library=library, bus=bus, classroom=classroom,
              supermarket=supermarket, hospital=hospital, kitchen=kitchen, livingroom=livingroom, cinema=cinema,
              museum=museum, gym=gym)
