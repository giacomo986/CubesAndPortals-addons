# Lisandra, the cursed bride: a torn grey gown and a veil over black hair.
# Built like Pepe (pepe/people.py).
#
#   flatpak run --env=CNP_GAME="$CNP_GAME" org.blender.Blender --background --python "$PWD/lisandra/make_lisandra.py"
#
# The shapes and colours follow a model sheet that shows only the front: sides
# and back are made up here. Writes lisandra.gltf and lisandra_<n>.bin.
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "pepe"))
from people import *   # noqa: E402,F403
from faces import take   # noqa: E402

COLOURS = {
    "skin": "e0c4b6", "nose": "cfab9c", "shade": "b79b98", "mouth": "b98686", "lip": "a87078",
    "hair": "211f21", "hair_dark": "161516", "hair_light": "353236", "tip": "211f21",
    "white": "e9e7e6", "iris": "4d4a50", "pupil": "141216", "brow": "2a2527", "lash": "231e20", "glint": "fafafa",
    "gown": "474846", "gown_dark": "343533", "gown_light": "5a5b58", "over": "3b3c3b", "over_dark": "2b2c2c",
    "panel": "666762", "panel_dark": "54554f", "lace": "83847e", "void": "0d0d0e",
    "veil": "a3a6aa", "veil_dark": "868a90", "veil_light": "bcbec1", "boot": "1f1f20", "boot_dark": "141415",
}


def panel(i, j, k):
    """The gown's lighter front, widening to the ground."""
    a = abs(i + 0.5)
    w = 2.5 + (45 - k) * 0.17
    return "gown" if j < 0 or a > w + 1 else "lace" if a > w else "panel"


# The overskirt first, then the gown inside it, then what stands in the gown.
tube("skirt", "over", (19, 46), (0, -0.5, 15.5, 12.5), (0, 0, 8.4, 6.6), power=2.6, fold=(11, 0.05),
     where=lambda i, j, k: j < 0 or abs(i + 0.5) > 3 + (45 - k) * 0.25)
tube("skirt", panel, (6, 46), (0, 0, 15.5, 12.8), (0, 0, 7.2, 5.6), power=2.4, fold=(13, 0.045))
ragged("skirt", ("over",), 19, 9)
ragged("skirt", ("gown", "panel", "lace"), 6, 6)
for x, k in ((-4, 33), (-5, 32), (3, 27), (-2, 23), (4, 18), (-6, 15), (5, 12), (0, 36), (1, 14)):   # moth holes
    on_front("void", (x, k), (x + 1, k), (x, k + 1))
two("foot_", "boot_dark", (0, 1), (5, 2, 3.2, 6.2))
two("foot_", "boot", (1, 3), (5, 2, 3, 6))
two("foot_", "boot", (3, 5), (5, 0, 2.8, 4))
two("shin_", "boot", (5, 17), (5, 0, 2.6, 3))
# The bodice, bare shoulders, straps.
tube("hips", "over", (44, 47), (0, 0, 7.6, 6))
tube("spine", "gown", (47, 55), (0, 0, 6.6, 5.2), (0, 0.2, 7, 5.4))
tube("chest", "gown", (55, 61), (0, 0.4, 7.4, 5.6), (0, 0.6, 8.2, 6.2))
tube("chest", "skin", (61, 67), (0, 0, 8.6, 5), (0, 0, 5, 4), power=3)
tube("chest", "gown", (61, 63), (0, 0.4, 8.4, 5.8), where=lambda i, j, k: j < 0 or abs(i + 0.5) > 1.2 + (k - 61) * 2)
tube("neck", "skin", (66, 71), (0, 0, 2.8, 3))
for s in (1, -1):
    for k in range(62, 67):
        x = mirror(5, s)
        js = [c[1] for c in cubes if c[0] == x and c[2] == k and cubes[c][0] == "chest"]
        if js:
            dot("chest", "over", (x, max(js) + 1, k), (x, min(js) - 1, k))
    on_front("lace", *((mirror(x, s), 61 + x // 3) for x in range(0, 8)), bones=("chest",))
    on_front("over", *((mirror(3, s), k) for k in range(47, 60)), bones=("spine", "chest"))   # seams
    on_front("gown_light", *((mirror(0, s), k) for k in range(47, 60, 2)), bones=("spine", "chest"))   # lacing
# Off the shoulder, sleeves that open in torn lace.
two("upper_arm_", "skin", (61, 65), (10.8, 0, 2.6, 3.2), (9.8, 0, 1.8, 2.4), power=3)
two("upper_arm_", "over", (57, 62), (11.6, 0, 3.4, 4), (11, 0, 3.4, 4))
two("upper_arm_", "gown", (49, 57), (11.6, 0, 2.8, 3.2))
two("forearm_", "gown", (41, 49), (11.8, 0, 2.9, 3.2), (11.6, 0, 2.8, 3.2))
two("forearm_", "over", (34, 41), (12, 0, 4.2, 4.8), (11.8, 0, 3, 3.4))
for end in "RL":
    ragged("forearm_" + end, ("over",), 34, 4)
two("hand_", "skin", (27, 36), (12, 0.2, 1.9, 3))
for s in (1, -1):
    for y in (-2, 0):   # between the fingers
        for x in (10, 13):
            for k in (27, 28, 29):
                cubes.pop((mirror(x, s), y, k), None)
    both("hand_", "skin", (11, 13), (3, 5), (30, 33))
# Her face: tired, the brows lifted in the middle.
skull(rx=7.6)
for c in [c for c, v in cubes.items() if v[0] == "head" and abs(c[0] + 0.5) > 8]:
    del cubes[c]   # the ears are under the hair
eyes(sad=1, tired=True)
nose()
on_front("mouth", *((x, 73) for x in range(-2, 2)))
on_front("lip", *((x, 72) for x in (-1, 0)))
# The veil over the head and down the back; the hair inside it, long, parted.
VEIL = ("veil",)
tube("head", "veil", (70, 92), (0, -3.5, 12.4, 9), (0, -1.5, 10.2, 8.6), power=3.4,
     where=lambda i, j, k: j < 1 + (k - 84) * 0.8 if k > 84 else j < 1)
tube("head", "veil", (92, 94), (0, -1.5, 9, 7.6), power=3.2)
tube("veil", "veil", (40, 70), (0, -9, 13.5, 2), (0, -7.5, 12.4, 4.4), power=3.4, fold=(9, 0.05))
ragged("veil", VEIL, 40, 12)
tube("head", "hair", (70, 91), (0, -2.5, 9.6, 8), (0, -0.8, 9, 8.2), power=4,
     where=lambda i, j, k: (j < 4 or k > 84) and (k > 84 or j < -3 or abs(i + 0.5) > 7))
for s in (1, -1):   # parted in the middle, falling beside the face
    for x in range(0, 9):
        low = 89 - round(x * x * 0.09) if x < 7 else 72
        i = mirror(x, s)
        box("head", "hair", (i, i + 1), (5, 9 if x < 7 else 8), (low, 91))
    for x, low in ((7, 60), (8, 57), (9, 61)):   # two locks before the shoulders
        i = mirror(x, s)
        box("veil", "hair", (i, i + 1), (5, 8), (low, 72))
        box("head", "hair", (i, i + 1), (3, 8), (72, 85))
tube("veil", "hair", (50, 70), (0, -6.6, 6.5, 1.8), (0, -5.5, 8.4, 3), power=4)
rounded({"hair", "veil"}, 3)
strands("hair", ("hair_dark", "hair_light"), ("head", "veil"))
strands("veil", ("veil_dark", "veil_light"), ("head", "veil"))
strands("over", ("over_dark",), ("skirt",))
strands("gown", ("gown_dark", "gown_light"), ("skirt",))
strands("panel", ("panel_dark",), ("skirt",))
stains("gown", "gown_dark", 14, 1.8)
# The scythe stands upright in her right hand (make_scythe.py), so these clips
# carry it there; the rest are the robot's.
take(HERE, "lisandra", cubes, COLOURS, 1.70 / (max(c[2] for c in cubes) + 1), also=("lip",))   # worn instead (pepe/make_faces.py)
make(HERE, "lisandra", 1.70, COLOURS, ("shade", "lash", "glint", "brow", "lip", "void"),
     clips=lambda rig: hold_upright(rig, ("idle", "walk", "run"), -0.1, 1.15))
