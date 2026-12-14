# Death's hourglass, hanging by its chain from the right fist (people.py, prop):
# wood and iron as Lisandra's scythe, and sand with the light of Death's eyes,
# most of it already down.
#
#   flatpak run --env=CNP_GAME="$CNP_GAME" org.blender.Blender --background --python "$PWD/morte/make_hourglass.py"
#
# Writes hourglass_held.gltf and hourglass_held_0.bin. No picture shows it: the
# shape is made up here.
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "pepe"))
from people import *   # noqa: E402,F403

COLOURS = {
    "wood": "2e2723", "wood_light": "453a33", "iron": "5d6268", "iron_dark": "3f4348",
    "glass": "4b5d67", "glass_light": "748994", "shine": "c3d6de", "sand": "8fdcec", "sand_light": "c9f3fa", "bone": "ddd2b4",
    "void": "08080a",
}
B = "held"
TOP, LOW = -8, -36          # the hourglass, under the fist
MID = (TOP + LOW) // 2
PLATE, WIDE = 3, 8          # each end's thickness and half width

# The chain: links seen flat and edge on by turns.
for n, k in enumerate(range(TOP, 2, 3)):
    if n % 2:
        box(B, "iron", (-2, 2), (-1, 1), (k, k + 3))
        for y in (-1, 0):
            for x in (-1, 0):
                cubes.pop((x, y, k + 1), None)
    else:
        box(B, "iron_dark", (-1, 1), (-1, 1), (k, k + 3))
box(B, "iron", (-3, 3), (-1, 1), (TOP, TOP + 1))

# The two ends, with an iron rim, and four posts between them.
for z in ((LOW, LOW + PLATE), (TOP - PLATE, TOP)):
    tube(B, "wood", z, (0, 0, WIDE, WIDE), power=5)
    k = z[0] + 1
    for c in [c for c in cubes if c[2] == k and max(abs(c[0] + 0.5), abs(c[1] + 0.5)) > WIDE - 1]:
        paint("iron", c)
for x in (-7, 5):
    for y in (-7, 5):
        box(B, "wood_light", (x, x + 2), (y, y + 2), (LOW + PLATE, TOP - PLATE))
        for k in (LOW + PLATE, MID, TOP - PLATE - 1):
            box(B, "iron_dark", (x, x + 2), (y, y + 2), (k, k + 1))

# The glass: two bulbs and the neck. The cubes are solid, so the sand is the
# colour of the glass where there is sand behind it.
DEEP = (TOP - LOW) // 2 - PLATE
for k in range(LOW + PLATE, TOP - PLATE):
    far = abs(k + 0.5 - MID) / DEEP
    r = 1.2 + 4.4 * min(far * 1.35, 1) ** 1.4
    up = k + 0.5 > MID
    for i in range(-7, 7):
        for j in range(-7, 7):
            d = math.hypot(i + 0.5, j + 0.5)
            if d > r:
                continue
            full = far < 0.36 if up else k < LOW + PLATE + 7 - d * 0.6   # a little left above, a heap below
            cubes[i, j, k] = (B, "sand" if full or (not up and d < 1.2) else "glass")
sprinkle(("sand",), "sand_light", 40, lambda c: True)
sprinkle(("glass",), "glass_light", 40, lambda c: True)
for s in (1, -1):   # a shine down each bulb, front and back
    for k in (*range(MID + 5, MID + 9), *range(MID - 5, MID - 2)):
        on = [c for c in cubes if c[0] == mirror(2, s) and c[2] == k and cubes[c][1] in ("glass", "glass_light")]
        if on:
            paint("shine", max(on, key=lambda c: c[1] * s))
# A small skull on the front and the back of the upper end.
for s in (1, -1):
    y = mirror(WIDE, s)
    for x in range(-3, 3):
        for k in range(TOP - 3, TOP + 3):
            if (x in (-3, 2) and k in (TOP + 2, TOP - 2, TOP - 3)) or (k == TOP - 3 and x in (-1, 0)):
                continue
            eye = k in (TOP, TOP - 1) and x in (-2, 1)
            cubes[x, y, k] = (B, "void" if eye else "bone")
prop(HERE, "hourglass_held", COLOURS, ("sand", "sand_light", "shine", "void"))
