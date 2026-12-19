# Captain Vela Morsalto: tricorn and long blue coat, an arm of brass, a leg of
# wood. Built like Pepe (pepe/people.py).
#
#   flatpak run --env=CNP_GAME="$CNP_GAME" org.blender.Blender --background --python "$PWD/vela/make_vela.py"
#
# The shapes and colours follow a model sheet that shows only the front: sides
# and back are made up here. Writes vela.gltf and vela_<n>.bin: her body, with no
# eyes, brows or mouth, which she wears (pepe/make_faces.py) so that they can change.
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "pepe"))
from people import *   # noqa: E402,F403
from faces import take   # noqa: E402

COLOURS = {
    "skin": "c08b6b", "nose": "ad7a5c", "shade": "a06f54", "mouth": "8f5a4a", "scar": "d8ab90",
    "hair": "2a211c", "hair_dark": "1b1512", "hair_light": "41342b", "tip": "2a211c", "band": "8a3a30",
    "white": "e6e0d6", "iris": "3c2a1e", "pupil": "120d0a", "brow": "1d1613", "lash": "2a1c16", "glint": "fafafa",
    "hat": "2b2826", "hat_dark": "1e1c1b", "hat_light": "3b3734", "feather": "8d8478", "feather_dark": "5f584f",
    "coat": "2f4a5c", "coat_dark": "223746", "coat_light": "3f5f70", "collar": "263c4c", "trim": "b08d57", "trim_dark": "86683c",
    "vest": "47635c", "shirt": "dccfb4", "shirt_dark": "c0b193", "sash": "cdbd97", "sash_dark": "ad9c78",
    "trousers": "4a3a2e", "trousers_dark": "382b22", "boot": "5d4130", "boot_dark": "432e22", "cuff": "77543c", "sole": "2c1f18",
    "belt": "6e4630", "belt_dark": "523322", "buckle": "b9b4a8", "iron": "6f7378", "iron_dark": "45484c",
    "brass": "a9793f", "brass_dark": "7c552b", "brass_light": "cfa05c", "steel": "8f969b", "void": "26221f",
    "wood": "9a7144", "wood_dark": "74522f", "wood_light": "b68a58", "gold": "d9a94a", "core": "58d4ff", "core_light": "c9f4ff",
}
W = ("spine", "chest")

# Her own leg: boot and folded cuff; the other ends at the knee, in a socket and a peg.
tube("foot_R", "sole", (0, 1), (6, 2, 3.6, 6.6))
tube("foot_R", "boot", (1, 4), (6, 2, 3.4, 6.4), (6, 1.4, 3.2, 5.4))
tube("foot_R", "boot", (4, 5), (6, 0, 3.2, 4.2))
tube("shin_R", "boot", (5, 16), (6, 0, 3.4, 4), (6, 0, 3.7, 4.4))
tube("shin_R", "cuff", (14, 21), (6, 0, 4.6, 5.4), (6, 0, 5.2, 6))
paint("belt_dark", *(c for c, v in cubes.items() if v[0] == "shin_R" and v[1] == "boot" and c[2] in (7, 11)))
on_front("buckle", *((x, k) for x in (4, 5, 6, 7) for k in (6, 7, 8) if k != 7 or x in (4, 7)), bones=("shin_R",))
tube("shin_L", "wood", (0, 2), (-6, 0, 2.6, 2.6))
tube("shin_L", "wood", (2, 14), (-6, 0, 1.8, 1.8), (-6, 0, 2.3, 2.3))
tube("shin_L", "iron", (13, 15), (-6, 0, 2.9, 2.9))
tube("shin_L", "wood", (15, 18), (-6, 0, 3.4, 3.6), (-6, 0, 4.2, 4.4))
tube("shin_L", "wood", (18, 21), (-6, 0, 4.8, 5.2))
paint("belt", *(c for c, v in cubes.items() if v[0] == "shin_L" and c[2] == 19))
two("thigh_", "trousers", (21, 39), (6, 0, 4.2, 4.8), (5.2, 0, 4.7, 5.2))
tube("hips", "trousers", (37, 46), (0, 0, 9, 5.4))
stains("trousers", "trousers_dark", 14, 1.8)

# The coat's tails: long, flared, open in front; gold along the opening and the hem.
def tails(k):
    return (10.4 + (45 - k) * 0.14, 7 + (45 - k) * 0.13)
def opening(k):
    return 5.4 + (45 - k) * 0.17
tube("skirt", "coat", (9, 46), (0, -0.5, *tails(9)), (0, 0, *tails(45)), power=3, fold=(9, 0.035),
     where=lambda i, j, k: j < 0 or abs(i + 0.5) > opening(k))
for c in [c for c in cubes if cubes[c][0] == "skirt"]:   # a shell: what is inside is left out
    i, j, k = c
    rx, ry = tails(k)
    if (abs((i + 0.5) / (rx - 2)) ** 3 + abs((j + 1) / (ry - 2)) ** 3) < 1 or (k < 30 and i in (-1, 0)):
        del cubes[c]
ragged("skirt", ("coat",), 9, 4)
for k in range(9, 45):
    for s in (1, -1):
        row = [c for c, v in cubes.items() if v[0] == "skirt" and c[2] == k and c[1] >= 1 and (c[0] >= 0) == (s > 0)]
        if row:
            edge = min(abs(c[0] + 0.5) for c in row)
            paint("trim", *(c for c in row if abs(c[0] + 0.5) < edge + 1))
            if k in (40, 36, 32, 28, 24):   # frogging, a button at its end
                on_front("trim", *((mirror(int(edge) + d, s), k) for d in (2, 3)), bones=("skirt",))
                on_front("gold", (mirror(int(edge) + 4, s), k), bones=("skirt",))
low = {}
for c, v in cubes.items():
    if v[0] == "skirt":
        low[c[:2]] = min(low.get(c[:2], 99), c[2])
paint("trim_dark", *((i, j, k) for (i, j), k in low.items() if k < 16))

# Waistcoat, shirt, coat.
tube("spine", "vest", (45, 55), (0, 0, 8.4, 5.8), (0, 0.2, 8.8, 6))
tube("chest", "vest", (55, 66), (0, 0.4, 9.2, 6.2), (0, 0, 7, 5))
tube("spine", "coat", (45, 55), (0, -0.2, 9.4, 6.6), (0, 0, 9.8, 6.8), where=lambda i, j, k: j < 2 or abs(i + 0.5) > 5 - (k - 45) * 0.1)
tube("chest", "coat", (55, 63), (0, 0.2, 10, 7), (0, 0.2, 10.4, 7), where=lambda i, j, k: j < 2 or abs(i + 0.5) > 4.2)
tube("chest", "coat", (63, 67), (0, 0, 10.4, 6.6), (0, 0, 6.6, 5), where=lambda i, j, k: j < 2 or abs(i + 0.5) > 3.4)
for k in range(54, 68):   # the shirt open at the throat
    w = (k - 53) * 0.32
    for x in range(-5, 5):
        if abs(x + 0.5) < w + 1.4:
            on_front("skin" if abs(x + 0.5) < w - 0.8 else "shirt", (x, k), bones=W)
tube("neck", "skin", (65, 71), (0, 0, 3, 3.2))
for s in (1, -1):
    for k in range(45, 66):
        a = 5 - (k - 45) * 0.1 if k < 55 else 4.2 if k < 63 else 3.4
        on_front("trim", (mirror(int(a + 0.5), s), k), bones=W)
        if k in (48, 52, 56, 60):
            on_front("trim", *((mirror(int(a + 0.5) + d, s), k) for d in (1, 2)), bones=W)
            on_front("gold", (mirror(int(a + 0.5) + 3, s), k), bones=W)
    paint("trim_dark", *(c for c, v in cubes.items() if v == ("chest", "coat") and c[2] == 65 and abs(c[0] + 0.5) > 5))
# The collar, stood up, open in front.
tube("chest", "collar", (65, 71), (0, -0.6, 6.4, 5.6), (0, -1, 7.4, 6.4),
     where=lambda i, j, k: ((i + 0.5) / 4.6) ** 2 + ((j + 0.8) / 4.2) ** 2 > 1 and (j < 2 or abs(i + 0.5) > 3.5))
paint("trim", *(c for c, v in cubes.items() if v == ("chest", "collar") and c[2] == 70))

# Belt, sash with its ends hanging on her left, the bandolier from her right shoulder.
tube("hips", "sash", (44, 47), (0, 0.2, 10.2, 7.4))
tube("hips", "belt", (40, 43), (0, 0.2, 10.8, 7.8), (0, 0.2, 10.6, 7.6))
for n in range(16):
    x = -2 - n // 5
    box("hips" if n < 5 else "skirt", "sash" if n % 5 else "sash_dark", (x - 2, x + 1), (7, 9), (44 - n - 1, 44 - n))
    if n < 12:
        box("hips" if n < 5 else "skirt", "sash_dark" if n % 4 else "sash", (x - 4, x - 2), (7, 8), (43 - n, 44 - n))
box("hips", "buckle", (-2, 3), (8, 9), (39, 44))
box("hips", "belt_dark", (-1, 2), (8, 9), (40, 43))
box("hips", "buckle", (0, 1), (8, 9), (40, 43))
for k in range(43, 67):   # across the chest and, the same, across the back
    x = round(8 - (66 - k) * 0.72)
    for d in range(-2, 2):
        for sgn in (1, -1):
            js = [c[1] for c, v in cubes.items() if c[0] == x + d and c[2] == k and v[0] in ("chest", "spine", "hips")]
            if js:
                j = max(js) + 1 if sgn > 0 else min(js) - 1
                bone = cubes[x + d, j - sgn, k][0]
                cubes[x + d, j, k] = (bone, "belt_dark" if d in (-2, 1) else "belt")
for x, k in ((2, 60), (3, 60), (4, 60), (5, 60), (2, 56), (3, 56), (4, 56), (5, 56), (2, 57), (2, 58), (2, 59), (5, 57), (5, 58), (5, 59)):
    j = front(x, k)
    dot(cubes[x, j, k][0], "buckle", (x, j + 1, k))

# The pistol on her right, butt up; the sabre on her left, its scabbard behind.
for n in range(13):
    box("hips", "iron" if n < 8 else "wood_dark", (11, 13), (5 - n // 6, 7 - n // 6), (32 + n, 33 + n))
box("hips", "brass_light", (11, 13), (5, 7), (31, 33))
box("hips", "wood", (11, 13), (5, 8), (43, 46))
box("hips", "wood", (11, 13), (6, 9), (46, 49))
box("hips", "gold", (11, 13), (6, 9), (49, 50))
box("hips", "iron_dark", (11, 13), (6, 8), (41, 43))
for n in range(26):
    y, k = 4 - n, 41 - round(n * 0.62 + n * n * 0.008)
    box("hips", "gold" if n in (0, 1, 13, 24, 25) else "belt_dark", (-14, -12), (y, y + 1), (k - 1, k + 2))
for n in range(8):
    box("hips", "belt" if n % 2 else "gold", (-14, -12), (5 + n, 6 + n), (42 + n // 2, 44 + n // 2))
box("hips", "gold", (-15, -11), (5, 6), (39, 47))
box("hips", "gold", (-14, -12), (12, 14), (41, 49))
for n in range(8):   # the guard's bow
    box("hips", "gold", (-14, -12), (6 + n, 7 + n), (39 + n // 3, 41 + n // 3))

# Her left arm: the coat's sleeve, a deep cuff, lace, a hand.
tube("upper_arm_L", "coat", (49, 62), (-13, 0, 3.1, 3.9), (-12.9, 0, 3.4, 4.3))
tube("upper_arm_L", "coat", (62, 66), (-12.6, 0, 3.3, 4.3), (-11.4, 0, 2.4, 3.6))
tube("forearm_L", "coat", (43, 49), (-13, 0, 3.2, 3.9))
tube("forearm_L", "coat_dark", (37, 44), (-13, 0, 4.3, 5), (-13, 0, 4.1, 4.8))
paint("trim", *(c for c, v in cubes.items() if v[0] == "forearm_L" and c[2] in (37, 43) and open_axes(c)))
on_front("gold", (-12, 40), (-15, 40), bones=("forearm_L",))
paint("gold", *((min(c[0] for c in cubes if cubes[c][0] == "forearm_L" and c[2] == 40), y, 40) for y in (-2, 1)))
tube("forearm_L", "shirt", (35, 37), (-13, 0, 3.6, 4.3), fold=(9, 0.12))
tube("hand_L", "skin", (27, 35), (-13, 0.3, 2.1, 3.3))
for y in (-2, 0, 2):
    for k in (27, 28, 29):
        for x in (-16, -15, -12, -11):
            cubes.pop((x, y, k), None)
box("hand_L", "skin", (-14, -12), (3, 5), (30, 33))

# The other is brass and steel: rods inside, plates outside, a blue core at the shoulder.
tube("upper_arm_R", "steel", (49, 62), (14, 0, 1.7, 1.9))
tube("upper_arm_R", "brass", (60, 67), (14, 0, 3.6, 4.8), (13.6, 0, 2.8, 3.8), power=2.6)
tube("upper_arm_R", "brass_dark", (59, 61), (14, 0, 4, 5), power=2.6)
for x in range(10, 18):   # the gear on its front, the core in the gear; another outside
    for k in range(59, 68):
        r, a = math.hypot(x - 13.5, k - 63), math.atan2(k - 63, x - 13.5)
        if r < 3.3 + 0.8 * (math.cos(8 * a) > 0):
            box("upper_arm_R", "core_light" if r < 0.8 else "core" if r < 1.9 else "steel", (x, x + 1), (4, 6), (k, k + 1))
for y in range(-5, 5):
    for k in range(59, 68):
        r, a = math.hypot(y + 0.5, k - 63), math.atan2(k - 63, y + 0.5)
        if r < 3.3 + 0.8 * (math.cos(8 * a) > 0):
            box("upper_arm_R", "core" if r < 1.9 else "steel", (17, 19), (y, y + 1), (k, k + 1))
for a, b, c, rx, ry in ((53, 58, "brass", 3.2, 3.8), (50, 52, "brass_dark", 2.8, 3.2)):
    tube("upper_arm_R", c, (a, b), (14, 0, rx, ry), power=8)
box("upper_arm_R", "void", (12, 16), (3, 4), (54, 57))
box("upper_arm_R", "steel", (13, 15), (3, 4), (53, 58))
tube("forearm_R", "steel", (35, 49), (14, 0, 1.6, 1.8))
tube("forearm_R", "brass_dark", (46, 50), (14, 0, 2.6, 3.4), power=2.4)   # the elbow's drum
paint("core", (13, 3, 47), (14, 3, 47), (13, 3, 48), (14, 3, 48))
for x, y in ((11, 0), (16, 0), (13, -4), (13, 3)):   # pistons from elbow to wrist
    box("forearm_R", "iron", (x, x + 1), (y, y + 1), (36, 47))
tube("forearm_R", "brass", (39, 45), (14, 0, 3.6, 4.2), (14, 0, 3.2, 3.8), power=8)
box("forearm_R", "void", (12, 16), (4, 5), (40, 43))
box("forearm_R", "steel", (12, 16), (4, 5), (41, 42))
tube("forearm_R", "brass_light", (35, 37), (14, 0, 3, 3.6))
tube("hand_R", "brass", (30, 35), (14, 0.3, 2.3, 3.5), power=8)
for y in (-3, -1, 1, 3):
    box("hand_R", "brass", (12, 16), (y, y + 1), (26, 30))
    box("hand_R", "iron_dark", (12, 16), (y, y + 1), (28, 29))
    box("hand_R", "iron_dark", (13, 15), (y - 1, y + 1), (29, 31))
box("hand_R", "brass_light", (12, 15), (4, 6), (30, 33))

# Her face: hard, the brows drawn down, a scar through the left one.
skull(rx=7.7)
for c in [c for c, v in cubes.items() if v[0] == "head" and abs(c[0] + 0.5) > 8]:
    del cubes[c]   # the ears are under the hair
eyes(sad=-1, tired=True)
nose()
on_front("mouth", *((x, 73) for x in range(-2, 2)), bones=("head",))
on_front("shade", (-3, 72), (2, 72), (-1, 71), (0, 71), bones=("head",))
paint("scar", *((x, 7, k) for x, k in ((-7, 82), (-6, 76), (-6, 75), (-5, 74), (-5, 73))))
# Dark locks to the shoulders, a red band, the tricorn over them.
tube("head", "hair", (70, 88), (0, -3, 9.6, 7.4), (0, -1.6, 9, 8), power=4, where=lambda i, j, k: j < -2 or abs(i + 0.5) > 7.4)
tube("veil", "hair", (56, 70), (0, -6.6, 8.6, 2.2), (0, -5, 9.6, 4.4), power=4)
for s in (1, -1):
    for x, y, end in ((8, 3, 64), (9, 1, 60), (9, 4, 67), (10, -1, 58), (10, -4, 61), (8, 5, 70)):
        i = mirror(x, s)
        sway = 0
        for k in range(87, end + (s < 0) * 2, -1):
            if k % 4 == 0:
                sway = rng.choice((0, 0, 1))
            box("head" if k > 69 else "veil", "hair", (i + sway * s, i + sway * s + 1), (y, y + 2), (k, k + 1))
for s in (1, -1):   # a few hairs over the brow
    for x, low in ((6, 82), (7, 78), (4, 85)):
        box("head", "hair", (mirror(x, s), mirror(x, s) + 1), (8, 9), (low, 88))
ragged("veil", ("hair",), 56, 6)
tube("head", "band", (86, 88), (0, 0, 8.6, 8.8), power=5)
rounded({"hair"}, 3)
strands("hair", ("hair_dark", "hair_light"), ("head", "veil"))


def corner(a):
    """1 at the hat's three points (ahead and either side behind), 0 between."""
    return 0.5 + 0.5 * math.cos(3 * (a - math.pi / 2))


tube("head", "hat", (88, 97), (0, -0.5, 9, 8.8), (0, -0.5, 7.6, 7.4), power=2.8)
for i in range(-21, 21):
    for j in range(-21, 21):
        x, y = i + 0.5, j + 1
        r, a = math.hypot(x, y), math.atan2(y, x)
        edge = 12 + 6.5 * corner(a) ** 1.6
        if r > edge:
            continue
        box("head", "hat", (i, i + 1), (j, j + 1), (88, 90))
        if r > edge - 2:   # the brim turned up, lowest at the points
            top = 90 + round(8.5 * (1 - corner(a)) ** 0.8)
            box("head", "hat", (i, i + 1), (j, j + 1), (90, top))
            cubes[i, j, top] = ("head", "trim")
stains("hat", "hat_dark", 22, 2)
stains("hat", "hat_light", 14, 1.6)
for x, k in ((6, 93), (7, 92), (6, 91), (-8, 94), (-7, 93)):
    on_front("trim_dark", (x, k), bones=("head",))
# The feather at her right, blown back.
spine = []
for n in range(60):
    t = n / 59
    at = (8 + round(13 * t), -2 - round(6 * t), 91 + round(17 * math.sin(t * 2)))
    wide = round(3 * math.sin(min(1, t * 0.85 + 0.12) * math.pi))
    for d in range(-wide, wide + 1):
        box("head", "feather", (at[0], at[0] + 1), (at[1], at[1] + 2), (at[2] + d, at[2] + d + 1))
    spine.append(at)
for at in spine:
    box("head", "feather_dark", (at[0], at[0] + 1), (at[1], at[1] + 2), (at[2], at[2] + 1))
for c in [c for c, v in cubes.items() if v[1] == "feather" and (c[0] + c[2]) % 5 == 0 and c[0] > 13]:
    del cubes[c]   # its barbs

strands("coat", ("coat_dark", "coat_light"), ("skirt",))
stains("coat", "coat_dark", 18, 1.8)
stains("coat", "coat_light", 18, 1.6)
strands("wood", ("wood_dark", "wood_light"), ("shin_L",))
stains("boot", "boot_dark", 10, 1.6)


def helm(t):   # both hands on the wheel, easing it one way and back, her eyes on the bow
    turn = math.sin(t * 2 * math.pi)
    keys = {"chest": {"r": (0.05, 0, 0.05 * turn)}, "head": {"r": (-0.04, 0.1 * math.sin(t * 2 * math.pi - 0.6), 0)},
            "thigh_L": {"r": (0.08, 0, 0.06)}, "thigh_R": {"r": (-0.08, 0, -0.06)}}
    for side, s in (("R", 1), ("L", -1)):
        keys["upper_arm_" + side] = {"r": (0.8 + 0.16 * s * turn, 0, 0)}
        keys["forearm_" + side] = {"r": (1.0 - 0.1 * s * turn, 0, 0)}
    return keys


def point(t):   # at the stern as her ship comes through: the brass arm out ahead, showing the way
    wind = math.sin(t * 2 * math.pi)
    keys = {"chest": {"r": (0.1, -0.12, 0.02 * wind)}, "head": {"r": (-0.1, -0.1, 0)},
            "upper_arm_R": {"r": (1.6 + 0.03 * wind, 0, -0.45)}, "forearm_R": {"r": (0.05, 0, 0)},
            "upper_arm_L": {"r": (-0.15, 0, 0.7)}, "forearm_L": {"r": (1.2, 0, 0)},
            "thigh_L": {"r": (0.45, 0, 0.1)}, "shin_L": {"r": (-0.25, 0, 0)},
            "thigh_R": {"r": (-0.2, 0, -0.1)}, "shin_R": {"r": (0.05, 0, 0)}}
    return keys


def clips(rig):
    p.game.clip(rig, "helm", 4.0, [(n / 16, helm(n / 16)) for n in range(17)])
    p.game.clip(rig, "point", 2.5, [(n / 16, point(n / 16)) for n in range(17)])


p.MOMENTS = (("point", 0.0), ("helm", 0.0), ("helm", 0.25), ("walk", 0.25))
TOP = max(c[2] for c in cubes) + 1
take(HERE, "vela", cubes, COLOURS, 1.75 / 92)
make(HERE, "vela", 1.75 * TOP / 92, COLOURS,   # 1.75 m without the hat
     ("shade", "lash", "glint", "brow", "core", "core_light", "gold", "scar", "buckle", "void",
      "hair", "hair_dark", "hair_light", "hat", "hat_dark", "hat_light", "belt", "belt_dark", "trim", "steel"), clips=clips)   # one shade each: fewer faces
