# Faces that change, for the story's grown-ups (people.py's skull and eyes).
#
# The body is made without eyes, brows or mouth (take), and each expression is
# two small models worn over it, one for the eyes and one for the mouth, that a
# mod puts on and takes off with core.mob_wear: nothing in the engine changes.
# A feature painted on the skin is a tile a hair's breadth in front of it; a
# brow is cubes, as it is on the body.
#
# Pure Python: no Blender. A look is drawn as text, one letter a cube, top row
# first, over the columns x = -8 .. 7 of people.py's grid.
import base64
import json
import os
import struct

FEATURES = {"white", "iris", "pupil", "lash", "glint", "brow", "mouth", "shade"}
LEFT = -8        # the first column's x
OUT = 0.06       # cubes a tile stands off the skin: 1 mm
LETTERS = {"w": "white", "i": "iris", "p": "pupil", "l": "lash", "g": "glint", "s": "shade",
           "m": "mouth", "d": "dark", "t": "teeth", "B": "brow",
           "o": "glow", "e": "eye", "v": "void", "u": "bone_dark"}   # a capital is a cube standing out


def take(here, name, cubes, colours, cell, skin="skin", also=()):
    """Takes a head's eyes, brows and mouth off and keeps, in <name>_face.json,
    what make_faces.py needs to give them back: the features as they were and
    what is foremost behind them. `also`: more colours that are features here."""
    marks = FEATURES | set(also)
    was = {c: v[1] for c, v in cubes.items() if v[0] == "head" and v[1] in marks and 2 < c[1] < (9 if v[1] == "brow" else 8)}
    for c, colour in was.items():
        if colour == "brow" and c[1] > 7:
            del cubes[c]   # it stood out
        else:
            cubes[c] = ("head", skin)
    ahead = {}
    for (x, y, z), (bone, colour) in cubes.items():
        if bone == "head" and abs(x + 0.5) < 10 and y > ahead.get((x, z), (-99,))[0]:
            ahead[x, z] = (y, colour)
    had = {}
    for (x, y, z), colour in sorted(was.items()):   # the foremost last
        had[x, z] = (colour, colour == "brow" and y > 7)
    # A thing in front, a nose or a lock, hides what was painted behind it.
    had = {at: v for at, v in had.items() if max(c[1] for c in was if (c[0], c[2]) == at) >= ahead[at][0]}
    with open(os.path.join(here, name + "_face.json"), "w") as f:
        json.dump({"cell": cell, "colours": colours,
                   "ahead": [[*at, *v] for at, v in sorted(ahead.items())],
                   "had": [[*at, *v] for at, v in sorted(had.items())]}, f, separators=(",", ":"))


def drawn(top, rows):
    """{(x, z): letter} of a picture whose first row is at height `top`."""
    out = {}
    for n, row in enumerate(rows):
        assert len(row) == 16, row
        for i, letter in enumerate(row):
            if letter != ".":
                out[LEFT + i, top - n] = letter
    return out


def write(path, look, colours, cell):
    """`look`, {(x, z): (colour, how far ahead, whether it is a cube)}, as a
    model worn on the head. `cell` is a cube in metres."""
    quads = {}
    for (x, z), (colour, y, cube) in look.items():
        if cube:
            near = [look.get((x + dx, z + dz), (0, 0, 0))[1:] == (y, True) for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1))]
            a, b, c, d, e, f = x, x + 1, y, y + 1, z, z + 1
            sides = [((b, c, e), (b, d, e), (b, d, f), (b, c, f)), ((a, d, e), (a, c, e), (a, c, f), (a, d, f)),
                     ((a, c, f), (b, c, f), (b, d, f), (a, d, f)), ((a, d, e), (b, d, e), (b, c, e), (a, c, e))]
            faces = [s for s, hid in zip(sides, near) if not hid] + [((b, d, e), (a, d, e), (a, d, f), (b, d, f))]
        else:
            f = y + OUT
            faces = [((x + 1, f, z), (x, f, z), (x, f, z + 1), (x + 1, f, z + 1))]
        quads.setdefault(colour, []).extend(faces)
    data, views, accessors, prims, mats = bytearray(), [], [], [], []

    def put(values, fmt, kind, ctype, target, span=None):
        views.append({"buffer": 0, "byteOffset": len(data), "byteLength": struct.calcsize(fmt) * len(values), "target": target})
        for v in values:
            data.extend(struct.pack(fmt, *v))
        data.extend(bytes(-len(data) % 4))
        a = {"bufferView": len(views) - 1, "componentType": ctype, "count": len(values), "type": kind}
        if span:
            a["min"], a["max"] = [min(c) for c in zip(*values)], [max(c) for c in zip(*values)]
        accessors.append(a)
        return len(accessors) - 1

    for colour, faces in sorted(quads.items()):
        pos, nor, idx = [], [], []
        for q in faces:
            # x right, y ahead, z up, to the game's x right, y up, -z ahead.
            v = [(c[0] * cell, c[2] * cell, -c[1] * cell) for c in q]
            u, w = [[v[k][i] - v[0][i] for i in range(3)] for k in (1, 2)]
            n = [u[1] * w[2] - u[2] * w[1], u[2] * w[0] - u[0] * w[2], u[0] * w[1] - u[1] * w[0]]
            size = sum(t * t for t in n) ** 0.5
            at = len(pos)
            pos += v
            nor += [tuple(t / size for t in n)] * 4
            idx += [(at + k,) for k in (0, 1, 2, 0, 2, 3)]
        hex_ = colours[colour]
        mats.append({"name": colour, "pbrMetallicRoughness": {
            "baseColorFactor": [int(hex_[i:i + 2], 16) / 255 for i in (0, 2, 4)] + [1]}})   # sRGB, as people.py's for_game
        prims.append({"attributes": {
            "POSITION": put(pos, "<3f", "VEC3", 5126, 34962, True), "NORMAL": put(nor, "<3f", "VEC3", 5126, 34962),
            "JOINTS_0": put([(0, 0, 0, 0)] * len(pos), "<4B", "VEC4", 5121, 34962),
            "WEIGHTS_0": put([(1, 0, 0, 0)] * len(pos), "<4f", "VEC4", 5126, 34962)},
            "indices": put(idx, "<H", "SCALAR", 5123, 34963), "material": len(mats) - 1})
    still = put([(1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1)], "<16f", "MAT4", 5126, None)
    del views[accessors[still]["bufferView"]]["target"]
    name = os.path.splitext(os.path.basename(path))[0]
    with open(path, "w") as f:
        json.dump({"asset": {"version": "2.0"}, "scene": 0, "scenes": [{"nodes": [0, 1]}],
                   "nodes": [{"name": "head"}, {"name": name, "mesh": 0, "skin": 0}],
                   "skins": [{"joints": [0], "inverseBindMatrices": still}],
                   "meshes": [{"name": name, "primitives": prims}], "materials": mats,
                   "accessors": accessors, "bufferViews": views,
                   "buffers": [{"byteLength": len(data),
                                "uri": "data:application/octet-stream;base64," + base64.b64encode(data).decode()}]},
                  f, separators=(",", ":"))


def picture(people, path, scale=8):
    """Each one's looks in a row, as flat pictures to judge them by:
    [(name, ahead, colours, [(look, eyes, mouth)])]."""
    from PIL import Image, ImageDraw
    w, h = 22 * scale, 30 * scale
    im = Image.new("RGB", (w * max(len(p[3]) for p in people), h * len(people)), "#6f9bd0")
    d = ImageDraw.Draw(im)
    for row, (who, ahead, colours, looks) in enumerate(people):
        top = max(z for x, z in ahead if ahead[x, z][1] in ("skin", "void", "bone")) + 2
        for n, (look, eyes, mouth) in enumerate(looks):
            def cube(x, z, colour):
                px, py = n * w + (x + 11) * scale, row * h + (top - z) * scale
                if top - z < 27:
                    d.rectangle((px, py, px + scale - 1, py + scale - 1), fill="#" + colours.get(colour, "555555"))
            for (x, z), (_, colour) in ahead.items():
                cube(x, z, colour)
            for (x, z), (colour, _, _) in {**eyes, **mouth}.items():
                cube(x, z, colour)
            d.text((n * w + scale, row * h + 27 * scale), f"{who} {look}", fill="black")
    im.save(path)
