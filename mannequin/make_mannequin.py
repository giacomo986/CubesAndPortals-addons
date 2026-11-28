#!/usr/bin/env python3
# The mannequin: the game's robot, already rigged, made a plain body to start a
# species from. No Blender needed: it reads the robot's glTF from the game's
# checkout ($CNP_GAME, else a "CubesAndPortals" beside this repository) and
# writes, beside this file,
#
#   robot_mannequin.gltf/.bin        the body, on the robot's skeleton (24 bones)
#   robot_mannequin_arms.gltf/.bin   the arms seen in first person
#
# with every clip left out (the client plays the robot's on a species, by bone
# name) and the colours of a tailor's dummy. Run:
#
#   CNP_GAME=~/dev/CubesAndPortals python3 mannequin/make_mannequin.py
import json
import os
import struct
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
GAME = os.environ.get("CNP_GAME", os.path.join(HERE, "..", "..", "CubesAndPortals"))
ROBOT = os.path.join(GAME, "mods", "robot")

# tint_1..3 stay tints: the colours a player picks on the look page paint them.
# These are what the body shows before anything is picked.
COLOURS = {
    "tint_1": [0.78, 0.70, 0.58, 1],       # beech
    "tint_2": [0.36, 0.30, 0.25, 1],       # walnut
    "tint_3": [0.60, 0.52, 0.42, 1],       # oak
    "Robot_Joint": [0.25, 0.22, 0.20, 1],  # the hinges
    "Robot_Glow": [0.30, 0.27, 0.24, 1],   # the visor, no longer lit
}


def make(src: str, dst: str) -> None:
    with open(os.path.join(ROBOT, src + ".gltf")) as f:
        g = json.load(f)
    with open(os.path.join(ROBOT, g["buffers"][0]["uri"]), "rb") as f:
        blob = f.read()

    g.pop("animations", None)
    for m in g["materials"]:
        if m.get("name") in COLOURS:
            pbr = m.setdefault("pbrMetallicRoughness", {})
            pbr["baseColorFactor"] = COLOURS[m["name"]]
            m.pop("emissiveFactor", None)
            m.pop("emissiveTexture", None)

    # Only the accessors something still uses, and their bytes.
    used = set()
    for mesh in g["meshes"]:
        for p in mesh["primitives"]:
            used.update(p["attributes"].values())
            if "indices" in p:
                used.add(p["indices"])
            for t in p.get("targets", []):
                used.update(t.values())
    for s in g.get("skins", []):
        if "inverseBindMatrices" in s:
            used.add(s["inverseBindMatrices"])
    acc_map, accessors, view_map, views = {}, [], {}, []
    out = bytearray()
    for old in sorted(used):
        a = dict(g["accessors"][old])
        v = a.get("bufferView")
        if v is not None and v not in view_map:
            bv = dict(g["bufferViews"][v])
            start = bv.get("byteOffset", 0)
            data = blob[start:start + bv["byteLength"]]
            while len(out) % 4:
                out.append(0)
            bv["byteOffset"] = len(out)
            bv["buffer"] = 0
            out += data
            view_map[v] = len(views)
            views.append(bv)
        if v is not None:
            a["bufferView"] = view_map[v]
        acc_map[old] = len(accessors)
        accessors.append(a)
    for mesh in g["meshes"]:
        for p in mesh["primitives"]:
            p["attributes"] = {k: acc_map[x] for k, x in p["attributes"].items()}
            if "indices" in p:
                p["indices"] = acc_map[p["indices"]]
            if "targets" in p:
                p["targets"] = [{k: acc_map[x] for k, x in t.items()} for t in p["targets"]]
    for s in g.get("skins", []):
        if "inverseBindMatrices" in s:
            s["inverseBindMatrices"] = acc_map[s["inverseBindMatrices"]]
    g["accessors"], g["bufferViews"] = accessors, views
    g["buffers"] = [{"uri": dst + ".bin", "byteLength": len(out)}]
    g.setdefault("asset", {})["generator"] = "make_mannequin.py from the game's robot"

    with open(os.path.join(HERE, dst + ".bin"), "wb") as f:
        f.write(out)
    with open(os.path.join(HERE, dst + ".gltf"), "w") as f:
        json.dump(g, f, separators=(",", ":"))
    print(f"{dst}: {len(g['skins'][0]['joints'])} bones, {len(out)} bytes")


if __name__ == "__main__":
    if not os.path.isfile(os.path.join(ROBOT, "robot.gltf")):
        sys.exit(f"no robot at {ROBOT}: set CNP_GAME to the game's checkout")
    make("robot", "robot_mannequin")
    make("robot_arms", "robot_mannequin_arms")
