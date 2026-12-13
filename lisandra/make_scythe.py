# Lisandra's scythe, held in her right fist (people.py, prop): the shaft stands
# up from the ground beside her, the blade reaches over her head.
#
#   flatpak run --env=CNP_GAME="$CNP_GAME" org.blender.Blender --background --python "$PWD/lisandra/make_scythe.py"
#
# Writes scythe_held.gltf and scythe_held_0.bin. The concept picture shows it;
# the model sheet does not.
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "pepe"))
from people import *   # noqa: E402,F403

COLOURS = {
    "wood": "2e2723", "wood_light": "453a33", "wrap": "5b4a3e", "iron": "5d6268", "iron_dark": "3f4348",
    "blade": "9aa4ad", "blade_dark": "77818a", "edge": "d4eef2", "rune": "8fdcec",
}
LOW, TOP = -40, 62   # the shaft, from the fist
B = "held"
for k in range(LOW, TOP):
    bend = round(1.5 * math.sin((k - LOW) / (TOP - LOW) * math.pi * 2))   # a shaft grown, not turned
    last = round(1.5 * math.sin((k - 1 - LOW) / (TOP - LOW) * math.pi * 2))
    for b in {bend, last}:
        box(B, "wood_light" if k % 11 == 0 else "wood", (b - 1, b + 1), (-1, 1), (k, k + 1))
for a, b in ((-6, 6), (18, 22), (44, 48)):
    for c in [c for c in cubes if a <= c[2] < b]:
        paint("wrap", c)
tube(B, "iron_dark", (LOW - 2, LOW + 2), (0, 0, 1.5, 1.5))
tube(B, "iron", (TOP - 6, TOP + 4), (0, 0, 2.4, 2.4))
box(B, "iron_dark", (-3, 3), (-2, 2), (TOP - 1, TOP + 1))
# The blade, over to her left: a crescent, its edge below, runes on its flat.
REACH = 38
for n in range(REACH):
    t = n / REACH
    back = TOP + 4 + round(4 * math.sin(t * 2.2) - 15 * t * t)
    wide = max(2, round(8.5 * (1 - t) ** 0.7))
    x = -3 - n
    box(B, "blade", (x, x + 1), (-1, 1), (back - wide, back))
    paint("blade_dark", (x, -1, back - 1), (x, 0, back - 1))
    paint("edge", *((x, y, back - wide + d) for y in (-1, 0) for d in range(min(2, wide))))
    if wide > 4 and n % 4 in (1, 2):
        paint("rune", (x, 0, back - 3 - n % 4 % 2), (x, -1, back - 3 - n % 4 % 2))
for n in range(9):   # the spike behind
    box(B, "blade_dark" if n < 3 else "blade", (2 + n, 3 + n), (-1, 1), (TOP - 2 - n // 2, TOP + 3 - n // 2 - n // 3))
prop(HERE, "scythe_held", COLOURS, ("edge", "rune"))
