"""Vela's scream, incontro_vela/vela_urlo.ogg: a loop of two seconds, out of her own voice.

  uv run --no-project --with praat-parselmouth --with soundfile python vela/voce/make_urlo.py

campioni/urlo.wav is one long "Aaaah!" of the cloned voice (README.md has its seed). The stretch where it holds its note is made longer and
raised so that it sits a fifth under the whistle it comes out of (make_sounds.py's NOTE), and its tail is laid
over its head. The scene raises it further (core.sound_loop_pitch)."""
import os, subprocess, tempfile
import numpy as np, parselmouth, soundfile as sf

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(os.path.dirname(os.path.dirname(HERE)), "incontro_vela", "vela_urlo.ogg")
RATE, LOOP, FOLD = 44100, 2.0, 0.3
NOTE = 1100 * 2 / 3

STEADY = (1.28, 3.22)         # seconds of urlo.wav held on one note

a, sr = sf.read(os.path.join(HERE, "campioni", "urlo.wav"))
a = a[int(STEADY[0] * sr):int(STEADY[1] * sr)]
snd = parselmouth.Sound(a, sr)
f0 = snd.to_pitch(pitch_floor=400, pitch_ceiling=1000).selected_array["frequency"]
k = NOTE / np.median(f0[f0 > 0])
n, fold = int(LOOP * RATE), int(FOLD * RATE)
# Long enough for the loop once it is raised: the note held for longer, the voice as it is.
longer = ((LOOP + FOLD) * k + 0.1) / snd.duration
a = parselmouth.praat.call(snd, "Lengthen (overlap-add)", 400, 1000, max(longer, 1.0)).values[0]
b = np.interp(np.arange(n + fold) * k * sr / RATE, np.arange(len(a)), a)
# Even loudness: no beat each time the loop comes round.
w = int(0.12 * RATE)
env = np.sqrt(np.convolve(b ** 2, np.ones(w) / w, "same")) + 1e-4
b = b / env
head = np.sqrt(np.arange(fold) / fold)
b[:fold] = b[:fold] * head + b[n:n + fold] * head[::-1]
b = np.tanh(1.2 * b[:n] / np.percentile(np.abs(b[:n]), 99))
b *= 0.89 / np.abs(b).max()
with tempfile.TemporaryDirectory() as tmp:
    wav = os.path.join(tmp, "u.wav")
    sf.write(wav, b, RATE)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", wav, "-ac", "1", "-c:a", "libvorbis", "-q:a", "5",
                    "-map_metadata", "-1", OUT], check=True)
print(f"{OUT}: held x{longer:.2f}, pitch x{k:.2f}")
