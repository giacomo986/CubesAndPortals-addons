# La voce di Vela (Qwen3-TTS, 2026-12-19)

Tutte le battute di `incontro_vela/scene.luau` in italiano, inglese e portoghese, con la stessa voce.

- `battute.json`: i testi nelle tre lingue (la chiave è il testo italiano, com'è scritto in `scene.luau`) e le risposte del giocatore.
- `campioni.json`: le descrizioni date a VoiceDesign, la frase del campione, i seed provati.
- `campioni/`: i tre campioni tenuti, `urlo.wav`, `mormorio.wav`.
- `make_voce.py`: battute -> `incontro_vela/vela_incontro_NN_<it|en|pt>.ogg`, `presa.json` (seed, durata, cosa ha sentito whisper) e `incontro_vela/voices.luau`.
- `make_urlo.py`: `campioni/urlo.wav` -> `incontro_vela/vela_urlo.ogg`.

## Modelli e server

GPU AMD RX 5700, Vulkan. Modelli in `~/Modelli/audio/`: Qwen3-TTS-12Hz-1.7B VoiceDesign Q8_0 e Base Q8_0.
Il server è lo stesso delle voci di Pepe e Bruno:

    ~/.unsloth/audio.cpp/audiocpp_server --config ~/dev/CubesAndPortals-extra/sound/voci-qwen3tts/ricette/server.json

## La voce scelta: `salmastra`, seed 2

VoiceDesign, lingua `it`, descrizione `salmastra` e frase `text` di `campioni.json`:
`campioni/vela_salmastra_s2.wav` (11,2 s, altezza mediana 199 Hz). Scelta sulle misure (whisper capisce ogni parola,
voce bassa, ritmo deciso), non a orecchio. Le altre due: `vela_bronzo_s3` (più grave, 175 Hz), `vela_capitana_s2` (204 Hz, più lenta).
Per cambiarla: `VOICE` in `make_voce.py`, poi rilanciarlo; rifà solo le battute con la voce vecchia.

Ogni battuta è clonata con Base (`voice_ref` = il campione, `reference_text` = la sua frase). Il seed di ognuna è in `presa.json`.

## Urlo e mormorio

- Urlo: Base, stesso campione, testo "Aaaaaaaaaaaaaaaaaaaaaaaah!", lingua `it`, seed 2. `make_urlo.py` ne allunga il tratto
  tenuto e lo alza di 1,16 volte; resta un giro di 2 s. Quello sintetizzato: `python3 incontro_vela/make_sounds.py --urlo`.
- Mormorio (`incontro_vela/vela_mormorio.ogg`), per una battuta senza registrazione: Base, "Mh. Mh-mh, mh.", seed 23.
- `vela/vela_talk.ogg` è la battuta 01 in italiano.

## Nel gioco

Il server non sa in che lingua gioca il giocatore: parte l'italiano, `/incontro_vela en` (o `it`, `pt`) cambia voce e testo.
Se a una lingua manca una battuta si sente quella inglese, e se manca anche quella il mormorio.
