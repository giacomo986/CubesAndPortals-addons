#!/usr/bin/env python3
# The fountain's water, made rather than recorded: noise shaped into a babble
# of small drops over a soft rush, four seconds that loop without a seam (the
# end fades into the start). Pure Python to a .wav, then ffmpeg to a mono .ogg
# beside this file.
#
#   python3 fountain/make_sound.py
import math
import os
import random
import struct
import subprocess
import tempfile
import wave

HERE = os.path.dirname(os.path.abspath(__file__))
RATE, SECONDS = 44100, 4.0
N = int(RATE * SECONDS)


def water():
    rnd = random.Random(11)
    out = [0.0] * N
    # The rush: white noise through two one-pole low-passes.
    a = b = 0.0
    for i in range(N):
        a += 0.08 * (rnd.uniform(-1, 1) - a)
        b += 0.3 * (a - b)
        out[i] = b * 0.9
    # The drops: short rising chirps, here and there.
    for _ in range(140):
        at = rnd.randrange(N)
        f0 = rnd.uniform(600, 1600)
        size = rnd.uniform(0.05, 0.18)
        for k in range(int(RATE * 0.03)):
            t = k / RATE
            env = math.exp(-t * 140)
            out[(at + k) % N] += size * env * math.sin(2 * math.pi * f0 * (1 + 40 * t) * t)
    # A loop: the last half second faded into the first.
    fade = int(RATE * 0.5)
    for k in range(fade):
        w = k / fade
        out[k] = out[k] * w + out[N - fade + k] * (1 - w)
    out = out[: N - fade]
    peak = max(abs(x) for x in out)
    return [x / peak * 0.5 for x in out]   # -6 dBFS: room under the mix


if __name__ == "__main__":
    data = water()
    with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as f:
        path = f.name
    with wave.open(path, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(RATE)
        w.writeframes(b"".join(struct.pack("<h", int(x * 32767)) for x in data))
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", path, "-c:a", "libvorbis", "-q:a", "3",
                    os.path.join(HERE, "water.ogg")], check=True)
    os.remove(path)
    print("fountain: water.ogg")
