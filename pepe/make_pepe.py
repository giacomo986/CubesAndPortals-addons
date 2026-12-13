# Pepe "Miccia", a boy with welder's goggles and a bandolier of dynamite: a
# secondary character of the story, built cube by cube on the robot's own
# skeleton. A prototype to be approved: nothing here is a mod yet.
#
#   flatpak run --env=CNP_GAME="$CNP_GAME" org.blender.Blender --background --python "$PWD/pepe/make_pepe.py"
#
# from this repository's top, with the game checked out at $CNP_GAME. The shapes
# and colours follow a concept picture that shows only his front: his sides and
# back are made up here.
#
# Every cube is CELL across and follows one bone whole, so the robot's clips
# play on him as they are; "death" is the one every creature has (tip_over,
# tools/make_pet_models.py). Each bone's cubes are a closed shell, so a bent
# elbow shows a face and not a hole. A cube takes one of SHADES shades of its
# colour, so that cubes side by side can be told apart.
#
# Writes pepe.gltf and pepe.bin beside this file, and views of him to
# $PEPE_LOOK (~/.cache/cnp_look): pepe_<view>.png at rest, pepe_<clip>.png in
# the middle of a few clips.
import importlib.util
import os
import random
import sys

import bpy
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.environ.get("CNP_GAME", os.path.join(HERE, "..", "..", "CubesAndPortals"))
LOOK = os.environ.get("PEPE_LOOK", os.path.expanduser("~/.cache/cnp_look"))
bpy.ops.wm.open_mainfile(filepath=os.path.join(ROOT, "assets", "blender", "robot18.blend"))

_spec = importlib.util.spec_from_file_location(
    "make_villager_models", os.path.join(ROOT, "tools", "make_villager_models.py"))
game = importlib.util.module_from_spec(_spec)
sys.modules["make_villager_models"] = game
_spec.loader.exec_module(game)

ROBOT = bpy.data.objects["Robot_Rig"].scale.x
SCALE = ROBOT * 0.75   # his skeleton, three quarters of the robot's
CELL = 0.04            # metres a cube
C = CELL / SCALE       # the same in the rig's own space, where he is built
SHADES = (0.86, 1.0, 1.12)
PLAIN = {"white", "pupil", "mouth", "lens", "glint"}   # one shade: a face stays clean
TAG = "pepe"           # what its files are called (make_pepe_2cm.py makes its own)
NAME = "pepe"          # what its materials are called
STEADY = False         # a cube's shade by its place: two models of one man differ only where they do
SOFT = {}              # parts that bend between bones (people.py): name -> weights at a place
MOMENTS = (("walk", 0.25), ("run", 0.25), ("mine", 0.5), ("death", 1.0))   # a clip, and when in it
VIEW, MID = 1.9, 0.82  # the pictures: metres across, and the height they look at

# sRGB, as read off the concept.
COLOURS = {
    "skin": "e8a582", "nose": "d98a6c", "mouth": "a9604b", "soot": "a3765f",
    "hair": "5f3622", "tip": "2b2320", "white": "f2efe8", "pupil": "24160f", "brow": "33201a",
    "brass": "b09a58", "lens": "28323a", "glint": "71838c", "strap": "4a2f22",
    "shirt": "9a9069", "hem": "7c734f", "denim": "4c6473", "denim_dark": "394d5b", "patch": "96714a",
    "cuff": "a8a292", "belt": "5f3f28", "steel": "a9abad", "gold": "d9a22c",
    "red": "c4241f", "band": "43291e", "fuse": "dccfa8", "pouch": "827a4c", "blue": "2c5c84",
    "glove": "7d5430", "glove_dark": "5c3c22", "boot": "8a5630", "sole": "3e2a1e",
}

cubes = {}   # (i, j, k): (bone, colour); x right, y ahead, z up, a cube's low corner at i * C


def box(bone, colour, x, y, z):
    """Cubes from the first number of each pair up to, not with, the second."""
    for i in range(*x):
        for j in range(*y):
            for k in range(*z):
                cubes[i, j, k] = (bone, colour)


def both(bone, colour, x, y, z):
    """The same on the two sides: x and the bone (named without its _R) given for the right."""
    side = bone.endswith("_")
    box(bone + "R" * side, colour, x, y, z)
    box(bone + "L" * side, colour, (-x[1], -x[0]), y, z)


def legs():
    both("foot_", "sole", (1, 5), (-2, 4), (0, 1))
    both("foot_", "boot", (1, 5), (-2, 4), (1, 2))
    both("shin_", "boot", (1, 5), (-2, 2), (2, 4))
    both("shin_", "sole", (2, 4), (1, 2), (2, 4))         # laces
    both("shin_", "skin", (2, 4), (-1, 1), (4, 5))
    both("shin_", "cuff", (1, 5), (-2, 2), (5, 7))        # turned up, a cube wider
    both("shin_", "cuff", (5, 6), (-2, 2), (5, 7))
    both("shin_", "cuff", (1, 5), (2, 3), (5, 7))
    both("shin_", "cuff", (1, 5), (-3, -2), (5, 7))
    both("shin_", "denim", (1, 5), (-2, 2), (7, 8))
    both("thigh_", "denim", (1, 5), (-2, 2), (8, 14))
    both("thigh_", "patch", (2, 4), (1, 2), (8, 11))
    both("thigh_", "denim_dark", (5, 6), (-1, 1), (9, 11))   # a side pocket


def torso():
    box("hips", "denim", (-4, 4), (-2, 2), (13, 15))
    box("hips", "belt", (-4, 4), (-3, 3), (15, 16))
    box("hips", "steel", (-1, 1), (2, 3), (15, 16))
    box("spine", "denim", (-4, 4), (-2, 2), (16, 20))
    box("chest", "shirt", (-4, 4), (-2, 2), (20, 24))
    box("chest", "denim", (-3, 3), (1, 2), (20, 22))      # the bib
    box("spine", "denim_dark", (-2, 1), (1, 2), (18, 20))   # its pocket
    for x in (-3, 2):                                     # the straps, over the shoulders
        box("chest", "denim", (x, x + 1), (1, 2), (22, 24))
        box("chest", "denim", (x, x + 1), (-2, 2), (23, 24))
        box("chest", "denim", (x, x + 1), (-2, -1), (20, 24))
        box("chest", "gold", (x, x + 1), (1, 2), (22, 23))
    box("neck", "skin", (-2, 2), (-1, 1), (24, 26))
    # The bandolier, from his right hip to his left shoulder: red sticks on a
    # dark band, a fuse out of every other one; the band alone behind.
    for n in range(8):
        x, z = 3 - n, 16 + n
        for k in range(z - 1, min(z + 2, 25)):
            bone = "spine" if k < 20 else "chest"
            box(bone, "band" if n % 3 == 2 else "red", (x, x + 1), (2, 4 if n % 3 != 2 else 3), (k, k + 1))
            box(bone, "band", (x, x + 1), (-3, -2), (k, k + 1))
        if n % 3 == 0 and z + 2 < 24:
            box("spine" if z + 2 < 20 else "chest", "fuse", (x, x + 1), (2, 3), (z + 2, z + 3))
    box("chest", "band", (-4, -2), (-3, 3), (24, 25))
    # The pouches: charges and a coil of wire in one, tools in the other.
    both("hips", "pouch", (2, 5), (2, 4), (11, 14))
    both("hips", "hem", (2, 5), (3, 4), (13, 14))
    box("hips", "red", (2, 3), (2, 4), (14, 15))
    box("hips", "blue", (4, 5), (2, 4), (14, 15))
    box("hips", "gold", (3, 4), (3, 4), (14, 15))
    box("hips", "red", (-3, -2), (2, 3), (14, 15))
    box("hips", "gold", (-5, -4), (3, 4), (14, 15))
    box("hips", "steel", (-4, -3), (2, 3), (14, 16))      # a spanner, its two jaws up
    box("hips", "steel", (-5, -2), (2, 3), (16, 17))
    box("hips", "steel", (-5, -4), (2, 3), (17, 18))
    box("hips", "steel", (-3, -2), (2, 3), (17, 18))


def arms():
    both("upper_arm_", "shirt", (4, 7), (-2, 2), (20, 24))
    both("upper_arm_", "hem", (4, 7), (-2, 2), (20, 21))
    both("upper_arm_", "skin", (4, 6), (-1, 1), (18, 20))
    both("forearm_", "skin", (4, 6), (-1, 1), (14, 18))
    both("forearm_", "glove_dark", (4, 7), (-2, 2), (13, 15))
    both("hand_", "glove", (4, 6), (-2, 2), (10, 13))
    both("hand_", "glove_dark", (4, 6), (-2, 2), (10, 11))
    both("hand_", "glove", (4, 5), (2, 3), (11, 13))      # the thumb


def spike(base, step, length):
    """A tuft of hair from `base` along `step`: two cubes thick, then one, the
    last singed. Where it steps aside the corner is filled, so that no cube
    hangs by an edge."""
    last = None
    for n in range(length):
        at = [round(b + s * n) for b, s in zip(base, step)]
        w = 2 if n < length - 1 else 1
        if w == 1:   # clear of the two-cube block before it, the way it grows
            at = [c + (d > 0.5) for c, d in zip(at, step)]
        colour = "tip" if n == length - 1 else "hair"
        if w == 1 and last:
            link = list(last)
            for a in range(3):
                link[a] = at[a]
                cubes.setdefault(tuple(link), ("head", colour))
        for i in range(w):
            for j in range(w):
                for k in range(w):
                    cubes.setdefault((at[0] + i, at[1] + j, at[2] + k), ("head", colour))
        last = at


def head():
    box("head", "skin", (-4, 4), (-3, 3), (25, 26))       # the chin
    box("head", "skin", (-5, 5), (-4, 4), (26, 34))
    both("head", "skin", (5, 6), (-1, 1), (28, 31))       # ears
    box("head", "mouth", (-2, 2), (3, 4), (26, 27))
    box("head", "nose", (-1, 1), (4, 5), (28, 29))
    both("head", "white", (1, 4), (3, 4), (28, 30))
    both("head", "pupil", (2, 3), (3, 4), (28, 30))
    both("head", "brow", (1, 2), (3, 4), (30, 31))        # a frown: low inside
    both("head", "brow", (2, 4), (3, 4), (31, 32))
    both("head", "brow", (4, 5), (3, 4), (32, 33))
    for c in ((3, 3, 27), (-5, 3, 27), (-4, 3, 27), (0, 3, 31), (4, 3, 28)):
        cubes[c] = ("head", "soot")
    # The hair: a cap over the skull, down the back and before the ears.
    box("head", "hair", (-6, 6), (-5, 2), (31, 35))
    box("head", "hair", (-5, 5), (-5, 4), (34, 36))
    box("head", "hair", (-4, 4), (-4, 3), (36, 37))
    box("head", "hair", (-5, 5), (-5, -3), (27, 34))
    both("head", "hair", (5, 6), (-4, -1), (28, 31))
    # The goggles, pushed up on the brow, and their strap round the head.
    box("head", "strap", (-7, 7), (-6, 2), (33, 34))
    box("head", "strap", (-5, 5), (4, 5), (33, 34))
    for x in (1, -5):
        box("head", "brass", (x, x + 4), (4, 6), (32, 36))
        for i in (x, x + 3):                              # the corners off: round
            for k in (32, 35):
                for j in (4, 5):
                    del cubes[i, j, k]
        box("head", "lens", (x + 1, x + 3), (5, 6), (33, 35))
        cubes[x + 2, 5, 34] = ("head", "glint")
    box("head", "strap", (-1, 1), (4, 5), (33, 34))
    # Tufts every way but forward, where the face is.
    for base, step, length in (
            ((-1, 0, 36), (0.4, 0.2, 1), 4), ((2, 1, 35), (0.7, 0.1, 1), 4), ((-4, 1, 35), (-0.7, 0.2, 1), 4),
            ((-1, -4, 35), (-0.3, -0.6, 1), 4), ((3, -3, 35), (0.7, -0.5, 1), 3), ((-5, -3, 35), (-0.7, -0.5, 1), 3),
            ((5, 0, 33), (1, 0, 0.8), 4), ((-7, 0, 33), (-1, 0, 0.8), 4),
            ((5, -3, 30), (1, -0.2, 0.4), 3), ((-7, -3, 30), (-1, -0.2, 0.4), 3),
            ((5, -4, 28), (0.8, -0.2, -0.6), 3), ((-7, -4, 28), (-0.8, -0.2, -0.6), 3),
            ((2, -6, 33), (0.2, -1, 0.6), 3), ((-4, -6, 33), (-0.2, -1, 0.6), 3), ((-1, -6, 31), (0, -1, 0.3), 3),
            ((3, -6, 28), (0.2, -0.6, -0.7), 3), ((-5, -6, 28), (-0.2, -0.6, -0.7), 3), ((-1, -6, 27), (0, -0.5, -1), 3)):
        spike(base, step, length)
    box("head", "hair", (-1, 1), (4, 5), (34, 37))        # a lock over the bridge
    box("head", "hair", (0, 1), (4, 5), (32, 33))


SIDES = [  # the way out, and the corners seen from there anticlockwise
    ((1, 0, 0), ((1, 0, 0), (1, 1, 0), (1, 1, 1), (1, 0, 1))),
    ((-1, 0, 0), ((0, 1, 0), (0, 0, 0), (0, 0, 1), (0, 1, 1))),
    ((0, 1, 0), ((1, 1, 0), (0, 1, 0), (0, 1, 1), (1, 1, 1))),
    ((0, -1, 0), ((0, 0, 0), (1, 0, 0), (1, 0, 1), (0, 0, 1))),
    ((0, 0, 1), ((0, 0, 1), (1, 0, 1), (1, 1, 1), (0, 1, 1))),
    ((0, 0, -1), ((0, 1, 0), (1, 1, 0), (1, 0, 0), (0, 0, 0))),
]


def linear(hex_, shade):
    out = []
    for i in (0, 2, 4):
        c = min(1.0, int(hex_[i:i + 2], 16) / 255 * shade)
        out.append(c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4)
    return out


def build(rig):
    used = sorted({c for _, c in cubes.values()})
    slot, mats = {}, []
    for c in used:
        for s, shade in enumerate((1.0,) if c in PLAIN else SHADES):
            slot[c, s] = len(mats)
            mats.append(game.material(f"{NAME}_{c}_{s}", linear(COLOURS[c], shade)))
    rng = random.Random(7)
    verts, faces, fmat, groups = [], [], [], {}
    for at in sorted(cubes):
        bone, colour = cubes[at]
        if STEADY:
            rng.seed(at[0] * 73856093 ^ at[1] * 19349663 ^ at[2] * 83492791)
        s = 0 if colour in PLAIN else rng.randrange(len(SHADES))
        for way, corners in SIDES:
            beside = cubes.get(tuple(a + w for a, w in zip(at, way)))
            if beside and beside[0] == bone:
                continue
            n = len(verts)
            verts += [tuple((a + c) * C for a, c in zip(at, corner)) for corner in corners]
            faces.append((n, n + 1, n + 2, n + 3))
            fmat.append(slot[colour, s])
            groups.setdefault(bone, []).extend(range(n, n + 4))
    me = bpy.data.meshes.new("Pepe_Mesh")
    me.from_pydata(verts, [], faces)
    for m in mats:
        me.materials.append(m)
    me.polygons.foreach_set("material_index", fmat)
    ob = bpy.data.objects.new("Pepe_Mesh", me)
    bpy.context.scene.collection.objects.link(ob)
    for bone, idx in groups.items():
        assert bone in rig.data.bones or bone in SOFT, bone
        ob.vertex_groups.new(name=bone).add(idx, 1.0, "REPLACE")
    ob.parent = rig
    ob.modifiers.new("Armature", "ARMATURE").object = rig
    for f in me.polygons[:]:   # every face looks out of its cube
        assert f.normal.length > 0.9
    top = max(v[2] for v in verts) * SCALE
    print(f"{NAME}: {len(cubes)} cubes of {CELL * 100:g} cm, {len(faces)} faces, {len(mats)} materials, {top:.2f} m tall")
    return ob


def look(rig):
    os.makedirs(LOOK, exist_ok=True)
    sc = bpy.context.scene
    sc.render.engine = "BLENDER_EEVEE"
    sc.view_settings.view_transform = "Standard"
    world = sc.world = bpy.data.worlds.new("look")
    world.use_nodes = True
    back = next(n for n in world.node_tree.nodes if n.type == "BACKGROUND")
    back.inputs["Color"].default_value, back.inputs["Strength"].default_value = (0.8, 0.85, 0.9, 1), 0.6
    sun = bpy.data.objects.new("sun", bpy.data.lights.new("sun", "SUN"))
    sc.collection.objects.link(sun)
    sun.data.energy = 2.6
    sc.render.film_transparent = False
    sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = 900, 1200, 100
    cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
    sc.collection.objects.link(cam)
    sc.camera = cam
    cam.data.type, cam.data.ortho_scale = "ORTHO", VIEW

    def shot(name, d, at=None):
        d, at = Vector(d).normalized(), at or (0, 0, MID)
        cam.location = Vector(at) + d * 6
        sun.rotation_euler = (d + Vector((-0.5 * d.y, 0.5 * d.x, 0.7))).to_track_quat("Z", "Y").to_euler()
        cam.rotation_euler = d.to_track_quat("Z", "Y").to_euler()
        sc.render.filepath = os.path.join(LOOK, f"{TAG}_{name}.png")
        bpy.ops.render.render(write_still=True)

    tracks = rig.animation_data.nla_tracks
    for tr in tracks:
        tr.mute = True
    for name, d in (("front", (0, 1, 0)), ("quarter", (0.7, 0.9, 0.4)), ("side", (1, 0, 0)), ("back", (0, -1, 0))):
        shot(name, d)
    for name, t in MOMENTS:
        tr = tracks[name]
        tr.mute = False
        a, b = tr.strips[0].frame_start, tr.strips[0].frame_end
        sc.frame_set(int(a + (b - a) * t))
        shot(name, (0.7, 0.9, 0.4), (0.75, 0, 0.4) if name == "death" else None)
        tr.mute = True
    for tr in tracks:
        tr.mute = False
    sc.frame_set(0)
    bpy.data.objects.remove(cam)
    bpy.data.objects.remove(sun)


def make():
    """The cubes there are now, on a rig with its clips: looked at and written."""
    bpy.context.scene.render.fps = game.FPS
    rig = game.new_rig("Pepe_Rig", SCALE)
    for o in list(bpy.data.objects):
        if o is not rig:
            bpy.data.objects.remove(o)
    ob = build(rig)
    game.pets.tip_over(rig, [ob])
    look(rig)
    game.export(rig, ob, os.path.join(HERE, TAG + ".gltf"))
    print("wrote", os.path.join(HERE, TAG + ".gltf"))


if __name__ == "__main__":
    legs(), torso(), arms(), head()
    make()
