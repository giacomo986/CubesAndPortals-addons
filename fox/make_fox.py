# The fox man, in cubes of 2 cm on the robot's own skeleton: a ranger in a
# green tunic, his own fur for trousers, dark to the elbows and the knees, with
# a brush of a tail. After meshy/concept.png. An add-on, not the game's
# (mod.conf, init.luau here). From this repository's top, with the game checked
# out at $CNP_GAME:
#
#   flatpak run --env=CNP_GAME="$CNP_GAME" org.blender.Blender --background --python "$PWD/fox/make_fox.py"
#
# Made as the game makes its mole-man and frog-man (tools/species_cubes.py says
# how a figure is put together and where the joints are, tools/make_species.py
# how it becomes files): each cube belongs whole to one bone, so the robot's
# clips move him without a fold. The fur is tint_1, its pale parts tint_2 and
# the tunic tint_3, which the player dyes.
#
# Writes beside this file, none of them with clips (the client plays the
# player model's on them: borrow_clips in src/client/main.cpp):
#   robot_fox               the body, without its tail
#   robot_fox_arms          the arms seen in first person, on robot_arms.gltf's rig
#   robot_fox_worn          the tail, always worn, on wag_* links that swing it
#   robot_fox_style_patch   the styles: a patch over one eye,
#   robot_fox_style_quiver  and a quiver of arrows on the back
# What he wears is make_wear.py's, run after this.
import math
import os
import sys

import bpy
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
# The game's checkout (its tools and its robot): CNP_GAME, else a
# "CubesAndPortals" beside this repository.
ROOT = os.environ.get("CNP_GAME", os.path.join(HERE, "..", "..", "CubesAndPortals"))
sys.path.insert(0, os.path.join(ROOT, "tools"))
import species_cubes as cubes   # noqa: E402
from make_species import ARM_BONES, TO_ARMS, export, fresh, keep_tools   # noqa: E402
from species_cubes import both, mottled, noise   # noqa: E402

ROBOT, ARMS = (os.path.join(ROOT, "mods", "robot", n) for n in ("robot.gltf", "robot_arms.gltf"))
TINTS = {"tint_1": "d4692a", "tint_1_dark": "b5541f", "tint_1_light": "e5823f",
         "tint_2": "eadcbb", "tint_2_dark": "d3c29c", "tint_2_light": "f6edd6",
         "tint_3": "4d8238", "tint_3_dark": "3b682b", "tint_3_light": "639a49",
         "sock": "46302b", "sock_dark": "372420", "sock_light": "573d36", "amber": "e0a22c", "nose": "1d1513"}


def fox():
    f = cubes.Figure()
    fur, pale, sock, tunic = mottled("tint_1", 0.4), mottled("tint_2", 0.3), mottled("sock", 0.4), mottled("tint_3", 0.3)
    ragged = lambda top: lambda i, j, k: sock(i, j, k) if k + 3 * noise(i, j) < top else fur(i, j, k)    # noqa: E731

    # A paw of three toes, a slim leg dark to below the knee, a strong thigh.
    f.tube("foot_R", sock, (0, 3), (5.75, 1.8, 3.9, 5.6), (5.75, 1.2, 3.6, 4.8), power=3)
    f.tube("foot_R", sock, (3, 8), (5.75, 0.4, 3.2, 3.8), (5.75, 0, 2.9, 3.2), power=3)
    for x, y in ((2, 8), (5, 9), (8, 8)):
        f.box("foot_R", sock, (x, x + 2), (4, y), (0, 3))
        f.box("foot_R", "sock_light", (x, x + 2), (y, y + 1), (0, 2))
    f.tube("shin_R", ragged(17), (7, 20), (5.75, 0, 2.9, 3.2), (5.75, 0, 3.7, 4.1), power=3)
    f.ball("shin_R", "tint_1_dark", (5.75, 0, 20.2), (3.3, 3.6, 3.7))
    f.tube("thigh_R", fur, (20, 37), (5.75, 0, 4.0, 4.4), (5.5, -0.2, 4.8, 5.7), power=3)

    # The tunic to the top of the thighs, belted, open in a point over the ruff.
    f.tube("hips", fur, (34, 40), (0, 0, 9.2, 5.8), power=3)
    f.tube("hips", tunic, (38, 44), (0, 0, 10.8, 7.6), (0, 0, 9.8, 6.8), power=2.8)
    f.paint("hips", "tint_3_dark", lambda i, j, k: k == 38 and (abs(i + 0.5) > 9 or abs(j + 0.5) > 5))
    f.tube("hips", "leather", (43, 46), (0, 0, 10.2, 7.3), power=2.8)
    f.on_front("hips", "steel", *((x, k) for x in range(-3, 3) for k in (42, 43, 44, 45, 46)), out=1)
    f.on_front("hips", "leather_dark", *((x, k) for x in (-2, -1, 1) for k in (43, 44, 45)))
    f.box("hips", "leather", (6, 10), (4, 9), (38, 43))             # a pouch
    f.box("hips", "leather_dark", (6, 10), (4, 10), (41, 43))
    f.put("hips", "gold_dark", (7, 9, 40), (8, 9, 40))
    f.tube("spine", tunic, (44, 54), (0, 0, 9.4, 6.6), (0, 0.2, 9.6, 7.0), power=2.8)
    f.paint("spine", "leather", lambda i, j, k: k < 46)             # under the belt, where the two meet
    f.tube("chest", tunic, (54, 62), (0, 0.3, 9.7, 7.3), (0, 0, 10.0, 6.4), power=2.8)
    f.tube("chest", tunic, (62, 66), (0, 0, 9.8, 6.2), (0, 0, 7.0, 5.4), power=2.8)
    f.on_front("spine", "tint_3_dark", *((-1, k) for k in range(47, 54)))
    point = lambda i, k: abs(i + 0.5) - (k - 55) * 0.62       # noqa: E731
    f.paint("chest", pale, lambda i, j, k: j > 0 and point(i, k) < 0)
    f.paint("chest", "tint_3_light", lambda i, j, k: j > 0 and 0 <= point(i, k) < 1.3)
    f.on_front("chest", "tint_3_light", *((i, k) for i in range(-8, 8) for k in range(54, 66) if 0 <= point(i, k) < 1.3), out=1)
    f.on_front("chest", pale, *((i, k) for i in range(-6, 6) for k in range(57, 66)
                                if point(i, k) < 0 and noise(i, k, 3) < 0.45), out=1)                  # the ruff
    f.on_front("chest", "leather", *((i, 57 + abs(2 * i + 1) // 2) for i in (-3, -2, 1, 2)), out=1)     # its lace
    f.tube("chest", "tint_3_light", (65, 68), (0, -0.4, 6.7, 6.1), (0, -0.8, 6.0, 5.7), power=2.6,
           where=lambda i, j, k: math.hypot(i + 0.5, j + 0.5) > 4.6 and (j < 1 or abs(i + 0.5) > 3.5 + (67 - k) * 0.4))

    # Bare arms, the tunic's edge on the shoulder, dark hands.
    f.ball("upper_arm_R", fur, (12.8, 0, 60.6), (3.6, 3.7, 4.2), power=2.4)
    f.tube("upper_arm_R", fur, (47, 61), (13.3, 0, 3.0, 3.2), (13.1, 0, 3.4, 3.6))
    f.ball("upper_arm_R", tunic, (12.6, 0, 60.8), (4.3, 4.4, 4.9), power=2.4, where=lambda i, j, k: k >= 60)
    f.paint("upper_arm_R", "tint_3_dark", lambda i, j, k: k == 60 and tunic(i, j, k) and (
        (i, j, k - 1) not in f.bones["upper_arm_R"]))
    f.ball("forearm_R", "tint_1_dark", (13.25, 0, 47.2), (2.5, 2.7, 2.8))
    f.tube("forearm_R", ragged(45), (33, 47), (13.25, 0, 2.6, 2.9), (13.3, 0, 3.0, 3.2))
    f.tube("hand_R", sock, (28, 33), (13.5, 0.3, 2.1, 3.4), (13.4, 0.1, 2.3, 3.0), power=3.5)
    for y, low in ((-3, 25), (-1, 24), (1, 24), (3, 25)):
        f.box("hand_R", sock, (12, 15), (y, y + 1 + (y < 3)), (low, 28))
        f.box("hand_R", "sock_light", (12, 15), (y, y + 1 + (y < 3)), (low, low + 1))
    for y in (-2, 0, 2):
        f.paint("hand_R", "sock_dark", lambda i, j, k, y=y: j == y and k < 28)
    f.box("hand_R", sock, (12, 14), (3, 5), (28, 31))
    f.box("hand_R", "sock_light", (12, 14), (4, 5), (27, 29))

    # The head: broad at the cheeks, their tufts out and down, a fine muzzle,
    # pale under a line from the tufts to the nose; tall ears with dark tips.
    f.tube("neck", fur, (62, 69), (0, -0.4, 4.2, 4.2))
    f.paint("neck", pale, lambda i, j, k: j > 0)
    f.ball("head", fur, (0, -0.4, 76.4), (8.8, 8.2, 8.6), power=2.7)
    for k in range(68, 79):                                         # the cheeks
        out = 12.2 - abs(k - 72.5) * (0.75 if k > 72 else 1.0) - (k % 2) * 0.6
        for i in range(-13, 13):
            if abs(i + 0.5) < out:
                deep = 5.2 * (1 - (abs(i + 0.5) / (out + 1.5)) ** 3)
                f.put("head", fur, *((i, j, k) for j in range(math.floor(-deep), math.ceil(deep + 1.5))))
    wedge = ((5, 74.0, 6.6, 5.4), (9, 73.2, 4.6, 3.9), (13, 72.3, 3.1, 2.8), (17, 71.8, 2.2, 2.0))
    for (y0, *at0), (y1, *at1) in zip(wedge, wedge[1:]):            # the muzzle, along y
        for j in range(y0, y1):
            z, rx, rz = (a + (b - a) * (j + 0.5 - y0) / (y1 - y0) for a, b in zip(at0, at1))
            for i in range(-8, 8):
                for k in range(66, 82):
                    if abs((i + 0.5) / rx) ** 2.5 + abs((k + 0.5 - z) / rz) ** 2.5 <= 1:
                        f.put("head", fur, (i, j, k))
    f.paint("head", pale, lambda i, j, k: j > -4 and (k < 72 + (abs(i + 0.5) > 2.2) + (abs(i + 0.5) > 8)))
    f.box("head", "nose", (-2, 2), (16, 18), (72, 74))
    f.put("head", "nose", (-1, 17, 71), (0, 17, 71))
    f.paint("head", "mouth", lambda i, j, k: 8 <= j < 16 and k == 70 and abs(i + 0.5) > 1.2)
    for s in (0, 1):
        side = lambda *at, s=s: [(both(x)[s], k) for x, k in at]    # noqa: E731
        f.on_front("head", "amber", *side(*((x, k) for x in (4, 5, 6) for k in (75, 76, 77) if (x, k) != (6, 75))))
        f.on_front("head", "eye", *side((4, 75), (4, 76), (4, 77), (5, 76), (5, 77)))
        f.on_front("head", "glint", *side((5 if s == 0 else 4, 77)))
        f.on_front("head", "sock", *side((3, 75), (4, 78), (5, 78), (6, 78), (7, 77)))           # a dark rim
        f.on_front("head", "tint_2", *side((4, 80), (5, 80), (5, 81)))                             # a pale brow
        for k in range(80, 96):                                     # an ear
            t = (k - 80) / 16
            x, w = 5.8 + 2.8 * t, 3.5 * (1 - t) ** 0.8 + 0.4
            for i in range(0, 13):
                if abs(i + 0.5 - x) < w:
                    inner = abs(i + 0.5 - x) < w - 1.3 and t < 0.75
                    tip = k + 2 * noise(i, 9) > 91
                    for j in range(-4, 0 if inner else 1):
                        c = "tint_2" if inner and j == -1 else "sock" if tip else fur(i, j, k)
                        f.put("head", c, (both(i)[s], j, k))
    f.mirror()
    return f


# ---- The tail: balls down a curve, cut across into links.
CURVE = ((-5, 38, 2.2), (-11, 34.5, 3.8), (-18, 28.5, 5.8), (-26, 23, 7.2), (-34, 20, 7.0), (-41, 20.5, 4.8), (-47, 23, 1.6))
LINKS = (0, 1.6, 3, 4.4, 6)      # where one ends and the next begins, along the curve's points


def along(t):
    n = min(int(t), len(CURVE) - 2)
    return [a + (b - a) * (t - n) for a, b in zip(CURVE[n], CURVE[n + 1])]


def tail():
    """The brush, and its links: (name, parent, head, tail) in cubes."""
    f, at = cubes.Figure(), {}
    steps = [n / 20 for n in range(20 * (len(CURVE) - 1) + 1)]
    for t in steps:
        y, z, r = along(t)
        for i in range(-9, 9):
            for j in range(math.floor(y - r), math.ceil(y + r)):
                for k in range(math.floor(z - r), math.ceil(z + r)):
                    d = math.dist((i + 0.5, j + 0.5, k + 0.5), (0, y, z)) / (r - 0.9 * noise(i // 2, j // 2, k // 2))
                    if d <= 1 and d < at.get((i, j, k), (9, 0))[0]:
                        at[i, j, k] = (d, t)
    fur, pale = mottled("tint_1", 0.45), mottled("tint_2", 0.35)
    for (i, j, k), (d, t) in at.items():
        n = max(m for m in range(4) if t >= LINKS[m])
        colour = (pale if t + 0.7 * noise(i // 2, k // 2) > 4.6 else fur)(i, j, k)
        f.put(f"wag_{n + 1}", colour, (i, j, k))
        # A link goes on inside the next, so no gap opens where it turns.
        if n and d < 0.8 and t < LINKS[n] + 0.5:
            f.put(f"wag_{n}", colour, (i, j, k))
    joints = [(0, *along(t)[:2]) for t in LINKS]
    return f, [(f"wag_{n + 1}", f"wag_{n}" if n else "hips", joints[n], joints[n + 1]) for n in range(4)]


def patch():
    """Over his left eye, on a strap round the head."""
    f, head = cubes.Figure(), fox().bones["head"]
    skin = {c for c in head if c[2] < 82}
    rows = lambda i: 78 + (i + 5) // 4      # noqa: E731
    f.put("head", "strap", *((i + a, j + b, k) for i, j, k in skin for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1))
                             if k in (rows(i), rows(i) + 1) and (i + a, j + b, k) not in head and j < 12))
    # It lies close on the eye: where the muzzle starts (j over 8) it stops, or it would run down to the nose.
    for i in range(-8, -2):
        for k in range(73, 80):
            far = math.hypot((i + 5.5) / 3, (k - 76) / 3.4)
            j = max([c[1] for c in head if c[0] == i and c[2] == k])
            if far <= 1.05 and j <= 8:
                f.box("head", "strap", (i, i + 1), (j, j + (3 if far < 0.7 else 2)), (k, k + 1))
    return f


def quiver():
    """Across the back, its strap over the right shoulder, five arrows in it."""
    f, body = cubes.Figure(), fox().bones
    trunk = {**body["chest"], **body["spine"]}
    for k in range(47, 66):
        x = round((k - 55) * 0.8)
        for back in (False, True):
            for i in (x - 1, x, x + 1):
                js = [c[1] for c in trunk if c[0] == i and c[2] == k]
                if js:
                    f.put("chest", "leather_dark" if (k + i) % 5 == 0 else "leather", (i, (min(js) - 1) if back else max(js) + 1, k))
    back = min(c[1] for c in trunk)
    for k in range(44, 67):
        x = (k - 56) * 0.35 + 2
        f.tube("chest", "leather_dark" if k in (44, 45, 64, 65, 66) else mottled("leather", 0) if k % 7 else "stitch",
               (k, k + 1), (x, back - 3.5, 3.4, 3.2), power=2.4)
    for n, (a, b) in enumerate(((-2, 0), (0, 1), (1, -1), (-1, -2), (1, 1))):
        x, y, top = round(5.5 + a), round(back - 3.5 + b), 73 + n % 3
        for k in range(66, top):
            f.put("chest", "wood", (x + (k - 66) // 3, y, k))
        for k in range(top - 4, top):
            c = "tint_3_light" if n % 2 else "tint_2_light"
            f.put("chest", c, (x + (k - 66) // 3 + 1, y, k), (x + (k - 66) // 3 - 1, y, k))
    return f


def write(name, figure, joints=(), clipless=ROBOT, tools=False, **how):
    rig, old = fresh(clipless)
    keep = [old] if tools else []
    if tools:
        keep_tools(old)
        old.name = name + "_tools"
    else:
        bpy.data.objects.remove(old)
    if joints:
        to_rig = rig.matrix_world.inverted()     # a bone is placed in the rig's own space, which is scaled
        bpy.context.view_layer.objects.active = rig
        bpy.ops.object.mode_set(mode="EDIT")
        for bone, parent, head, end in joints:
            b = rig.data.edit_bones.new(bone)
            b.head, b.tail = (to_rig @ (Vector(p) * cubes.CUBE) for p in (head, end))
            b.parent = rig.data.edit_bones[parent]
        bpy.ops.object.mode_set(mode="OBJECT")
    export(rig, [cubes.mesh(rig, name, figure, TINTS, **how), *keep], os.path.join(HERE, name + ".gltf"))


def main():
    body = fox()
    write("robot_fox", body, tools=True)
    write("robot_fox_arms", body, clipless=ARMS, tools=True, offset=TO_ARMS, bones=ARM_BONES)
    write("robot_fox_worn", *tail())
    write("robot_fox_style_patch", patch())
    write("robot_fox_style_quiver", quiver())


if __name__ == "__main__":
    main()
