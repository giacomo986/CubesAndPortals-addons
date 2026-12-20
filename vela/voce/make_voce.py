"""Captain Vela's voice: every line of incontro_vela/scene.luau in Italian, English and Portuguese.
METODO.md says how it all works and how to start the local Qwen3-TTS server. From the add-ons' folder:

  FONEMI_PYTHON=<a python with torch, torchaudio, transformers> \\
  uv run --no-project --with praat-parselmouth --with soundfile python vela/voce/make_voce.py [18_it ...] [--luau]

Each line of battute.json is cloned from campioni/ (VOICES) once for each of SEEDS. fonemi.py hears the phones of
every take, and the one nearest to pronuncia.json is kept, the stress, the double consonants and her pitch counted too.
Writes incontro_vela/vela_incontro_NN_LL.ogg, presa.json and incontro_vela/voices.luau. A line whose text,
pronunciation and voice have not changed is kept, unless it is asked for: 18_it, with three times the takes; --luau writes voices.luau only."""
import json, math, os, re, subprocess, sys, tempfile, urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
MOD = os.path.join(ROOT, "incontro_vela")
URL = "http://127.0.0.1:8791/v1/audio/speech"
LANGS = ("it", "en", "pt")
# The sample each language is cloned from, and the entry of campioni.json with its words. One for all keeps one voice, with an
# Italian accent in English and Portuguese; without it: "en": ("vela_notte_en_s4", "vela_en"), "pt": ("vela_notte_pt_s5", "vela_pt").
VOICES = {"it": ("vela_notte_s2", "vela"), "en": ("vela_notte_s2", "vela"), "pt": ("vela_notte_s2", "vela")}
SAMPLES = json.load(open(os.path.join(HERE, "campioni.json"), encoding="utf-8"))
SEEDS = (11, 23, 37, 51, 71, 89, 107, 131)
MORE = tuple(range(201, 217))        # as well, for a line asked for by its number
TAKES = os.path.join(HERE, "presa.json")
VOWELS = set("aeiouɛɔɪʊəɐæʌɑɜᵻ")


def speak(text, lang, seed):
    body = {"model": "base", "input": text, "language": lang, "response_format": "wav", "seed": seed,
            "voice_ref": os.path.join(HERE, "campioni", VOICES[lang][0] + ".wav"), "reference_text": SAMPLES[VOICES[lang][1]]["text"]}
    req = urllib.request.Request(URL, json.dumps(body).encode(), {"Content-Type": "application/json"})
    return urllib.request.urlopen(req, timeout=600).read()


def pitch(a, sr):
    import numpy as np, parselmouth
    f = parselmouth.Sound(a.astype(np.float64), sr).to_pitch(pitch_floor=75, pitch_ceiling=600).selected_array["frequency"]
    return float(np.median(f[f > 0])) if (f > 0).any() else 0.0


def delivery(file, expected, at):
    """Words stressed elsewhere than expected, words with a stress to check, and how much longer a double consonant is
    than a single one (None with no such pair). All from the sound; a hint, not a proof."""
    import numpy as np, parselmouth, soundfile as sf
    a, sr = sf.read(file)
    s = parselmouth.Sound(a, sr)
    loud, tone = s.to_intensity(100), s.to_pitch(pitch_floor=75, pitch_ceiling=600)
    f = tone.selected_array["frequency"]
    mid = float(np.median(f[f > 0])) if (f > 0).any() else 1.0
    wrong, checked, long, short, k = [], 0, [], [], 0
    for word in (w.split() for w in expected.split("|")):
        said, sounds = "".join(word).replace("'", "\u02c8"), [p.lstrip("'") for p in word]
        vowels = []
        for i, p in enumerate(sounds):
            t = at[k + i]
            if p[0] in VOWELS:
                since = at[k + i - 1] if k + i else t - 0.08
                until = at[k + i + 1] if k + i + 1 < len(at) else t + 0.12
                hz = tone.get_value_at_time(t)
                vowels.append((word[i][0] == "'", math.log(min(max(until - since, 0.03), 0.35)) + loud.get_value(t) / 10
                               + math.log2((hz if hz == hz else mid) / mid)))
            elif i and sounds[i - 1][0] in VOWELS:
                j = i
                while j < len(sounds) and sounds[j] == p:
                    j += 1
                if j < len(sounds) and sounds[j][0] in VOWELS:
                    (long if j - i > 1 else short).append(at[k + j] - at[k + i - 1])
        if len(vowels) > 1 and any(v[0] for v in vowels):
            if len(vowels) > 2 and not vowels[-1][0]:
                vowels.pop()       # the last vowel of a word is long by itself
            checked += 1
            if not max(vowels, key=lambda v: v[1] if v[1] == v[1] else -99)[0]:
                wrong.append(said)
        k += len(word)
    return wrong, checked, float(np.mean(long) / np.mean(short)) if long and short else None


def record(texts, again):
    import io
    import numpy as np, soundfile as sf
    said = json.load(open(os.path.join(HERE, "pronuncia.json"), encoding="utf-8"))
    hers = {lang: pitch(*sf.read(os.path.join(HERE, "campioni", VOICES[lang][0] + ".wav"))) for lang in LANGS}
    old = {r["file"]: r for r in json.load(open(TAKES, encoding="utf-8"))["takes"]} if os.path.isfile(TAKES) else {}
    kept = []
    ear = [os.environ.get("FONEMI_PYTHON", sys.executable), os.path.join(HERE, "fonemi.py")]
    subprocess.run(ear, input='{"takes": []}', stdout=subprocess.DEVNULL, text=True, check=True)     # known now, not after the recording
    with tempfile.TemporaryDirectory() as tmp:
        todo = []
        for n, row in enumerate(texts["battute"], 1):
            for lang in LANGS:
                num = f"{n:02d}"
                r = {"file": f"vela_incontro_{num}_{lang}.ogg", "lang": lang, "say": row[lang], "expected": said[lang][num], "voice": VOICES[lang][0]}
                if row.get("guida", {}).get(lang):
                    r["guide"] = row["guida"][lang]
                was = old.get(r["file"], {})
                if f"{num}_{lang}" not in again and os.path.isfile(os.path.join(MOD, r["file"])) and \
                        all(was.get(k) == r.get(k) for k in ("say", "guide", "expected", "voice")):
                    kept.append(was)
                    continue
                for seed in SEEDS + MORE * (f"{num}_{lang}" in again):
                    a, sr = sf.read(io.BytesIO(speak(r.get("guide", r["say"]), lang, seed)), dtype="float32")
                    loud = np.nonzero(np.abs(a) > 0.004)[0]
                    if len(loud) == 0:
                        continue
                    a = a[max(loud[0] - 600, 0): loud[-1] + 2400]
                    wav = os.path.join(tmp, f"{num}_{lang}_{seed}.wav")
                    sf.write(wav, a, sr, subtype="PCM_16")
                    todo.append((r, {"file": wav, "lang": lang, "expected": r["expected"]}, seed, len(a) / sr, pitch(a, sr)))
                print("recorded", r["file"], flush=True)
        heard = json.loads(subprocess.run(ear, input=json.dumps({"takes": [t[1] for t in todo]}), stdout=subprocess.PIPE, text=True, check=True).stdout) if todo else []
        best = {}
        for (r, take, seed, seconds, f0), h in zip(todo, heard):
            wrong, checked, double = delivery(take["file"], r["expected"], h["at"])
            off = abs(12 * math.log2(f0 / hers[r["lang"]])) if f0 else 12      # semitones from the sample
            score = h["distance"] + 0.1 * len(wrong) / max(checked, 1) + 0.05 * max(0, off - 2)
            if r["lang"] == "it" and double:
                score += 0.1 * max(0, 1.5 - double)
            if r["file"] not in best or score < best[r["file"]][0]:
                best[r["file"]] = (score, take["file"], {**r, "seed": seed, "seconds": round(seconds, 2), "pitch": round(f0), "score": round(score, 3),
                                   "distance": h["distance"], "double": double and round(double, 2), "stress": wrong, "heard": h["heard"]})
        for _, wav, r in best.values():
            subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", wav, "-af", "loudnorm=I=-18:TP=-1.5", "-ac", "1", "-ar", "44100",
                            "-c:a", "libvorbis", "-q:a", "5", "-map_metadata", "-1", os.path.join(MOD, r["file"])], check=True)
            print(f"{r['file']} {r['seconds']:4.1f}s seed={r['seed']} distance={r['distance']:.2f} stress={r['stress']} double={r['double']}")
            kept.append(r)
    kept.sort(key=lambda r: (r["file"][:-6], LANGS.index(r["lang"])))
    json.dump({"takes": kept}, open(TAKES, "w", encoding="utf-8"), ensure_ascii=False, indent=1)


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
        record(texts, sys.argv[1:])
    luau(texts)
