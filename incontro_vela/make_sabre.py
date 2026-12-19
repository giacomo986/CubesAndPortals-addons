# Vela's cutlass, drawn and held in her brass fist (people.py, prop) as she
# points the way from the stern: the blade goes on from the fist along her arm,
# broad and a little curved, a gold guard over the knuckles.
#
#   flatpak run --env=CNP_GAME="$CNP_GAME" org.blender.Blender --background --python "$PWD/incontro_vela/make_sabre.py"
#
# Writes sabre_held.gltf and sabre_held_0.bin. No picture shows it: the shape is made up here,
# to go with the hilt at her belt (vela/make_vela.py).
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "pepe"))
from people import *   # noqa: E402,F403

COLOURS = {"blade": "a7b0b8", "blade_dark": "7d868e", "edge": "e4f1f5", "gold": "d9a94a", "gold_dark": "9c7330",
           "grip": "4a2f22", "wrap": "6e4630"}
B = "held"
GRIP, GUARD, LONG = 4, -5, 42   # the grip out of the fist up to here, the guard below it, the blade's length past it

# The grip, wrapped, and a gold pommel on top.
for k in range(GUARD + 1, GRIP):
    box(B, "wrap" if k % 2 else "grip", (-1, 1), (-1, 1), (k, k + 1))
box(B, "gold", (-2, 2), (-2, 2), (GRIP, GRIP + 2))
box(B, "gold_dark", (-1, 1), (-1, 1), (GRIP + 2, GRIP + 3))
# The guard: a bar across, and a bow over the knuckles to the pommel.
box(B, "gold", (-4, 5), (-2, 2), (GUARD - 1, GUARD + 1))
for k in range(GUARD, GRIP + 1):
    box(B, "gold_dark" if k % 3 == 0 else "gold", (4, 5), (-1, 1), (k, k + 1))
box(B, "gold", (1, 5), (-1, 1), (GRIP, GRIP + 1))
# The blade, curving towards its back (-x) and broadening towards the point, which is clipped.
for n in range(LONG):
    t = n / LONG
    k = GUARD - 2 - n
    bend = -round(3 * t * t)
    wide = 3 + round(1.5 * math.sin(t * math.pi * 0.9))
    if n > LONG - 6:
        wide = max(2, wide - (n - (LONG - 6)))      # the point
    lo = bend - 1
    box(B, "blade", (lo, lo + wide), (-1, 1), (k, k + 1))
    paint("edge", (lo + wide - 1, -1, k), (lo + wide - 1, 0, k))
    if n % 7 == 3:
        paint("blade_dark", (lo, -1, k), (lo, 0, k))
prop(HERE, "sabre_held", COLOURS, ("edge", "gold"))
