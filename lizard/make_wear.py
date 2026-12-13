# What the lizard man wears, in cubes of 2 cm and to his measure: the sandbox's
# twenty pieces of armour, the robot's six extras, the jetpack, the backpack and
# the arm pack, and the eighteen pieces worn in the arpg. From this repository's
# top, with the game checked out at $CNP_GAME:
#
#   flatpak run --env=CNP_GAME="$CNP_GAME" org.blender.Blender --background --python "$PWD/lizard/make_wear.py"
#
# The game's own tools make them, as they make its species': each piece is grown
# out of the cubes the body fills, read off robot_lizard.gltf (make_lizard.py's:
# run that first when the body changes). Only where his head wears things is said
# here. Writes beside this file:
#   robot_lizard_<extra>            drawn on the lizard for the robot's extras
#   <material>_<piece>_lizard       registered "armor:<material>_<piece>_lizard" (init.luau),
#   jetpack_lizard, backpack_lizard, armpack_lizard    and so on: the client has a
#   gear_<base>_lizard              worn thing as "<its name>_lizard" when there is one
import os
import sys

import bpy

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.environ.get("CNP_GAME", os.path.join(HERE, "..", "..", "CubesAndPortals"))
sys.path.insert(0, os.path.join(ROOT, "tools"))
import make_armor_cubes as armor   # noqa: E402
import make_armpack as armpack   # noqa: E402
import make_arpg_gear_cubes as arpg   # noqa: E402
import make_wear_cubes as wear   # noqa: E402

# make_wear_cubes.py says what each number is. A helmet goes up to a
# ball, over the one row of scales on the crown (make_armor_cubes.py, DOME).
wear.HEAD["lizard"] = dict(cap=dict(c=(0.0, 0.02), z=1.60, rx=0.17, ry=0.20, h=0.12),
                           hat=dict(c=(0.0, 0.0), z=1.65, r=0.11, h=0.24), ears=(0.02, 1.50))
armor.DOME["lizard"] = ((0, 0, 79), (8, 10, 8.5))


def filled(path):
    """The body's cubes, bone -> cells of 2 cm: between the faces across x of
    each bone's shell, which is closed and lies on this grid. No tools."""
    bpy.ops.wm.read_homefile(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=path)
    cube, walls = wear.cubes.CUBE, {}
    for ob in [o for o in bpy.data.objects if o.type == "MESH" and o.vertex_groups]:
        for face in ob.data.polygons:
            vs = [ob.data.vertices[v] for v in face.vertices]
            bone = ob.vertex_groups[max(vs[0].groups, key=lambda g: g.weight).group].name
            at = [[(ob.matrix_world @ v.co)[a] / cube for v in vs] for a in range(3)]
            if bone.startswith("tool_") or max(at[0]) - min(at[0]) > 0.01:
                continue
            x, (y0, y1), (z0, z1) = round(at[0][0]), *((min(a), max(a)) for a in at[1:])
            assert all(abs(v - round(v)) < 0.02 for a in at for v in a), f"{bone}: off the grid"
            mid, tri = [sum(a) / len(a) for a in at[1:]], len(vs) == 3
            for j in range(round(y0), round(y1)):
                for k in range(round(z0), round(z1)):
                    p = (j + 0.501, k + 0.503)
                    if not tri or within(p, list(zip(at[1], at[2])), mid):
                        walls.setdefault(bone, {}).setdefault((j, k), []).append(x)
    out = {}
    for bone, rows in walls.items():
        for (j, k), xs in rows.items():
            xs.sort()
            assert len(xs) % 2 == 0, f"{bone}: open at {j}, {k}"
            for a, b in zip(xs[::2], xs[1::2]):
                out.setdefault(bone, {}).update({(i, j, k): "iron" for i in range(a, b)})
    return out


def within(p, corners, mid):
    """Whether a point is in a triangle, whose middle is `mid`."""
    side = lambda a, b, q: (b[0] - a[0]) * (q[1] - a[1]) - (b[1] - a[1]) * (q[0] - a[0])    # noqa: E731
    return all(side(a, b, p) * side(a, b, mid) > 0 for a, b in zip(corners, corners[1:] + corners[:1]))


def main():
    body = filled(os.path.join(HERE, "robot_lizard.gltf"))
    for bone, cells in body.items():
        print("BONE", bone, len(cells), [(min(c[a] for c in cells), max(c[a] for c in cells)) for a in range(3)])
    if os.environ.get("MEASURE"):
        for k in range(62, 90):
            row = [c for c in body["head"] if c[2] == k]
            print("ROW", k, [(min(c[a] for c in row), max(c[a] for c in row)) for a in range(2)] if row else "")
        return
    armor.fit(body, HERE, "_lizard")
    wear.fit("lizard", body, HERE, HERE, HERE)
    arpg.fit("lizard", body, HERE)
    armpack.make("body", "lizard", body, HERE)
    for n in os.listdir(HERE):
        assert os.path.isdir(os.path.join(HERE, n)) or os.path.getsize(os.path.join(HERE, n)) < 1024 * 1024 - 4096, \
            f"{n}: over the 1 MB a server serves"


if __name__ == "__main__":
    main()
