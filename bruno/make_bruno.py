# Bruno, Pepe's big friend: a boy of twelve in a patched green jumper, with a
# contraption strapped to his left wrist. Built like Pepe (pepe/people.py).
#
#   flatpak run --env=CNP_GAME="$CNP_GAME" org.blender.Blender --background --python "$PWD/bruno/make_bruno.py"
#
# The shapes and colours follow a model sheet that shows only his front: his
# sides and back are made up here. Writes bruno.gltf and bruno_<n>.bin.
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "pepe"))
from people import *   # noqa: E402,F403
from faces import take   # noqa: E402

COLOURS = {
    "skin": "e6ab8b", "nose": "d8917a", "shade": "cf9277", "mouth": "7a4436", "blush": "dd9a80",
    "hair": "70472d", "hair_dark": "573522", "hair_light": "8a5b3a", "tip": "70472d",
    "white": "f2efe8", "iris": "4a2c1e", "pupil": "20130e", "brow": "553622", "lash": "4a2f22", "glint": "ffffff",
    "wool": "4f8257", "wool_light": "6b9a58", "wool_dark": "3d6a48", "rib": "bd8a2d", "rib_dark": "96691f",
    "patch": "a8955b", "stitch": "4d4630", "elbow": "6b4637",
    "cloth": "7f6f63", "cloth_dark": "695a50", "cloth_light": "918073", "knee": "7c5546", "turnup": "94867a",
    "wrap": "553a2d", "boot": "4e392d", "boot_dark": "3a2a21", "sole": "2c201a",
    "steel": "8c9094", "steel_dark": "64686c", "rust": "7b4f3b", "copper": "c46a3c", "screen": "63c4f2", "ray": "d8f5ff",
}


def ribbed(i, j, k):
    return "rib_dark" if (i + j) % 3 == 0 else "rib"


# Boots, trousers with a turn-up, a patch on each knee.
two("foot_", "sole", (0, 1), (7.5, 2, 5, 7.5))
two("foot_", "boot", (1, 3), (7.5, 2, 4.8, 7.2))
two("foot_", "boot", (3, 5), (7.5, 0.5, 4.5, 5.5))
two("shin_", "boot_dark", (5, 6), (7.5, -0.5, 4.8, 5))
two("shin_", "boot", (6, 9), (7.5, -0.5, 4.2, 4.5))
two("shin_", "turnup", (9, 12), (7.5, 0, 6, 6.2))
two("shin_", "cloth", (12, 21), (7.5, 0, 5.2, 5.5), (7.3, 0, 5.4, 5.8))
two("thigh_", "cloth", (21, 39), (7.2, 0, 5.5, 6), (6.6, 0, 6.2, 7))
tube("hips", "cloth", (37, 46), (0, 0, 12.2, 7.5))
for s in (1, -1):
    for x in range(3, 11):
        for k in range(18, 26):
            if (x, k) not in ((3, 18), (3, 25), (10, 18), (10, 25)):
                on_front("knee", (mirror(x, s), k))
    on_front("stitch", *((mirror(x, s), k) for x in (4, 6, 8) for k in (17, 26)), *((mirror(x, s), k) for x in (2, 11) for k in (19, 23)))
    on_front("cloth_dark", *((mirror(x, s), 41 - x // 4) for x in range(5, 11)))     # a pocket
    on_front("boot_dark", *((mirror(x, s), k) for x in (6, 7, 8) for k in (4, 6, 8)))   # laces
on_front("cloth_dark", *((0, k) for k in range(38, 42)))
# The jumper: wide, its ribbed hem over the trousers, a ribbed collar.
tube("hips", ribbed, (42, 45), (0, 0, 13.3, 8.6))
tube("spine", "wool", (45, 55), (0, 0.3, 14, 9.2), (0, 0.2, 13.4, 8.6))
tube("chest", "wool", (55, 64), (0, 0.2, 13.4, 8.6), (0, 0, 13, 8))
tube("chest", "wool", (64, 67), (0, 0, 12.5, 7.5), (0, 0, 9, 6.5))
tube("chest", ribbed, (66, 69), (0, 0, 6.5, 6.5), (0, 0, 6, 6))
tube("neck", "skin", (66, 71), (0, 0, 4.2, 4.2))
two("upper_arm_", "wool", (49, 62), (18.2, 0, 4.8, 5.4), (17.5, 0, 5, 5.8))
two("upper_arm_", "wool", (62, 67), (17.3, 0, 4.8, 5.8), (14.5, 0, 3.2, 4.8))
two("forearm_", "wool", (40, 49), (18.2, 0, 5, 5.4))
two("forearm_", ribbed, (37, 40), (18.2, 0, 4.2, 4.6))
two("hand_", "wrap", (32, 37), (18.2, 0, 3.4, 3.9))
two("hand_", "skin", (27, 32), (18.2, 0.3, 2.8, 3.8))
for s in (1, -1):
    for y in (-2, 0, 2):   # between the fingers
        for x in range(14, 22):
            for k in (27, 28, 29):
                if y != 0 or x < 17 or x > 19:
                    cubes.pop((mirror(x, s), y, k), None)
    both("hand_", "skin", (16, 18), (3, 6), (30, 33))
for c, v in list(cubes.items()):
    if v[0].startswith("forearm") and c[1] < -2 and 43 <= c[2] < 49 and v[1] == "wool":
        paint("elbow", c)
    if v[0].startswith("upper_arm") and c[1] < -2 and c[2] < 52:
        paint("elbow", c)
# Patches with their stitches.
for x0, k0, bones in ((-9, 59, ("chest",)), (-10, 47, ("spine",)), (4, 50, ("spine",))):
    on_front("patch", *((x, k) for x in range(x0, x0 + 4) for k in range(k0, k0 + 4)), bones=bones)
    on_front("stitch", *((x, k) for x in (x0, x0 + 2) for k in (k0 - 1, k0 + 4)),
             *((x, k) for x in (x0 - 1, x0 + 4) for k in (k0, k0 + 2)), bones=bones)
# The contraption on his left wrist: steel hoops on a rusty case, a lit
# screen facing out and up, copper wire round it.
tube("forearm_L", "rust", (38, 48), (-18.2, 0, 6, 6.4))
for k in (38, 42, 46):
    tube("forearm_L", "steel", (k, k + 2), (-18.2, 0, 6.8, 7.2))
box("forearm_L", "steel_dark", (-27, -24), (-4, 5), (39, 48))
for j in range(-3, 4):
    for k in range(40, 47):
        dot("forearm_L", "ray" if (j + k) % 5 == 0 or (j, k) in ((0, 43), (1, 43), (0, 44)) else "screen", (-27, j, k))
box("forearm_L", "steel_dark", (-22, -15), (7, 8), (40, 47))   # a second one, to be seen from ahead
for i in range(-21, -16):
    for k in range(41, 46):
        dot("forearm_L", "ray" if (i + k) % 4 == 0 else "screen", (i, 7, k))
wire = [(-14, 7, k) for k in range(38, 49)] + [(i, 7, 48) for i in range(-19, -14)] + [(-19, j, 48) for j in range(3, 7)]
wire += [(-23, 6, k) for k in range(37, 49)] + [(i, 6, 37) for i in range(-23, -17)]
dot("forearm_L", "copper", *wire)
# The head: a broad, worried face.
skull(rx=8.9)
eyes(sad=1)
nose()
on_front("mouth", *((x, 73) for x in range(-3, 3)))
on_front("shade", (-4, 72), (3, 72))
paint("blush", *((mirror(x, s), 7, k) for s in (1, -1) for x in (5, 6, 7) for k in (74, 75)))
# Hair: a cap, and locks every way, some over the brow.
tube("head", "hair", (84, 90), (0, -1.5, 10, 8.6), (0, -1.5, 9.5, 8.4), power=4)
tube("head", "hair", (90, 92), (0, -1, 8, 7.2), power=4)
tube("head", "hair", (74, 84), (0, -6.5, 9.6, 4), power=5)
both("head", "hair", (8, 10), (-4, 0), (80, 85))
for base, step, length in (
        ((-6, 6, 88), (-0.5, 0.7, -0.5), 4), ((-2, 7, 89), (-0.4, 0.6, -0.7), 5), ((2, 7, 89), (0.5, 0.6, -0.6), 5),
        ((6, 6, 89), (0.6, 0.6, -0.6), 5), ((0, 4, 91), (0.3, 0.8, 0.3), 4), ((-5, 3, 91), (-0.6, 0.5, 0.4), 4),
        ((5, 2, 91), (0.7, 0.4, 0.4), 4), ((0, -3, 92), (-0.5, -0.2, 0.5), 4), ((4, -4, 91), (0.5, -0.5, 0.4), 4),
        ((-9, 1, 87), (-0.8, 0.3, -0.4), 4), ((9, 1, 87), (0.8, 0.3, -0.4), 4), ((-9, -4, 84), (-0.7, -0.2, -0.6), 5),
        ((9, -4, 84), (0.7, -0.2, -0.6), 5), ((-5, -9, 87), (-0.3, -0.8, -0.3), 4), ((4, -9, 88), (0.3, -0.8, -0.2), 4),
        ((0, -9, 82), (0, -0.7, -0.6), 4), ((-6, -9, 78), (-0.3, -0.5, -0.9), 4), ((6, -9, 78), (0.3, -0.5, -0.9), 4),
        ((1, -9, 76), (0.1, -0.3, -0.9), 3)):
    tuft(base, step, length, 4)
rounded({"hair", "wool", "cloth", "boot"}, 3)
strands("hair", ("hair_dark", "hair_light"))
stains("wool", "wool_light", 24, 2.2)
stains("wool", "wool_dark", 24, 2.0)
stains("cloth", "cloth_dark", 20, 2.0)
stains("cloth", "cloth_light", 16, 1.8)
stains("boot", "boot_dark", 10, 1.6)
take(HERE, "bruno", cubes, COLOURS, 1.85 / (max(c[2] for c in cubes) + 1))   # worn instead (pepe/make_faces.py)
make(HERE, "bruno", 1.85, COLOURS, ("ray", "screen", "shade", "lash", "stitch", "glint", "brow"))
