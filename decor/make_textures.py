#!/usr/bin/env python3
# The pictures of decor's blocks, drawn rather than painted: 32 x 32, one per
# block (and a top for the table), beside this file. Needs Pillow.
#
#   python3 decor/make_textures.py
import os
import random

from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
N = 32


def save(name, img):
    img.save(os.path.join(HERE, name + ".png"))


def noisy(rgb, rnd, amount=12):
    return tuple(max(0, min(255, c + rnd.randint(-amount, amount))) for c in rgb)


def bricks(brick, mortar, seed):
    rnd = random.Random(seed)
    img = Image.new("RGB", (N, N), mortar)
    px = img.load()
    for row in range(4):
        shift = 0 if row % 2 == 0 else 8
        for col in range(-1, 3):
            x0 = col * 16 + shift
            tone = noisy(brick, rnd, 18)
            for y in range(row * 8 + 1, row * 8 + 7):
                for x in range(x0 + 1, x0 + 15):
                    if 0 <= x < N:
                        px[x, y] = noisy(tone, rnd, 6)
    return img


def tiles():
    rnd = random.Random(3)
    img = Image.new("RGB", (N, N))
    px = img.load()
    for y in range(N):
        for x in range(N):
            light = ((x // 8) + (y // 8)) % 2 == 0
            grout = x % 8 == 0 or y % 8 == 0
            base = (120, 115, 105) if grout else (232, 226, 210) if light else (150, 70, 60)
            px[x, y] = noisy(base, rnd, 5)
    return img


def plain(rgb, seed, grain=10):
    rnd = random.Random(seed)
    img = Image.new("RGB", (N, N))
    px = img.load()
    for y in range(N):
        for x in range(N):
            px[x, y] = noisy(rgb, rnd, grain)
    return img


def planks():
    rnd = random.Random(5)
    img = Image.new("RGB", (N, N))
    px = img.load()
    for y in range(N):
        for x in range(N):
            seam = x % 8 == 0
            base = (90, 60, 30) if seam else (165, 115, 65)
            px[x, y] = noisy(base, rnd, 8 if not seam else 3)
    return img


if __name__ == "__main__":
    save("decor_brick_red", bricks((160, 62, 48), (190, 180, 165), 1))
    save("decor_brick_blue", bricks((60, 84, 150), (200, 200, 205), 2))
    save("decor_tiles", tiles())
    save("decor_lantern", plain((250, 215, 130), 4, 20))
    save("decor_table", plain((140, 95, 50), 6))
    save("decor_table_top", planks())
    save("decor_pot", plain((175, 88, 52), 7))
    print("decor: 7 pictures")
