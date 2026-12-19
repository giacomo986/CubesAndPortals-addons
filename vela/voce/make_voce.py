"""Captain Vela's voice: every line of incontro_vela/scene.luau in Italian, English and Portuguese.
Needs the local Qwen3-TTS server (README.md says how to start it). From the add-ons' folder:

  uv run --no-project --with faster-whisper --with praat-parselmouth --with soundfile python vela/voce/make_voce.py

battute.json has the texts. Each line is cloned from campioni/<VOICE>.wav, checked with whisper and taken again
with another seed if it does not say the words or strays from her pitch. Writes incontro_vela/vela_incontro_NN_LL.ogg,
presa.json (seed, length, what whisper heard) and incontro_vela/voices.luau. A line whose text and voice have not
changed is kept; --luau writes voices.luau only."""
import difflib, json, math, os, re, subprocess, sys, tempfile, urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
MOD = os.path.join(ROOT, "incontro_vela")
URL = "http://127.0.0.1:8791/v1/audio/speech"
VOICE = "vela_notte_s2"
REF_TEXT = json.load(open(os.path.join(HERE, "campioni.json"), encoding="utf-8"))["vela"]["text"]
LANGS = ("it", "en", "pt")
SEEDS = (11, 23, 37, 51, 71, 89, 107, 131, 151, 173, 197, 211)
TAKES = os.path.join(HERE, "presa.json")


def words(s):
    return re.sub(r"[^\w ]", "", s.lower().replace("'", " ")).split()


def speak(text, lang, seed):
    body = {"model": "base", "input": text, "language": lang, "response_format": "wav", "seed": seed,
            "voice_ref": os.path.join(HERE, "campioni", VOICE + ".wav"), "reference_text": REF_TEXT}
    req = urllib.request.Request(URL, json.dumps(body).encode(), {"Content-Type": "application/json"})
    return urllib.request.urlopen(req, timeout=600).read()


def record(texts):
    import io
    import numpy as np, parselmouth, soundfile as sf
    from faster_whisper import WhisperModel
    asr = WhisperModel("small", device="cpu", compute_type="int8")

    def pitch(a, sr):
        f = parselmouth.Sound(a.astype(np.float64), sr).to_pitch(pitch_floor=75, pitch_ceiling=600).selected_array["frequency"]
        return float(np.median(f[f > 0])) if (f > 0).any() else 0.0

    hers = pitch(*sf.read(os.path.join(HERE, "campioni", VOICE + ".wav")))
    old = {(r["lang"], r["say"]): r for r in json.load(open(TAKES, encoding="utf-8"))["takes"]
           if r["voice"] == VOICE} if os.path.isfile(TAKES) else {}
    takes = []
    for n, row in enumerate(texts["battute"], 1):
        for lang in LANGS:
            text, name = row[lang], f"vela_incontro_{n:02d}_{lang}"
            out = os.path.join(MOD, name + ".ogg")
            if (lang, text) in old and old[lang, text]["file"] == name + ".ogg" and os.path.isfile(out):
                takes.append(old[lang, text])
                continue
            best = None
            for seed in SEEDS:
                a, sr = sf.read(io.BytesIO(speak(text, lang, seed)), dtype="float32")
                loud = np.nonzero(np.abs(a) > 0.004)[0]
                if len(loud) == 0:
                    continue
                a = a[max(loud[0] - 600, 0): loud[-1] + 2400]
                a16 = np.interp(np.arange(0, len(a), sr / 16000), np.arange(len(a)), a).astype(np.float32)
                heard = " ".join(s.text.strip() for s in asr.transcribe(a16, language=lang, beam_size=3)[0])
                match = difflib.SequenceMatcher(None, words(text), words(heard)).ratio()
                f0 = pitch(a, sr)
                off = abs(12 * math.log2(f0 / hers)) if f0 else 12   # semitones from the sample
                score = match - max(0, off - 2.5) * 0.05
                if best is None or score > best[0]:
                    best = (score, a, sr, seed, heard, match, f0)
                if score >= 0.97:
                    break
            _, a, sr, seed, heard, match, f0 = best
            with tempfile.TemporaryDirectory() as tmp:
                wav = os.path.join(tmp, "a.wav")
                sf.write(wav, a, sr)
                subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", wav, "-af", "loudnorm=I=-18:TP=-1.5",
                                "-ac", "1", "-ar", "44100", "-c:a", "libvorbis", "-q:a", "5", "-map_metadata", "-1", out], check=True)
            takes.append({"file": name + ".ogg", "lang": lang, "say": text, "voice": VOICE, "seed": seed,
                          "seconds": round(len(a) / sr, 2), "whisper": heard, "match": round(match, 2), "pitch": round(f0)})
            print(f"{name} {len(a) / sr:4.1f}s seed={seed} match={match:.2f} {f0:3.0f}Hz {text} | {heard}", flush=True)
    json.dump({"takes": takes}, open(TAKES, "w", encoding="utf-8"), ensure_ascii=False, indent=1)


def q(s):
    return '"' + s.replace("\\", "\\\\").replace('"', '\\"') + '"'


def luau(texts):
    rows = {(r["lang"], r["say"]): r for r in json.load(open(TAKES, encoding="utf-8"))["takes"]}
    out = ["--!strict", "-- Written by vela/voce/make_voce.py: do not edit by hand. For each language, keyed by the",
           "-- Italian text as scene.luau has it: what is written on the screen, and Vela's recorded lines",
           "-- (the English one where a language has none; with neither, talk.luau murmurs).",
           'local T = require("./talk")', "", "export type Voice = { words: { [string]: string }, lines: { [string]: T.Line } }",
           "local V: { [string]: Voice } = {"]
    for lang in LANGS:
        out.append(f"    {lang} = {{")
        out.append("        words = {")
        if lang != "it":
            out += [f"            [{q(r['it'])}] = {q(r[lang])}," for r in texts["battute"] + texts["risposte"]]
        out += ["        },", "        lines = {"]
        for r in texts["battute"]:
            take = next((t for t in (rows.get((lang, r[lang])), rows.get(("en", r["en"])))
                         if t and os.path.isfile(os.path.join(MOD, t["file"]))), None)
            if take:
                out.append(f"            [{q(r['it'])}] = {{ sound = \"incontro_vela:{take['file'][:-4]}\", ticks = {math.ceil(take['seconds'] * 20)} }},")
        out += ["        },", "    },"]
    out += ["}", "", "return V", ""]
    open(os.path.join(MOD, "voices.luau"), "w", encoding="utf-8").write("\n".join(out))
    # What the scene says and battute.json has not: murmured, and in Italian for everybody.
    scene = open(os.path.join(MOD, "scene.luau"), encoding="utf-8").read()
    known = {r["it"] for r in texts["battute"]}
    for say in re.findall(r'(?:say = |then |else )"([^"]+)"', scene):
        if say not in known:
            print("no voice for:", say)


if __name__ == "__main__":
    texts = json.load(open(os.path.join(HERE, "battute.json"), encoding="utf-8"))
    if "--luau" not in sys.argv:
        record(texts)
    luau(texts)
