"""Vela's scream, out of her own voice and out of this world. Long takes, each played once from its start
(as a loop only to follow her and be heard far off; init.luau stops it in the silence at its end):

  uv run --no-project --with praat-parselmouth --with soundfile python vela/voce/make_urlo.py [variant [folder]]

  incontro_vela/vela_urlo.ogg        her arrival, from the whistle turning into it (timeline.luau: TURN_FROM)
  incontro_vela/vela_urlo_via.ogg    her leaving (OUT_SCREAM)
  incontro_vela/vela_urlo_muro.ogg   carrying the player off in the backrooms (CARRY_SCREAM)

campioni/urlo.wav and urlo_grave.wav are the same voice on a high "aaah" and a deep one (README.md has their
seeds). The held note of each is rebuilt for as long as needed from short grains taken here and there in it, each
laid where its wave meets what is there already: no stretch comes back, so no round is heard. The pitch is drawn
here. Then the ghost: the note again an octave under and over, slow choruses, echoes and a long reverb that climbs an
octave as it dies."""
import os, subprocess, sys, tempfile
import numpy as np, parselmouth, soundfile as sf

HERE = os.path.dirname(os.path.abspath(__file__))
MOD = os.path.join(os.path.dirname(os.path.dirname(HERE)), "incontro_vela")
RATE = 44100
HIGH, DEEP = ("urlo.wav", 3.0, 6.25), ("urlo_grave.wav", 2.0, 4.35)     # the seconds each holds its note
WHISTLE = 1100.0        # what make_sounds.py's whistle ends on: the octave of the note the scream starts on
CHOSEN = "spettro"
# How loud each part is. low, high: the octaves; wet: reverb; shimmer: its octave over; whisper: breath.
VARIANTS = {
    "spettro": dict(voice=1.0, low=0.35, high=0.10, chorus=0.6, echo=0.35, wet=0.9, shimmer=0.45, whisper=0.04, note=1.0),
    "coro":    dict(voice=0.7, low=0.55, high=0.22, chorus=1.1, echo=0.25, wet=1.3, shimmer=0.60, whisper=0.03, note=1.0),
    "lamento": dict(voice=0.9, low=0.60, high=0.00, chorus=0.5, echo=0.55, wet=1.2, shimmer=0.25, whisper=0.12, note=0.75),
}
# name: seconds in all; the world gives way; the voice starts to fall and is gone; the voice is full
TAKES = {"vela_urlo": (14.0, 5.0, 8.6, 10.6, 2.4), "vela_urlo_via": (11.5, 3.5, 7.4, 9.0, 1.2), "vela_urlo_muro": (5.5, 2.1, 1.9, 2.7, 0.7)}


def band(x, lo, hi):
    n = 1 << (len(x) + RATE // 4).bit_length()
    f = np.fft.rfftfreq(n, 1 / RATE) + 1e-9
    return np.fft.irfft(np.fft.rfft(x, n) / np.sqrt((1 + (lo / f) ** 4) * (1 + (f / hi) ** 4)), n)[:len(x)]


def convolve(x, ir):
    n = 1 << (len(x) + len(ir)).bit_length()
    return np.fft.irfft(np.fft.rfft(x, n) * np.fft.rfft(ir, n), n)


def source(take):
    name, since, until = take
    a, sr = sf.read(os.path.join(HERE, "campioni", name))
    a = np.interp(np.arange(int(len(a) * RATE / sr)) * sr / RATE, np.arange(len(a)), a)
    a = a[int(since * RATE):int(until * RATE)]
    p = parselmouth.Sound(a, RATE).to_pitch(time_step=0.01, pitch_floor=200, pitch_ceiling=1300)
    f, t = p.selected_array["frequency"], p.xs()
    f = np.interp(np.arange(len(a)) / RATE, t[f > 0], f[f > 0])
    w = int(0.05 * RATE)
    a = a / (np.sqrt(np.convolve(a ** 2, np.ones(w) / w, "same")) + 0.02)     # one loudness
    return a, f


def held(a, f, note, rng, grain=0.16):
    """The voice on `note` (Hz, a sample each), from grains of a (its pitch f)."""
    g = int(grain * RATE)
    hop, win = g // 4, np.hanning(g)
    out, sum_w = np.zeros(len(note) + g), np.zeros(len(note) + g)
    last = 0
    for at in range(0, len(note), hop):
        hz = note[at]
        for _ in range(30):     # not where the grain before was
            p = int(rng.integers(0, len(a) - int(g * 2.6)))
            if abs(p - last) > g // 2 and (hz / f[p]) * g < len(a) - p - RATE / f[p] - 2:
                break
        last = p
        k = hz / f[p + g // 2]
        tries = np.arange(0, RATE / f[p], 3)
        x = np.arange(g) * k
        best, piece = -1e9, None
        for d in tries:
            y = np.interp(p + d + x, np.arange(len(a)), a)
            c = float(np.dot(y[:g - hop], out[at:at + g - hop])) if at else 0.0
            if c > best:
                best, piece = c, y
        out[at:at + g] += piece * win
        sum_w[at:at + g] += win
    return out[:len(note)] / np.maximum(sum_w[:len(note)], 0.3)


def wobble(x, depth, hz, delay, phase):
    """A copy late by `delay` seconds, more and less: a chorus's voice."""
    i = np.arange(len(x))
    return np.interp(i - RATE * (delay + depth * np.sin(2 * np.pi * hz * i / RATE + phase)), i, x, left=0)


def hall(rng, secs, dark):
    n = int(secs * 1.2 * RATE)
    t = np.arange(n) / RATE
    ir = sum(band(rng.standard_normal(n), lo, hi) * 10 ** (-3 * t / (secs * s))
             for lo, hi, s in ((150, 900, 1.0), (900, 3000, 0.8), (3000, 8000, 0.5 * dark)))
    ir *= np.minimum(t / 0.06, 1)      # no slap: it swells
    return np.concatenate([np.zeros(int(0.03 * RATE)), ir / np.sqrt((ir ** 2).sum())])


def octave_up(x, g=4096):
    """x an octave higher and as long: two heads reading twice as fast, taking turns."""
    i = np.arange(len(x))
    out = np.zeros(len(x))
    for half in (0, 0.5):
        ph = (i / g + half) % 1
        out += np.interp(i - g + ph * g, i, x, left=0) * np.sin(np.pi * ph) ** 2
    return out


def smooth(k):
    k = np.clip(k, 0, 1)
    return k * k * (3 - 2 * k)


def scream(take, v, seed=7):
    secs, tear, fall, gone, full = take
    rng = np.random.default_rng(seed)
    t = np.arange(int(secs * RATE)) / RATE
    (a, f), (deep, deep_f) = source(HIGH), source(DEEP)
    # Out of the whistle's lower octave, up to the tear, a slow drift, and down as it dies.
    base = WHISTLE / 2 * v["note"]
    semis = 3.5 * smooth(t / tear) + 0.35 * np.sin(2 * np.pi * 0.23 * t) - 7 * smooth((t - fall) / (gone - fall + 0.6))
    note = base * 2 ** (semis / 12)
    loud = smooth(t / full) * (1 - smooth((t - fall) / (gone - fall)))
    voice = held(a, f, note, rng)
    shake = 0.0011 * smooth(t / tear)        # her vibrato, wider towards the top
    i = np.arange(len(t))
    voice = np.interp(i + RATE * shake * np.sin(2 * np.pi * 5.3 * t + 0.8 * np.sin(2 * np.pi * 0.4 * t)), i, voice)
    low, high = held(deep, deep_f, note / 2, rng, 0.2), held(a, f, np.minimum(note * 2, 1500), rng, 0.1)
    whisper = band(rng.standard_normal(len(t)), 1500, 6000) * (0.6 + 0.4 * np.sin(2 * np.pi * 0.7 * t))
    # The whistle, sliding down into the voice's own octave as that comes up.
    ph = 2 * np.pi * np.cumsum(2 * base * 2 ** (semis / 12)) / RATE
    whistle = 0.5 * np.sin(ph + 0.3 * np.sin(2 * np.pi * 5 * t)) * (1 - smooth(t / (full * 1.4)))
    dry = v["voice"] * voice + v["low"] * low + v["high"] * high + v["whisper"] * whisper * 2
    wide = sum(wobble(dry, 0.0022, hz, d, p) for hz, d, p in ((0.31, 0.017, 0), (0.47, 0.026, 2), (0.23, 0.037, 4))) / 3
    dry = (dry + v["chorus"] * wide) * loud + whistle * smooth(t / 0.4) * (1 - smooth((t - fall) / 0.5))
    echo = np.zeros(len(t))
    for n in range(1, 7):
        d = int(0.39 * n * RATE)
        if d < len(t):
            echo[d:] += band(dry, 250, 4200 / n ** 0.5)[:-d] * v["echo"] * 0.62 ** (n - 1)
    sent = dry + echo
    wet = convolve(sent, hall(rng, 3.4, 1.0))[:len(t)]
    glow = convolve(octave_up(band(wet, 200, 5000)), hall(rng, 4.2, 1.6))[:len(t)]
    out = 0.75 * dry + echo + v["wet"] * wet + v["shimmer"] * glow
    out = band(out, 110, 11000)
    out = np.tanh(0.9 * out / np.percentile(np.abs(out), 99)) / 0.9
    out *= 1 - smooth((t - (secs - 1.6)) / 1.1)       # silence for the last half second
    return 0.89 * out / np.abs(out).max()


if __name__ == "__main__":
    variant = sys.argv[1] if len(sys.argv) > 1 else CHOSEN
    folder = sys.argv[2] if len(sys.argv) > 2 else MOD
    for name, take in TAKES.items():
        x = scream(take, VARIANTS[variant])
        out = os.path.join(folder, name + ".ogg")
        with tempfile.TemporaryDirectory() as tmp:
            wav = os.path.join(tmp, "u.wav")
            sf.write(wav, x, RATE)
            subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", wav, "-ac", "1", "-c:a", "libvorbis", "-q:a", "5",
                            "-map_metadata", "-1", out], check=True)
        print(f"{out}: {len(x) / RATE:.1f} s, {variant}", flush=True)
