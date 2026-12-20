"""Adds the robot's clips to Pepe's game model, joints matched by name (his rig is the robot's).

    python3 pepe/add_clips.py crouch_idle [CLIP ...]

As the game's tools/gltf_add_clips.py, but the keys go to pepe_2cm's last .bin,
or a new one: the first is already near the most a file may be to be served
(MEDIA in make_pepe_2cm.py). A clip already there under that name is replaced.
Run again after make_pepe_2cm.py, which writes the model with the clips of the
.blend only. $CNP_GAME: the game's folder (~/dev/Cubes and portals).
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
GAME = os.environ.get("CNP_GAME", os.path.expanduser("~/dev/Cubes and portals"))
TARGET = os.path.join(HERE, "pepe_2cm.gltf")
SOURCE = os.path.join(GAME, "mods", "robot", "robot.gltf")
MEDIA = 1_000_000   # bytes a .bin may hold


def load(path):
    with open(path) as f:
        doc = json.load(f)
    bins = []
    for b in doc["buffers"]:
        with open(os.path.join(os.path.dirname(path), b["uri"]), "rb") as f:
            bins.append(bytearray(f.read()))
    return doc, bins


def main(names):
    tgt, tbins = load(TARGET)
    src, sbins = load(SOURCE)
    at = {n.get("name"): i for i, n in enumerate(tgt["nodes"])}
    src_name = {i: n.get("name") for i, n in enumerate(src["nodes"])}
    clips = {a["name"]: a for a in src["animations"]}
    tgt["animations"] = [a for a in tgt["animations"] if a["name"] not in names]
    keys = bytearray()   # what the new clips need

    def copy(ai):
        acc = dict(src["accessors"][ai])
        view = src["bufferViews"][acc["bufferView"]]
        start = view.get("byteOffset", 0) + acc.get("byteOffset", 0)
        size = {"SCALAR": 1, "VEC3": 3, "VEC4": 4}[acc["type"]] * 4 * acc["count"]
        assert acc["componentType"] == 5126 and view.get("byteStride", 0) in (0, size // acc["count"])
        acc.pop("byteOffset", None)
        acc["bufferView"] = ("new", len(keys), size)
        keys.extend(sbins[view["buffer"]][start:start + size])
        keys.extend(bytes(-len(keys) % 4))
        tgt["accessors"].append(acc)
        return len(tgt["accessors"]) - 1

    for name in names:
        clip = clips[name]
        samplers, channels = [], []
        for ch in clip["channels"]:
            bone = src_name[ch["target"]["node"]]
            if bone not in at:
                continue
            s = clip["samplers"][ch["sampler"]]
            samplers.append({"input": copy(s["input"]), "output": copy(s["output"]),
                             "interpolation": s.get("interpolation", "LINEAR")})
            channels.append({"sampler": len(samplers) - 1, "target": {"node": at[bone], "path": ch["target"]["path"]}})
        tgt["animations"].append({"name": name, "samplers": samplers, "channels": channels})
        print(name, len(channels), "channels")

    last = len(tbins) - 1
    if len(tbins[last]) + len(keys) > MEDIA:
        tbins.append(bytearray())
        tgt["buffers"].append({"byteLength": 0, "uri": f"pepe_2cm_{len(tbins) - 1}.bin"})
        last += 1
    base = len(tbins[last])
    for acc in tgt["accessors"]:
        if isinstance(acc.get("bufferView"), tuple):
            _, off, size = acc["bufferView"]
            tgt["bufferViews"].append({"buffer": last, "byteOffset": base + off, "byteLength": size})
            acc["bufferView"] = len(tgt["bufferViews"]) - 1
    tbins[last].extend(keys)
    tgt["buffers"][last]["byteLength"] = len(tbins[last])
    with open(os.path.join(HERE, tgt["buffers"][last]["uri"]), "wb") as f:
        f.write(tbins[last])
    with open(TARGET, "w") as f:
        json.dump(tgt, f, separators=(",", ":"))
    print(tgt["buffers"][last]["uri"], len(tbins[last]), "bytes")


if __name__ == "__main__":
    main(sys.argv[1:] or ["crouch_idle"])
