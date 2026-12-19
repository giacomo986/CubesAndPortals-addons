# La voce di Vela (Qwen3-TTS, 2026-12-19)

Tutte le battute di `incontro_vela/scene.luau` in italiano, inglese e portoghese, con la stessa voce.

- `battute.json`: i testi nelle tre lingue (la chiave è il testo italiano, com'è scritto in `scene.luau`) e le risposte del giocatore.
- `campioni.json`: le descrizioni date a VoiceDesign, la frase del campione, i seed provati.
- `campioni/`: i campioni tenuti, `urlo.wav`, `urlo_grave.wav`, `mormorio.wav`.
- `make_voce.py`: battute -> `incontro_vela/vela_incontro_NN_<it|en|pt>.ogg`, `presa.json` (seed, durata, cosa ha sentito whisper) e `incontro_vela/voices.luau`.
- `make_urlo.py`: `campioni/urlo.wav` e `urlo_grave.wav` -> `incontro_vela/vela_urlo.ogg`, `vela_urlo_via.ogg`, `vela_urlo_muro.ogg`.

## Modelli e server

GPU AMD RX 5700, Vulkan. Modelli in `~/Modelli/audio/`: Qwen3-TTS-12Hz-1.7B VoiceDesign Q8_0 e Base Q8_0.
Il server è lo stesso delle voci di Pepe e Bruno:

    ~/.unsloth/audio.cpp/audiocpp_server --config ~/dev/CubesAndPortals-extra/sound/voci-qwen3tts/ricette/server.json

## La voce scelta: `notte`, seed 2

VoiceDesign, lingua `it`, descrizione `notte` e frase `text` di `campioni.json`: `campioni/vela_notte_s2.wav`.
Dolce, profonda e suadente, come l'ha chiesta Giacomo. Scelta sulle misure, non a orecchio:

| | `notte` s2 | `salmastra` s2 (la prima voce) |
|---|---|---|
| altezza mediana | 166 Hz | 199 Hz |
| parole al secondo | 2,3 | 2,9 |
| energia tra 2 e 5 kHz (asprezza) | 0,9% | 3,8% |

Whisper ne capisce ogni parola. Le altre due dolci: `vela_miele_s2` (164 Hz), `vela_velluto_s2` (163 Hz).
Le prime tre, più ruvide: `vela_salmastra_s2`, `vela_bronzo_s3`, `vela_capitana_s2`.
Per cambiarla: `VOICE` in `make_voce.py`, poi rilanciarlo; rifà solo le battute con la voce vecchia.

Ogni battuta è clonata con Base (`voice_ref` = il campione, `reference_text` = la sua frase). Il seed di ognuna è in `presa.json`.
Se cambia la durata di una battuta il gioco la segue da `voices.luau`; `vela/vela_talk.ogg` è la battuta 01 in italiano,
e la sua durata in tick sta in `vela/init.luau` (`F.talk`).

## Urlo

Clonata con Base la voce `notte` non regge un urlo, quindi le due note tenute vengono da VoiceDesign, lingua `it`, testo
"Aaaaaaaaaaaaaaaaaaaaaaaaaaaaah!", seed 2, con la descrizione `notte` seguita da:

- `urlo.wav` (`max_tokens` 80): " She sings one very high, long, sustained soprano note, \"aaah\", haunting and ghostly, no words."
- `urlo_grave.wav` (`max_tokens` 90): " She holds one long, pure, open sung note, \"aaah\", like a ghostly siren calling over the sea."

`make_urlo.py` ne fa tre riprese lunghe, ognuna sentita una volta sola dall'inizio alla fine, senza giri: l'arrivo (14 s),
la partenza (11,5 s), il rapimento nelle backrooms (5,5 s). Il fischio scivola nella voce; sopra e sotto ci sono le ottave,
cori lenti, echi e un riverbero lungo che sale di un'ottava mentre si spegne.
Tre varianti: `spettro` (quella nel gioco), `coro` (più voci, più riverbero), `lamento` (più grave, con più eco e fiato).

    uv run --no-project --with praat-parselmouth --with soundfile python vela/voce/make_urlo.py coro

Senza cartella scrive nel gioco. Se cambiano le durate (`TAKES`), cambiare anche `URLO` in `incontro_vela/init.luau`.

## Mormorio

`incontro_vela/vela_mormorio.ogg`, per una battuta senza registrazione: Base, campione `notte` s2, "Mh. Mh-mh, mh.", seed 23,
`max_tokens` 40. La sua durata in tick è `MURMUR` in `incontro_vela/init.luau`.

## Nel gioco

Il server non sa in che lingua gioca il giocatore: parte l'italiano, `/incontro_vela en` (o `it`, `pt`) cambia voce e testo.
Se a una lingua manca una battuta si sente quella inglese, e se manca anche quella il mormorio.
