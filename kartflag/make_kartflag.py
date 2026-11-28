# kartflag's part: a tall flag on a pole at the back of the kart, a "wing"
# (the kart has none of its own, so it only adds). Made on the kart's own rig
# with the game's tools/make_kart_parts.py (its shapes and its export), and
# written beside this file as kartflag_wing.gltf/.bin. From this repository's
# top, with the game checked out at $CNP_GAME:
#
#   flatpak run --env=CNP_GAME="$CNP_GAME" org.blender.Blender --background --python "$PWD/kartflag/make_kartflag.py"
#
# Metres, Z up, the kart facing +Y, the road at z = 0. tint_1..3 are the colours
# a player paints in the garage: here the flag, its stripe and the pole.
import os
import sys

import bpy

HERE = os.path.dirname(os.path.abspath(__file__))
GAME = os.environ.get("CNP_GAME", os.path.join(HERE, "..", "..", "CubesAndPortals"))
sys.path.insert(0, os.path.join(GAME, "tools"))
import make_kart_parts as kp  # noqa: E402

P = kp.P
FLAG = [
    P("cyl", "body", "tint_3", (0.32, -0.72, 0.85), (0.015, 0.015, 1.1)),               # the pole
    P("ball", "body", "tint_2", (0.32, -0.72, 1.42), (0.035, 0.035, 0.035)),             # its knob
    P("box", "body", "tint_1", (0.32, -0.92, 1.22), (0.01, 0.38, 0.24), (0, 0, 0)),      # the flag
    P("box", "body", "tint_2", (0.32, -0.92, 1.22), (0.012, 0.38, 0.06), (0, 0, 0)),     # a stripe
    P("box", "body", "tint_3", (0.32, -0.66, 0.31), (0.06, 0.06, 0.04)),                 # the clamp
]


def main():
    bpy.ops.wm.read_homefile(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=os.path.join(GAME, "games", "track", "mods", "track_core",
                                                    "track_core_kart.gltf"))
    rig = next(o for o in bpy.data.objects if o.type == "ARMATURE")
    for o in bpy.data.objects:
        if o.type == "MESH":
            o.hide_set(True)
    rig.data.pose_position = "REST"
    kp.OUT = HERE
    ob = kp.build(rig, "kartflag_wing", FLAG)
    kp.export(rig, ob, "kartflag_wing")
    print("kartflag: written")


main()
