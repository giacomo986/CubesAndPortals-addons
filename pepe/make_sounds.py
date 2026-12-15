#!/usr/bin/env python3
"""The story characters' sounds, synthesised: no recording, no sample, no licence.

  <who>_say      a short hum of their own, now and then (the engine plays it)
  <who>_hurt     a blow landed on them
  <who>_death    the last one
  <who>_talk     their line, as a murmur with its vowels (init.luau plays it)
  step, peg ...  their feet (init.luau, while they walk)

and the fox's and the lizard's, whom a player can be: <who>_step_dirt, _stone and
_wood, _hurt, _death, and _say when they speak or /call (the client plays them).

A voice is a pulse of the throat and some air through four resonances, which
glide from one vowel to the next. Pure Python to a .wav, then ffmpeg to a mono
.ogg. Seeded by name: a rerun writes the same samples.

    python3 pepe/make_sounds.py [who ...]
"""
import math
import os
import random
import struct
import subprocess
import sys
import tempfile
import wave

RATE = 44100
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
rng = random.Random(0)

VOWELS = {"a": (730, 1150, 2440), "e": (500, 1840, 2480), "i": (290, 2250, 2950), "o": (520, 880, 2400),
          "u": (320, 800, 2240), "m": (250, 1050, 2200), "x": (520, 1450, 2450)}


class Voice:
    def __init__(self, pitch, size=1.0, breath=0.15, rough=0.015, dull=1.0):
        self.pitch, self.size = pitch, size   # Hz; how much shorter the throat is than a man's
        self.breath, self.rough = breath, rough   # air in it; how unsteady
        self.dull = dull   # under 1, a softer pulse


def say(v, marks, wobble=0.0):
    """`marks`: (seconds, vowel, pitch, loudness) the voice passes through, the
    first at 0; pitch is times the voice's own."""
    n = int(marks[-1][0] * RATE)
    out, at, phase, drift, shake = [], 0, 0.0, 0.0, 1.0
    y = [[0.0, 0.0] for _ in range(4)]
    coef = [(0, 0, 0)] * 4
    soft = last = 0.0
    for i in range(n):
        t = i / RATE
        while at < len(marks) - 2 and t >= marks[at + 1][0]:
            at += 1
        a, b = marks[at], marks[at + 1]
        k = min((t - a[0]) / (b[0] - a[0]), 1)
        k = k * k * (3 - 2 * k)
        loud = a[3] + (b[3] - a[3]) * k
        if i % 64 == 0:
            f = [x + (z - x) * k for x, z in zip(VOWELS[a[1]], VOWELS[b[1]])] + [3500]
            for j, (hz, wide) in enumerate(zip(f, (80, 100, 150, 250))):
                c = -math.exp(-2 * math.pi * wide / RATE)
                d = 2 * math.exp(-math.pi * wide / RATE) * math.cos(2 * math.pi * min(hz * v.size, 9000) / RATE)
                coef[j] = (1 - d - c, d, c)
            drift += 0.04 * (rng.uniform(-1, 1) - drift)
        hz = v.pitch * (a[2] + (b[2] - a[2]) * k) * (1 + drift * 0.12 + wobble * math.sin(2 * math.pi * 5.5 * t))
        phase += hz / RATE
        if phase >= 1:
            phase -= 1
            shake = 1 + rng.uniform(-1, 1) * v.rough * 6
        # The throat opens, shuts quicker than it opened, and stays shut.
        g = 0.5 * (1 - math.cos(math.pi * phase / 0.42)) if phase < 0.42 else math.cos(math.pi / 2 * (phase - 0.42) / 0.18) if phase < 0.6 else 0
        g *= shake
        air = rng.uniform(-1, 1) * v.breath * (0.3 + g) * 0.12
        s = (g - last) * RATE / 9000 + air
        last = g
        soft += v.dull * (s - soft)
        s = soft
        for j, (c0, c1, c2) in enumerate(coef):
            s = c0 * s + c1 * y[j][0] + c2 * y[j][1]
            y[j][1], y[j][0] = y[j][0], s
        out.append(s * loud)
    return norm(out)


def norm(s, to=1.0):
    peak = max(1e-9, max(abs(x) for x in s))
    return [x * to / peak for x in s]


def talk(v, vowels, pace=0.17, fall=0.25):
    """A line's vowels with its consonants as dips; a space is a pause."""
    marks, t = [(0, "m", 1.1, 0)], 0.03
    for i, c in enumerate(vowels):
        if c == " ":
            t += pace * 0.6
            continue
        tune = 1.15 - fall * i / len(vowels) + rng.uniform(-0.07, 0.07)
        marks += [(t + pace * 0.3, c, tune + 0.05, 1), (t + pace * 0.65, c, tune, 0.85), (t + pace, "x", tune - 0.04, 0.08)]
        t += pace
    return say(v, marks + [(t + 0.08, "m", 0.8, 0)])


def noise(seconds, low, high, env):
    """Hiss between two frequencies."""
    a, b = 1 - math.exp(-2 * math.pi * high / RATE), 1 - math.exp(-2 * math.pi * low / RATE)
    out, p, p2, q = [], 0.0, 0.0, 0.0
    for i in range(int(seconds * RATE)):
        p += a * (rng.uniform(-1, 1) - p)
        p2 += a * (p - p2)
        q += b * (p2 - q)
        out.append((p2 - q) * env(i / RATE))
    return norm(out)


def ring(seconds, tones):
    """Something solid struck: (Hz, loudness, how quickly it dies)."""
    return norm([sum(g * math.sin(2 * math.pi * f * i / RATE) * math.exp(-i / RATE * d) for f, g, d in tones)
                 for i in range(int(seconds * RATE))])


def thump(hz=75, seconds=0.16):
    """A weight coming down: a low tone that drops, and the scuff on top."""
    body = [math.sin(2 * math.pi * hz * (t + 0.02 * (1 - math.exp(-t * 60)))) * math.exp(-t * 28)
            for t in (i / RATE for i in range(int(seconds * RATE)))]
    return mix(body, (noise(seconds, 200, 1800, lambda t: math.exp(-t * 60)), 0, 0.5))


def mix(base, *more):
    """(samples, from second, loudness) over `base`."""
    out = list(base)
    for s, at, g in more:
        d = int(at * RATE)
        out += [0.0] * (d + len(s) - len(out))
        for i, x in enumerate(s):
            out[d + i] += x * g
    return out


def echo(s, delay=0.13, gain=0.35, times=3):
    return mix(s, *((s, delay * k, gain ** k) for k in range(1, times + 1)))


def swish(seconds=0.3, low=500, high=3500):
    return noise(seconds, low, high, lambda t: math.sin(math.pi * min(t / seconds, 1)) ** 2)


def bones(count, over, first=0.0):
    """Dry little knocks, thinning out."""
    out = [0.0] * 10
    for k in range(count):
        f = rng.uniform(900, 1900)
        out = mix(out, (ring(0.07, ((f, 1, 70), (f * 2.3, 0.5, 110), (f * 0.5, 0.4, 60))),
                        first + over * (k / count) ** 1.4 + rng.uniform(0, 0.02), rng.uniform(0.4, 1) * (1 - 0.5 * k / count)))
    return out


def laugh(v, count, pace=0.16, high=1.25, low=0.85):
    marks = [(0, "x", high, 0)]
    for k in range(count):
        t, tune = k * pace, high + (low - high) * k / count
        marks += [(t + 0.035, "a", tune * 1.06, 1 - 0.5 * k / count), (t + pace * 0.55, "a", tune, 0.6 * (1 - 0.5 * k / count)), (t + pace * 0.9, "x", tune * 0.93, 0.02)]
    return say(v, marks + [(count * pace + 0.1, "x", low, 0)])


def hum(v, up=1.0, seconds=0.5):
    return say(v, [(0, "m", up, 0), (0.08, "m", up, 0.9), (seconds * 0.6, "m", 0.95, 0.8), (seconds, "m", 0.85, 0)])


def cry(v, vowel="a", high=1.6, seconds=0.32):
    """Struck: the blow, then the voice jumps and drops."""
    voice = say(v, [(0, "x", high * 0.8, 0), (0.025, vowel, high, 1), (seconds * 0.5, vowel, high * 0.85, 0.7), (seconds, "x", high * 0.6, 0)])
    return mix([0.0], (thump(95), 0, 0.7), (voice, 0.03, 1))


def last(v, vowels="ao", high=1.5, seconds=1.1):
    return say(v, [(0, "x", high * 0.9, 0), (0.05, vowels[0], high, 1), (seconds * 0.35, vowels[0], high * 0.8, 0.8),
                   (seconds * 0.75, vowels[1], high * 0.5, 0.35), (seconds, "x", high * 0.42, 0)], wobble=0.02)


# The characters' voices -- their hum (_say) and their lines (_talk) -- are not
# heard yet: they go to <mod>/voice_draft/, where neither the server (which
# serves the files beside a mod) nor the client looks, until they are good
# (Giacomo, 2026-12-15). True puts them back beside the mod.
VOICES_HEARD = False
VOICED = {"vela", "pepe", "bruno", "lisandra", "tobia", "morte"}


def out_path(mod, name):
    if not VOICES_HEARD and mod in VOICED and (name.endswith("_say") or name.endswith("_talk")):
        os.makedirs(os.path.join(ROOT, mod, "voice_draft"), exist_ok=True)
        return os.path.join(ROOT, mod, "voice_draft", name + ".ogg")
    return os.path.join(ROOT, mod, name + ".ogg")


def write(mod, name, samples, peak):
    k = int(0.004 * RATE)   # no click at either end
    samples = norm(samples, peak)
    samples = [s * min(i / k, (len(samples) - 1 - i) / k, 1) for i, s in enumerate(samples)]
    with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as f:
        tmp = f.name
    with wave.open(tmp, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(RATE)
        w.writeframes(b"".join(struct.pack("<h", int(s * 32767)) for s in samples))
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", tmp, "-ac", "1", "-ar", str(RATE), "-map_metadata", "-1",
                    out_path(mod, name)], check=True)
    os.unlink(tmp)
    print(f"{os.path.relpath(out_path(mod, name), ROOT)}  {len(samples) / RATE:.2f} s")


HUM, TALK, CRY, STEP = 0.4, 0.6, 0.75, 0.3   # how loud each is, at its loudest


def vela():
    v = Voice(205, 1.15, 0.2)
    write("vela", "vela_say", hum(v, 1.15), HUM)
    write("vela", "vela_talk", talk(v, "u ieoaia"), TALK)              # Tu! Ti devo la vita
    write("vela", "vela_hurt", cry(v, "a", 1.7), CRY)
    write("vela", "vela_death", last(v, "ao", 1.6), CRY)
    write("vela", "step", thump(80, 0.14), STEP)
    write("vela", "peg", ring(0.12, ((310, 1, 45), (690, 0.5, 70), (1250, 0.25, 110))), STEP)   # the leg of wood


def pepe():
    v = Voice(165, 1.08, 0.18, 0.02)
    write("pepe", "pepe_say", hum(v, 1.3, 0.35), HUM)
    write("pepe", "pepe_talk", talk(v, "oueaoa", 0.15, -0.05), TALK)   # Non questa volta!
    write("pepe", "pepe_hurt", cry(v, "a", 1.8, 0.28), CRY)
    write("pepe", "pepe_death", last(v, "ea", 1.7, 1.0), CRY)
    write("pepe", "step", thump(95, 0.11), STEP * 0.8)


def bruno():
    v = Voice(88, 0.9, 0.12, 0.02, 0.6)
    write("bruno", "bruno_say", hum(v, 1.05, 0.7), HUM)
    write("bruno", "bruno_talk", talk(v, "iaaiae ee", 0.2), TALK)      # Ti farai male, Pepe
    write("bruno", "bruno_hurt", cry(v, "o", 1.5, 0.36), CRY)
    write("bruno", "bruno_death", last(v, "ou", 1.4, 1.3), CRY)
    write("bruno", "step", thump(55, 0.2), STEP * 1.3)


def lisandra():
    v = Voice(225, 1.17, 0.7, 0.01, 0.5)
    write("lisandra", "lisandra_say", echo(say(v, [(0, "m", 1, 0), (0.25, "u", 1.15, 0.8), (0.7, "o", 1.0, 0.6), (1.2, "m", 0.8, 0)], 0.02)), HUM)
    write("lisandra", "lisandra_talk", echo(talk(v, "aioiioooo", 0.2, 0.1), 0.15, 0.25, 2), TALK)   # Hai visto il mio sposo?
    write("lisandra", "lisandra_hurt", cry(v, "i", 1.9, 0.4), CRY)
    write("lisandra", "lisandra_death", echo(last(v, "au", 1.9, 1.6), 0.16, 0.4), CRY)
    write("lisandra", "step", swish(0.28, 600, 3000), STEP * 0.6)      # the gown


def tobia():
    v = Voice(98, 0.97, 0.3, 0.02, 0.5)
    mad = Voice(150, 0.97, 0.3, 0.035)
    write("tobia", "tobia_say", say(v, [(0, "m", 1, 0), (0.2, "m", 1.05, 0.7), (0.9, "o", 0.85, 0.4), (1.2, "m", 0.75, 0)]), HUM)
    # He cannot be hurt: a blow makes him laugh.
    write("tobia", "tobia_hurt", mix([0.0], (thump(90), 0, 0.6), (laugh(mad, 9, 0.14, 1.6, 0.9), 0.1, 1)), CRY)
    write("tobia", "chuckle", laugh(mad, 5, 0.2, 1.0, 0.75), HUM)
    write("tobia", "tobia_death", last(v, "ao", 1.5, 1.4), CRY)   # only in a game where he can die
    worn = Voice(80, 0.95, 0.9, 0.09, 0.7)   # the copy: a rattle
    write("tobia", "copy_say", say(worn, [(0, "x", 0.8, 0), (0.2, "a", 0.9, 0.8), (0.7, "o", 0.6, 0.3), (0.8, "x", 0.5, 0)]), HUM)
    write("tobia", "copy_hurt", cry(worn, "a", 1.3, 0.4), CRY * 0.8)
    write("tobia", "copy_death", last(worn, "ax", 1.0, 1.5), CRY * 0.8)
    write("tobia", "drag", swish(0.5, 150, 1300), STEP)
    write("tobia", "step", thump(72, 0.16), STEP)


def morte():
    v = Voice(58, 0.85, 1.2, 0.04, 0.5)
    write("morte", "morte_say", echo(noise(1.2, 250, 900, lambda t: math.sin(math.pi * t / 1.2) ** 2)), HUM * 0.8)   # a cold breath
    write("morte", "morte_talk", echo(talk(v, "oiaoaueo", 0.23, 0.2), 0.17, 0.35), TALK)   # Ogni patto ha un prezzo
    write("morte", "morte_hurt", mix([0.0], (thump(80), 0, 0.5), (bones(7, 0.25), 0, 1)), CRY * 0.8)
    write("morte", "morte_death", echo(mix(last(v, "ou", 1.3, 1.5), (bones(22, 1.1), 0.25, 0.7)), 0.2, 0.35), CRY)
    write("morte", "step", mix(swish(0.34, 300, 1800), (bones(2, 0.08), 0.1, 0.25)), STEP * 0.8)   # the robe, and a bone in it


def incontro():
    # A bomb that fails: a small bang and the fizzle after it.
    write("incontro", "puff", mix(thump(55, 0.3), (noise(0.9, 150, 1500, lambda t: math.exp(-t * 6)), 0.01, 0.8)), CRY)
    # Gone through a portal: a rush of air that closes on a note.
    write("incontro", "portal", mix(swish(0.7, 300, 3000), (ring(0.7, ((330, 1, 6), (495, 0.6, 7), (663, 0.3, 9))), 0.25, 0.6)), HUM)


def steps(mod, who, weight, foot, loud=STEP * 1.8):
    """A playable body's feet on the three grounds (its client plays them,
    body_sounds in src/client/main.cpp): `weight` is (Hz, seconds) of it coming
    down, `foot` the foot itself, over that. The game's own bodies have theirs
    from its tools/make_body_sounds.py, made the same way."""
    hz, seconds = weight
    scuff = noise(seconds, 250, 1600, lambda t: math.exp(-t * 34))
    knock = ring(0.09, ((820, 1, 60), (1730, 0.5, 90), (2900, 0.25, 130)))
    board = ring(0.14, ((190, 1, 32), (410, 0.6, 45), (760, 0.3, 70)))
    heel = thump(hz, seconds)
    write(mod, f"{who}_step_dirt", mix(heel, (scuff, 0, 0.5), (foot, 0.01, 0.35)), loud * 0.9)
    write(mod, f"{who}_step_stone", mix(heel, (knock, 0, 0.45), (foot, 0.01, 0.7)), loud)
    write(mod, f"{who}_step_wood", mix(heel, (board, 0, 0.8), (foot, 0.01, 0.5)), loud)


def claws(count, hz):
    """Nails on the ground, one after the other."""
    out = [0.0] * 10
    for k in range(count):
        f = hz * rng.uniform(0.85, 1.2)
        out = mix(out, (ring(0.03, ((f, 1, 170), (f * 1.7, 0.4, 230))), 0.012 * k + rng.uniform(0, 0.004), rng.uniform(0.6, 1)))
    return out


def fox():
    v = Voice(310, 1.28, 0.3, 0.03)
    yip = [(0, "x", 1.2, 0), (0.02, "a", 1.9, 1), (0.07, "a", 1.5, 0.7), (0.12, "x", 1.0, 0)]
    steps("fox", "fox", (104, 0.11), claws(2, 3100))   # a light paw
    write("fox", "fox_hurt", mix([0.0], (thump(95), 0, 0.6), (say(v, [(0, "x", 1.7, 0), (0.02, "a", 2.5, 1), (0.11, "i", 2.0, 0.8), (0.24, "x", 1.3, 0)]), 0.02, 1)), CRY)
    write("fox", "fox_death", last(v, "au", 2.1, 1.1), CRY)
    write("fox", "fox_say", mix(say(v, yip), (say(v, yip), 0.17, 0.85), (say(v, yip), 0.33, 0.7)), HUM * 1.25)   # three barks


def lizard():
    v = Voice(105, 1.05, 0.9, 0.05, 0.6)
    def hiss(seconds):
        return noise(seconds, 2400, 7500, lambda t: min(t / 0.03, 1) * math.exp(-t * 3.2 / seconds) * (0.8 + 0.2 * math.sin(2 * math.pi * 31 * t)))
    steps("lizard", "lizard", (70, 0.16), mix(claws(4, 2300), (swish(0.14, 400, 2200), 0.02, 0.4)))   # four nails, and the tail behind
    write("lizard", "lizard_hurt", mix([0.0], (thump(85), 0, 0.6), (hiss(0.3), 0.02, 0.6), (cry(v, "e", 1.7, 0.28), 0, 0.8)), CRY)
    write("lizard", "lizard_death", mix(last(v, "eo", 1.6, 1.2), (hiss(1.1), 0.15, 0.5)), CRY)
    write("lizard", "lizard_say", mix(hiss(0.4), (say(v, [(0, "x", 1, 0), (0.06, "a", 1.2, 0.9), (0.3, "x", 0.8, 0)], 0.03), 0.22, 0.8)), HUM * 1.25)


if __name__ == "__main__":
    for make in (vela, pepe, bruno, lisandra, tobia, morte, incontro, fox, lizard):
        if len(sys.argv) < 2 or make.__name__ in sys.argv[1:]:
            rng.seed(make.__name__)
            make()
