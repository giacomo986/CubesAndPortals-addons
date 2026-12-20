# The Morsalto's crew: four sailors who live on her deck. Built like Pepe and
# Vela (pepe/people.py), cubes of about 2 cm on the robot's own skeleton.
#
#   for c in nostromo vedetta cannoniere mozzo; do
#     flatpak run --env=CNP_GAME="$CNP_GAME" --env=CREW=$c org.blender.Blender --background --python "$PWD/morsalto/make_crew.py"
#   done
#
# Writes <crew>.gltf and <crew>_<n>.bin beside this file, and views of each to
# ~/.cache/cnp_look. Their faces are on the body, not worn (pepe/faces.py):
# they are the crew, not the story's characters.
#
#   nostromo   Bartolo, the boatswain: broad, grey-bearded, a red knitted cap.
#   vedetta    Nina, the lookout: freckles, red hair in a bun, goggles on her brow.
#   cannoniere Ferro, the gunner: tall and lean, a leather apron, a brass lens on one eye.
#   mozzo      Tappo, the ship's boy: small, barefoot, a faded green bandana, a mop.
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "pepe"))
from people import *   # noqa: E402,F403

WHO = os.environ.get("CREW", "nostromo")
FACE = {"white": "f2efe8", "iris": "4a2c1e", "pupil": "1a120e", "brow": "4a3226", "lash": "3a2a20", "glint": "ffffff"}


def legs(boot, trousers, w=1.0):
    two("foot_", "sole", (0, 1), (6.5, 2, 3.8 * w, 6.8))
    two("foot_", boot, (1, 4), (6.5, 2, 3.6 * w, 6.5), (6.5, 1.4, 3.4 * w, 5.4))
    two("foot_", boot, (4, 5), (6.5, 0, 3.3 * w, 4.3))
    two("shin_", boot, (5, 15), (6.5, 0, 3.6 * w, 4.1), (6.5, 0, 3.9 * w, 4.4))
    two("shin_", trousers, (15, 21), (6.5, 0, 4.3 * w, 4.7))
    two("thigh_", trousers, (21, 39), (6.5, 0, 4.6 * w, 5.0), (5.8, 0, 5.4 * w, 5.8))
    tube("hips", trousers, (37, 46), (0, 0, 10 * w, 6 * w))


def torso(shirt, skin, w=1.0, belly=0.0):
    tube("spine", shirt, (45, 55), (0, belly * 0.6, 9.6 * w, 6 * w + belly), (0, 0.2 + belly * 0.3, 9.8 * w, 6.2 * w + belly * 0.5))
    tube("chest", shirt, (55, 64), (0, 0.2, 10 * w, 6.4 * w), (0, 0, 9.6 * w, 6 * w))
    tube("chest", shirt, (64, 67), (0, 0, 9 * w, 5.6 * w), (0, 0, 6 * w, 4.6))
    tube("neck", skin, (65, 71), (0, 0, 3.2 * w, 3.4 * w))


def arms(sleeve, skin, ax, rolled=False, hand=None):
    hand = hand or skin
    two("upper_arm_", sleeve, (49, 62), (ax, 0, 3.3, 3.9), (ax, 0, 3.5, 4.2))
    two("upper_arm_", sleeve, (62, 67), (ax - 0.4, 0, 3.4, 4.2), (ax - 2.4, 0, 2.4, 3.5))
    two("forearm_", skin if rolled else sleeve, (37, 49), (ax, 0, 3.0, 3.4), (ax, 0, 3.2, 3.6))
    if rolled:
        two("forearm_", sleeve, (45, 49), (ax, 0, 3.8, 4.2))
    two("hand_", hand, (27, 37), (ax, 0.3, 2.2, 3.3))
    for s in (1, -1):
        for y in (-2, 0, 2):   # between the fingers
            for x in range(int(ax) - 4, int(ax) + 5):
                for k in (27, 28, 29):
                    if y != 0 or abs(x + 0.5 - ax) > 1.2:
                        cubes.pop((mirror(x, s), y, k), None)
    both("hand_", hand, (round(ax) - 2, round(ax)), (3, 5), (30, 33))   # thumbs


def mouth(width=2, k=73):
    on_front("mouth", *((x, k) for x in range(-width, width)), bones=("head",))
    on_front("shade", (-width - 1, k - 1), (width, k - 1), bones=("head",))


# ---------------------------------------------------------------- Bartolo
def nostromo():
    COLOURS.update({
        "skin": "d9a184", "nose": "c98d71", "shade": "b97e62", "mouth": "6e3e32", "blush": "d18d78", "tip": "c9c4bb",
        "navy": "2f3f66", "stripe": "e8e4da", "leather": "6b4a32", "leather_dark": "523825", "leather_light": "80593b",
        "trousers": "2b3346", "trousers_dark": "222839", "boot": "3d2c22", "boot_dark": "2c2019", "sole": "211812",
        "cap": "a8322c", "cap_dark": "86261f", "cap_light": "bd463c", "hair": "b9b4ab", "beard": "b9b4ab",
        "beard_dark": "9a958c", "beard_light": "d4d0c8", "rope": "b39a6b", "rope_dark": "8f784f", "brass": "c39a4c", "ink": "3e4d7a", "belt": "3b2a1e",
    })
    w = 1.22

    def striped(i, j, k):
        return "navy" if k % 4 < 2 else "stripe"
    legs("boot", "trousers", w)
    torso(striped, "skin", w, belly=1.6)
    arms(striped, "skin", 4.5 + 10 * w, rolled=True)
    on_front("ink", *((x, k) for x, k in ((-17, 42), (-17, 41), (-17, 40), (-18, 41), (-16, 41), (-17, 39), (-18, 38), (-16, 38))),
             bones=("forearm_L",))   # an anchor on his forearm
    # The leather waistcoat, open in front, over the shirt.
    tube("spine", "leather", (45, 55), (0, 1.0, 12.3, 9.4), (0, 0.5, 12.6, 8.6), where=lambda i, j, k: j < 3 or abs(i + 0.5) > 5)
    tube("chest", "leather", (55, 65), (0, 0.3, 12.8, 8.4), (0, 0, 11.5, 7.6), where=lambda i, j, k: j < 3 or abs(i + 0.5) > 4.5)
    tube("hips", "belt", (42, 45), (0, 0.6, 12.6, 9.4))
    box("hips", "brass", (-2, 2), (9, 11), (42, 45))
    for k in range(52, 66):   # the whistle's cord, a brass whistle at its end
        on_front("rope", (round(-3 + (65 - k) * 0.3), k), bones=("chest", "spine"))
    on_front("brass", (1, 52), (2, 52), (1, 51), bones=("spine",))
    # A coil of rope at his left hip.
    for n in range(64):
        a = n / 64 * 2 * math.pi
        for d in (0, 1):
            y, k = round(5.5 * math.cos(a)), round(34 + 5.5 * math.sin(a))
            dot("hips", "rope" if n % 4 else "rope_dark", (-14 - d, y, k), (-14 - d, y + 1, k))
    # The head: broad, a grey beard, the cap.
    skull(rx=8.8)
    eyes(sad=-0.5)
    tube("head", "beard", (62, 77), (0, 4.5, 7.2, 4.2), (0, 2.5, 9.2, 6.6), power=3, where=lambda i, j, k: j > 2 or k < 70)
    for c in [c for c, v in cubes.items() if v[1] == "beard" and c[2] < 66 and abs(c[0] + 0.5) > 4 + (c[2] - 62)]:
        del cubes[c]   # to a point below the chin
    box("head", "beard", (-5, 5), (8, 11), (74, 77))   # the moustache, out over the beard
    nose(long=1)
    on_front("mouth", *((x, 72) for x in range(-2, 2)), bones=("head",))
    both("head", "hair", (8, 10), (-6, 1), (77, 84))
    tube("head", "cap_dark", (82, 86), (0, -0.5, 9.6, 8.9), power=3)
    tube("head", "cap", (86, 94), (0, -0.8, 9.2, 8.4), (0, -0.8, 5.4, 5), power=2.6)
    box("head", "cap_light", (-1, 1), (-2, 0), (94, 96))
    for c in [c for c, v in cubes.items() if v[1] == "cap_dark" and c[0] % 2 == 0]:
        paint("cap", c)   # its ribs
    rounded({"beard", "cap", "leather", "boot"}, 3)
    strands("beard", ("beard_dark", "beard_light"))
    stains("leather", "leather_dark", 14, 1.8)
    stains("leather", "leather_light", 10, 1.4)
    stains("trousers", "trousers_dark", 16, 1.8)
    stains("boot", "boot_dark", 10, 1.6)
    return 1.82, ("navy", "stripe", "shade", "lash", "glint", "brow", "ink", "rope_dark", "belt"), None


# ---------------------------------------------------------------- Nina
def vedetta():
    COLOURS.update({
        "skin": "f0c5a5", "nose": "e0ad8e", "shade": "d59c80", "mouth": "a8524a", "freckle": "cf8f6c", "iris": "3f7a5a",
        "hair": "b5532a", "hair_dark": "9a4422", "hair_light": "cf6b38", "tip": "b5532a",
        "jacket": "c08f2e", "jacket_dark": "9c7222", "jacket_light": "d6a644", "button": "5a3d1e", "shirt": "e8dfca",
        "scarf": "3f7a4e", "scarf_dark": "2f6040", "trousers": "6b5140", "trousers_dark": "574132",
        "boot": "3a2a20", "boot_dark": "2a1e17", "sole": "1e1611", "belt": "4a3324",
        "brass": "b98a45", "brass_dark": "8c6430", "lens": "7fc6d6", "lens_light": "c8eef5", "strap": "4a3324",
    })
    w = 0.9
    legs("boot", "trousers", w)
    two("shin_", "boot", (5, 21), (6.5, 0, 3.7 * w, 4.2), (6.5, 0, 4.1 * w, 4.6))   # tall boots
    two("shin_", "boot_dark", (19, 21), (6.5, 0, 4.4 * w, 4.9))
    torso("shirt", "skin", w)
    # A short jacket, open over the shirt, buttons down either side.
    tube("spine", "jacket", (46, 55), (0, 0, 9.4, 6.1), (0, 0.2, 9.6, 6.2), where=lambda i, j, k: j < 2 or abs(i + 0.5) > 3)
    tube("chest", "jacket", (55, 66), (0, 0.2, 9.8, 6.4), (0, 0, 8, 5.2), where=lambda i, j, k: j < 2 or abs(i + 0.5) > 3)
    for k in (48, 52, 56, 60):
        on_front("button", (-5, k), (4, k), bones=("spine", "chest"))
    tube("hips", "belt", (43, 46), (0, 0.2, 9.4, 5.8))
    arms("jacket", "skin", 13.5)
    two("forearm_", "jacket_dark", (37, 40), (13.5, 0, 3.6, 4.0))
    # The green scarf round her neck, an end down her front.
    tube("chest", "scarf", (64, 70), (0, 0.4, 5.4, 5.0), (0, 0, 4.6, 4.4), power=3)
    for k in range(52, 66):
        box("chest", "scarf" if k % 5 else "scarf_dark", (2, 5), (6, 8), (k, k + 1))
    # The spyglass at her right hip, on its strap.
    tube("hips", "brass", (31, 44), (10.5, 2, 1.6, 1.6), power=6)
    for k in (33, 37, 41):
        tube("hips", "brass_dark", (k, k + 1), (10.5, 2, 2.1, 2.1), power=6)
    box("hips", "lens", (10, 11), (2, 3), (30, 31))
    # Her face: young, open, freckled.
    skull(rx=7.8)
    eyes(sad=0.4)
    nose()
    mouth(2)
    for x, k in ((-6, 75), (-5, 76), (-4, 75), (-6, 77), (3, 75), (4, 76), (5, 75), (5, 77), (-1, 77), (0, 76)):
        on_front("freckle", (x, k), bones=("head",))
    # Red hair: a cap of it, a fringe, a bun up behind.
    tube("head", "hair", (76, 90), (0, -2.6, 8.6, 7.2), (0, -1.4, 8.2, 7.6), power=4, where=lambda i, j, k: j < -1 or k > 84 or abs(i + 0.5) > 7.2)
    for x in range(-8, 8):   # the fringe
        low = 84 - (2 if (x + 8) % 5 in (1, 2) else 0)
        box("head", "hair", (x, x + 1), (7, 9), (low, 88))
    tube("head", "hair", (86, 96), (0, -6, 3.2, 3.2), (0, -6, 2.4, 2.4), power=2)
    tube("head", "hair", (89, 93), (0, -6, 4.4, 4.4), power=2)
    # The goggles pushed up on her brow, their strap round her head.
    tube("head", "strap", (86, 88), (0, -1.4, 8.9, 7.9), power=4)
    for s in (1, -1):
        for x in range(1, 7):
            for k in range(85, 91):
                r = math.hypot(x - 3.5, k - 87.5)
                if r < 3.2:
                    box("head", "lens_light" if r < 1.1 and k > 87 else "lens" if r < 2.2 else "brass", (mirror(x, s), mirror(x, s) + 1), (8, 10), (k, k + 1))
    box("head", "brass_dark", (-1, 1), (8, 10), (86, 88))
    rounded({"hair", "boot", "jacket"}, 3)
    strands("hair", ("hair_dark", "hair_light"), ("head",))
    stains("jacket", "jacket_dark", 14, 1.8)
    stains("jacket", "jacket_light", 10, 1.4)
    stains("trousers", "trousers_dark", 12, 1.6)
    stains("boot", "boot_dark", 10, 1.6)

    def lookout(t):   # at the bow: a hand over her eyes against the light, her head going slowly from side to side
        sweep = math.sin(t * 2 * math.pi)
        return {"upper_arm_R": {"r": (1.9, 0, 0.1)}, "forearm_R": {"r": (1.8, 0, 0)},
                "upper_arm_L": {"r": (0.1, 0, 0)}, "forearm_L": {"r": (0.3, 0, 0)},
                "chest": {"r": (-0.05, 0.25 * sweep, 0)}, "head": {"r": (-0.12, 0.3 * sweep, 0)}}

    def clips(rig):
        p.game.clip(rig, "lookout", 6.0, [(n / 16, lookout(n / 16)) for n in range(17)])
    p.MOMENTS = (("lookout", 0.0), ("lookout", 0.25), ("walk", 0.25))
    return 1.66, ("shade", "lash", "glint", "brow", "freckle", "lens_light", "button"), clips


# ---------------------------------------------------------------- Ferro
def cannoniere():
    COLOURS.update({
        "skin": "7a4b33", "nose": "6a3f2a", "shade": "5c3726", "mouth": "3e2219", "brow": "1e1a18", "iris": "2a1a12",
        "soot": "4a3a32", "tip": "1e1a18", "moustache": "1e1a18",
        "shirt": "8a8a84", "shirt_dark": "73736d", "apron": "5a3b26", "apron_dark": "47301f", "apron_light": "6c4a31",
        "sash": "9b2f2a", "sash_dark": "7c2420", "trousers": "3b3b3d", "trousers_dark": "2e2e30",
        "boot": "2e241e", "boot_dark": "211a15", "sole": "161210", "glove": "6e5038", "glove_dark": "543b29",
        "brass": "b98a45", "brass_dark": "8c6430", "core": "58d4ff", "core_light": "c9f4ff", "iron": "55595e", "rivet": "c9b07a",
    })
    w = 1.0
    legs("boot", "trousers", w)
    torso("shirt", "skin", w)
    arms("shirt", "skin", 14, rolled=True, hand="glove")
    two("hand_", "glove", (33, 39), (14, 0, 3.6, 4.2))   # the gauntlets' cuffs
    # The red sash, its ends on his left.
    tube("hips", "sash", (42, 47), (0, 0.2, 10.4, 6.6))
    for n in range(10):
        box("hips" if n < 4 else "skirt", "sash_dark" if n % 3 == 0 else "sash", (-8, -5), (6, 8), (41 - n, 42 - n))
    # The leather apron from his chest to his knees, its strap round his neck.
    for k in range(18, 62):
        half = 7.5 if k < 46 else 6.5 if k < 54 else 5.5
        bone = "chest" if k >= 55 else "spine" if k >= 45 else "hips" if k >= 37 else "skirt"
        for x in range(-round(half), round(half)):
            j = front(x, k, lambda v: v[0] in ("chest", "spine", "hips")) if k >= 37 else 6
            j = max(j if j is not None else 6, 6)
            box(bone, "apron", (x, x + 1), (j + 1, j + 2), (k, k + 1))
    for k in range(60, 68):
        for s in (1, -1):
            on_front("apron_dark", (mirror(round(5 - (k - 60) * 0.3), s), k), bones=("chest", "neck"))
    paint("apron_dark", *(c for c, v in cubes.items() if v[1] == "apron" and c[2] in (18, 19)))
    # A powder horn at his right hip.
    for n in range(12):
        tube("hips", "brass" if n in (0, 11) else "rivet" if n == 6 else "apron_light", (32 + n, 33 + n), (11.5, -1 - n * 0.2, 1.8 - n * 0.08, 1.8 - n * 0.08))
    # His face: long and lean, bald, a black moustache, a brass lens on his left eye.
    skull(rx=7.4)
    eyes(sad=-1.2, tired=True)
    nose(long=1)
    mouth(2, 72)
    for x in range(-5, 5):   # the moustache, down at the ends
        box("head", "moustache", (x, x + 1), (8, 9), (74, 76))
    for s in (1, -1):
        box("head", "moustache", (mirror(5, s), mirror(5, s) + 1), (8, 9), (71, 75))
    for x in range(-8, 0):   # the lens: a brass ring, a blue light in it, a strap round his head
        for k in range(75, 84):
            r = math.hypot(x + 4, k - 79)
            if r < 4.2:
                box("head", "core_light" if r < 1 else "core" if r < 2.4 else "brass_dark" if r < 3.2 else "brass", (x, x + 1), (8, 10), (k, k + 1))
    tube("head", "iron", (80, 82), (0, -0.4, 7.9, 8.1), power=5, where=lambda i, j, k: j < 7)
    sprinkle({"skin"}, "soot", 24, lambda c: cubes[c][0] == "head" and c[1] > 4)
    sprinkle({"apron"}, "soot", 40, lambda c: True)
    sprinkle({"glove"}, "glove_dark", 20, lambda c: True)
    rounded({"apron", "boot"}, 3)
    stains("apron", "apron_dark", 16, 1.8)
    stains("apron", "apron_light", 12, 1.4)
    stains("shirt", "shirt_dark", 18, 1.8)
    stains("trousers", "trousers_dark", 14, 1.6)
    return 1.95, ("shade", "lash", "glint", "brow", "core", "core_light", "rivet", "moustache", "iron"), None


# ---------------------------------------------------------------- Tappo
def mozzo():
    COLOURS.update({
        "skin": "e8b08c", "nose": "d99b78", "shade": "cf9477", "mouth": "8a4a3c", "blush": "e09a80", "toe": "cf9477",
        "hair": "3a2a20", "hair_dark": "2a1e17", "hair_light": "4d392b", "tip": "3a2a20",
        "shirt": "e6e1d6", "shirt_dark": "cfc8b8", "patch": "8fa3b8", "stitch": "4d4630",
        "shorts": "7a5a3c", "shorts_dark": "62472f", "rope": "b39a6b",
        "bandana": "5f7a70", "bandana_dark": "4b6259", "dot": "cfc6b2",
        "wood": "9a7144", "wood_dark": "74522f", "mop": "b9b2a2", "mop_dark": "8f887a", "sole": "cf9477",
    })
    w = 1.0
    # Barefoot, short trousers cut off below the knee, rope for a belt.
    two("foot_", "skin", (0, 4), (6.5, 2, 3.6, 6.4), (6.5, 1.4, 3.4, 5.4))
    two("foot_", "skin", (4, 5), (6.5, 0, 3.2, 4.2))
    for s in (1, -1):
        for x in (4, 6, 8):
            paint("toe", *((mirror(x, s), j, 0) for j in range(7, 9)))
    two("shin_", "skin", (5, 21), (6.5, 0, 3.2, 3.6), (6.5, 0, 3.6, 4.0))
    two("shin_", "shorts", (16, 21), (6.5, 0, 4.6, 5.0))
    two("thigh_", "shorts", (21, 39), (6.5, 0, 4.9, 5.3), (5.8, 0, 5.6, 6.0))
    tube("hips", "shorts", (37, 46), (0, 0, 10.4, 6.4))
    tube("hips", "rope", (42, 44), (0, 0.2, 10.8, 6.8))
    # A big shirt, untucked, a patch on it, its sleeves rolled up.
    tube("hips", "shirt", (39, 45), (0, 0.2, 11, 7), (0, 0.2, 10.6, 6.8), fold=(7, 0.05))
    torso("shirt", "skin", 1.04)
    arms("shirt", "skin", 15, rolled=True)
    on_front("patch", *((x, k) for x in range(3, 8) for k in range(47, 52)), bones=("spine",))
    on_front("stitch", *((x, k) for x in (3, 5, 7) for k in (46, 52)), bones=("spine",))
    tube("chest", "skin", (62, 67), (0, 4.2, 2.6, 1.6), power=2)   # the open collar
    # The mop, in his right fist, its head on the deck.
    box("hand_R", "wood", (14, 16), (4, 6), (6, 60))
    paint("wood_dark", *(c for c, v in cubes.items() if v == ("hand_R", "wood") and c[2] % 9 == 0))
    box("hand_R", "wood_dark", (13, 17), (3, 7), (6, 9))
    for x in range(10, 21):
        for y in range(1, 10):
            if math.hypot(x - 14.5, y - 5) < 5.2:
                low = rng.choice((0, 0, 1, 2))
                box("hand_R", "mop" if (x + y) % 3 else "mop_dark", (x, x + 1), (y, y + 1), (low, 6))
    # His face: round, a big grin's start, dark hair everywhere under the bandana.
    skull(rx=9.0)
    eyes(sad=0.8)
    nose()
    on_front("mouth", *((x, 73) for x in range(-3, 3)), (-4, 74), (3, 74), bones=("head",))
    paint("blush", *((mirror(x, s), 7, k) for s in (1, -1) for x in (6, 7) for k in (74, 75)))
    tube("head", "hair", (74, 86), (0, -2.4, 9.8, 7.2), (0, -1.4, 9.6, 8.0), power=4, where=lambda i, j, k: j < -1 or abs(i + 0.5) > 8.4)
    for x in range(-9, 9):   # locks over the brow and out under the bandana
        if (x + 9) % 3 != 1:
            box("head", "hair", (x, x + 1), (7, 9), (83 - (x * 7 % 3), 86))
    tube("head", lambda i, j, k: "dot" if (i * 3 + j + k * 2) % 11 == 0 else "bandana", (84, 92), (0, -0.8, 10.0, 9.0), (0, -1, 8.4, 7.4), power=3)
    tube("head", "bandana", (92, 94), (0, -1.2, 6.6, 5.6), power=3)
    for n in range(14):   # the knot behind, its ends blown back
        box("head", "bandana_dark", (-2 + (n % 2), 2 + (n % 2)), (-11 - n // 2, -9 - n // 2), (86 - n, 89 - n))
    rounded({"hair", "shirt", "bandana"}, 3)
    strands("hair", ("hair_dark", "hair_light"))
    stains("shirt", "shirt_dark", 14, 1.6)
    stains("shorts", "shorts_dark", 12, 1.6)

    def swab(t):   # bent over the mop, pushing it from side to side
        s = math.sin(t * 2 * math.pi)
        return {"chest": {"r": (0.32, 0.3 * s, 0)}, "spine": {"r": (0.12, 0.1 * s, 0)}, "head": {"r": (-0.25, -0.2 * s, 0)},
                "upper_arm_R": {"r": (0.55, 0, 0.1 * s)}, "forearm_R": {"r": (0.3, 0, 0)}, "hand_R": {"r": (-0.9, 0, 0)},
                "upper_arm_L": {"r": (0.8, 0, -0.1 * s)}, "forearm_L": {"r": (0.6, 0, 0)}}

    def clips(rig):
        p.game.clip(rig, "swab", 1.6, [(n / 16, swab(n / 16)) for n in range(17)])
    p.MOMENTS = (("swab", 0.0), ("swab", 0.25), ("walk", 0.25))
    return 1.32, ("shade", "lash", "glint", "brow", "dot", "stitch", "toe", "rope"), clips


COLOURS = dict(FACE)
height, plain, clips = {"nostromo": nostromo, "vedetta": vedetta, "cannoniere": cannoniere, "mozzo": mozzo}[WHO]()
make(HERE, WHO, height, COLOURS, plain, clips=clips)
