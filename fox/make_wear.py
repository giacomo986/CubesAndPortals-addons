# What the fox man wears, in cubes of 2 cm and to his measure: the sandbox's
# twenty pieces of armour, the robot's six extras, the jetpack, the backpack and
# the arm pack, and the eighteen pieces worn in the arpg. From this repository's
# top, with the game checked out at $CNP_GAME:
#
#   flatpak run --env=CNP_GAME="$CNP_GAME" org.blender.Blender --background --python "$PWD/fox/make_wear.py"
#
# The game's own tools make them, as they make its species': each piece is grown
# out of the body's own cubes (make_fox.py). Only where his head wears things is
# said here. Writes beside this file:
#   robot_fox_<extra>               drawn on the fox for the robot's extras
#   <material>_<piece>_fox          registered "armor:<material>_<piece>_fox" (init.luau),
#   jetpack_fox, backpack_fox, armpack_fox       and so on: the client has a worn
#   gear_<base>_fox                 thing as "<its name>_fox" when there is one
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.environ.get("CNP_GAME", os.path.join(HERE, "..", "..", "CubesAndPortals"))
sys.path.insert(0, os.path.join(ROOT, "tools"))
sys.path.insert(0, HERE)
import make_fox   # noqa: E402
import make_armor_cubes as armor   # noqa: E402
import make_armpack as armpack   # noqa: E402
import make_arpg_gear_cubes as arpg   # noqa: E402
import make_wear_cubes as wear   # noqa: E402

# make_wear_cubes.py says what each number is. The cap takes the crown, the ears
# through it; the top hat stands between them; the headphones' band passes ahead.
wear.HEAD["fox"] = dict(cap=dict(c=(0.0, 0.0), z=1.62, rx=0.20, ry=0.19, h=0.12),
                        hat=dict(c=(0.0, 0.02), z=1.68, r=0.09, h=0.24), ears=(0.04, 1.50))


def main():
    body = make_fox.fox().bones
    armor.fit(body, HERE, "_fox")
    wear.fit("fox", body, HERE, HERE, HERE)
    arpg.fit("fox", body, HERE)
    armpack.make("body", "fox", body, HERE)
    for n in os.listdir(HERE):
        assert os.path.getsize(os.path.join(HERE, n)) < 1024 * 1024 - 4096, f"{n}: over the 1 MB a server serves"


if __name__ == "__main__":
    main()
