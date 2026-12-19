# Angle library: 600+ named camera angles that work in any place.
# Use in a shot as "cam": {"angle": "CU-low-L30", "on": [x, y]}  (on = the character/point to frame; default [0,0])
# Name = FRAMING-HEIGHT-DIRECTION. Framings: ECU (face), BADGE (badge above head), CU, MCU, MS, FS (full body),
# WS (wide), EWS (very wide). Heights: worm, low, eye, high, bird. Direction: F (front), L30 = 30 deg to the
# camera's left of the subject, R60, ..., B (from behind). "OTS-..." = over the shoulder of a second person.
import math, json
FR = dict(ECU=(4.2, 85, 4.6), BADGE=(5.5, 85, 6.2), CU=(8.5, 45, 4.4), MCU=(10.5, 40, 4.0),
          MS=(12.5, 35, 3.6), FS=(16, 30, 3.2), WS=(21, 28, 3.4), EWS=(28, 24, 3.6))
HT = dict(worm=lambda t, r: 0.9, low=lambda t, r: 2.2, eye=lambda t, r: t, high=lambda t, r: t + r * 0.45, bird=lambda t, r: t + r * 0.9)
FRONT = [0, 15, 30, 45, 60, 75, 90]
BACK = [120, 150, 180]

def build():
    A = {}
    for f, (r, lens, tz) in FR.items():
        dirs = [(-a, f"L{a}") for a in FRONT[1:]][::-1] + [(0, "F")] + [(a, f"R{a}") for a in FRONT[1:]]
        if f in ("ECU", "BADGE", "CU", "MCU", "MS", "FS"):
            dirs += [(-a, f"L{a}") for a in BACK[:-1]] + [(a, f"R{a}") for a in BACK[:-1]] + [(180, "B")]
        for h, hf in HT.items():
            if f in ("ECU", "BADGE") and h in ("bird", "worm"): continue
            for az, dn in dirs:
                rr = r * (0.45 if h == "bird" else 1)
                z = round(hf(tz, r), 2)
                sx = rr * math.sin(math.radians(az)); sy = -rr * math.cos(math.radians(az))
                A[f"{f}-{h}-{dn}"] = dict(dx=round(sx, 2), dy=round(sy, 2), z=z, tz=tz, lens=lens,
                                          indoor=abs(sx) <= 17 and sy <= 8 and z <= 13)
    for side, s in (("L", -1), ("R", 1)):
        for h, z in (("low", 4.4), ("eye", 5.8), ("high", 7.6)):
            for lens, back, nm in ((32, 5.0, "wide"), (42, 6.5, "mid"), (55, 8.0, "tight")):
                # subject at "on"; the other person stands 3.6 to the side (L = left of subject), turned to face
                # the subject; the camera sits just behind that person's shoulder
                A[f"OTS-{nm}-{h}-{side}"] = dict(dx=round(s * (3.6 + back), 2), dy=-2.4, z=z, tz=4.4, lens=lens, indoor=True)
    return A

ANGLES = build()

def cam_for(spec):
    a = ANGLES[spec["angle"]]; x, y = spec.get("on", [0, 0])
    return [[x + a["dx"], y + a["dy"], a["z"]], [x, y, a["tz"]], a["lens"]]

if __name__ == "__main__":
    json.dump(ANGLES, open("angles.json", "w"), indent=0); print(len(ANGLES), "angles,", sum(a["indoor"] for a in ANGLES.values()), "indoor-safe")
