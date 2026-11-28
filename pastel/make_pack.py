#!/usr/bin/env python3
# pastel: an example texture pack -- the game's own pictures of its basic
# blocks, softened into pastel tones. A pack is a folder of images named after
# the blocks, the colon an underscore (core:stone -> core_stone.png, a face of
# its own core_grass_top.png); what it has not got is taken from the next pack
# or the block's colour. Reads the game's assets/textures ($CNP_GAME, else a
# "CubesAndPortals" beside this repository) and writes here. Needs Pillow.
#
#   CNP_GAME=~/dev/CubesAndPortals python3 pastel/make_pack.py
import colorsys
import os
import sys

from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
GAME = os.environ.get("CNP_GAME", os.path.join(HERE, "..", "..", "CubesAndPortals"))
SRC = os.path.join(GAME, "assets", "textures")
FILES = ["core_stone", "core_dirt", "core_grass", "core_grass_top", "core_grass_bottom", "core_sand",
         "core_snow", "core_bedrock", "core_glass"]


def pastel(r, g, b):
    h, l, s = colorsys.rgb_to_hls(r / 255, g / 255, b / 255)
    h = (h + 0.04) % 1.0              # a little towards pink
    l = 0.55 + l * 0.4                 # lighter
    s = min(1.0, 0.25 + s * 0.5)       # soft but not grey
    return tuple(round(c * 255) for c in colorsys.hls_to_rgb(h, l, s))


if __name__ == "__main__":
    if not os.path.isdir(SRC):
        sys.exit(f"no textures at {SRC}: set CNP_GAME to the game's checkout")
    for name in FILES:
        im = Image.open(os.path.join(SRC, name + ".png")).convert("RGBA")
        px = im.load()
        for y in range(im.height):
            for x in range(im.width):
                r, g, b, a = px[x, y]
                px[x, y] = (*pastel(r, g, b), a)
        im.save(os.path.join(HERE, name + ".png"))
    print(f"pastel: {len(FILES)} pictures")
