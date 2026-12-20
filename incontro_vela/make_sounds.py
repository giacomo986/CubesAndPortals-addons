# The sounds of Vela's arrival, synthesised with no recording in them: pure
# Python to a .wav, then ffmpeg to a mono .ogg at 44.1 kHz.
#
#   python3 incontro_vela/make_sounds.py
#
# vela_sibilo: a thin high whistle, a loop of two seconds; the scene raises its
#   pitch and loudness (core.sound_loop_pitch, _gain) until it is a shriek.
# Vela's scream, which the whistle turns into, is her own voice: vela/voce/make_urlo.py.
# vela_squarcio: the world torn open at the top of the scream, once: a crack, a
#   deep blow and the air rushing through.
# vela_cannonata: one of the Morsalto's guns, crystal powder (crew.luau: "il
#   botto e' blu"): a hard crack, a short deep thud, a glassy ring, and smoke.
# The loop is periodic by construction (every frequency a whole number of
# cycles in it); what noise there is is folded over its own end.
import math
import os
import random
import struct
import subprocess
import tempfile
import wave

HERE = os.path.dirname(os.path.abspath(__file__))
RATE = 44100
LOOP = 2.0          # seconds: 1100 Hz, 5 Hz, 6 Hz, 70 Hz all go round a whole number of times
NOTE = 1100.0       # the whistle ends on it, and the scream begins on it
TAU = 2 * math.pi


def band_noise(n, low, high, rng):
    """White noise through a band-pass (two one-pole filters), n samples."""
    a_hi = math.exp(-TAU * high / RATE)
    a_lo = math.exp(-TAU * low / RATE)
    out, lp, hp_in, hp = [], 0.0, 0.0, 0.0
    for _ in range(n):
        x = rng.uniform(-1, 1)
        lp = (1 - a_hi) * x + a_hi * lp            # under `high`
        hp = a_lo * (hp + lp - hp_in)              # over `low`
        hp_in = lp
        out.append(hp)
    peak = max(abs(v) for v in out) or 1
    return [v / peak for v in out]


def looped_noise(n, low, high, rng, fold=0.25):
    """Noise of n samples whose end runs into its start: a longer piece, its tail laid over its head."""
    k = int(fold * RATE)
    raw = band_noise(n + k, low, high, rng)
    out = raw[:n]
    for i in range(k):
        w = i / k
        out[i] = out[i] * w + raw[n + i] * (1 - w)
    return out


def sibilo(rng):
    n = int(LOOP * RATE)
    air = looped_noise(n, 1800, 5000, rng)
    out = []
    for i in range(n):
        t = i / RATE
        ph = TAU * NOTE * t + (NOTE * 0.004 / 5) * math.sin(TAU * 5 * t)   # a breath of vibrato
        tone = math.sin(ph) + 0.12 * math.sin(2 * ph) + 0.05 * math.sin(3 * ph)
        swell = 0.85 + 0.15 * math.sin(TAU * 1.5 * t)                         # the air in it comes and goes
        out.append(0.62 * tone * swell + 0.22 * air[i] * (0.8 + 0.2 * math.sin(TAU * 2.5 * t + 1)))
    return out


def squarcio(rng):
    secs = 3.4
    n = int(secs * RATE)
    crack = band_noise(n, 900, 9000, rng)
    rush = band_noise(n, 200, 2500, rng)
    out = []
    phase = 0.0
    for i in range(n):
        t = i / RATE
        f = 34 + 60 * math.exp(-t * 3)                    # a blow that sinks
        phase += TAU * f / RATE
        boom = math.sin(phase) * math.exp(-t * 1.6) * min(t / 0.01, 1)
        snap = crack[i] * math.exp(-t * 9)                # the tear itself
        whoosh = rush[i] * math.sin(math.pi * min(t / secs, 1)) ** 1.5 * 0.6
        out.append(0.9 * boom + 0.55 * snap + 0.35 * whoosh)
    # Crackles running off it, fewer and fewer.
    for _ in range(140):
        at = int(min(rng.expovariate(1.6), secs - 0.05) * RATE)
        size = rng.uniform(0.2, 0.7) * math.exp(-at / RATE)
        for j in range(int(0.004 * RATE)):
            if at + j < n:
                out[at + j] += size * rng.uniform(-1, 1) * (1 - j / (0.004 * RATE))
    for i in range(int(0.05 * RATE)):                   # and down to nothing at the end
        out[n - 1 - i] *= i / (0.05 * RATE)
    return out


def cannonata(rng):
    secs = 1.6
    n = int(secs * RATE)
    crack = band_noise(n, 1500, 12000, rng)
    smoke = band_noise(n, 120, 1800, rng)
    out = []
    phase = 0.0
    for i in range(n):
        t = i / RATE
        f = 48 + 90 * math.exp(-t * 14)                   # the charge going off, low
        phase += TAU * f / RATE
        thud = math.sin(phase) * math.exp(-t * 4.5) * min(t / 0.003, 1)
        snap = crack[i] * math.exp(-t * 28)
        ring = sum(math.sin(TAU * h * t) for h in (1870, 2810, 3990)) / 3 * math.exp(-t * 5) * 0.18
        rumble = smoke[i] * math.exp(-t * 2.2) * min(t / 0.04, 1) * 0.45
        out.append(1.0 * thud + 0.7 * snap + ring + rumble)
    for i in range(int(0.05 * RATE)):
        out[n - 1 - i] *= i / (0.05 * RATE)
    return out


def write(samples, name, peak_at=0.89):
    peak = max(abs(v) for v in samples) or 1
    data = b"".join(struct.pack("<h", int(v / peak * peak_at * 32767)) for v in samples)
    with tempfile.TemporaryDirectory() as tmp:
        wav = os.path.join(tmp, name + ".wav")
        with wave.open(wav, "wb") as w:
            w.setnchannels(1)
            w.setsampwidth(2)
            w.setframerate(RATE)
            w.writeframes(data)
        out = os.path.join(HERE, name + ".ogg")
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", wav, "-ac", "1", "-ar", str(RATE),
                        "-c:a", "libvorbis", "-q:a", "5", out], check=True)
    print("wrote", out)


if __name__ == "__main__":
    import sys
    only = set(sys.argv[1:])   # names to make; none: all of them
    if not only or "vela_sibilo" in only:
        write(sibilo(random.Random(1)), "vela_sibilo", 0.7)
    if not only or "vela_squarcio" in only:
        write(squarcio(random.Random(3)), "vela_squarcio")
    if not only or "vela_cannonata" in only:
        write(cannonata(random.Random(5)), "vela_cannonata")
