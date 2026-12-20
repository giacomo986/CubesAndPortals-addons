# Come si fanno le voci dei personaggi

Il metodo usato per la capitana Vela, scritto per rifarlo con Pepe, Bruno, Tobia, Lisandra, la Morte e chiunque altro.
Tutto gira sul computer: nessun servizio esterno, nessun audio che esce.
In `README.md` ci sono le scelte fatte per Vela (voce, seed, urlo); qui c'è il procedimento.

In breve: si descrive una voce a parole e se ne ricava un campione di 10-15 secondi; ogni battuta viene clonata da quel campione,
più volte; un secondo programma trascrive i fonemi di ogni ripresa e si tiene quella più vicina alla pronuncia giusta.

## 1. Cosa serve

- **Server vocale**: audio.cpp di Unsloth per Linux con Vulkan (provato con `v0.9.8-mr3-acemusic-unsloth.1` su una AMD RX 5700 da 8 GB).
  Dal repository GitHub `unslothai/audio.cpp` si prende `audio-<versione>-bin-ubuntu-x64-vulkan.tar.gz` e si estrae in `~/.unsloth/audio.cpp/`.
  Non servono né CUDA né ROCm.
- **Modelli vocali** in `~/Modelli/audio/`:
  - `Qwen3-TTS-12Hz-1.7B-VoiceDesign-GGUF/qwen3-tts-12hz-1.7b-voicedesign-q8_0.gguf`: inventa una voce da una descrizione;
  - `Qwen3-TTS-12Hz-1.7B-Base-GGUF/qwen3-tts-12hz-1.7b-base-q8_0_v2.gguf`: clona una voce da un campione.
- **Modello dei fonemi** in `~/Modelli/audio/wav2vec2-lv-60-espeak-cv-ft/` (1,3 GB), da Hugging Face `facebook/wav2vec2-lv-60-espeak-cv-ft`:
  bastano `config.json`, `vocab.json` e `pytorch_model.bin`. Un'altra cartella si indica con `FONEMI_MODEL`.
- **Un Python con torch, torchaudio e transformers**, da indicare con `FONEMI_PYTHON`. Basta il processore.
- `uv`, `ffmpeg` e `libespeak-ng` (per la prima stesura della pronuncia attesa).

### Avviare e spegnere il server

    ~/.unsloth/audio.cpp/audiocpp_server --config ~/dev/CubesAndPortals-extra/sound/voci-qwen3tts/ricette/server.json

Ascolta su `127.0.0.1:8791` ed è pronto dopo una ventina di secondi. La configurazione carica i due modelli con i nomi `design` e `base`:

```json
{"host": "127.0.0.1", "port": 8791, "backend": "vulkan", "device": 0, "lazy_load": false, "max_loaded_models": 2, "busy_timeout_ms": 0,
 "models": [
  {"id": "design", "family": "qwen3_tts", "path": ".../qwen3-tts-12hz-1.7b-voicedesign-q8_0.gguf", "task": "tts", "mode": "offline"},
  {"id": "base", "family": "qwen3_tts", "path": ".../qwen3-tts-12hz-1.7b-base-q8_0_v2.gguf", "task": "tts", "mode": "offline"}]}
```

Si spegne con Ctrl+C. Tiene occupata la scheda video: conviene chiuderlo prima di provare il gioco.

Una richiesta è un POST JSON a `/v1/audio/speech` e restituisce un wav:

| Campo | VoiceDesign (`"model": "design"`) | Clonazione (`"model": "base"`) |
|---|---|---|
| `input` | la frase del campione | la battuta |
| `language` | `it`, `en`, `pt` | `it`, `en`, `pt` |
| `instruct` | la descrizione della voce | non si usa |
| `voice_ref` | non si usa | percorso completo del campione |
| `reference_text` | non si usa | le parole esatte del campione |
| `seed` | sì | sì |
| `response_format` | `wav` | `wav` |

`max_tokens` limita la durata (serve per urla e mormorii). `"options": {"x_vector_only_mode": true}` clona solo il timbro e non il modo di parlare; allora `reference_text` non serve.

## 2. Il campione

1. Scrivi in `campioni.json` la frase (2-4 periodi, 10-15 secondi, nel tono del personaggio) e 3 descrizioni diverse.
2. Genera ogni descrizione con almeno 6 seed. **Il seed conta quanto la descrizione**: cambia proprio la persona.
3. Scarta con le misure: altezza mediana, parole al secondo, energia tra 2 e 5 kHz (asprezza), parole capite. Poi **sceglie Giacomo a orecchio**.
4. Salva il campione in `campioni/<nome>_s<seed>.wav`, e descrizione e seed in `campioni.json`.

Per generare un campione (qui la voce di Vela, seed 2), con il server acceso, dalla cartella degli add-on:

```bash
python3 - <<'FINE'
import json, urllib.request
v = json.load(open("vela/voce/campioni.json"))["vela"]
corpo = {"model": "design", "input": v["text"], "instruct": v["voices"]["notte"], "language": "it", "seed": 2, "response_format": "wav"}
r = urllib.request.Request("http://127.0.0.1:8791/v1/audio/speech", json.dumps(corpo).encode(), {"Content-Type": "application/json"})
open("/tmp/vela_notte_s2.wav", "wb").write(urllib.request.urlopen(r).read())
FINE
```

**I campioni scelti vanno conservati: il seed non basta a rifarli.** Lo stesso comando dà lo stesso file da un avvio del server all'altro,
ma riprovato il 2026-12-20 ha dato una ripresa diversa da `vela_notte_s2.wav`, registrata il giorno prima con stessa frase, descrizione e seed:
uguale all'inizio, poi un'altra lettura, di 16,2 secondi invece di 14,1. Il motivo non è stato trovato. Vale anche per le battute.

Una descrizione che funziona dice: età e mestiere, registro (contralto, baritono...), timbro, ritmo, umore, lingua madre e accento, "natural, not theatrical".

Cosa abbiamo imparato:

- Il clone copia anche il **tono** del campione: un campione gridato dà battute gridate (Pepe).
- Il clone copia anche l'**accento**: da un campione italiano, inglese e portoghese escono con accento italiano.
- "Raspy" o "hoarse" nella descrizione non rende più roca la voce. La raucedine di Pepe è un effetto aggiunto dopo (`rasp.py`, tra le ricette di Pepe e Bruno).
- Una voce clonata dolce non regge un urlo: le note lunghe si fanno con VoiceDesign, stessa descrizione e stesso seed, più una frase sul modo di cantarle.

### Un campione per tutte le lingue, o uno per lingua

| Distanza dalla pronuncia giusta, 4 battute | italiano | inglese | portoghese |
|---|---|---|---|
| **C**: un campione italiano per tutte, più riprese | 7,5% | 15,3% | 17,9% |
| **A**: un campione per lingua, con l'accento dichiarato | 6,3% | 2,5% | 15,3% |
| **B**: come C, con accenti e pause scritti nel testo | 7,2% | 15,3% | 17,7% |
| **D**: solo il timbro (`x_vector_only_mode`) | 7,1% | 3,2% | 29,7% |

Per Vela Giacomo ha scelto **C** il 2026-12-19: la voce resta una sola. Per un personaggio che in inglese deve suonare madrelingua la strada è A.
Il portoghese del gioco è quello del Brasile: con A e D il modello scivola spesso in quello europeo ("s" finale che diventa "sc", vocali mangiate).
In `make_voce.py` si sceglie con `VOICES`, lingua per lingua.

## 3. La pronuncia attesa

`pronuncia.json` ha, per lingua e numero di battuta, i fonemi giusti nella scrittura del modello: fonemi separati da spazi, parole da `|`,
un apostrofo davanti alla vocale accentata, consonanti doppie scritte due volte.

    "18": "e|a d 'ɛ s s o|t 'a p p a t i|l e|o r 'e k k j e"

La prima stesura viene da espeak-ng (voci `it`, `en-us`, `pt-br`), ma **l'italiano va riletto a mano con un dizionario di pronuncia**. Errori di espeak trovati:
*tappati* (imperativo) letto "tappàti", *è* letta chiusa. Sono da controllare sempre:

- imperativi con il pronome (*tàppati*, *tièniti*, *chiàmala*) e parole sdrucciole (*ìsole*, *dèbiti*, *arrìvano*);
- e/è e o/ò accentate, s sorda o sonora, nomi inventati (*Morsàlto*, *Véla*).

Ogni simbolo deve esistere in `vocab.json` del modello, altrimenti `fonemi.py` si ferma.

## 4. Il testo guida

Qwen3-TTS legge solo testo normale: niente IPA né SSML. Se una parola esce male anche con più seed, si dà alla voce un testo diverso da quello che si legge sullo schermo.
In `battute.json` si aggiunge `"guida": {"it": "..."}` alla battuta; il testo mostrato non cambia.

- **Accento scritto sulla parola sbagliata**, e solo su quella: "tàppati". Senza, la voce diceva "tappàti": in tutte le 8 riprese della battuta 18 la seconda "a" era più lunga della prima; con l'accento la più lunga è la prima.
- **Pause**: una virgola stacca, tre puntini staccano di più. "Non sei di molte parole, eh?" perdeva "eh"; con "... eh?" si sente.
- **Doppie deboli** ("lasù"): accenti e pause le allungano. In alternativa si tiene la ripresa in cui durano di più.
- **Numeri e sigle** in lettere.
- **Eccezioni**: non accentare *quella* e *quello*. "Quélla" viene letto spesso "chella".
- Non riempire la frase di accenti: peggiora le parole che andavano già bene.

## 5. La scelta della ripresa

`make_voce.py` registra ogni battuta con 8 seed e misura ogni ripresa. Il punteggio è una somma, più bassa è meglio:

| Voce | Peso | Come si misura |
|---|---|---|
| distanza fonetica | 1 | `fonemi.py`: fonemi sbagliati, mancanti o in più, divisi per quelli attesi; un suono vicino (e/ɛ, o/ɔ, s/z...) vale mezzo errore |
| accento tonico | 0,1 × quota di parole sospette | durata, volume e altezza della vocale accentata confrontati con le altre della parola |
| doppie (italiano) | 0,1 per ogni punto sotto 1,5 | durata delle doppie divisa per quella delle semplici |
| altezza | 0,05 per semitono oltre 2 | quanto la ripresa si allontana dal campione |

Come leggere `distance` in `presa.json`:

- sotto **0,10**: buona;
- tra **0,10 e 0,20**: da riascoltare, spesso è solo il trascrittore;
- sopra **0,20**: da rifare, o da correggere con un testo guida. Fa eccezione l'accento italiano voluto: "Captain Vela Morsalto" resta intorno a 0,23.

**Limiti.** Il modello non segna l'accento tonico né le doppie, in italiano confonde è ed é, e sulle frasi corte un solo suono pesa molto.
Il controllo dell'accento tonico sbaglia circa una parola su cinque: è un indizio. L'ultima parola è dell'orecchio.

## 6. Generare le battute

Con il server acceso, dalla cartella degli add-on:

    export FONEMI_PYTHON=~/dev/python/llm/venv/bin/python
    uv run --no-project --with praat-parselmouth --with soundfile python vela/voce/make_voce.py

| Cosa vuoi | Comando (dopo `make_voce.py`) |
|---|---|
| le battute nuove o cambiate (testo, guida, pronuncia o campione) | niente |
| rifare una battuta, con 24 riprese invece di 8 | `18_it`, anche più d'una: `18_it 17_pt` |
| rifare tutto | cancella `presa.json` e lancia senza argomenti |
| riscrivere solo `voices.luau` | `--luau` |

Senza rete si aggiunge `--offline` a `uv run`, se i pacchetti sono già stati scaricati una volta.
Una battuta nuova: aggiungila in fondo a `battute.json` nelle tre lingue, aggiungi la sua pronuncia in `pronuncia.json` con il numero successivo, rilancia.
I numeri sono le posizioni in `battute.json`: inserirne una in mezzo sposta tutte le altre.

Ogni ripresa viene tagliata ai silenzi e portata a -18 LUFS, mono, 44,1 kHz, ogg.

### Provare nel gioco

`/incontro_vela` fa partire la scena. Le battute cambiano con la risposta scelta, con il silenzio e con il luogo (cielo o backrooms):
per sentirle tutte bisogna rifarla più volte. Dopo aver rigenerato la battuta 01 in italiano, copiala su `vela/vela_talk.ogg`
e aggiorna i tick in `vela/init.luau` (`F.talk`).

### Nomi dei file

- `<mod>/vela_incontro_NN_LL.ogg`: battuta NN (due cifre), lingua LL (`it`, `en`, `pt`).
- `campioni/<personaggio>_<descrizione>_s<seed>.wav`: i campioni.
- `presa.json`: per ogni file testo, guida, campione, seed, durata, altezza, distanza, fonemi sentiti.
- Gli ogg stanno accanto a `init.luau`: il server del gioco serve solo quelli.

## 7. Come il gioco sceglie la lingua

`voices.luau`, scritto da `make_voce.py`, ha per ogni lingua le parole da mostrare e per ogni battuta il suono e la durata in tick (20 al secondo).
La chiave è sempre il testo italiano di `scene.luau`: se lo cambi lì, va cambiato uguale in `battute.json`, e `make_voce.py` avvisa delle battute senza voce.

Il server non sa in che lingua gioca il giocatore, quindi:

1. si parte in italiano;
2. `/incontro_vela en` (o `it`, `pt`) fa partire la scena in quella lingua e la ricorda per quel giocatore;
3. se a una lingua manca una registrazione si sente quella inglese;
4. se manca anche quella, il mormorio (`vela_mormorio.ogg`).

I comandi sono per gli amministratori: `/incontro_vela`, `/incontro_vela it`, `/incontro_vela en`, `/incontro_vela pt`.

## 8. Urla e suoni lunghi

Un urlo in loop si sente ripetere. `make_urlo.py` ne fa invece riprese lunghe, suonate una volta sola:

1. due note tenute, una alta e una grave, fatte con VoiceDesign (stessa descrizione e seed del personaggio);
2. la nota viene ricostruita lunga quanto serve con piccoli grani presi in punti diversi, ognuno agganciato all'onda di quello prima: nessun giro che torna;
3. l'altezza è disegnata: il fischio del varco scivola nella voce;
4. lo spettro: ottava sotto e sopra, cori lenti, echi, riverbero lungo che sale di un'ottava mentre si spegne.

Varianti in `VARIANTS`: `spettro` (nel gioco), `coro` (più voci e riverbero), `lamento` (più grave, con eco e fiato). Per la Morte `lamento` è un buon punto di partenza.
Nel gioco l'urlo è un `core.sound_loop` fermato nel silenzio finale, così può seguire il personaggio ed essere sentito da lontano.

## 9. Un personaggio nuovo, passo per passo

1. Copia `vela/voce/` in `<personaggio>/voce/` senza `campioni/`, `presa.json` e `make_urlo.py`.
2. Scrivi frase e descrizioni in `campioni.json`, genera i campioni, falli scegliere a Giacomo.
3. Scrivi `battute.json` e `pronuncia.json`.
4. In `make_voce.py` cambia `MOD` (la mod della scena), `VOICES` e il nome dei file `vela_incontro_`.
5. Lancia, leggi le distanze, correggi con il testo guida, rifai le peggiori.
6. Ascolta tutto una volta, poi prova la scena nel gioco nelle lingue che hai.

Punto di partenza:

| Personaggio | A che punto è |
|---|---|
| Vela | fatta, tre lingue |
| Pepe, Bruno | voci scelte e battute italiane già nel gioco, fatte prima di questo metodo e senza controllo dei fonemi; campioni in `~/dev/CubesAndPortals-extra/sound/voci-qwen3tts/riferimenti/` |
| Tobia, Lisandra, la Morte | da fare, dal punto 1 |
