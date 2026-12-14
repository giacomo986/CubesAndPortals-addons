# Death, who makes the pacts: a skeleton in a hooded black robe.
# Built like Pepe (pepe/people.py).
#
#   flatpak run --env=CNP_GAME="$CNP_GAME" org.blender.Blender --background --python "$PWD/morte/make_morte.py"
#
# The shapes and colours follow a model sheet that shows only the front: sides
# and back are made up here. Writes morte.gltf and morte_<n>.bin.
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "pepe"))
from people import *   # noqa: E402,F403
from faces import take   # noqa: E402

COLOURS = {
    "bone": "ddd2b4", "bone_dark": "b6a987", "bone_light": "ece4cc", "void": "08080a", "glow": "bfe9ff", "eye": "2f6488",
    "robe": "2b2b2d", "robe_dark": "1e1e20", "robe_light": "3a3a3d", "cowl": "333336", "cowl_dark": "252528", "cowl_light": "444448",
    "belt": "4a4947", "brown": "3a3532",
}


def robe(i, j, k):
    """Two folds down the front stand out from the rest."""
    a = abs(i + 0.5)
    return "cowl_light" if j > 0 and 3 < a - (46 - k) * 0.06 < 5.5 else "robe"


# The robe to the ground: no legs under it.
tube("skirt", robe, (0, 47), (0, 0, 17, 13.5), (0, 0, 10.4, 7.6), power=2.8, fold=(14, 0.04))
tube("skirt", robe, (0, 4), (0, 0, 19, 15), (0, 0, 17.4, 13.8), power=2.8, fold=(14, 0.06))
for k in range(3, 46):   # the two folds, a cube proud
    for s in (1, -1):
        x = mirror(round(3.7 + (46 - k) * 0.06), s)
        j = front(x, k, lambda v: v[0] == "skirt")
        dot("skirt", "cowl_light", (x, j + 1, k), (mirror(mirror(x, s) + 1, s), j + 1, k))
tube("spine", "robe", (47, 55), (0, 0, 10.4, 7.4), (0, 0, 11.2, 7.6))
tube("hips", "belt", (44, 47), (0, 0, 11.2, 8.4))
tube("chest", "robe", (55, 66), (0, 0, 11.4, 7.6), (0, 0, 11, 7))
# Sleeves that open wide over the bones of the hands.
two("upper_arm_", "robe", (49, 63), (16, 0, 4.6, 5.4), (15, 0, 4.4, 5.2))
two("upper_arm_", "robe", (63, 66), (14.4, 0, 4, 4.8), (12.5, 0, 3, 4))
two("forearm_", "robe", (33, 49), (18.5, -0.5, 6.6, 9), (16.2, 0, 4.8, 5.6), power=3)
for end in "RL":
    for c in [c for c, v in cubes.items() if v[0] == "forearm_" + end and c[2] < 37]:
        if all((c[0] + a, c[1] + b, c[2]) in cubes for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1))):
            if c[2] < 36:
                cubes[c] = None
            else:
                cubes[c] = ("forearm_" + end, "void")
    for c in [c for c, v in cubes.items() if v is None]:
        del cubes[c]
for s, end in ((1, "R"), (-1, "L")):
    def at(x):
        return mirror(x, s)
    for x in (16, 17):
        box("hand_" + end, "bone", (at(x), at(x) + 1), (-3, 4), (30, 34))            # the palm
        box("forearm_" + end, "bone_dark", (at(x), at(x) + 1), (-1, 1), (34, 37))   # the wrist
    for y, low in ((-3, 25), (-1, 23), (1, 23), (3, 24)):                              # the fingers
        box("hand_" + end, "bone", (at(17), at(17) + 1), (y, y + 1), (low, 30))
        paint("bone_dark", (at(17), y, low + 2), (at(17), y, low + 5))
    for c in ((16, 4, 32), (16, 5, 31), (16, 5, 30), (16, 5, 29), (16, 4, 31)):
        dot("hand_" + end, "bone", (at(c[0]), *c[1:]))
# The hood: hollow in front, black inside; a skull in the black.
tube("head", "cowl", (68, 90), (0, -0.5, 11.6, 9.6), (0, -0.5, 11, 9.6), power=2.8)
tube("head", "cowl", (90, 97), (0, -1, 10.8, 9.4), (0, -2.5, 5.5, 6), power=2.5)
for c in [c for c in cubes if cubes[c][0] == "head"]:
    inside = ((c[0] + 0.5) / 8.4) ** 2 + ((c[2] + 0.5 - 80) / 11.8) ** 2
    if inside < 1 and c[1] > -1:
        del cubes[c]
    elif inside < 1.5 and 0 <= c[1] < 8 or inside < 1 and c[1] == -1:
        paint("void", c)
FACE = 6
tube("head", "bone", (77, 89), (0, 0, 6.9, FACE + 1), (0, 0, 6, FACE), power=3.6, where=lambda i, j, k: j >= -1)
tube("head", "bone", (70, 77), (0, 0, 4, FACE), (0, 0, 5.2, FACE + 1), power=4, where=lambda i, j, k: j >= -1)
tube("neck", "bone_dark", (66, 71), (0, 0, 2, 2))
for s in (1, -1):
    for x in range(1, 6):
        for k in range(79, 84):
            if (x, k) in ((1, 79), (5, 83), (1, 83), (5, 79)):
                continue
            j = front(mirror(x, s), k, lambda v: v[1] == "bone")
            for d in range(2):
                cubes.pop((mirror(x, s), j - d, k), None)
            lit = x in (2, 3) and k in (80, 81)
            ring = 1 <= x <= 4 and 79 <= k <= 82
            paint("glow" if lit else "eye" if ring and x in (2, 3) or x == 4 and k in (80, 81) else "void", (mirror(x, s), j - 2, k))
    on_front("bone_light", *((mirror(x, s), 84) for x in range(1, 6)), *((mirror(x, s), 78) for x in (4, 5)), bones=("head",))
    on_front("bone_dark", *((mirror(5, s), k) for k in (75, 76)), *((mirror(4, s), k) for k in (71, 72)), bones=("head",))
for x, k in ((-1, 78), (0, 78), (-1, 77), (0, 77), (-2, 77), (1, 77), (-1, 79), (0, 79)):   # the nose
    j = front(x, k, lambda v: v[0] == "head")
    del cubes[x, j, k]
    paint("void", (x, j - 1, k))
for x in range(-4, 4):   # two rows of teeth
    on_front("void", (x, 73), bones=("head",))
    for k in (72, 74, 75):
        on_front("bone_dark" if x % 2 else "bone_light", (x, k), bones=("head",))
# The cowl over the shoulders, fastened off centre.
tube("chest", "cowl", (58, 69), (0, 0, 15.5, 10), (0, 0, 9, 9), power=2.8, fold=(8, 0.03),
     where=lambda i, j, k: k > 57 + abs(i + 0.5) * 0.25 and (i, j, k) not in cubes or cubes.get((i, j, k), ("",))[0] in ("chest", "upper_arm_R", "upper_arm_L"))
for x, k in ((2, 57), (3, 56), (4, 56), (4, 55), (5, 55), (5, 54), (6, 54)):   # its loose end
    j = front(x, k, lambda v: v[0] in ("chest", "spine"))
    box(cubes[x, j, k][0], "cowl", (x, x + 2), (j + 1, j + 2), (k, k + 2))
strands("robe", ("robe_dark", "robe_light"), ("skirt", "forearm_R", "forearm_L"))
stains("robe", "robe_dark", 24, 1.8)
stains("robe", "brown", 16, 1.5)
stains("cowl", "cowl_dark", 20, 1.7)
stains("cowl", "cowl_light", 16, 1.5)
stains("bone", "bone_dark", 5, 1.2)
take(HERE, "morte", cubes, COLOURS, 2.0 / (max(c[2] for c in cubes) + 1), skin="void", also=("glow", "eye"))   # worn instead (pepe/make_faces.py)
# The hourglass hangs from its right hand (make_hourglass.py): these clips hold
# it out, upright; the rest are the robot's.
make(HERE, "morte", 2.0, COLOURS, ("void", "glow", "eye"),
     clips=lambda rig: hold_upright(rig, ("idle", "walk", "run"), 0.5, 1.3))
