# The Morsalto, Captain Vela's flying ship: a patched galleon with brass
# propellers and two engines of blue portal crystal under the keel.
#
#   flatpak run --env=CNP_GAME="$CNP_GAME" org.blender.Blender --background --python "$PWD/morsalto/make_morsalto.py"
#
# Cubes of a quarter of a block, after two concept pictures. Writes two models
# with one origin, under the middle of the keel: morsalto.gltf (the hull, with
# the propellers on bones of their own that turn in every clip) and
# morsalto_rig.gltf (masts, sails, ropes), each within the 65535 corners the
# game can at its top, DECK cubes up. Moved here, a mast, the helm or the rail is moved
# in init.luau's SOLID too.
import json
import math
import os
import sys

from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "pepe"))
from people import *   # noqa: E402,F403
import people   # noqa: E402

p, bpy, fine = people.p, people.bpy, people.fine
SIZE = 0.25   # metres a cube
DECK = 16     # the deck's height: the top of the box, 4 m
COLOURS = {
    "plank_0": "7d5433", "plank_1": "6d472a", "plank_2": "8b5f3b", "low_0": "4d3322", "low_1": "432c1d", "low_2": "583b28",
    "deck_0": "a27a4c", "deck_1": "94704a", "deck_2": "ad8657", "beam": "4a301e", "rail": "5e3e26", "gold": "c99a3f",
    "port": "1d1715", "lid": "7c3129", "iron": "4b4f54", "iron_light": "71777d", "patch": "7b7f80", "brass": "b5853c",
    "brass_dark": "80592a", "core": "45c8ff", "core_light": "b9f0ff", "roof": "74352a", "roof_dark": "5f2a22",
    "glass": "ffd36b", "door": "3c2719", "bone": "e6dfcb", "bone_dark": "b9b09a", "lamp": "ffc04d",
    "mast": "5a3b25", "yard": "46301f", "rope": "a98f5f", "sail_0": "ddd0b2", "sail_1": "d2c3a3", "sail_2": "e6dbc1",
    "sew_0": "a8694f", "sew_1": "8f8a78", "sew_2": "b79a5c", "sew_3": "6f8784", "black": "1f1e20",
}


def lerp(a, b, t):
    return a + (b - a) * t


def wide(y, z):
    """Half the hull's width at `y` along it and `z` up: 0 where there is none."""
    ahead, aft = clamp((y - 16) / 36), clamp((-36 - y) / 16)
    keel = 15 * ahead ** 2.2 + 9 * aft ** 1.3
    if z < keel:
        return 0
    side = 13.4 * (1 - ahead ** 2.1) ** 0.75 * (1 - 0.14 * aft)
    return side * min(1.0, 0.42 + 0.58 * ((z - keel) / 10) ** 0.6) if z < DECK else side


def rim(y):
    """The bulwark's top, rising to both ends."""
    return DECK + 4 + round(5 * clamp((y - 22) / 28) ** 1.4 + 4 * clamp((-26 - y) / 12))


def plank(y, z, kind):
    return f"{kind}_{(z * 7 + ((y + z * 5) // 11) * 5) % 3}"


def line(colour, a, b, bone="root", thick=0):
    """A bar of cubes from a to b, every step touching the last by a face."""
    n = int(max(abs(v - w) for v, w in zip(a, b)) * 2) + 1
    last = None
    for m in range(n + 1):
        at = [round(lerp(v, w, m / n)) for v, w in zip(a, b)]
        if last:
            for d in range(3):   # by a face, one way at a time
                last[d] = at[d]
                box(bone, colour, *((v - thick, v + 1 + thick) for v in last))
        last = at


def hull():
    for y in range(-52, 52):
        for z in range(0, rim(y)):
            w = wide(y, z)
            if w < 0.5:
                continue
            for i in range(-15, 15):
                a = abs(i + 0.5)
                if a >= w:
                    continue
                inner = min(wide(y + 1, z), wide(y - 1, z), wide(y, z - 1) if z else 0, w)
                if a < inner - 1.2 and z != DECK - 1:
                    continue
                if z == DECK - 1 and a < w - 1.2:
                    colour = f"deck_{(abs(i) // 2 + (y + i // 2 * 5) // 13) % 3}"
                elif z in (DECK - 4, rim(y) - 1):
                    colour = "gold" if z == DECK - 4 else "rail"
                elif z in (4, DECK - 1):
                    colour = "beam"
                else:
                    colour = plank(y, z, "low" if z < 5 else "plank")
                cubes[i, y, z] = ("root", colour)
    # Stem and keel, the rudder.
    for y in range(-44, 52):
        z = next((z for z in range(0, 30) if wide(y, z) > 0), None)
        if z is not None:
            box("root", "beam", (-1, 1), (y, y + 1), (z - 2, z + 1))
    box("root", "beam", (-1, 1), (-54, -50), (2, 14))
    box("root", "iron", (-1, 1), (-54, -49), (9, 10))
    # Tin and odd boards over old holes.
    for s, y, z, l, h in ((1, 26, 8, 6, 4), (1, -30, 10, 5, 3), (-1, 14, 9, 7, 3), (-1, -24, 6, 5, 4), (1, 2, 5, 5, 3), (-1, 33, 11, 4, 4)):
        for yy in range(y, y + l):
            for zz in range(z, z + h):
                side = [c for c in cubes if c[1] == yy and c[2] == zz and (c[0] >= 0) == (s > 0)]
                if side:
                    paint("patch", max(side, key=lambda c: abs(c[0] + 0.5)))
    # Five guns a side behind red lids.
    for y in (-27, -16, -5, 6, 17):
        for s in (1, -1):
            x = int(wide(y, 9))
            for yy in range(y - 1, y + 3):
                box("root", "port", *[sorted((mirror(x - 2, s), mirror(x, s) + 1))], (yy, yy + 1), (7, 11))
            for xx in range(x - 1, x + 4):
                box("root", "iron", (mirror(xx, s), mirror(xx, s) + 1), (y, y + 2), (8, 10))
            box("root", "iron_light", (mirror(x + 4, s), mirror(x + 4, s) + 1), (y - 1, y + 3), (7, 11))
            paint("port", *((mirror(x + 4, s), yy, z) for yy in (y, y + 1) for z in (8, 9)))
            for xx in (x, x + 1, x + 2):
                box("root", "lid", (mirror(xx, s), mirror(xx, s) + 1), (y - 1, y + 3), (11, 12))
    # The rail's posts.
    for y in range(-34, 40):
        top = rim(y)
        for s in (1, -1):
            x = int(wide(y, top - 1) - 0.01)
            if y % 4 < 2 and DECK + 1 < top - 1:
                for z in range(DECK + 1, top - 1):
                    for xx in (x, x - 1):
                        cubes.pop((mirror(xx, s), y, z), None)
    # A hatch, the helm, barrels.
    box("root", "beam", (-4, 4), (6, 14), (DECK, DECK + 1))
    box("root", "port", (-3, 3), (7, 13), (DECK, DECK + 1))
    for n in (-2, 0, 2):
        box("root", "beam", (n, n + 1), (7, 13), (DECK, DECK + 1))
    box("root", "beam", (-1, 1), (-21, -19), (DECK, DECK + 5))
    for a in range(48):
        box("root", "rail", *((v, v + 1) for v in (round(3 * math.cos(a / 48 * math.tau) - 0.5),)), (-19, -18),
            (DECK + 5 + round(3 * math.sin(a / 48 * math.tau)), DECK + 6 + round(3 * math.sin(a / 48 * math.tau))))
    box("root", "rail", (-4, 4), (-19, -18), (DECK + 5, DECK + 6))
    box("root", "rail", (-1, 1), (-19, -18), (DECK + 1, DECK + 10))
    for x, y in ((8, 26), (-10, 22), (-10, -18)):
        tube("root", "plank_2", (DECK, DECK + 5), (x + 1, y + 1, 1.9, 1.9), power=2.4)
        paint("iron", *(c for c in cubes if c[2] in (DECK + 1, DECK + 3) and abs(c[0] - x) < 4 and abs(c[1] - y) < 4
                        and cubes[c][1] == "plank_2"))


def cabin():
    """Astern of the box people stand on: the captain's, with lit windows, a deck over it."""
    for y in range(-54, -37):
        out = clamp((-44 - y) / 8)
        for z in range(DECK - round(3 * out), DECK + 13):
            for i in range(-12, 12):
                edge = abs(i + 0.5) > 11 or y in (-54, -38) or z in (DECK + 12,) or z == DECK - round(3 * out)
                if edge:
                    cubes[i, y, z] = ("root", "beam" if abs(i + 0.5) > 11 and y in (-54, -38) else plank(y + i, z, "plank"))
    for s in (1, -1):   # windows on both sides and astern
        for y in (-51, -46):
            for yy in range(y, y + 3):
                for z in range(DECK + 4, DECK + 9):
                    paint("gold" if z in (DECK + 4, DECK + 8) else "glass", (mirror(11, s), yy, z))
        for x in (1, 5, 8):
            for xx in range(x, x + 3 - (x == 8)):
                for z in range(DECK + 3, DECK + 9):
                    paint("gold" if z in (DECK + 3, DECK + 8) or xx == x + 2 else "glass", (mirror(xx, s), -54, z))
    box("root", "door", (-3, 3), (-38, -37), (DECK, DECK + 9))
    box("root", "gold", (1, 2), (-37, -36), (DECK + 4, DECK + 5))
    box("root", "gold", (-4, 4), (-38, -37), (DECK + 9, DECK + 10))
    for n in range(4):   # a red awning of tiles under the poop's edge
        for i in range(-13 - (n < 2), 13 + (n < 2)):
            for y in (-58 + n, -34 - n):
                box("root", "roof" if i // 2 % 2 else "roof_dark", (i, i + 1), (y, y + 1), (DECK + 9 + n, DECK + 11 + n))
    box("root", "deck_0", (-12, 12), (-55, -37), (DECK + 13, DECK + 14))
    for i in range(-12, 12):
        for y in range(-55, -37):
            if i in (-12, 11) or y in (-55, -38):
                if (i + y) % 3 == 0:
                    box("root", "rail", (i, i + 1), (y, y + 1), (DECK + 14, DECK + 17))
                box("root", "rail", (i, i + 1), (y, y + 1), (DECK + 17, DECK + 18))
    box("root", "gold", (-13, -11), (-56, -54), (DECK - 2, DECK + 13))
    box("root", "gold", (11, 13), (-56, -54), (DECK - 2, DECK + 13))
    # The lantern.
    box("root", "iron", (-1, 1), (-56, -54), (DECK + 13, DECK + 24))
    box("root", "brass", (-3, 3), (-58, -52), (DECK + 24, DECK + 25))
    box("root", "lamp", (-2, 2), (-57, -53), (DECK + 25, DECK + 30))
    for i, y in ((-3, -58), (2, -58), (-3, -53), (2, -53)):
        box("root", "brass", (i, i + 1), (y, y + 1), (DECK + 25, DECK + 30))
    box("root", "brass", (-3, 3), (-58, -52), (DECK + 30, DECK + 31))
    box("root", "brass", (-1, 1), (-56, -54), (DECK + 31, DECK + 33))


def bow():
    """The skull she is known by, gold rails back to the hull, the anchors."""
    for x in range(-6, 6):
        for y in range(50, 61):
            for z in range(13, 25):
                a = (abs(x + 0.5) / 5.6) ** 2.6 + (abs(y - 55) / 5.4) ** 2.6 + (abs(z - 19.5) / 5.4) ** 2.6
                if a < 1:
                    cubes[x, y, z] = ("root", "bone")
    box("root", "bone", (-4, 4), (52, 60), (10, 15))
    for x in (-4, -2, 0, 2):
        box("root", "bone_dark", (x, x + 1), (59, 60), (10, 14))
    box("root", "port", (-4, 4), (59, 60), (12, 13))
    for s in (1, -1):
        for x in (1, 2, 3):
            for z in (17, 18, 19, 20):
                for y in range(56, 62):
                    cubes.pop((mirror(x, s), y, z), None)
                if (x, z) not in ((1, 20), (3, 17)):
                    box("root", "port", (mirror(x, s), mirror(x, s) + 1), (55, 56), (z, z + 1))
        box("root", "core", (mirror(2, s), mirror(2, s) + 1), (56, 57), (18, 20))
        line("gold", (mirror(4, s), 53, 22), (mirror(11, s), 34, 21))
        line("gold", (mirror(4, s), 53, 15), (mirror(11, s), 34, 14))
        for t in (0.25, 0.5, 0.75):
            a = [round(lerp(v, w, t)) for v, w in zip((mirror(4, s), 53, 15), (mirror(11, s), 34, 14))]
            line("gold", a, (a[0], a[1], a[2] + 7))
        x = int(wide(30, 12)) + 1   # an anchor
        box("root", "gold", *[(mirror(x, s), mirror(x, s) + 1)], (30, 32), (6, 17))
        box("root", "gold", *[(mirror(x, s), mirror(x, s) + 1)], (27, 35), (14, 15))
        box("root", "gold", *[(mirror(x, s), mirror(x, s) + 1)], (27, 35), (6, 8))
        box("root", "gold", *[(mirror(x, s), mirror(x, s) + 1)], (26, 28), (7, 10))
        box("root", "gold", *[(mirror(x, s), mirror(x, s) + 1)], (34, 36), (7, 10))
    box("root", "port", (-1, 1), (60, 61), (15, 17))


def engines():
    for s in (1, -1):
        for y in range(-24, 16):
            end = 1 if y < -19 else 0.6 + (16 - y) / 12 if y > 8 else 1
            r = (4.6 if y % 9 < 2 and -19 < y < 8 else 4) * min(1, end)
            for x in range(1, 13):
                for z in range(-11, 0):
                    d = math.hypot(x + 0.5 - 7, z + 0.5 + 5.5)
                    if d < r and (d > r - 1.6 or y in (-21, -24, 15) or y > 7):
                        colour = ("core_light" if d < 1.6 else "core") if y > 7 or y == -21 else "brass" if y % 9 < 2 else \
                            "core" if y % 9 in (5, 6) and (z % 3 == 0) else "iron_light" if y % 9 in (3, 8) else "iron"
                        cubes[mirror(x, s), y, z] = ("root", colour)
        for y in (-14, 3):
            box("root", "brass_dark", (min(mirror(6, s), mirror(8, s)), max(mirror(6, s), mirror(8, s)) + 1),
                (y, y + 4), (-3, 3))
        for n in range(7):   # what they push out, in tongues
            r = 3.2 - n * 0.4
            for x in range(1, 13):
                for z in range(-11, 0):
                    if math.hypot(x + 0.5 - 7, z + 0.5 + 5.5) < r:
                        cubes[mirror(x, s), -25 - n, z] = ("root", "core_light" if n < 2 else "core")


PROPS = {   # bone: hub (x, y, z), the blades' length
    "prop_R": (21, -33, 7, 8), "prop_L": (-22, -33, 7, 8), "prop_AR": (7, -57, 8, 6), "prop_AL": (-8, -57, 8, 6)}


def propellers():
    for bone, (x, y, z, long) in PROPS.items():
        if long == 8:   # on an arm out from the hull
            inner = 11 if x > 0 else -12
            box("root", "beam", (min(x, inner), max(x, inner) + 1), (y - 4, y - 2), (z - 1, z + 2))
            box("root", "brass", (x - 2, x + 3), (y - 5, y - 1), (z - 2, z + 3))
        else:
            box("root", "brass_dark", (x, x + 1), (y + 2, y + 8), (z, z + 2))
        box(bone, "brass_dark", (x - 1, x + 2), (y - 1, y + 2), (z - 1, z + 2))
        for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            for n in range(2, long + 1):
                w = 1 if n < 3 or n == long else 2
                for d in range(-w, w + 1):
                    cubes[x + dx * n + dz * d, y + (d > 0), z + dz * n + dx * d] = (bone, "brass")


def sail(y, z, half, belly):
    """A square sail hung at `y`: from z[1] down to z[0], `half` its width at the foot and the head."""
    patches = [(rng.uniform(-0.8, 0.7), rng.uniform(0.1, 0.8), rng.randrange(4), rng.choice((2, 3, 4))) for _ in range(7)]
    for k in range(*z):
        t = (k - z[0]) / (z[1] - z[0])
        w = lerp(*half, t)
        for i in range(-math.ceil(w), math.ceil(w)):
            u = (i + 0.5) / w
            if abs(u) > 1 or (k - z[0] < 3 * (1 - u * u) * 0.8 + (i // 3 % 3 == 0) and t < 0.2):
                continue
            def at(k2):
                return round(belly * (1 - 0.6 * u * u) * math.sin(clamp((k2 - z[0]) / (z[1] - z[0]) * 0.85 + 0.15) * math.pi) ** 0.8)
            j = at(k)
            colour = f"sail_{(i // 7 + k // 9) % 3}"
            for a, b, c, r in patches:
                if abs(i - a * w) < r and abs(k - lerp(*z, b)) < r:
                    colour = f"sew_{c}"
            for yy in range(min(j, at(k + 1)), max(j, at(k + 1)) + 1):   # no gaps where it bends
                cubes[i, y + yy, k] = ("root", colour)
    box("root", "yard", (-math.ceil(half[1]) - 2, math.ceil(half[1]) + 2), (y - 1, y + 1), (z[1], z[1] + 2))


def mast(y, top, nests, flag):
    tube("root", "mast", (DECK - 1, top), (0, y, 1.8, 1.8), (0, y, 1, 1), power=3)
    for z in nests:
        tube("root", "yard", (z, z + 1), (0, y, 4.4, 4.4), power=2.4)
        tube("root", "mast", (z + 1, z + 4), (0, y, 4.6, 4.6), power=2.4,
             where=lambda i, j, k: math.hypot(i + 0.5, j + 0.5 - y) > 3.3 and (k == z + 3 or (i + j) % 3 == 0))
    for n in range(flag):   # blown aft, as she goes ahead
        wave = round(1.2 * math.sin(n * 0.7))
        box("root", "black", (wave, wave + 1), (y - 2 - n, y - 1 - n), (top - 8 + (n > flag - 3), top - 1 - (n > flag - 3)))
        if wave != round(1.2 * math.sin((n - 1) * 0.7)) and n:
            last = round(1.2 * math.sin((n - 1) * 0.7))
            box("root", "black", (min(wave, last), max(wave, last) + 1), (y - 2 - n, y - 1 - n), (top - 7, top - 2))
    if flag > 9:
        for dy, dz in ((4, 4), (5, 4), (6, 4), (4, 5), (6, 5), (5, 5), (5, 3), (4, 6), (5, 6), (6, 6), (3, 2), (7, 2)):
            for x in (-3, -2, -1, 0, 1, 2):
                if cubes.get((x, y - 2 - dy, top - 8 + dz), ("", ""))[1] == "black":
                    paint("bone", (x, y - 2 - dy, top - 8 + dz))


def masts():
    mast(22, 84, (50,), 8)
    mast(-6, 94, (54, 80), 12)
    mast(-29, 66, (), 7)
    sail(24, (24, 48), (17, 15), 5)
    sail(24, (56, 74), (13, 10), 4)
    sail(-4, (24, 52), (19, 17), 6)
    sail(-4, (60, 78), (14, 11), 4)
    line("mast", (0, 46, 20), (0, 78, 40), thick=0)
    line("mast", (-1, 46, 20), (-1, 78, 40))
    line("mast", (0, 46, 21), (0, 70, 36))
    line("mast", (-1, 46, 21), (-1, 70, 36))
    # The jib between bowsprit and foremast; the spanker on its slanted yard astern.
    for y in range(28, 71):
        t = (y - 28) / 43
        for z in range(round(lerp(31, 37, t) + 5 * math.sin(t * math.pi)), round(lerp(69, 38, t))):
            cubes[0, y, z] = ("root", "sew_0" if 40 < y < 46 and 41 < z < 47 else "sew_2" if 33 < y < 38 and 52 < z < 57
                              else f"sail_{(y // 8 + z // 9) % 3}")
    line("yard", (0, -17, 30), (0, -46, 60))
    for y in range(-46, -20):
        t = (y + 46) / 26
        for z in range(round(lerp(40, 34, t)), round(lerp(60, 34, t))):
            cubes.setdefault((0, y, z), ("root", "sew_1" if -40 < y < -35 and 44 < z < 49 else f"sail_{(y // 8 + z // 9) % 3}"))
    # Stays and shrouds.
    line("rope", (0, 78, 40), (0, 23, 80))
    line("rope", (0, 21, 82), (0, -5, 88))
    line("rope", (0, -8, 84), (0, -29, 64))
    line("rope", (0, 77, 39), (0, 58, 24))
    for s in (1, -1):
        for y, top in ((22, 50), (-6, 54)):
            for d in (-5, 5):
                line("rope", (mirror(12, s), y + d - 5, DECK + 3), (mirror(3, s), y + (1 if d > 0 else -1) - 2, top))
            for z in range(DECK + 6, top - 3, 4):
                t = (z - DECK - 3) / (top - DECK - 3)
                x = round(lerp(12, 3, t))
                box("root", "rope", (mirror(x, s), mirror(x, s) + 1), (round(lerp(y - 10, y - 3, t)), round(lerp(y, y - 1, t)) + 1), (z, z + 1))


def build(name, bones, clips):
    """The cubes there are as name.gltf, each bone a root bone at its own place."""
    for piece in fine.stray():
        print("apart from the rest, left out:", len(piece), piece[0], cubes[piece[0]])
        for c in piece:
            del cubes[c]
    for o in list(bpy.data.objects):
        bpy.data.objects.remove(o)
    scene = bpy.context.scene
    scene.render.fps = 30
    data = bpy.data.armatures.new(name)
    rig = bpy.data.objects.new(name + "_Rig", data)
    scene.collection.objects.link(rig)
    bpy.context.view_layer.objects.active = rig
    bpy.ops.object.mode_set(mode="EDIT")
    for bone, at in bones.items():
        b = data.edit_bones.new(bone)
        b.head = [v * SIZE for v in at]
        b.tail = b.head + Vector((0, 1, 0))   # along the ship: it turns about its length
        if bone != "root":
            b.parent = data.edit_bones["root"]
    bpy.ops.object.mode_set(mode="OBJECT")
    slot, verts, faces, fmat, groups = {}, [], [], [], {}
    me = bpy.data.meshes.new(name)
    for at in sorted(cubes):
        bone, colour = cubes[at]
        if colour not in slot:
            slot[colour] = len(slot)
            me.materials.append(p.game.material(f"{name}_{colour}", p.linear(p.COLOURS[colour], 1.0)))
        for way, corners in p.SIDES:
            if cubes.get(tuple(a + w for a, w in zip(at, way)), (None,))[0] == bone:
                continue
            n = len(verts)
            verts += [tuple((a + c) * SIZE for a, c in zip(at, corner)) for corner in corners]
            groups.setdefault(bone, []).extend(range(n, n + 4))
            faces.append((n, n + 1, n + 2, n + 3))
            fmat.append(slot[colour])
    me.from_pydata(verts, [], faces)
    me.polygons.foreach_set("material_index", fmat)
    ob = bpy.data.objects.new(name, me)
    scene.collection.objects.link(ob)
    for bone in bones:
        ob.vertex_groups.new(name=bone).add(groups.get(bone, []), 1.0, "REPLACE")
    p.NAME, p.C = name, SIZE
    fine.light(ob)
    ob.parent = rig
    ob.modifiers.new("Armature", "ARMATURE").object = rig
    ad = rig.animation_data_create()
    for clip in clips:
        act = bpy.data.actions.new(f"{name}_{clip}")
        ad.action = act
        for pb in rig.pose.bones:
            pb.rotation_mode = "QUATERNION"
            for n in range(9):   # one turn, an eighth at a time; the two sides against each other
                a = 0 if pb.name == "root" else n / 8 * math.tau * (1 if pb.name[-1] == "R" else -1)
                pb.rotation_quaternion = (math.cos(a / 2), 0, math.sin(a / 2), 0)
                pb.keyframe_insert("rotation_quaternion", frame=n * 5)
            for curve in (c for layer in act.layers for st in layer.strips for bag in st.channelbags for c in bag.fcurves):
                for key in curve.keyframe_points:
                    key.interpolation = "LINEAR"
        ad.action = None
        track = ad.nla_tracks.new()
        track.name = clip
        track.strips.new(clip, 0, act)
    path = os.path.join(HERE, name + ".gltf")
    p.game.export(rig, ob, path)
    fine.for_game(path)
    with open(path) as f:
        g = json.load(f)
    corners = sum(g["accessors"][q["attributes"]["POSITION"]]["count"] for m in g["meshes"] for q in m["primitives"])
    print(f"{name}: {corners} vertices of 65535")
    assert corners <= 65535, corners


def look(name, paths):
    """What was written, seen from three sides."""
    for o in list(bpy.data.objects):
        bpy.data.objects.remove(o)
    for path in paths:
        bpy.ops.import_scene.gltf(filepath=path)
    for m in bpy.data.materials:   # the files are in sRGB: shown as the game shows them
        for n in (m.node_tree.nodes if m.node_tree else ()):
            if n.type == "BSDF_PRINCIPLED":
                c = n.inputs["Base Color"].default_value
                c[:3] = [v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4 for v in c[:3]]
    for o in bpy.data.objects:   # small enough for the camera, six metres off
        if not o.parent:
            o.scale = (0.1, 0.1, 0.1)
    p.VIEW, p.MID, p.TAG = 4.8, 1.0, name
    p.MOMENTS = ()
    p.look(next(o for o in bpy.data.objects if o.type == "ARMATURE"))


p.COLOURS.update(COLOURS)
hull(), cabin(), bow(), engines(), propellers()
build("morsalto", {"root": (0, 0, 0), **{b: (x + 0.5, y, z + 0.5) for b, (x, y, z, _) in PROPS.items()}}, ("idle", "walk", "run"))
cubes.clear()
masts()
build("morsalto_rig", {"root": (0, 0, 0)}, ("idle",))
look("morsalto", [os.path.join(HERE, f) for f in ("morsalto.gltf", "morsalto_rig.gltf")])
