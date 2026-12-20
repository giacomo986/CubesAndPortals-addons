"""What was really said, phone by phone: reads {"takes": [{"file", "lang", "expected"}]} (wav files; expected as in
pronuncia.json) from stdin, writes a list of {"distance", "heard", "at"} to stdout.

  distance  wrong, missing and added phones over those expected (a near miss, e for ɛ, is half a one)
  at        when each expected phone is heard, in seconds: what make_voce.py measures stress and long consonants by

The ear is facebook/wav2vec2-lv-60-espeak-cv-ft, in MODEL; needs torch, torchaudio and transformers. It marks
neither stress nor double consonants."""
import json, os, sys, wave
import numpy as np, torch, torchaudio
from transformers import Wav2Vec2Config, Wav2Vec2ForCTC

MODEL = os.environ.get("FONEMI_MODEL", os.path.expanduser("~/Modelli/audio/wav2vec2-lv-60-espeak-cv-ft"))
VOWELS = set("aeiouɛɔɪʊəɐæʌɑɜᵻɚãẽĩõũ")
# Long phones cut in two, so that "tʃ" heard as "t ʃ" is right; and, by language, sounds that are one for us.
SPLIT = {"ts": "t s", "tʃ": "t ʃ", "dʒ": "d ʒ", "aɪ": "a ɪ", "eɪ": "e ɪ", "ɔɪ": "ɔ ɪ", "aʊ": "a ʊ", "oʊ": "o ʊ", "əʊ": "ə ʊ", "oɪ": "o ɪ",
         "ɔɹ": "ɔ ɹ", "oɹ": "o ɹ", "ɑɹ": "ɑ ɹ", "ɛɹ": "ɛ ɹ", "ʊɹ": "ʊ ɹ", "ɪɹ": "ɪ ɹ", "əl": "ə l", "ɐ̃ʊ": "ɐ̃ ʊ"}
SAME = {"it": {"ɾ": "r", "ɹ": "r", "ɪ": "i", "ʊ": "u", "ɐ": "a", "ɑ": "a", "æ": "a", "w": "u", "j": "i"},
        "en": {"ɐ": "ə", "ᵻ": "ɪ", "ɑ": "ɔ", "ɾ": "t", "r": "ɹ", "ʊ": "u", "w": "u"},
        "pt": {"ʊ": "u", "w": "u", "æ": "a", "ɐ": "a", "ə": "a", "ɪ": "i", "j": "i", "r": "ɾ", "ŋ": "n", "ũ": "u", "ɹ": "x", "ʁ": "x", "h": "x"}}
NEAR = [set(p) for p in ("eɛ", "oɔ", "sz", "iɪ", "əʌ", "əɪ", "əɛ", "æɛ", "aæ", "nɲ", "lʎ")] + [{"ɐ̃", "a"}]


def simple(phones, lang):
    out = []
    for p in phones:
        if len(p) > 1:
            p = p.replace("ʲ", "").replace("h", "").replace("ʊ̃", "ʊ")
        twice = p.endswith("ː") and p[0] not in VOWELS
        parts = [SAME[lang].get(q, q) for q in SPLIT.get(p.replace("ː", ""), p.replace("ː", "")).split()]
        out += parts + parts[:1] * twice
    return out


def distance(a, b):
    d = np.zeros((len(a) + 1, len(b) + 1))
    d[:, 0], d[0] = range(len(a) + 1), range(len(b) + 1)
    for i, x in enumerate(a):
        for j, y in enumerate(b):
            cost = 0 if x == y else 0.5 if any(x in s and y in s for s in NEAR) else 1
            d[i + 1, j + 1] = min(d[i, j] + cost, d[i, j + 1] + 1, d[i + 1, j] + 1)
    return d[-1, -1] / len(a)


def model():
    net = Wav2Vec2ForCTC(Wav2Vec2Config.from_json_file(os.path.join(MODEL, "config.json"))).eval()
    weights = torch.load(os.path.join(MODEL, "pytorch_model.bin"), map_location="cpu", weights_only=True)
    conv = "wav2vec2.encoder.pos_conv_embed.conv."
    if conv + "weight_g" not in net.state_dict():      # newer transformers name these two otherwise
        weights[conv + "parametrizations.weight.original0"] = weights.pop(conv + "weight_g")
        weights[conv + "parametrizations.weight.original1"] = weights.pop(conv + "weight_v")
    missing = net.load_state_dict(weights, strict=False).missing_keys
    assert set(missing) <= {"wav2vec2.masked_spec_embed"}, missing
    return net


@torch.inference_mode()
def listen(net, ids, take):
    with wave.open(take["file"]) as w:
        a = torch.tensor(np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768)
        a = torchaudio.functional.resample(a, w.getframerate(), 16000)
    p = net(((a - a.mean()) / (a.var() + 1e-7).sqrt())[None]).logits.log_softmax(-1)
    names = {v: k for k, v in ids.items()}
    best = p[0].argmax(-1).tolist()
    heard = [names[i] for k, i in enumerate(best) if i > 3 and (k == 0 or best[k - 1] != i)]
    want = [x.lstrip("'") for x in take["expected"].replace("|", " ").split()]
    path, score = torchaudio.functional.forced_align(p, torch.tensor([[ids[x] for x in want]]))
    at = [round((s.start + s.end) * 0.01, 3) for s in torchaudio.functional.merge_tokens(path[0], score[0])]
    return {"distance": round(float(distance(simple(want, take["lang"]), simple(heard, take["lang"]))), 3), "heard": " ".join(heard), "at": at}


if __name__ == "__main__":
    ids = json.load(open(os.path.join(MODEL, "vocab.json"), encoding="utf-8"))
    net = model()
    json.dump([listen(net, ids, t) for t in json.load(sys.stdin)["takes"]], sys.stdout, ensure_ascii=False)
