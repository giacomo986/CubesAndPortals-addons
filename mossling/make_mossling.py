# The mossling, an example creature: a cube of moss on two stubby legs, built
# out of boxes in Blender, rigged and animated with the game's own helpers
# (tools/make_pet_models.py: boxes, a rig, clips, the death tip-over), and
# exported beside this file as mossling.gltf/.bin. From this repository's top,
# with the game checked out at $CNP_GAME:
#
#   flatpak run --env=CNP_GAME="$CNP_GAME" org.blender.Blender --background --python "$PWD/mossling/make_mossling.py"
#
# Front +Y, feet on z = 0, every bone pointing up (+Z): a bone's own X is the
# world's X, so a leg swings and the body pitches about X. Clips, by the
# names the engine plays: idle, walk, run, attack (melee) and death -- which
# every creature must have (docs/MODDING.md, Creatures).
import importlib.util
import os
import sys

import bpy

HERE = os.path.dirname(os.path.abspath(__file__))
GAME = os.environ.get("CNP_GAME", os.path.join(HERE, "..", "..", "CubesAndPortals"))
_spec = importlib.util.spec_from_file_location("make_pet_models", os.path.join(GAME, "tools", "make_pet_models.py"))
pets = importlib.util.module_from_spec(_spec)
sys.modules["make_pet_models"] = pets
_spec.loader.exec_module(pets)


def mossling():
    mats = {"moss": pets.material("moss", (0.22, 0.45, 0.12)),
            "dark": pets.material("moss_dark", (0.12, 0.28, 0.07)),
            "bark": pets.material("moss_bark", (0.30, 0.20, 0.10)),
            "eye": pets.material("moss_eye", (0.95, 0.90, 0.45)),
            "pupil": pets.material("moss_pupil", (0.05, 0.05, 0.03))}
    boxes = [
        ("body", "moss", (-0.25, -0.25, 0.18), (0.25, 0.25, 0.66)),
        ("body", "dark", (-0.27, -0.27, 0.60), (0.27, 0.27, 0.70)),     # a darker cap of moss
        ("body", "dark", (-0.10, -0.08, 0.70), (0.02, 0.04, 0.78)),     # tufts on top
        ("body", "dark", (0.08, 0.02, 0.70), (0.16, 0.12, 0.76)),
        ("body", "eye", (-0.17, 0.25, 0.44), (-0.05, 0.27, 0.54)),      # eyes on the front (+Y)
        ("body", "eye", (0.05, 0.25, 0.44), (0.17, 0.27, 0.54)),
        ("body", "pupil", (-0.13, 0.27, 0.46), (-0.08, 0.28, 0.51)),
        ("body", "pupil", (0.08, 0.27, 0.46), (0.13, 0.28, 0.51)),
        ("body", "bark", (-0.12, 0.25, 0.26), (0.12, 0.27, 0.32)),      # a mouth
        ("leg_l", "bark", (-0.20, -0.08, 0.0), (-0.06, 0.08, 0.20)),
        ("leg_r", "bark", (0.06, -0.08, 0.0), (0.20, 0.08, 0.20)),
    ]
    bones = [("body", None, (0, 0, 0.20)), ("leg_l", "body", (-0.13, 0, 0.20)),
             ("leg_r", "body", (0.13, 0, 0.20))]
    arm = pets.rig("mossling_rig", bones)
    mesh = pets.boxes_mesh("mossling", boxes, mats)
    pets.skin(mesh, arm)

    # keys: {bone: [(t in 0..1, (rx, ry, rz), (lx, ly, lz) or None)]}
    pets.clip(arm, "mossling", "idle", 2.0, {
        "body": [(0.0, (0, 0, 0), (0, 0, 0)), (0.5, (0, 0, 0), (0, 0.03, 0))],   # breathing: up a little
    })
    walk = {
        "leg_l": [(0.0, (0.6, 0, 0), None), (0.5, (-0.6, 0, 0), None)],
        "leg_r": [(0.0, (-0.6, 0, 0), None), (0.5, (0.6, 0, 0), None)],
        "body": [(0.0, (0, 0, 0.08), (0, 0, 0)), (0.25, (0, 0, 0), (0, 0.04, 0)),
                 (0.5, (0, 0, -0.08), (0, 0, 0)), (0.75, (0, 0, 0), (0, 0.04, 0))],
    }
    pets.clip(arm, "mossling", "walk", 0.6, walk)
    pets.clip(arm, "mossling", "run", 0.4, walk)
    pets.clip(arm, "mossling", "attack", 0.7, {   # a lunge: leans in and bites
        "body": [(0.0, (0, 0, 0), None), (0.4, (0.5, 0, 0), None), (0.6, (0.5, 0, 0), None)],
    })
    pets.tip_over(arm, [mesh])   # death: over onto its side, once
    return arm, mesh


def main():
    bpy.ops.wm.read_homefile(use_empty=True)
    bpy.context.scene.render.fps = pets.FPS
    arm, mesh = mossling()
    pets.export(arm, [mesh], os.path.join(HERE, "mossling.gltf"))
    print("mossling: written")


main()
