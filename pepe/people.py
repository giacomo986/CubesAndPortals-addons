# What the story's grown-up figures are made with (bruno/, tobia/, lisandra/,
# morte/ beside this folder): Pepe's way of building (make_pepe_2cm.py), on a
# grid fine enough for somebody 1.7 to 2 metres tall in cubes of about 2 cm.
#
# The robot's joints, in this grid's cubes (x right, y ahead, z up):
#   ankle 5, knee 21, hip 38 (legs at x 6), waist 45, ribs 55, neck 67, head 70,
#   shoulder 64 (arms at x 14), elbow 49, wrist 35, fingertips about 27.
#
# A part named in SOFT (a skirt, a coat's tails, a veil) is bent between the
# bones it hangs from, corner by corner, where everything else follows one bone
# whole.
import json
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy   # noqa: E402
import make_pepe as p   # noqa: E402
import make_pepe_2cm as fine   # noqa: E402
from mathutils import Matrix   # noqa: E402
from make_pepe_2cm import box, both, cubes, dot, open_axes, paint, rng, rounded, stains, tuft   # noqa: E402,F401

p.C *= 0.72   # Pepe's 2 cm grid, finer: the joints above
FOREARM = 14.42   # cubes from elbow to wrist


def clamp(v):
    return max(0.0, min(1.0, v))


def skirt(x, z):
    """Cloth round the legs: held at the waist, with the legs further down,
    the two sides running into one another across the middle."""
    hips, low = clamp((z - 21) / 23), 0.6 * clamp((21 - z) / 12)
    right = clamp((x + 7) / 14)
    right = right * right * (3 - 2 * right)
    return {"hips": hips, "thigh_R": (1 - hips) * (1 - low) * right, "thigh_L": (1 - hips) * (1 - low) * (1 - right),
            "shin_R": (1 - hips) * low * right, "shin_L": (1 - hips) * low * (1 - right)}


def veil(x, z):
    """What falls from the head over the shoulders and lies on the back."""
    head = clamp((z - 58) / 14)
    return {"head": head, "chest": 1 - head}


p.SOFT = {"skirt": skirt, "veil": veil}


def tube(bone, colour, z, low, high=None, power=4, fold=None, where=None):
    """A rounded column from z[0] up to z[1]: `low` and `high` are the middle and
    the half widths (x, y, rx, ry) at its two ends, `fold` (how many, how deep)
    ripples it. The colour may be a function of the cube."""
    high = high or low
    for k in range(*z):
        t = (k + 0.5 - z[0]) / (z[1] - z[0])
        cx, cy, rx, ry = (a + (b - a) * t for a, b in zip(low, high))
        for i in range(math.floor(cx - rx * 1.3), math.ceil(cx + rx * 1.3)):
            for j in range(math.floor(cy - ry * 1.3), math.ceil(cy + ry * 1.3)):
                x, y = (i + 0.5 - cx) / rx, (j + 0.5 - cy) / ry
                wide = 1 + fold[1] * math.cos(fold[0] * math.atan2(y, x)) if fold else 1
                if (abs(x) ** power + abs(y) ** power) ** (1 / power) <= wide and (not where or where(i, j, k)):
                    cubes[i, j, k] = (bone, colour(i, j, k) if callable(colour) else colour)


def two(bone, colour, z, low, high=None, **more):
    """The same on the two sides, given for the right."""
    for s, end in ((1, "R"), (-1, "L")):
        tube(bone + end, colour, z, (low[0] * s, *low[1:]), high and (high[0] * s, *high[1:]), **more)


def mirror(x, s):
    return x if s > 0 else -1 - x


def front(i, k, within=lambda v: True):
    """The foremost cube of a column seen from ahead."""
    js = [c[1] for c, v in cubes.items() if c[0] == i and c[2] == k and within(v)]
    return max(js) if js else None


def on_front(colour, *at, bones=None):
    """Paints the foremost cubes at (x, z)."""
    for i, k in at:
        j = front(i, k, lambda v: bones is None or v[0] in bones)
        if j is not None:
            paint(colour, (i, j, k))


def skull(skin="skin", rx=8.5):
    """A head's flesh: a flat face at y 7, a chin below it."""
    tube("head", skin, (70, 74), (0, 0.5, rx - 3.5, 5.5), (0, 0, rx - 0.5, 7.5), power=5)
    tube("head", skin, (74, 88), (0, 0, rx, 8), power=7)
    both("head", skin, (int(rx), int(rx) + 3), (-2, 2), (76, 81))   # ears


def eyes(iris="iris", lid="lash", sad=0, tired=False):
    """Two eyes of five by four, on the face at y 7; their brows, the inner end
    lifted by `sad` (lowered when it is negative)."""
    for s in (1, -1):
        for x in range(2, 7):
            for k in range(77, 81):
                paint("white" if x in (2, 6) or (x == 5 and k == 77) else iris, (mirror(x, s), 7, k))
            paint(lid, (mirror(x, s), 7, 81))
            if tired:
                paint(lid, (mirror(x, s), 7, 80))
                paint("shade", (mirror(x, s), 7, 76))
        paint("pupil", *((mirror(x, s), 7, k) for x in (3, 4) for k in (78, 79)))
        for x in range(1, 8):
            k = 83 + round(sad * (4 - x) / 4)
            dot("head", "brow", (mirror(x, s), 8, k), (mirror(x, s), 8, k + 1))
    paint("glint", (3, 7, 80 - tired), (-5, 7, 80 - tired))


def nose(colour="nose", long=0):
    box("head", colour, (-1, 1), (8, 9), (75, 79 + long))
    box("head", colour, (-2, 2), (8, 9), (75, 77))
    box("head", colour, (-1, 1), (9, 10), (75, 77))


def strands(base, others, part=("head",)):
    """Hair's colour runs down a column and changes now and then."""
    tone = {}
    for c in sorted(c for c, v in cubes.items() if v[1] == base and v[0] in part):
        if c[:2] not in tone or rng.random() < 0.14:
            tone[c[:2]] = rng.choice((base, base, *others))
        paint(tone[c[:2]], c)


def sprinkle(on, colour, count, where):
    """Specks of a colour on the cubes that show."""
    there = sorted(c for c, v in cubes.items() if v[1] in on and where(c) and open_axes(c))
    paint(colour, *rng.sample(there, min(count, len(there))))


def ragged(bone, colours, low, deep):
    """A torn hem: the columns of cloth that reach `low` end at their own height."""
    for at in {(c[0] // 2, c[1] // 2) for c, v in cubes.items() if v[0] == bone and c[2] == low}:
        cut = rng.choice((0, 0, 1, 2, 2, 3, deep))
        for c in [c for c, v in cubes.items() if v[0] == bone and v[1] in colours
                  and (c[0] // 2, c[1] // 2) == at and c[2] < low + cut]:
            del cubes[c]


def hold_upright(rig, names, upper, fore):
    """The clips `names` with the right arm kept as it carries a staff: the
    upper arm and the forearm turned forward by so many radians, and the hand
    turned back, so that what it holds stays upright however the body moves."""
    scene, tracks = bpy.context.scene, rig.animation_data.nla_tracks
    arm = [rig.pose.bones[b] for b in ("upper_arm_R", "forearm_R", "hand_R")]
    for name in names:
        for tr in tracks:
            tr.mute = tr.name != name
        strip = tracks[name].strips[0]
        act = strip.action.copy()
        body = []
        for f in range(int(act.frame_range[0]), int(act.frame_range[1]) + 1):
            scene.frame_set(f)
            body.append((f, rig.pose.bones["chest"].matrix.copy()))
        tracks[name].mute = True
        rig.animation_data.action = act
        rig.animation_data.action_slot = act.slots[0]   # the robot's own, not a new one
        for f, chest in body:
            at = chest @ rig.data.bones["chest"].matrix_local.inverted()   # from rest to here
            for pb, turn in zip(arm, (upper, fore, None)):
                rest = pb.bone.matrix_local
                if turn is None:   # as at rest in the rig's own axes
                    turned = at.to_3x3().inverted().to_4x4()
                else:
                    turned = Matrix.Rotation(turn, 4, "X")
                head = Matrix.Translation(pb.bone.head_local)
                whole = at @ head @ turned @ head.inverted()
                pb.matrix_basis = rest.inverted() @ at.inverted() @ whole @ rest
                at = whole
                pb.rotation_mode = "QUATERNION"
                pb.keyframe_insert("rotation_quaternion", frame=f)
                pb.keyframe_insert("location", frame=f)
        rig.animation_data.action = None
        strip.action = act
        strip.action_slot = act.slots[0]
        for pb in rig.pose.bones:
            pb.matrix_basis = Matrix.Identity(4)
    for tr in tracks:
        tr.mute = False


def prop(here, name, colours, plain=()):
    """The cubes there are, about the grip of a fist at (0, 0, 0), as a held
    item's model: its cubes as big as those of whoever's forearm this grid is."""
    p.COLOURS.update(colours)
    p.PLAIN |= set(plain)
    for o in list(bpy.data.objects):
        bpy.data.objects.remove(o)
    assert not fine.stray(), "in pieces"
    p.NAME = name
    p.C = p.SCALE = None   # not a body's
    size = 0.21 / FOREARM   # the game draws it forearm / 0.21 times as big
    slot, verts, faces, fmat = {}, [], [], []
    me = bpy.data.meshes.new(name)
    for at in sorted(cubes):
        colour = cubes[at][1]
        s = 1 if colour in p.PLAIN else rng.randrange(3)
        if (colour, s) not in slot:
            slot[colour, s] = len(slot)
            me.materials.append(p.game.material(f"{name}_{colour}_{s}", p.linear(p.COLOURS[colour], p.SHADES[s])))
        for way, corners in p.SIDES:
            if tuple(a + w for a, w in zip(at, way)) in cubes:
                continue
            n = len(verts)
            verts += [tuple((a + c) * size for a, c in zip(at, corner)) for corner in corners]
            faces.append((n, n + 1, n + 2, n + 3))
            fmat.append(slot[colour, s])
    me.from_pydata(verts, [], faces)
    me.polygons.foreach_set("material_index", fmat)
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    bpy.ops.object.select_all(action="DESELECT")
    ob.select_set(True)
    path = os.path.join(here, name + ".gltf")
    bpy.ops.export_scene.gltf(filepath=path, export_format="GLTF_SEPARATE", use_selection=True, export_yup=True,
                              export_animations=False, export_materials="EXPORT", export_image_format="NONE")
    fine.for_game(path)


def make(here, name, height, colours, plain=(), clips=None):
    """The cubes there are, `height` metres tall, as here/name.gltf; `clips` is
    given the rig, to add or change its clips."""
    p.COLOURS.update(colours)
    p.PLAIN |= set(plain)
    for piece in fine.stray():
        print("apart from the rest, left out:", len(piece), piece[0], cubes[piece[0]])
        for c in piece:
            del cubes[c]
    low, top = min(c[2] for c in cubes), max(c[2] for c in cubes) + 1
    assert low == 0, low
    p.CELL = height / top
    p.SCALE = p.CELL / p.C
    p.HERE, p.TAG, p.NAME = here, name, name
    p.VIEW, p.MID = height * 1.15, height * 0.5
    plain_build = p.build

    def build(rig):
        ob = fine.light(plain_build(rig))
        for part, weights in p.SOFT.items():
            group = ob.vertex_groups.get(part)
            if not group:
                continue
            for v in ob.data.vertices:
                if v.groups[0].group != group.index:
                    continue
                for bone, w in weights(v.co.x / p.C, v.co.z / p.C).items():
                    if w > 0.001:
                        (ob.vertex_groups.get(bone) or ob.vertex_groups.new(name=bone)).add([v.index], w, "REPLACE")
            ob.vertex_groups.remove(group)
        for v in ob.data.vertices:
            assert 1 <= len(v.groups) <= 4 and abs(sum(g.weight for g in v.groups) - 1) < 1e-3
        if clips:
            clips(rig)
        return ob
    p.build = build
    p.make()
    fine.for_game(os.path.join(here, name + ".gltf"))
    with open(os.path.join(here, name + ".gltf")) as f:
        g = json.load(f)
    corners = sum(g["accessors"][q["attributes"]["POSITION"]]["count"] for m in g["meshes"] for q in m["primitives"])
    assert corners <= 65535, f"{corners} vertices: the game draws nothing past 65535, and says so only in its log"
    print(f"{name}: {corners} vertices of 65535")
