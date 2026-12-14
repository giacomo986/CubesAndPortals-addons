# Everybody's expressions (faces.py): <who>/<who>_eyes_<look>.gltf and
# <who>/<who>_mouth_<look>.gltf, from the <who>_face.json each one's make_<who>.py
# leaves, and faces.luau, which puts them on, into each one's folder.
#
#   python3 pepe/make_faces.py [a picture of them all to write, .png]
import json
import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..")
sys.path.insert(0, HERE)
import faces   # noqa: E402

# From height 86 down to 76, the brows first.
EYES = {
    "plain": ["................", "................", "BB............BB", ".BBBBB....BBBBB.",
              "..BBBBB..BBBBB..", ".lllll....lllll.", ".lllll....lllll.", ".wippw....wppiw.", ".wippw....wppiw.",
              ".wwiiw....wiiww.", ".sssss....sssss."],
    "shut": ["................", "................", "BB............BB", ".BBBBB....BBBBB.",
             "..BBBBB..BBBBB..", "................", "................", "................", ".lllll....lllll.",
             "..sss......sss..", "................"],
    "angry": ["................", "BB............BB", "BBBB........BBBB", "..BBB......BBB..",
              "....BBB..BBB....", ".ll..BB..BB..ll.", ".lllll....lllll.", ".wippw....wppiw.", ".wippw....wppiw.",
              ".lllll....lllll.", "..sss......sss.."],
    "happy": ["................", "..BBBB....BBBB..", ".BBBBBB..BBBBBB.", "BB............BB",
              "................", ".lllll....lllll.", ".wippw....wppiw.", ".wippw....wppiw.", ".sssss....sssss.",
              "................", "................"],
    "scared": ["...BBB....BBB...", ".BBBB......BBBB.", "BB............BB", "................",
               ".lllll....lllll.", ".wwwww....wwwww.", ".wwwww....wwwww.", ".wwipw....wpiww.", ".wwipw....wpiww.",
               ".wwwww....wwwww.", ".sssss....sssss."],
    "sad": ["................", "....BB....BB....", "..BBBB....BBBB..", "BBBB........BBBB",
            "BB............BB", "................", ".lllll....lllll.", ".lwppw....wppwl.", ".wwppw....wppww.",
            ".swiiw....wiiws.", "..sss......sss.."],
}
EYES["left"] = [r.replace("wippw", "wwipp").replace("wppiw", "wwipp").replace("wwiiw", "wwwii").replace("wiiww", "wwwii") for r in EYES["plain"]]
EYES["right"] = [r[::-1] for r in EYES["left"]]
# From height 75 down to 70.
MOUTHS = {
    "plain": ["................", "................", "......mmmm......", ".....s....s.....", ".......ss.......", "................"],
    "angry": ["................", "................", ".....mmmmmm.....", "....mttttttm....", "....m......m....", "................"],
    "happy": ["................", "...mm......mm...", "....mmmmmmmm....", ".....tttttt.....", "......mmmm......", "................"],
    "scared": ["................", "......mmmm......", ".....mddddm.....", ".....mddddm.....", "......mmmm......", "................"],
    "sad": ["................", "................", "......mmmm......", "....mm....mm....", ".......ss.......", "................"],
    "open": ["................", "................", ".....mttttm.....", ".....mddddm.....", "......mmmm......", "................"],
}

# Death has lights in two holes. From height 85 down to 78.
HOLES = {
    "shut": ["................"] * 8,
    "angry": [".............u..", "..uuuu....uuuu..", "...uuu....uuu...", "....uu....uu....", "...eoe....eoe...", "...eee....eee...", "................", "................"],
    "happy": ["................", "................", "...eee....eee...", "..eoooe..eoooe..", "..eo.oe..eo.oe..", "................", "................", "................"],
    "scared": ["................", "................", "................", "....e......e....", "...eoe....eoe...", "....e......e....", "................", "................"],
    "sad": ["................", "..uu........uu..", "..uuu......uuu..", "...eee....eee...", "...eooe..eooe...", "....ee....ee....", "................", "................"],
}
HOLES["angry"][0] = "................"
HOLES["left"] = ["................"] * 2 + ["..eee....eee....", "..ooe....ooe....", "..ooe....ooe....", "..eee....eee...."] + ["................"] * 2
HOLES["right"] = [r[::-1] for r in HOLES["left"]]
TEETH = {
    "plain": ["................"] * 2 + ["....vvvvvvvv....", "................", "................", "................"],
    "angry": ["................"] * 2 + ["....vvvvvvvv....", "....v......v....", "................", "................"],
    "happy": ["...v........v...", "...vv......vv...", "....vvvvvvvv....", "................", "................", "................"],
    "scared": ["................", ".....vvvvvv.....", ".....vvvvvv.....", ".....vvvvvv.....", "......vvvv......", "................"],
    "sad": ["................"] * 2 + [".....vvvvvv.....", "....vv....vv....", "................", "................"],
    "open": ["................", "................", ".....vvvvvv.....", ".....vvvvvv.....", "................", "................"],
}
# Who: how far out and up their eyes are from those above, and their mouth; colours of their own.
WHO = {
    "vela": (0, 0, 0, {"mouth": "7c4637", "dark": "3a1c18", "teeth": "e4dac4"}),
    "pepe": (1, -21, -20, {"dark": "4a1f1a", "teeth": "efe6d4", "lash": "33201a", "shade": "cf8b69"}),
    "bruno": (0, 0, 0, {"dark": "3d1a16", "teeth": "efe6d4"}),
    "lisandra": (0, 0, 0, {"mouth": "94595f", "dark": "3a1a1e", "teeth": "ddd6cc"}),
    "tobia": (0, 0, 0, {"mouth": "8a6259", "dark": "2c1414", "teeth": "e0d5bd"}),
    "morte": (0, 0, 0, {}),
}
ON = {"skin", "soot", "blush", "skin_dark", "void", "bone", "bone_dark", "bone_light"}   # what a feature may be drawn on


def laid(ahead, picture, out, up):
    """A picture on a head: each letter where the skin is under it."""
    look = {}
    for (x, z), letter in picture.items():
        at = (x + out if x >= 0 else x - out, z + up)
        if at not in ahead or ahead[at][1] not in ON:
            continue
        y = ahead[at][0] + 1
        if letter == "u":   # a lid: over the hole, not down in it
            y = max(v[0] for (a, b), v in ahead.items() if b == at[1] and v[1].startswith("bone")) + 1
        look[at] = (faces.LETTERS[letter], y, letter.isupper())
    return look


def kept(ahead, had, mouth):
    """The features the body had, as a look: those of the eyes, or the mouth's."""
    of_mouth = {"mouth", "lip", "lips", "teeth", "gap"}
    low = max((z for (x, z), v in had.items() if v[0] in of_mouth and v[0] != "lips"), default=0)
    return {at: (c, ahead[at][0] + 1, cube) for at, (c, cube) in had.items() if (c in of_mouth or at[1] <= low) == mouth}


def moved(plain):
    """The same eyes looking aside, and shut: the brows stay where they are."""
    ball = {at: v for at, v in plain.items() if v[0] in ("white", "iris", "pupil", "glint")}
    white = next(v for v in ball.values() if v[0] == "white")
    out = {}
    for name, way in (("left", 1), ("right", -1)):
        out[name] = {**plain, **{at: white for at in ball}}
        for (x, z), v in ball.items():
            if v[0] != "white" and (x + way, z) in ball:
                out[name][x + way, z] = v
    low = min(z for _, z in ball)
    out["shut"] = {at: v for at, v in plain.items() if v[2]}
    for x, z in ball:
        if z == low:
            out["shut"][x, z + 1], out["shut"][x, z] = ("lash", *white[1:]), ("shade", *white[1:])
    return out


def looks(who):
    out, up, low, more = WHO[who]
    with open(os.path.join(ROOT, who, who + "_face.json")) as f:
        kit = json.load(f)
    ahead = {(x, z): (y, c) for x, z, y, c in kit["ahead"]}
    had = {(x, z): (c, cube) for x, z, c, cube in kit["had"]}
    colours = {**kit["colours"], **more}
    death = who == "morte"
    top = 85 if death else 86
    eyes = {n: faces.drawn(top, r) for n, r in (HOLES if death else EYES).items()}
    if not death:
        for look in eyes.values():   # lit from one side: a glint in each open eye's highest row of pupil
            black = [c for c, v in look.items() if v == "p"]
            for side in (lambda x: x >= 0, lambda x: x < 0):
                mine = [c for c in black if side(c[0])]
                if mine:
                    look[min(mine, key=lambda c: (-c[1], c[0]))] = "g"
    eyes = {n: laid(ahead, p, out, up) for n, p in eyes.items()}
    mouths = {n: laid(ahead, faces.drawn(75, r), 0, low) for n, r in (TEETH if death else MOUTHS).items()}
    if who != "vela":   # as they were made
        eyes["plain"] = kept(ahead, had, False)
        if not death:
            mouths["plain"] = kept(ahead, had, True)
            eyes.update(moved(eyes["plain"]))
    if not eyes["shut"]:   # no light at all: a model needs something
        eyes["shut"] = {at: ("void", v[0] + 1, False) for at, v in ahead.items() if v[1] == "void" and at in {(2, 80), (-3, 80)}}
    if os.path.exists(os.path.join(ROOT, who, who + "_mad_face.json")):
        with open(os.path.join(ROOT, who, who + "_mad_face.json")) as f:
            mad = json.load(f)
        grin = {(x, z): (c, cube) for x, z, c, cube in mad["had"]}
        eyes["mad"], mouths["mad"] = kept(ahead, grin, False), kept(ahead, grin, True)
    return ahead, colours, kit["cell"], eyes, mouths


if __name__ == "__main__":
    shown = []
    for who in WHO:
        if not os.path.exists(os.path.join(ROOT, who, who + "_face.json")):
            print(who, "has no face yet")
            continue
        ahead, colours, cell, eyes, mouths = looks(who)
        shown.append((who, ahead, colours, [(n, e, mouths.get(n, mouths["plain"])) for n, e in eyes.items()] + [("talk", eyes["plain"], mouths["open"])]))
        for kind, some in (("eyes", eyes), ("mouth", mouths)):
            for n, look in some.items():
                assert look, (who, kind, n)
                faces.write(os.path.join(ROOT, who, f"{who}_{kind}_{n}.gltf"), look, colours, cell)
        shutil.copyfile(os.path.join(HERE, "faces.luau"), os.path.join(ROOT, who, "faces.luau")) if who != "pepe" else None
        print(who, len(eyes), "eyes,", len(mouths), "mouths")
    shutil.copyfile(os.path.join(HERE, "faces.luau"), os.path.join(ROOT, "incontro", "faces.luau"))   # a scene's
    if len(sys.argv) > 1:
        faces.picture(shown, sys.argv[1])
