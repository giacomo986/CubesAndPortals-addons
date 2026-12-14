# Pepe again at twice the definition: cubes of 2 cm, 1.6 once he is brought
# down to a boy's height (SMALLER). A prototype beside
# make_pepe.py's, to choose between.
#
#   flatpak run --env=CNP_GAME="$CNP_GAME" org.blender.Blender --background --python "$PWD/pepe/make_pepe_2cm.py"
#
# The body of make_pepe.py is taken, each cube made eight, its corners rounded
# off, and what the finer cube has room for is made again: the face, the round
# goggles, the sticks of the bandolier, the hair's tufts and strands, stitches,
# laces, fingers, stains. Everything below is in the fine cubes: twice the
# numbers of make_pepe.py. Writes pepe_2cm.gltf and pepe_2cm_<n>.bin, views pepe_2cm_*.png.
import math
import json
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bmesh   # noqa: E402
import make_pepe as p   # noqa: E402
from make_pepe import both, box, cubes   # noqa: E402

p.COLOURS.update({
    "hair_dark": "452618", "hair_light": "7a4a2e", "skin_dark": "cf8b69", "lip": "c77e66",
    "iris": "4b2d1c", "brass_dark": "7d6a36", "red_dark": "97201b", "worn": "6b7358", "rust": "7a5f4a",
    "dirt": "776a47", "boot_dark": "68401f", "stitch": "cbbd97", "flap": "978e5a",
})
p.PLAIN |= {"iris", "lip", "skin_dark", "stitch", "brass_dark"}
p.TAG, p.CELL, p.C = "pepe_2cm", p.CELL / 2, p.C / 2
# A boy of eleven beside the robot's 1.8 m: built at 1.66 tall, hair and all,
# and the whole of him brought down to 1.30, his cubes with him.
SMALLER = 1.30 / 1.66
p.SCALE, p.CELL = p.SCALE * SMALLER, p.CELL * SMALLER
p.SHADES = (0.92, 1.0, 1.07)   # closer than the big cubes': so many of them would be noise
rng = random.Random(3)
WAYS = [w for w, _ in p.SIDES]


def dot(bone, colour, *at):
    for c in at:
        cubes[c] = (bone, colour)


def paint(colour, *at):
    """A colour on cubes that are there already."""
    for c in at:
        if c in cubes:
            cubes[c] = (cubes[c][0], colour)


def open_axes(c):
    """Along how many axes a cube has an open side."""
    return len({next(a for a in range(3) if w[a]) for w in WAYS
                if tuple(x + d for x, d in zip(c, w)) not in cubes})


def rounded(colours, axes, where=lambda c: True):
    """Corners (axes 3) or edges too (2) taken off what has those colours."""
    for c in [c for c, (_, col) in cubes.items() if col in colours and where(c) and open_axes(c) >= axes]:
        del cubes[c]


def double():
    old = dict(cubes)
    cubes.clear()
    for (i, j, k), v in old.items():
        if v[0] == "head" and j >= 4:
            continue   # the nose, the goggles and the lock, made again
        if v[1] in ("red", "band", "fuse") and j >= 2 and k >= 15:
            continue   # the bandolier's front, too
        for a in (0, 1):
            for b in (0, 1):
                for c in (0, 1):
                    cubes[2 * i + a, 2 * j + b, 2 * k + c] = v


def stains(on, colour, count, r):
    """Blots of a colour on cubes that show and have the colour `on`."""
    there = sorted(c for c, (_, col) in cubes.items() if col == on and open_axes(c))
    for at in rng.sample(there, count):
        for c in there:
            if math.dist(c, at) < r * rng.uniform(0.6, 1.1):
                paint(colour, c)


def face():
    box("head", "skin", (-10, 10), (7, 8), (52, 64))
    for k, w in ((50, 5), (51, 7), (52, 8), (53, 9)):     # narrowing to the chin
        for c in [c for c in cubes if c[2] == k and cubes[c][0] == "head" and cubes[c][1] in ("skin", "soot", "mouth")]:
            if not -w <= c[0] < w:
                del cubes[c]
    for s in (1, -1):
        def at(x):
            return x if s > 0 else -1 - x
        for x in range(3, 8):
            for k in range(56, 60):
                dot("head", "iris" if 4 <= x < 7 else "white", (at(x), 7, k))
            dot("head", "skin_dark", (at(x), 7, 55))
            dot("head", "brow", (at(x), 7, 60))           # the lashes
        dot("head", "pupil", *((at(x), 7, k) for x in (4, 5) for k in (57, 58)))
        for x in range(1, 9):                             # the brows, low inside: a scowl
            k = 61 + x // 3
            dot("head", "brow", (at(x), 8, k), (at(x), 8, k + 1))
            dot("head", "skin", (at(x), 7, k), (at(x), 7, k + 1))
        dot("head", "skin_dark", *((s * 11 - (s < 0), 1, k) for k in range(57, 61)))   # in the ear
    dot("head", "glint", (5, 7, 59), (-5, 7, 59))         # lit from one side
    box("head", "nose", (-1, 1), (8, 9), (55, 58))
    box("head", "nose", (-2, 2), (8, 9), (55, 57))
    box("head", "nose", (-1, 1), (9, 10), (55, 56))
    box("head", "mouth", (-4, 4), (7, 8), (53, 54))
    box("head", "lip", (-2, 2), (7, 8), (52, 53))
    dot("head", "skin_dark", (-5, 7, 54), (4, 7, 54))
    for x, k in ((7, 54), (-8, 55), (1, 62), (-7, 53), (8, 62)):   # soot
        paint("soot", *((x + a, 7, k + b) for a, b in ((0, 0), (1, 0), (0, 1), (-1, -1), (1, 1)) if rng.random() < 0.85
                        and cubes.get((x + a, 7, k + b), ("", ""))[1] == "skin"))


def goggles():
    box("head", "strap", (-11, 11), (7, 9), (66, 68))
    for cx in (6, -6):
        for i in range(cx - 5, cx + 5):
            for k in range(63, 73):
                r = math.hypot(i + 0.5 - cx, k + 0.5 - 68)
                if r < 3.1:
                    band = (i - cx - (k - 68)) % 7   # light across the glass
                    box("head", "glint" if band in (0, 1) else "lens", (i, i + 1), (8, 10), (k, k + 1))
                elif r < 4.6:
                    box("head", "brass_dark", (i, i + 1), (8, 10), (k, k + 1))
                    box("head", "brass", (i, i + 1), (10, 11), (k, k + 1))
        dot("head", "gold", (cx - 1, 11, 72), (cx, 11, 72), (cx - 1, 11, 63), (cx, 11, 63))
        for i in (cx - 1, cx):
            for k in (63, 72):
                cubes.pop((i, 11, k))
                paint("gold", (i, 10, k))
    box("head", "strap", (-2, 2), (9, 10), (66, 69))


def tuft(base, step, length, width=4):
    """Hair from `base` along `step`, curling up a little, `width` cubes thick
    and thinning to one; its last quarter singed."""
    n_all = length * 2
    for n in range(n_all):
        t = n / n_all
        curl = 1.6 * t * t * (1 if step[2] > -0.3 else -0.6)
        at = [b + s * n / 2 for b, s in zip(base, step)]
        at[2] += curl
        w = max(1.0, width * (1 - t) ** 0.8)
        lo = [math.floor(a - w / 2 + 0.5) for a in at]
        for i in range(round(w)):
            for j in range(round(w)):
                for k in range(round(w)):
                    cubes.setdefault((lo[0] + i, lo[1] + j, lo[2] + k), ("head", "tip" if t > 0.74 else "hair"))


def hair():
    for base, step, length, width in (
            ((0, 2, 73), (0.35, 0.3, 1), 9, 5), ((-5, 3, 72), (-0.5, 0.35, 1), 8, 5), ((6, 3, 72), (0.6, 0.2, 1), 8, 5),
            ((3, -3, 72), (0.3, -0.3, 1), 9, 5), ((-4, -4, 72), (-0.3, -0.4, 1), 9, 5),
            ((8, -3, 70), (0.9, -0.2, 0.9), 8, 5), ((-8, -3, 70), (-0.9, -0.2, 0.9), 8, 5),
            ((7, -8, 70), (0.6, -0.7, 0.9), 7, 4), ((-7, -8, 70), (-0.6, -0.7, 0.9), 7, 4), ((0, -9, 71), (0.1, -0.8, 1), 7, 5),
            ((11, 1, 67), (1, 0.1, 0.45), 8, 5), ((-11, 1, 67), (-1, 0.1, 0.45), 8, 5),
            ((11, -5, 65), (1, -0.4, 0.3), 8, 4), ((-11, -5, 65), (-1, -0.4, 0.3), 8, 4),
            ((11, -2, 63), (1, 0.1, -0.05), 7, 4), ((-11, -2, 63), (-1, 0.1, -0.05), 7, 4),
            ((11, -6, 59), (0.8, -0.3, -0.5), 7, 4), ((-11, -6, 59), (-0.8, -0.3, -0.5), 7, 4),
            ((5, -11, 67), (0.2, -1, 0.4), 7, 5), ((-5, -11, 67), (-0.2, -1, 0.4), 7, 5), ((0, -11, 63), (0, -1, 0.1), 7, 5),
            ((7, -10, 61), (0.4, -0.8, -0.3), 7, 4), ((-7, -10, 61), (-0.4, -0.8, -0.3), 7, 4),
            ((3, -10, 57), (0.1, -0.5, -0.9), 7, 4), ((-3, -10, 57), (-0.1, -0.5, -0.9), 7, 4),
            ((8, -9, 56), (0.2, -0.3, -0.9), 6, 4), ((-8, -9, 56), (-0.2, -0.3, -0.9), 6, 4)):
        tuft(base, step, length, width)
    # The fringe: a lock between the glasses, down over the brow, points beside.
    for k in range(62, 75):
        w = 1 if k < 64 else 2 if k < 70 else 3
        y = 8 if k < 66 else 10 if k < 70 else 8
        box("head", "hair", (-1, w - 1), (8, y + 1), (k, k + 1))
    for x, low in ((10, 59), (9, 62), (-11, 60), (-10, 62)):
        box("head", "hair", (x, x + 1), (6, 8), (low, 68))
    # Strands: the colour runs down a column and changes now and then.
    tone = {}
    for c in sorted((c for c, v in cubes.items() if v[1] == "hair"), key=lambda c: (c[0], c[1], c[2])):
        if c[:2] not in tone or rng.random() < 0.16:
            tone[c[:2]] = rng.choice(("hair", "hair", "hair_dark", "hair_light"))
        paint(tone[c[:2]], c)


def bandolier():
    """Eight sticks of dynamite up the chest from his right hip to his left
    shoulder, a loop of the band round each, a fuse out of its top."""
    for n in range(8):
        x, z = 6 - 2 * n, 30 + round(2.1 * n)
        top = min(z + 6, 50)
        bone = "spine" if z + 3 < 40 else "chest"
        ahead = 7 if n % 2 else 6
        box(bone, "red_dark" if n % 2 else "red", (x, x + 2), (4, ahead), (z, top))
        box(bone, "band", (x, x + 2), (4, ahead + 1), (z + 2, z + 3))
        if top < 48:
            dot(bone, "fuse", (x, 5, top), (x, 5, top + 1), (x + 1, 5, top + 1))


def clothes():
    # Straps with a steel buckle and a brass button.
    for x in (-6, 4):
        box("chest", "steel", (x, x + 2), (4, 5), (45, 47))
        box("chest", "gold", (x, x + 2), (4, 5), (43, 45))
    box("chest", "hem", (-5, 5), (-3, 3), (48, 49))       # a collar round the neck
    box("neck", "skin", (-4, 4), (-2, 2), (48, 52))
    # The belt: loops, and a buckle the belt shows through.
    for x in (-5, 4):
        box("hips", "denim", (x, x + 1), (6, 7), (29, 33))
        box("hips", "denim", (x, x + 1), (-7, -6), (29, 33))
    box("hips", "steel", (-3, 3), (6, 7), (29, 33))
    for i in (-2, -1, 1):
        for k in (30, 31):
            cubes.pop((i, 6, k))
    # Seams and pockets: the bib's, the fly, two on the seat.
    paint("denim_dark", *((-1, 3, k) for k in range(26, 30)))
    paint("stitch", *((x, 3, 40) for x in range(-4, 2, 2)))
    for x0 in (-7, 2):
        paint("denim_dark", *((x, -4, k) for x in range(x0, x0 + 5) for k in range(23, 29)))
        paint("stitch", *((x, -4, 28) for x in range(x0, x0 + 5, 2)))
    # The patches' stitches, over their edges.
    for s in (1, -1):
        def at(x):
            return x if s > 0 else -1 - x
        paint("stitch", *((at(x), 3, k) for x, k in ((3, 17), (3, 19), (3, 21), (8, 17), (8, 19))),   # the glove is over the sixth
              *((at(x), 3, k) for x in (5, 7) for k in (15, 22)))
        paint("rust", (at(5), 3, 18), (at(6), 3, 18), (at(6), 3, 19))
        # Laces across the tongue, a toe cap.
        paint("stitch", *((at(x), 3, k) for k in (4, 6) for x in (4, 7)), *((at(x), 3, k) for k in (5, 7) for x in (5, 6)))
        paint("boot_dark", *((at(x), y, k) for x in range(2, 10) for y in (6, 7) for k in (2, 3)))
        # Fingers: gaps between them, at the hand's end.
        for x in range(8, 12):
            for y in (-2, 1):
                for k in (20, 21):
                    cubes.pop((at(x), y, k), None)
        # Pouches with a flap and a stud.
        both("hips", "flap", (4, 10), (8, 9), (25, 28))
        dot("hips", "steel", (at(6), 9, 25), (at(7), 9, 25))
    # Two wires out of the right pouch, down its front.
    wire = [(10, 7, 28), (10, 7, 27), (10, 7, 26), (10, 7, 25), (10, 8, 25), (10, 8, 24), (10, 8, 23), (9, 8, 23),
            (9, 8, 22), (9, 8, 21), (10, 8, 21), (10, 8, 20), (10, 8, 19)]
    dot("hips", "red", (9, 7, 28), *wire[:7])
    dot("hips", "blue", *wire[7:12])
    dot("hips", "fuse", wire[12])
    dot("hips", "fuse", (4, 5, 30), (4, 5, 31), (5, 5, 31))


def stray():
    """What hangs by no side of a cube from the rest: none may."""
    left = set(cubes)
    sizes = []
    while left:
        todo = [left.pop()]
        piece = list(todo)
        while todo:
            c = todo.pop()
            for w in WAYS:
                n = tuple(a + d for a, d in zip(c, w))
                if n in left:
                    left.remove(n)
                    todo.append(n)
                    piece.append(n)
        sizes.append(piece)
    sizes.sort(key=len)
    return sizes[:-1]


def light(ob):
    """Cubes' faces of one colour side by side made one, each bone's apart from
    the next's: the same to look at, with fewer corners."""
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    deform = bm.verts.layers.deform.verify()
    bones = {}
    for v in bm.verts:
        bones.setdefault(next(iter(v[deform].keys())), []).append(v)
    for vs in bones.values():
        bmesh.ops.remove_doubles(bm, verts=vs, dist=p.C / 100)
    # What bends keeps all its corners, to bend at.
    soft = {g.index for g in ob.vertex_groups if g.name in p.SOFT}
    hard = [v for v in bm.verts if v[deform].keys()[0] not in soft]
    edges = [e for e in bm.edges if e.verts[0][deform].keys()[0] not in soft]
    bmesh.ops.dissolve_limit(bm, angle_limit=0.01, verts=hard, edges=edges, delimit={"MATERIAL"})
    bm.to_mesh(ob.data)
    bm.free()
    print(p.NAME + ": lightened to", len(ob.data.polygons), "faces,", sum(len(f.vertices) - 2 for f in ob.data.polygons), "triangles")
    return ob


MEDIA = 1000 * 1000   # the game serves no file over 1 MiB (kMaxMediaBytes)


def for_game(path):
    """The .gltf as the game wants it: its .bin shared among several small
    enough to be served, and its colours in sRGB, which the game draws as they
    are written (glTF says linear: there they came out dark and burnt)."""
    with open(path) as f:
        g = json.load(f)
    data = []   # Blender itself may write more than one, at about a megabyte each
    for b in g["buffers"]:
        old = os.path.join(os.path.dirname(path), b["uri"])
        with open(old, "rb") as f:
            data.append(f.read())
        os.remove(old)
    stem = os.path.splitext(path)[0]
    for n in range(10):
        if os.path.exists(f"{stem}_{n}.bin"):
            os.remove(f"{stem}_{n}.bin")
    parts = [bytearray()]
    for v in g["bufferViews"]:
        at = v.get("byteOffset", 0)
        piece = data[v["buffer"]][at:at + v["byteLength"]]
        assert len(piece) == v["byteLength"], "a view past its file's end"
        assert len(piece) <= MEDIA, "one view alone is too big to serve"
        if len(parts[-1]) + len(piece) > MEDIA:
            parts.append(bytearray())
        v["buffer"], v["byteOffset"] = len(parts) - 1, len(parts[-1])
        parts[-1] += piece + bytes(-len(piece) % 4)
    for m in g["materials"]:
        c = m["pbrMetallicRoughness"].get("baseColorFactor", [1, 1, 1, 1])   # left out when white
        c[:3] = [12.92 * v if v <= 0.0031308 else 1.055 * v ** (1 / 2.4) - 0.055 for v in c[:3]]
    g["buffers"] = []
    for n, part in enumerate(parts):
        with open(f"{stem}_{n}.bin", "wb") as f:
            f.write(part)
        g["buffers"].append({"byteLength": len(part), "uri": f"{os.path.basename(stem)}_{n}.bin"})
    with open(path, "w") as f:
        json.dump(g, f, separators=(",", ":"))
    print(p.NAME + ":", os.path.getsize(path), "bytes of .gltf and", [len(b) for b in parts], "of .bin")


if __name__ == "__main__":
    p.spike = lambda *a: None   # the tufts are made here
    p.legs(), p.torso(), p.arms(), p.head()
    double()
    rounded({"skin", "hair"}, 2, lambda c: cubes[c][0] == "head")
    rounded({"skin", "hair", "shirt", "hem", "glove", "glove_dark", "boot", "sole", "cuff", "pouch", "denim", "gold", "blue"}, 3)
    face()
    stains("denim", "worn", 26, 1.9)
    stains("denim", "denim_dark", 22, 1.7)
    stains("denim", "rust", 7, 1.5)
    stains("shirt", "dirt", 12, 1.7)
    stains("cuff", "dirt", 6, 1.3)
    stains("boot", "boot_dark", 10, 1.5)
    clothes()
    bandolier()
    goggles()
    hair()
    for piece in stray():
        print("apart from the rest, left out:", len(piece), piece[0], cubes[piece[0]])
        for c in piece:
            del cubes[c]
    from faces import take   # his eyes, brows and mouth are worn (make_faces.py)
    take(p.HERE, "pepe", cubes, p.COLOURS, p.CELL, also=("lip",))
    plain_build = p.build
    p.build = lambda rig: light(plain_build(rig))
    p.make()
    for_game(os.path.join(p.HERE, p.TAG + ".gltf"))
