"""incontro/voices.luau from <mod>/voice_draft/lines/lines.json: which recorded line goes with which text.
The .ogg files sit beside their mod (pepe/pepe_line01.ogg), where the server serves them.
The voices are made with Qwen3-TTS in CubesAndPortals-extra/sound/voci-qwen3tts (ricette/lines.py).
python3 incontro/make_voices.py"""
import json, math, os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
out = ["--!strict",
       "-- Written by make_voices.py from <mod>/voice_draft/lines/lines.json: do not edit by hand.",
       "-- For each character, a line's text -> its recorded sound and how many ticks it lasts.",
       "local T = require(\"./talk\")", "", "local V: { [string]: { [string]: T.Line } } = {"]
for who in ("pepe", "bruno"):
    rows = json.load(open(os.path.join(ROOT, who, "voice_draft", "lines", "lines.json"), encoding="utf-8"))["lines"]
    out.append(f"    {who} = {{")
    for r in rows:
        name = r["file"][:-4]
        if not os.path.isfile(os.path.join(ROOT, who, r["file"])):
            raise SystemExit(f"missing {who}/{r['file']}")
        text = r["say"].replace("\\", "\\\\").replace('"', '\\"')
        out.append(f'        ["{text}"] = {{ sound = "{who}:{name}", ticks = {math.ceil(r["seconds"] * 20)} }},')
    out.append("    },")
out += ["}", "", "return V", ""]
open(os.path.join(ROOT, "incontro", "voices.luau"), "w", encoding="utf-8").write("\n".join(out))
print("incontro/voices.luau")
