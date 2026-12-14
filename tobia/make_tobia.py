# Tobia, the cursed groom: pale and grave in a tailcoat with rust on it.
# Built like Pepe (pepe/people.py).
#
#   flatpak run --env=CNP_GAME="$CNP_GAME" org.blender.Blender --background --python "$PWD/tobia/make_tobia.py" [-- mad | -- copy]
#
# His eyes, brows and mouth are worn (pepe/make_faces.py). With `mad`, no model
# but tobia_mad_face.json, the face he laughs with, struck -- a smile too wide,
# eyes that do not blink, shadows round them. With `copy`, tobia_copy.gltf: the
# dying copy a blow leaves on the ground, the same man with that face on him and
# the clips to fall, crawl, grab and die by.
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "pepe"))
import people   # noqa: E402
from people import *   # noqa: E402,F403
from faces import take   # noqa: E402

COPY = "copy" in sys.argv
MAD = COPY or "mad" in sys.argv
COLOURS = {
    "teeth": "e9dfc8", "gap": "c2b496", "lips": "35201f", "shadow": "8f7176", "shadow_dark": "6f5560",
    "skin": "ddc3b4", "nose": "cfae9f", "shade": "c2a294", "mouth": "a9857b", "crack": "a5776a",
    "hair": "1d1b1c", "hair_dark": "131213", "hair_light": "2d2a2b", "tip": "1d1b1c",
    "white": "ece8e2", "iris": "2c2422", "pupil": "110d0d", "brow": "1b1718", "lash": "2a2020", "glint": "fafafa",
    "coat": "252526", "coat_dark": "1a1a1b", "coat_light": "323234", "lapel": "38383a", "vest": "3f3f42", "edge": "66666a",
    "shirt": "f0eeea", "fold": "d2cfca", "button": "8f8d8a", "tie": "141415",
    "glove": "efeeec", "glove_dark": "cfccc8", "rose": "f6f1e4", "rose_dark": "dccfae", "leaf": "4c7040",
    "rust": "8a5a2c", "rust_light": "b07a3a", "shoe": "19191a", "shoe_light": "3a3a3d", "sole": "0f0f10",
}

# Shoes, trousers.
two("foot_", "sole", (0, 1), (6, 2, 3.8, 7))
two("foot_", "shoe", (1, 3), (6, 2, 3.6, 6.8))
two("foot_", "shoe", (3, 5), (6, 0, 3.4, 4.6))
two("shin_", "coat", (5, 21), (6, 0, 4.3, 4.8), (6, 0, 4.4, 4.9))
two("thigh_", "coat", (21, 39), (6, 0, 4.4, 4.9), (5.2, 0, 4.9, 5.4))
tube("hips", "coat", (37, 46), (0, 0, 9.6, 5.6))
for s in (1, -1):
    on_front("coat_light", *((mirror(5, s), k) for k in range(5, 37)))          # the crease
    on_front("shoe_light", *((mirror(x, s), 1) for x in (4, 5, 6)), (mirror(5, s), 3))
# The tails: a shell behind the legs, cut away to the front, parted behind.
tube("skirt", "coat", (16, 45), (0, -0.5, 10.6, 7.8), (0, -0.2, 10.6, 6.8),
     where=lambda i, j, k: j < 2 and k > 15 + max(0, j + 7) * 2.6 and not (k < 34 and i in (-1, 0))
     and cubes.get((i, j, k)) is None and (j < -5 or abs(i + 0.5) > 8.5))
# Waistcoat and coat.
tube("hips", "vest", (42, 45), (0, 0, 10, 6.2))
tube("spine", "coat", (45, 55), (0, 0, 10.2, 6.4), (0, 0, 10.6, 6.6))
tube("chest", "coat", (55, 63), (0, 0, 10.8, 6.7), (0, 0, 11.2, 6.6))
tube("chest", "coat", (63, 67), (0, 0, 11, 6.4), (0, 0, 7, 5.2))
two("upper_arm_", "coat", (49, 62), (14.5, 0, 3.4, 4.2), (14.2, 0, 3.6, 4.6))
two("upper_arm_", "coat", (62, 66), (14, 0, 3.6, 4.6), (12.6, 0, 2.6, 3.8))
two("forearm_", "coat", (37, 49), (14.5, 0, 3.6, 4.1), (14.5, 0, 3.4, 4.1))
two("forearm_", "shirt", (35, 37), (14.5, 0, 3, 3.6))
two("hand_", "glove", (27, 35), (14.5, 0.3, 2.4, 3.6))
for s in (1, -1):
    for y in (-2, 0, 2):   # between the fingers
        for x in range(11, 18):
            for k in (27, 28, 29):
                if y != 0 or x < 14 or x > 14:
                    cubes.pop((mirror(x, s), y, k), None)
    both("hand_", "glove", (13, 15), (3, 6), (30, 33))
    paint("glove_dark", *((mirror(x, s), y, 34) for x in range(11, 18) for y in range(-5, 6)))
# The shirt's V between raised lapels, its folds and studs; the waistcoat's points.
for k in range(48, 67):
    w = (k - 47) * 0.27
    for x in range(-12, 12):
        a = abs(x + 0.5)
        j = front(x, k, lambda v: v[0] in ("spine", "chest"))
        if j is None:
            continue
        if a < w:
            paint("fold" if int(a) == 2 else "shirt", (x, j, k))
        elif a < w + 2.6 and k > 49:
            dot(cubes[x, j, k][0], "lapel", (x, j + 1, k))
for k in (50, 54, 58, 62):
    paint("button", (0, front(0, k), k))
for k in range(38, 50):
    for x in range(-9, 9):
        a = abs(x + 0.5)
        if k >= 41 - 0.0 - a * 0.4 + (1.5 if a < 1 else 0) and k <= 49 - a * 0.9:
            on_front("vest", (x, k), bones=("hips", "spine"))
    for s in (1, -1):
        x = mirror(round((k - 38) * 0.6), s)
        if k < 43:
            on_front("edge", (x, k), bones=("hips",))
paint("button", *((0, front(0, k), k) for k in (43, 46)))
tube("neck", "skin", (66, 71), (0, 0, 3.6, 3.6))
tube("chest", "shirt", (66, 69), (0, 0, 4.6, 4.8))
# The bow tie, the flower, the handkerchief: on his left breast.
for s in (1, -1):
    for x, low, high in ((1, 66, 68), (2, 65, 68), (3, 64, 69), (4, 64, 69)):
        box("chest", "tie", (mirror(x, s), mirror(x, s) + 1), (4, 7), (low, high))
box("chest", "coat_light", (-1, 1), (4, 8), (65, 68))
box("chest", "rose", (-9, -5), (6, 9), (60, 63))
box("chest", "rose", (-8, -6), (6, 10), (59, 64))
paint("rose_dark", (-8, 9, 61), (-7, 9, 62), (-6, 8, 60), (-9, 8, 61), (-7, 9, 59))
box("chest", "leaf", (-6, -4), (6, 8), (57, 60))
box("chest", "leaf", (-9, -7), (6, 8), (58, 59))
box("chest", "shirt", (-9, -5), (6, 8), (54, 56))
dot("chest", "shirt", (-8, 7, 56), (-6, 7, 56))
# A long grave face, cracked on his left.
skull(rx=7.9)
if MAD:
    eyes(sad=0)
    for s in (1, -1):
        for x in range(2, 7):   # up from under the lids, the white showing below
            for k in range(77, 82):
                paint("white", (mirror(x, s), 7, k))
            paint("lash", (mirror(x, s), 7, 82))
            paint("shadow_dark", (mirror(x, s), 7, 76))
            paint("shadow", (mirror(x, s), 7, 75))
        paint("iris", *((mirror(x, s), 7, k) for x in (3, 4, 5) for k in (79, 80, 81)))
        paint("pupil", (mirror(4, s), 7, 80))
        paint("shadow_dark", *((mirror(x, s), 7, k) for x in (1, 7) for k in range(77, 82)))
        paint("shadow", (mirror(7, s), 7, 76), (mirror(6, s), 7, 74))
else:
    eyes(sad=0, tired=True)
nose(long=1)
if MAD:   # a thin smile from cheek to cheek, one row of teeth, shut
    for x in range(-7, 7):
        a = abs(x + 0.5)
        up = int(a * a / 15)
        out = int((a + 1) ** 2 / 15)   # the next cube's, towards the cheek
        on_front("lips", *((x, k) for k in range(73 + up, 74 + out)), bones=("head",))
        if a < 6:
            on_front("gap" if x % 2 else "teeth", (x, 72 + up), bones=("head",))
            on_front("shadow", (x, 71 + up), bones=("head",))
else:
    on_front("mouth", *((x, 73) for x in range(-3, 3)))
    on_front("shade", (-4, 72), (3, 72), *((x, 71) for x in (-1, 0)))
if not MAD:
    paint("shade", *((mirror(x, s), 7, 74 + x - 5) for s in (1, -1) for x in (5, 6, 7)))
HAD = {c for c, v in cubes.items() if v[1] in ("teeth", "gap", "lips", "white", "iris", "pupil", "shadow", "shadow_dark")}
paint("crack", *((x, 7, k) for x, k in ((-7, 86), (-6, 85), (-7, 82), (-8, 78), (-7, 77), (-6, 76), (-7, 75), (-5, 75), (-5, 74), (-4, 73),
                                        (-8, 84), (-6, 74))
                 if (x, 7, k) not in HAD))
# Hair combed across from a parting.
tube("head", "hair", (84, 90), (0, -1.2, 9, 8.2), (0, -1, 8.8, 8.2), power=4.5)
tube("head", "hair", (90, 92), (0.4, -0.8, 7.8, 7.4), power=4)
tube("head", "hair", (92, 93), (1, -0.8, 5.6, 5.6), power=3)
tube("head", "hair", (74, 84), (0, -6, 8.7, 3.2), power=5)
both("head", "hair", (7, 9), (-4, 2), (80, 85))
for x in range(-8, 8):   # the sweep over the brow, higher at the parting
    low = 89 - round(max(0, x + 4) * 0.22) if x > -5 else 88
    box("head", "hair", (x, x + 1), (6, 9), (low, 91))
rounded({"hair", "coat", "shoe"}, 3)
strands("hair", ("hair_dark", "hair_light"))
stains("coat", "coat_dark", 22, 2.0)
stains("coat", "coat_light", 14, 1.6)
for where, n in ((lambda c: c[2] > 62 and abs(c[0]) > 6, 34), (lambda c: 36 < c[2] < 45 and abs(c[0]) > 10, 36),
                 (lambda c: c[2] < 13, 36), (lambda c: 24 < c[2] < 60, 26)):
    sprinkle(("coat", "coat_dark", "coat_light"), "rust", n, where)
    sprinkle(("coat", "coat_dark", "rust"), "rust_light", n // 3, where)


KEYS = 48   # a clip
GASPS = 5   # in its first two thirds; then he holds his breath and looks


def mirth(t):
    """His face down and to one side, his eyes on you, his shoulders jerking."""
    gasp = max(0.0, math.sin(t * 1.5 * GASPS * 2 * math.pi)) if t < 2 / 3 else 0.0
    lean = 0.17 + 0.05 * math.sin(t * 2 * math.pi)
    up = (0, 0, 0.014 * gasp)
    return {"chest": {"r": (-0.03 * gasp, 0, 0)}, "head": {"r": (-0.14 + 0.04 * gasp, lean, 0)},
            "upper_arm_R": {"r": (0.04, -0.03, 0), "l": up}, "upper_arm_L": {"r": (0.04, 0.03, 0), "l": up},
            "forearm_R": {"r": (0.12, 0, 0)}, "forearm_L": {"r": (0.12, 0, 0)}}


def stalk(t):
    """The same, and a slow step: half a metre a second (init.luau)."""
    keys = mirth(t)
    for side, at in (("R", t), ("L", (t + 0.5) % 1)):
        if at < 0.5:    # on the ground, going back under him
            thigh, knee = 0.35 - 1.4 * at, 0.0
        else:           # lifted and brought forward
            u = (at - 0.5) * 2
            thigh, knee = -0.35 + 0.7 * u * u * (3 - 2 * u), -0.55 * math.sin(u * math.pi)
        keys["thigh_" + side] = {"r": (thigh, 0, 0)}
        keys["shin_" + side] = {"r": (knee, 0, 0)}
        keys["foot_" + side] = {"r": (-thigh - knee, 0, 0)}
    keys["root"] = {"l": (0, 0, -0.018 * abs(math.cos(t * 2 * math.pi)))}   # lower with the legs apart
    return keys


def clips(rig):
    for name, seconds, at in (("laugh", 3.0, mirth), ("stalk", 2.0, stalk)):
        people.p.game.clip(rig, name, seconds, [(n / KEYS, at(n / KEYS)) for n in range(KEYS)])


def down(p, reach_r=0.0, reach_l=0.0, rise=0.25, look=1.0, bend=0.0):
    """Falling on his face (p from 0, standing, to 1, down), the middle of him
    staying where he is; each arm from drawn in under him (0) to stretched
    out ahead (1), the chest off the ground by `rise`, the face up by `look`,
    one knee drawn up by `bend`."""
    cell = people.p.C
    back, lift = 46 * cell, 9 * cell
    knees = math.sin(p * math.pi)   # they give way first
    keys = {"root": {"r": (-math.pi / 2 * p, 0, 0), "l": (0, -back * p, lift * p - 4 * cell * knees)},
            "spine": {"r": (rise * p, 0, 0)}, "chest": {"r": (rise * 0.6 * p, 0, 0)},
            "head": {"r": (look * p - 0.14 * (1 - p), 0.17, 0)},
            "thigh_R": {"r": (0.7 * knees, 0, 0)}, "shin_R": {"r": (-1.3 * knees, 0, 0)},
            "thigh_L": {"r": (0.7 * knees, bend * 0.7, 0)}, "shin_L": {"r": (-1.3 * knees, -bend * 1.1, 0)},
            "foot_R": {"r": (-0.9 * p, 0, 0)}, "foot_L": {"r": (-0.9 * p, 0, 0)}}
    for side, out, reach in (("R", -1, reach_r), ("L", 1, reach_l)):
        keys["upper_arm_" + side] = {"r": ((1.3 + 1.15 * reach + 2.8 * max(0, 0.25 - rise)) * p, out * 0.35 * (1 - reach) * p, 0)}
        keys["forearm_" + side] = {"r": ((1.5 - 1.3 * reach) * p, 0, 0)}
    return keys


def ease(x):
    x = min(1.0, max(0.0, x))
    return x * x * (3 - 2 * x)


def fall(t):   # down by two thirds, then he gathers himself
    u = ease(t * 1.5)
    return down(u * u, reach_r=0.6 * ease(t * 3 - 2), reach_l=0.6 * ease(t * 3 - 2))


def crawl(t):   # hand over hand, one leg pushing, the other dragged
    s = math.sin(t * 2 * math.pi)
    keys = down(1, 0.5 + 0.5 * s, 0.5 - 0.5 * s, bend=0.5 + 0.5 * s)
    keys["chest"]["r"] = (0.15, 0, 0.16 * s)
    keys["head"]["r"] = (1.0, 0.17, -0.16 * s)
    return keys


def grab(t):   # both arms at your ankles, pulling, his shoulders still jerking
    pull = 0.5 - 0.5 * math.cos(t * 2 * math.pi)
    return down(1, 1 - 0.35 * pull, 1 - 0.35 * pull, rise=0.3 + 0.08 * pull, look=1.1 + 0.06 * math.sin(t * 8 * math.pi))


def die(t):   # one hand out to you, a shudder, then flat
    u = ease(t * 1.6 - 0.35)
    shake = 0.06 * math.sin(t * 40) * (1 - u)
    return down(1, 0.9, 0.5 + 0.2 * u, rise=0.25 * (1 - u) + shake, look=1.0 - 0.85 * u)


def copy_clips(rig):
    clip, n = people.p.game.clip, KEYS // 2
    for name, seconds, at in (("fall", 1.2, fall), ("crawl", 1.4, crawl), ("grab", 1.0, grab), ("death", 1.0, die)):
        clip(rig, name, seconds, [(k / n, at(k / n)) for k in range(n + 1)], loop=name in ("crawl", "grab"))


if COPY:
    people.p.game.pets.tip_over = lambda *_: None   # he dies where he lies, by his own "death"
CELL = 1.80 / (max(c[2] for c in cubes) + 1)
if not COPY:
    take(HERE, "tobia_mad" if MAD else "tobia", cubes, COLOURS, CELL, also=("teeth", "gap", "lips", "shadow", "shadow_dark"))
if MAD and not COPY:
    sys.exit()
people.p.STEADY = True
people.p.MOMENTS = (("fall", 0.35), ("crawl", 0.25), ("grab", 0.0), ("death", 1.0)) if COPY else people.p.MOMENTS
make(HERE, "tobia_copy" if COPY else "tobia", 1.80, COLOURS,
     ("shade", "lash", "glint", "brow", "button", "crack", "edge", "rose", "fold", "teeth", "gap", "lips", "shadow", "shadow_dark"), clips=copy_clips if COPY else clips)
