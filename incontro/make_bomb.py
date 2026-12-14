# Pepe's bomb, held by its neck in the right fist (people.py, prop): a round
# iron one, mended with a riveted copper patch, its fuse curling out lit.
#
#   flatpak run --env=CNP_GAME="$CNP_GAME" org.blender.Blender --background --python "$PWD/incontro/make_bomb.py"
#
# Writes bomb_held.gltf and bomb_held_0.bin. No picture shows it: the shape is made up here.
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "pepe"))
from people import *   # noqa: E402,F403

COLOURS = {"iron": "33363c", "iron_light": "4b5058", "shine": "8b939c", "copper": "a8673c", "rivet": "d99a62",
           "neck": "5d6268", "fuse": "dccfa8", "ember": "ff9a2e", "spark": "ffe38a"}
B, R, DOWN = "held", 8, -11   # the ball's radius and its middle, under the fist

for x in range(-R, R):
    for y in range(-R, R):
        for z in range(-R, R):
            if math.dist((x + 0.5, y + 0.5, z + 0.5), (0, 0, 0)) <= R - 0.1:
                cubes[x, y, z + DOWN] = (B, "iron")
sprinkle(("iron",), "iron_light", 60, lambda c: True)
for s in (1, -1):   # front and back alike: the hand turns it about
    for x in range(-2, 5):
        for k in range(DOWN - 5, DOWN + 1):
            on = [c for c in cubes if c[0] == x and c[2] == k and cubes[c][1].startswith("iron")]
            corner = x in (-2, 4) and k in (DOWN - 5, DOWN)
            paint("rivet" if corner else "copper", max(on, key=lambda c: c[1] * s))
    for x, k in ((-5, 4), (-4, 4), (-5, 3), (-4, 5)):
        on = [c for c in cubes if c[0] == x and c[2] == k + DOWN]
        paint("shine", max(on, key=lambda c: c[1] * s))
tube(B, "neck", (DOWN + R - 2, 3), (0, 0, 2.5, 2.5))   # what the fist is about
fuse = [(0, 0, 3), (0, 0, 4), (0, 0, 5), (0, 1, 5), (0, 1, 6), (0, 2, 6), (0, 2, 7), (0, 3, 7), (0, 4, 7), (0, 4, 8)]
for x, y, z in fuse:
    box(B, "fuse", (x - 1, x + 1), (y - 1, y + 1), (z, z + 1))
box(B, "ember", (-1, 1), (3, 5), (9, 11))
for at in ((0, 5, 10), (-2, 3, 10), (0, 4, 11)):
    cubes[at] = (B, "spark")
prop(HERE, "bomb_held", COLOURS, ("shine", "ember", "spark", "copper"))
