"""Pepe black after his bomb went off: soot worn on his face (core.mob_wear),
blotches of three greys on the skin, under the eyes' and the mouth's looks
so that his face still changes. Pure Python, from pepe/pepe_face.json.

    python3 incontro/make_soot.py [a picture of it to write, .png]

Writes incontro/pepe_soot_1.gltf .. pepe_soot_6.gltf: the soot as it fades,
put on one after the other (init.luau), each with fewer blotches and paler."""
import math
import os
import random
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "pepe"))
import faces        # noqa: E402
import make_faces   # noqa: E402

ON = {"skin", "soot", "skin_dark", "nose", "lens", "glint", "brass"}   # skin, and the goggles he wears up
COLOURS = {"soot_1": "1c1816", "soot_2": "332b28", "soot_3": "54463f", "soot_4": "7a6458", "soot_5": "a07f6c"}
STAGES = 6       # looks from the bang to almost clean; the mod takes the last one off
# Where the blast caught him, (x, z) in the face's cubes (people.py's grid:
# the goggles at 64-71, the eyes 54-63, the nose 55-57, the chin 50), and how
# wide: the nose, both cheeks, the chin, a lens of each eye of the goggles.
SPOTS = [(0, 58, 2.5), (-7, 56, 2.8), (7, 55, 2.6), (-1, 51, 2.3), (-5, 68, 2.5), (6, 67, 2.3), (0, 63, 1.8), (-9, 61, 1.6), (9, 60, 1.6)]


def soot(stage=1):
    """The soot at `stage` (1 just after the bang): a blotch goes when its own
    chance is under how far it has faded, and every two stages one grey paler."""
    ahead, colours, cell, eyes, mouths = make_faces.looks("pepe")
    # Under where the looks of the eyes and the mouth are drawn as well: it shows
    # only where the look on now draws nothing.
    rng = random.Random(47)   # the forty-seventh try
    look = {}
    for (x, z), (y, colour) in ahead.items():
        if colour not in ON:
            continue
        near = max(math.exp(-((x - sx) ** 2 + (z - sz) ** 2) / (2 * w * w)) for sx, sz, w in SPOTS)
        k = near * (0.5 + 0.5 * rng.random())
        stays = rng.random()   # drawn for every cell, so that the stages agree
        if k < 0.36 or rng.random() < 0.15 or stays < (stage - 1) / STAGES:   # speckled, not painted over: black, not burnt
            continue
        shade = 1 if k > 0.7 else 2 if k > 0.5 else 3
        shade = f"soot_{min(shade + (stage - 1) // 2, 5)}"
        look[x, z] = (shade, y + 1, False)   # the cube's front face, as make_faces.laid lays a look
    return look, cell


if __name__ == "__main__":
    faces.OUT = 0.03   # half as far out as a look's tiles: under them, still over the skin
    for stage in range(1, STAGES + 1):
        look, cell = soot(stage)
        faces.write(os.path.join(HERE, f"pepe_soot_{stage}.gltf"), look, COLOURS, cell)
        print(f"incontro/pepe_soot_{stage}.gltf:", len(look), "tiles")
    look, cell = soot(1)
    if len(sys.argv) > 1:   # the face as it is and sooty, side by side, to judge it by
        from PIL import Image
        ahead, colours, _, _, _ = make_faces.looks("pepe")
        xs, zs = [x for x, _ in ahead], [z for _, z in ahead]
        w, h, s = max(xs) - min(xs) + 1, max(zs) - min(zs) + 1, 12
        img = Image.new("RGB", (w * s * 2 + s, h * s), "white")
        for n, extra in enumerate(({}, look)):
            for (x, z), (_, c) in ahead.items():
                c = extra[x, z][0] if (x, z) in extra else c
                hex_ = {**colours, **COLOURS}.get(c, "ff00ff")
                img.paste(tuple(int(hex_[i:i + 2], 16) for i in (0, 2, 4)),
                          ((x - min(xs)) * s + n * (w * s + s), (max(zs) - z) * s, (x - min(xs) + 1) * s + n * (w * s + s), (max(zs) - z + 1) * s))
        img.save(sys.argv[1])
