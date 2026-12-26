# Fare un add-on: la guida

*[Read in English](GUIDE.md) · [Leia em português](GUIDE.pt.md)*

Cosa può essere un add-on per [Cubes and Portals](https://github.com/giacomo986/CubesAndPortals),
come si fa ogni tipo e come provarlo prima di mandarlo. Gli esempi di questo repository sono i punti
di partenza: ogni sezione dice quale copiare.

Il riferimento completo è quello del gioco: [docs/MODDING.it.md](https://github.com/giacomo986/CubesAndPortals/blob/main/docs/MODDING.it.md)
spiega ogni parte dell'interfaccia per le mod, e [docs/API.md](https://github.com/giacomo986/CubesAndPortals/blob/main/docs/API.md)
elenca tutte le 300 funzioni con i loro argomenti. Questa guida è la mappa; quelli sono il territorio.

**Indice**

1. [Cosa serve](#1-cosa-serve)
2. [Cos'è un add-on](#2-cosè-un-add-on)
3. [Cosa si può fare](#3-cosa-si-può-fare)
4. [Come si fa ogni tipo](#4-come-si-fa-ogni-tipo)
5. [Provarlo](#5-provarlo)
6. [Mandarlo](#6-mandarlo)

---

## 1. Cosa serve

- **Il gioco.** Una release (launcher, `.tar.gz`, AppImage o flatpak: vedi il README del gioco) o
  una build dai sorgenti. Un `.tar.gz` scompattato, e ogni versione che il launcher installa
  (`~/.local/share/cubes-and-portals/versions/<versione>/`), contengono `cnp_client`, `cnp_server`,
  `cnp_modpack` e le `mods/`, `games/` e `assets/` del gioco. Questa guida chiama quella cartella, o
  un checkout dei sorgenti del gioco, **`$GAME`**.
- **Un editor di testo.** Gli add-on si scrivono in [Luau](https://luau.org), un Lua tipizzato. Per
  il controllo mentre scrivi: il Luau Language Server (luau-lsp, fra l'altro un'estensione di VS
  Code) puntato al `docs/api.d.luau` del gioco, che descrive ogni funzione `core.*`.
- **Per i modelli:** Blender (4.x; gli script qui lo fanno girare in background). **Per le
  immagini:** qualunque editor, o Python con Pillow. **Per i suoni:** un `.ogg` da dove vuoi, o
  Python e ffmpeg.
- **Una copia di questo repository**, accanto a quella del gioco se usi gli script degli esempi:

  ```sh
  git clone https://github.com/giacomo986/CubesAndPortals-addons.git
  export CNP_GAME=/percorso/del/gioco    # quello che leggono gli script qui; vedi 5.6
  ```

### 1.1 Le cartelle che il gioco legge

| Dove | Cosa |
|---|---|
| `~/.cubes-and-portals/mods/` (Windows `%APPDATA%/cubes-and-portals/mods/`) | le tue mod, caricate in ogni mondo avviato dal menù del titolo (il suo sandbox e le sale tascabili; ogni stanza per una mod che dice `rooms = all`) |
| `~/.local/share/cubes-and-portals/worlds/<mondo>/mods/` | mod solo per quel mondo |
| `~/.cubes-and-portals/mods.conf`, `<mondo>/mods.conf` | `off = nome, altro` spegne delle mod ovunque, o in un mondo |
| `~/.local/share/cubes-and-portals/game.log` | cosa ha detto il gioco l'ultima volta che è girato |
| `~/.local/share/cubes-and-portals/worlds/<mondo>/server.log` | cosa ha detto il server di quel mondo: i messaggi e gli errori di ogni mod |

La pagina **Mod** del launcher fa lo stesso coi clic: aggiunge una cartella o un `.cnpmod` lasciato
cadere sulla finestra (copiato, o **collegato** così ogni salvataggio si vede), dice cosa serve a ogni
mod, le accende e le spegne, ovunque o in un mondo. La sua pagina **Percorsi** apre queste cartelle e
il log, e tiene **altre cartelle di mod** caricate in ogni mondo (`~/.cubes-and-portals/mod_paths`):
trascinaci tutto questo repository e ogni add-on qui si carica -- tranne `flatland`, spento com'è
(`enabled = false`) perché non appiattisca ogni mondo. (Il gioco da 0.21.0-alpha.5 in poi.)

---

## 2. Cos'è un add-on

Una **cartella** con un `mod.conf`, un `init.luau` e i file che nominano, accanto:

```
mioaddon/
  mod.conf             cos'è
  init.luau            cosa fa
  mioaddon_cosa.png    immagini, modelli (.gltf + .bin), suoni (.ogg) che usa
```

Due tipi non sono mod: un **texture pack** è solo una cartella di immagini (sezione 4.9), e una
**stanza** è una cartella di mod che un server avvia come mondo a sé (4.12).

### 2.1 mod.conf

```
# i commenti cominciano con #
name = mioaddon         # obbligatorio: a-z, 0-9 e _; anche lo spazio dei nomi di tutto ciò che registra
version = 0.1.0
api = 1                 # l'interfaccia per le mod per cui è scritta
description = Una riga che dice cos'è.
entry = init.luau       # il file caricato (il predefinito)
depends =               # mod che devono caricarsi prima: depends = decor, timber
capabilities =          # vuoto quasi sempre; vedi sotto
```

E, quando serve:

| chiave | quando |
|---|---|
| `rooms = all` | la mod deve stare in ogni stanza di un server, non solo dove è stata data: una specie, un pezzo del kart, qualunque cosa un giocatore si porta da un mondo all'altro |
| `side = both` | la mod gira anche sulla macchina del giocatore, per disegnare sullo schermo (`core.hud`), sentire i tasti (`core:input`) o disegnare nel mondo (`core.render`); `client` gira solo lì |
| `capabilities = os` | `os.clock`, `os.date`, `os.time`: una mod che legge l'orologio. `debug` dà la tabella `debug`. Nient'altro è concesso: niente file, niente rete, niente programmi |
| `memory_kb`, `interrupt_budget` | una mod che ha bisogno di più di 32 MB o di chiamate molto lunghe |

**Una chiave sconosciuta, o una capability che nessuno concede, impedisce alla mod di caricarsi**,
col motivo nel log: un errore di battitura non viene mai letto come "niente".

### 2.2 I nomi

- Tutto ciò che una mod registra si chiama `<mod>:<nome>`: `decor:brick_red`, `mossling:mossling`.
  Quelli del gioco si cercano con `core.node_id("core:stone")`, `core.model_id("track_core:kart")`.
- Un file prende il nome di chi lo usa, i due punti un trattino basso: `decor:brick_red` indossa
  `decor_brick_red.png`. Un modello e un suono si nominano nella chiamata che li registra o li suona.
- Le frasi che il giocatore legge passano da `core.notice` e `core.chat`. Il gioco traduce le sue
  (assets/lang); un add-on scrive le sue in una lingua, l'inglese per quelli mandati qui.

### 2.3 Dove gira il codice

Una mod gira **sul server** se non dice altrimenti: registra blocchi, oggetti, creature e modelli,
scrive il mondo, risponde agli eventi. Il server è l'autorità: quello che la macchina di un
giocatore dichiara, il server lo controlla. `side = both` aggiunge una metà sulla macchina del
giocatore, che solo disegna e ascolta (non registra e non scrive niente) e parla con la metà del
server sul canale della mod (`core.net`). `core.side()` dice quale metà sta girando.

### 2.4 Gli eventi

Una mod reagisce a quello che succede con `core.event.on(nome, function(ev) ... end)`. Quelli che
usano quasi tutti gli add-on:

| evento | campi | quando |
|---|---|---|
| `core:world_ready` | -- | il file del mondo è letto: avvia ciò che ha bisogno del mondo (e `core.storage_get`) |
| `core:tick` | `dt` | venti volte al secondo: timer, cose che vanno avanti da sole |
| `core:used` | `x, y, z, id, player, held` | un clic destro su un blocco; `ev.cancel = true` dice che hai risposto tu |
| `core:pre_place`, `core:placed` | `x, y, z, id, player` | prima (annullabile) e dopo che un blocco viene messo |
| `core:pre_break`, `core:broken` | `x, y, z, id, player` | prima (annullabile) e dopo che uno viene scavato |
| `core:command` | `player, name, args` | un `/comando` che la mod ha dichiarato con `core.command` |
| `core:hit`, `core:hurt`, `core:died` | ... | combattimenti |
| `core:ui_click` | `panel, id, player, text` | un pulsante di un pannello |

Una mod può definirne di suoi con `core.event.define` ed emetterli per le altre: è così che
`kartflag` annuncia il suo pezzo al garage della pista. La tabella intera è in MODDING.it.md,
"Event bus tipizzato".

### 2.5 Cosa ricorda

- `core.storage_set(chiave, valore)` / `core.storage_get(chiave)`: stringhe, della mod, tenute nel
  file del mondo. Leggile da `core:world_ready` in poi.
- `core.shared_storage_*`: lo stesso, uno per tutte le stanze di un server (ciò che appartiene a
  un giocatore ovunque sia).
- `core.meta_set(x, y, z, chiave, valore)`: ciò che ricorda una cella; se ne va quando la cella
  viene scavata.
- Il resto vive finché gira il server, e attraverso un ricaricamento a caldo solo con `on_save` e
  `on_load` (MODDING.it.md, "Stato che sopravvive al reload").

---

## 3. Cosa si può fare

Tutto quello che segue è possibile oggi da un add-on, con la funzione da cui partire e l'esempio da
copiare.

| Vuoi | Parti da | Esempio |
|---|---|---|
| **Blocchi**: colorati o con immagini, lampade, vetro, liquidi, forme non cubiche, porte, scale a pioli, nastri trasportatori, blocchi che cadono, blocchi che si girano | `core.register_node`, `node_box`, `node_glass`, `node_liquid`, `node_door`, `node_climbable`, `node_conveyor`, `node_falls`, `node_model` | [`decor`](decor) |
| **Oggetti e attrezzi**: cose da tenere in mano, attrezzi che scavano più in fretta o blocchi più duri, si consumano, mettono un blocco | `core.register_item`, `core:used` | [`tape`](tape) |
| **Ricette** per la griglia di crafting | `core.recipe_shaped`, `recipe_shapeless` | [`decor`](decor), [`tape`](tape) |
| **Creature**: mostri (corpo a corpo, arcieri), animali da domare, tosare, allevare, lavoratori guidati da una mod | `core.register_mob`, `spawn_mob`, `mob_tame`, `mob_drop`, `mob_goto`, `mob_act` | [`mossling`](mossling) |
| **Una specie**: chi è il giocatore, con stili, accessori su misura, facce e suoni | `core.register_model("robot:robot_<nome>")` | [`mannequin`](mannequin), [`fox`](fox), [`lizard`](lizard) |
| **Un personaggio della storia**: una faccia che cambia, un dialogo con risposte, una vita a bordo di un mezzo | `faces.luau`, `talk.luau`, `crew.luau` (4.14) | [`pepe`](pepe), [`incontro`](incontro), [`morsalto`](morsalto) |
| **Cose che il giocatore indossa**: cappelli, armature, uno zaino, disegnati sul suo scheletro | `core.player_wear`, `mob_wear` | API.md, `core.player_wear` |
| **Generazione del mondo**: mondi piatti, strutture, minerali, grotte, mondi interi nuovi | `core.register_mapgen`, `mapgen_core`, `terrain_height`, `biome`, `world_sky`, `cloud_sea` | [`flatland`](flatland), [`island`](island) |
| **Una stanza**: un mondo suo su un server, raggiunto da un portale | una cartella di mod e un rooms file | [`island`](island) |
| **Giochi e regole**: comandi, timer, punteggi, premi, aree | `core.command`, `core:tick`, `notice`, `chat`, `give_item`, `storage_*` | [`treasure`](treasure) |
| **Finestre e pannelli**: pulsanti, etichette, oggetti, modelli in un riquadro | `core.ui_define`, `ui_button`, `ui_label`, `ui_item`, `ui_model`, `ui_show`; `core.page_register` per una pagina di testo | MODDING.it.md, `mods/console` del gioco |
| **Contenitori**: bauli, macchine con slot | `core.container_make`, `container_show` | `mods/chest`, `mods/furnace` del gioco |
| **Sullo schermo**: un HUD, tasti propri | `side = both`, `core.hud.*`, `core:input`, `core.register_key` | MODDING.it.md, "Sullo schermo e dai tasti" |
| **Nel mondo, disegnato**: riquadri, modelli, effetti di luce, scritte, schermi di telecamere | `side = both`, `core.render.pass`, `render.box`, `render.model`, `render.fx`, `render.text` | MODDING.it.md, "Disegnare" |
| **Suoni e musica** | un `.ogg`, `core.play_sound`, `core.sound_loop` | [`fountain`](fountain) |
| **Movimento**: velocità, salto, planata, volo, nuoto, dimensione, come si muove un corpo | `core.movement`, `body_movement`, `body_glide`, `body_scale`, `player_launch` | MODDING.it.md, "Come si muove un corpo" |
| **Veicoli**: kart, barche, carrelli, cavalcature, macchine con la loro fisica | `core.body_drive`, `body_boat`, `body_cart`, `body_mount`, `core.craft.*` | `games/track`, `mods/boats`, `games/front` del gioco |
| **Pezzi del kart** per il garage della pista | un modello sullo scheletro del kart, `track_game:kart_part` | [`kartflag`](kartflag) |
| **Portali**: aprirli, collegarli, muoverli, girarli, portali che scalano, finestre a senso unico | `core.portal_open`, `portal_link`, `portal_move`, `portal_scale`, `portal_window` | MODDING.it.md, l'elenco delle API |
| **Un texture pack**: l'aspetto di ogni blocco | una cartella di immagini | [`pastel`](pastel) |
| **Parlare fra le due metà** di una mod, o con un altro server | `core.net.open`, `net.send`, `core:net_message`; `core.fed_send` | MODDING.it.md, "Un canale per mod" |

### 3.1 Cosa un add-on non può fare (ancora)

Queste servono una modifica al gioco stesso, che è un contributo benvenuto là:

- **Leggere o scrivere file, aprire connessioni di rete, lanciare programmi**: rifiutato apposta (le
  capability `fs`, `net:http`, `exec`, `native`). Una mod tiene quello che le serve in
  `core.storage`.
- **Girare sulla macchina del giocatore senza una metà sul server** con cui parlare: una mod solo
  client disegna e ascolta, niente di più (TODO.md OPEN-49 nel gioco).
- **Elencare i modelli, i blocchi o gli oggetti registrati da altre mod** per schema: una mod chiede
  per nome (`core.model_id`, `core.node_id`, `core.item_id`).
- **Cambiare le regole del motore**: costanti della fisica, il renderer, il protocollo di rete, i
  limiti di misura del mondo.
- **Aggiungere varianti a una lista che una mod del gioco tiene fissa**, se quella mod non offre un
  evento per farlo (come fa `track_game:kart_part` per il garage).

Quando ti manca qualcosa, apri una issue sul repository del gioco dicendo cosa ci farebbe l'add-on.

---

## 4. Come si fa ogni tipo

Ogni tipo comincia allo stesso modo: **copia la cartella dell'esempio, rinominala e rinomina ogni
nome dentro col nome del tuo add-on (a-z, 0-9), poi cambiala.** Sotto, cosa cambiare e a cosa stare
attenti.

### 4.1 Blocchi — da [`decor`](decor)

```luau
local BRICK = core.register_node("mioaddon:brick", 150, 60, 50)          -- r, g, b
local LAMP  = core.register_node("mioaddon:lamp", 250, 210, 120, true, 14) -- solido, luce 0..15
core.node_box(LAMP, 0.3, 0.0, 0.3, 0.7, 0.5, 0.7)                         -- non un cubo: riquadri, 0..1
```

- L'**immagine** è `mioaddon_brick.png`, 32 x 32, accanto a `init.luau`; `mioaddon_brick_top.png`,
  `_bottom`, `_side` danno alle facce la loro. Senza, il blocco è del suo colore. (Immagini accanto
  a una mod: il gioco da 0.21.0-alpha.5 in poi.)
- Gli argomenti successivi di `register_node`: `turn` (come si gira un blocco messo: `"upright"`,
  `"facing"`, `"wallmounted"`...), `dig_level` (che attrezzo serve), `hardness` (quanto ci vuole).
- Un blocco è già un oggetto: si tiene in mano, si mette, si dà e si crafta.
- Un blocco che è un **modello**: `core.node_model(id, modello)`. Un liquido: `core.node_liquid`.
  Un vetro che colora la luce: `core.node_glass`.

### 4.2 Oggetti e attrezzi — da [`tape`](tape)

```luau
core.register_item("mioaddon:wand", 1)   -- nome, quanti in uno slot (1 per un attrezzo)
core.event.on("core:used", function(ev)
    if ev.held ~= "mioaddon:wand" then return end
    ev.cancel = true
    core.notice(ev.player, `Hai indicato {ev.x} {ev.y} {ev.z}`)
end)
```

- Immagine: `mioaddon_wand.png`, 32 x 32, trasparente dove non c'è niente.
- `register_item(nome, max_stack, places, dig_level, dig_speed, ...)`: un attrezzo scava i blocchi
  fino al suo `dig_level`, `dig_speed` volte più in fretta di una mano; gli altri argomenti (durata,
  su cosa si consuma) sono in API.md, `core.register_item`.
- In mano come modello: registra `<mod>:<oggetto>_held` (un `.gltf`), come fa `mods/archery` del
  gioco.

### 4.3 Ricette

```luau
core.recipe_shaped("mioaddon:lamp", 1,         -- cosa fa, quanti
    "-          core:glass  -",                -- fino a tre righe; "-" è un quadrato vuoto
    "core:glass torches:torch core:glass")
core.recipe_shapeless("mioaddon:dust", 4, "core:sand core:stone")
```

Una forma che un'altra mod usa già è **rifiutata** e detta nel log (`the same shape is already made
by ...`): scegline un'altra. Scrivi i nomi degli oggetti del gioco esatti; `core.item_count()` e il
catalogo creativo (C, per il proprietario del mondo) li elencano.

### 4.4 Creature — da [`mossling`](mossling)

```luau
local MODEL = core.register_model("mioaddon:beast", "beast.gltf")
--                nome              modello vita vel. lotta    danno portata ogni
core.register_mob("mioaddon:beast", MODEL,  12,  2.4, "melee", 2,    1.6,    1.0)
```

- Il **modello**: davanti +Y, piedi a 0 (gli assi di Blender; l'esportazione li gira), uno
  scheletro, e animazioni coi nomi che il motore suona: `idle`, `walk`, `run`, `jump_loop`, `swim`,
  `attack` (corpo a corpo) o `shoot` (arciere), `sit` (un animale), e **sempre `death`** -- un'
  animazione che suona una volta e tiene l'ultima posa, circa un secondo. Il server scrive un avviso
  per una creatura che non ce l'ha.
- `make_mossling.py` ne costruisce una con dei riquadri usando `tools/make_pet_models.py` del
  gioco: una lista di riquadri legati ognuno a un osso, una lista di ossa, animazioni come chiavi di
  rotazioni e posizioni, e `tip_over` per la morte. Cambia i riquadri, le ossa e le chiavi.
- **Tipi**: `"melee"` e `"archer"` escono al buio vicino ai giocatori; `"pet"` esce di giorno, si
  doma con `core.mob_tame` (un oggetto, e un modello col collare -- che vuole la sua `death`);
  `"worker"` non esce mai da solo: la mod lo crea e lo guida (`mob_goto`, `mob_act`).
- `core.mob_drop(tipo, oggetto, quanti)` per quello che lascia. `core.spawn_mob(tipo, x, y, z)` ne
  mette uno adesso (lo fa il comando `/mossling` dell'esempio, per guardarlo di giorno).
- **I suoni**: `<tipo>_say.ogg`, `_hurt`, `_death`, `_attack`, `_shoot` accanto a `init.luau` e (un gioco dopo la
  0.24.0-alpha.1) i passi col nome del modello: `<modello>_step_dirt.ogg`, `_step_stone`, `_step_wood`.

### 4.5 Una specie — da [`mannequin`](mannequin)

- Due modelli col nome del robot: `robot:robot_<nome>` (il corpo) e `robot:robot_<nome>_arms` (le
  braccia viste in prima persona), e `rooms = all`.
- **Tieni lo scheletro del robot**: le ossa, i loro nomi e i pesi. Il gioco suona le animazioni del
  robot su una specie per nome d'osso, quindi i file non ne portano.
- In Blender: importa `robot_mannequin.gltf`, cambia la mesh (scolpisci, sostituisci, aggiungi pezzi
  imparentati alle ossa), tieni l'armatura, esporta **glTF Separate** con lo skinning e **senza
  animazioni**.
- Facoltativi, per nome: `_worn` (sempre indossato, una coda su ossa sue), `_style_<s>` e
  `_hat_<s>` (fino a tre stili), `_<extra>` per i sei extra del robot adattati al corpo. `fox` e
  `lizard` li hanno tutti.
- **Una faccia che cambia** (un gioco dopo la 0.24.0-alpha.1): i pezzi `robot:robot_<nome>_eyes_<espressione>` (`shut`,
  `left`, `right`, `hurt`, `scared`, `sad`, `angry`, `happy`) e `robot:robot_<nome>_mouth_<espressione>` (`open`, e
  quelle che vuoi delle ultime cinque), ognuno uno strato sottile sopra la testa. Il client li mette da solo; uno che manca
  non si vede. `tools/make_faces.py` del gioco, a cui si dà la cartella di questo repository, fa quelli della volpe e della lucertola.
- **I suoni** (lo stesso gioco): `<nome>_step_dirt.ogg`, `_step_stone`, `_step_wood`, `_hurt`, `_death` e `_say` (la chat
  e `/call`) accanto a `init.luau`, in una mod che ha il nome della specie. Non c'è niente da registrare; al posto di un passo
  o di un colpo che manca si sente quello comune del gioco. `python3 pepe/make_sounds.py fox lizard` fa quelli delle due.

### 4.6 Un mondo — da [`flatland`](flatland)

```luau
core.mapgen_core(false)                       -- niente colline del motore
core.register_mapgen("mioaddon:ground", function(ctx)
    for x = ctx.min_x, ctx.max_x do
        for z = ctx.min_z, ctx.max_z do
            core.set_block(x, 19, z, GRASS)   -- un corpo sta a y 20, l'altezza della piazza
        end
    end
end)
```

Quattro regole, da MODDING.it.md "Generare una parte del mondo":

1. Uno stage gira **una volta per colonna** di 32 x 32, tutta l'altezza, quando qualcuno ci si
   avvicina la prima volta. Scrive solo dentro la sua colonna: una struttura a cavallo di due
   colonne la scrivono tutte e due, ognuna la sua metà. Più semplice: tieni ogni cosa dentro una
   colonna.
2. **Deterministico**: lo stesso seme dà lo stesso mondo su ogni macchina. Niente orologio, niente
   `math.random` senza seme: lavora da `x`, `z` e `ctx.seed`.
3. Registra gli stage **mentre la mod si carica**, non dopo.
4. Gli stage girano nell'ordine delle mod, e vedono quello che hanno scritto i precedenti. Con
   `mapgen_core(false)` le altre mod del gioco fanno ancora girare i loro: spegni quelli che non vuoi
   (`off = trees, villages` nel `mods.conf` del mondo) o avvia il mondo con le sole tue mod (4.12).

Un add-on di mondo sostituisce il terreno, quindi va nella cartella delle mod di **un** mondo, non in
quella di tutti; `flatland` arriva con `enabled = false` -- mettilo a `true` in quella copia.

### 4.7 Un gioco, un comando, un timer — da [`treasure`](treasure)

```luau
core.command("score", "-- il tuo punteggio", "player")   -- nome, aiuto, chi può (guest .. owner)
core.event.on("core:command", function(ev)
    if ev.name ~= "score" then return end
    core.notice(ev.player, `Punti: {core.storage_get("score:" .. core.player_name(ev.player))}`)
end)
```

- Qualcosa ogni pochi secondi: somma `ev.dt` in `core:tick`, come fa il fuocherello/acqua
  dell'esempio.
- Parole: `core.notice` (sullo schermo, qualche secondo), `core.chat` (una riga in chat; il
  giocatore 0 è tutti).
- Premi: `core.give_item(giocatore, oggetto, quanti)` dice quanti ci stanno.
- Permessi: il terzo argomento di `core.command`, `core.has_perm`, `core.role`.

### 4.8 Pannelli, pagine, HUD

- Un **pannello** (lato server): `core.ui_define(nome, w, h)`, poi `ui_label`, `ui_button`,
  `ui_item`, `ui_model`, `ui_field`, e `core.ui_show(pannello, true, giocatore)`; un clic arriva come
  `core:ui_click`.
- Una **pagina** di testo: `core.page_register(nome, titolo)` e `core.page_show(giocatore, nome,
  markup)` (`# titolo`, `## sottotitolo`, righe semplici).
- Un **HUD** disegnato a ogni frame vuole `side = both`: nella metà client,
  `core.hud.pass(nome, ordine, function() core.hud.text(...) end)`; la metà server manda cosa
  mostrare con `core.net.send`.

### 4.9 Un texture pack — da [`pastel`](pastel)

- Una cartella di immagini 32 x 32 coi nomi dei blocchi: `core_stone.png`, `core_grass_top.png`.
  Quello che il pack non ha viene dal pack dopo, poi dal colore del blocco.
- Non è una mod e non si installa nella cartella delle mod: il client lo indossa con
  `cnp_client --textures $GAME/assets/textures --textures pastel` e **F7** passa da un pack
  all'altro mentre giochi. Un server può farlo indossare a tutti (`cnp_server --textures`).
- Altro (un foglio che collega i nomi, i pack via rete): docs/TEXTURE_PACKS.it.md del gioco.

### 4.10 Un pezzo del kart — da [`kartflag`](kartflag)

- Un modello fatto **sullo scheletro del kart** (`make_kartflag.py` importa il kart del gioco e usa
  `tools/make_kart_parts.py`): un pezzo chiamato `wheel`, `nose`, `pods` o `pipes` sostituisce le
  ossa del kart con quel nome; `wing` aggiunge e basta.
- I materiali `tint_1`, `tint_2`, `tint_3` prendono i colori che il giocatore dipinge nel garage.
- Annunciato da `core:world_ready` con
  `pcall(core.event.emit, "track_game:kart_part", { part = "wing", variant = "flag", model = "kartflag:wing" })`,
  e `rooms = all` perché la stanza della pista lo carichi. (Il gioco da 0.21.0-alpha.5 in poi.)

### 4.11 Suoni — da [`fountain`](fountain)

- Un `.ogg` accanto alla mod (meglio mono; 44,1 o 48 kHz), chiamato `<mod>:<file>` nella chiamata:
  `water.ogg` è `"fountain:water"`.
- Una volta, in un posto: `core.play_sound("mioaddon:ding", x, y, z)`. In giro:
  `core.sound_loop(nome, x, y, z, raggio, volume)` finché `core.sound_loop_stop(id)`. Un loop non si
  salva: rifallo partire da `core:world_ready`.
- Tieni il livello sotto il fondo scala (l'esempio arriva a -6 dBFS): i suoni si sommano.

### 4.12 Una stanza — da [`island`](island)

- Una cartella con dentro una cartella `mods/` (come le `games/<mondo>/mods` del gioco), data a una
  stanza di un server dal suo **rooms file** -- il file che nomina `--rooms-file`, il `rooms.conf`
  accanto ai mondi di un mondo avviato dal menù del titolo:

  ```
  [room island]
  world-file worlds/island.world
  no-plaza
  mods /percorso/CubesAndPortals-addons/island/mods
  add-mod /percorso/del/gioco/mods/portal
  ```

- La stanza parte quando qualcosa ci porta: un portale fra stanze (`portal:frame`, impostato come
  dice docs/ADMIN.it.md del gioco), `/go island` per un admin, o `/room start island`. Si ferma un
  minuto dopo che l'ultimo giocatore se n'è andato.
- Carica solo le mod che servono alla stanza: le mod del gioco si aspettano il suo solito terreno, e
  su un altro costruiscono a mezz'aria.

### 4.13 I modelli in generale

- glTF 2.0, **Separate** (`.gltf` + `.bin`, e le sue immagini accanto), metri. Si disegna il colore
  di un materiale o la sua immagine di base; i materiali chiamati `tint_1..3` prendono i colori che
  il gioco dipinge (l'aspetto di un giocatore, la vernice di un kart).
- Animato: uno scheletro, animazioni come tracce NLA coi nomi detti sopra, esportato con "Always
  sample animations".
- Un oggetto in mano `<mod>:<oggetto>_held`; un blocco modello con `core.node_model`; una creatura
  con `core.register_mob`; qualunque altra cosa la disegna una mod `side = both` con
  `core.render.model`.

### 4.14 Un personaggio della storia — da [`pepe`](pepe) e [`incontro`](incontro)

Una creatura di tipo `"worker"`, con tre cose fatte per essere copiate. Sono semplice Luau: nel motore non c'è niente dei
personaggi.

**Una faccia.** Il corpo è fatto senza occhi, sopracciglia e bocca; indossa un modello per gli occhi e uno per la bocca
(`core.mob_wear`, posti 1 e 2), fatti sul suo scheletro: `<chi>_eyes_<espressione>.gltf` per `plain`, `happy`, `angry`, `scared`, `sad`,
`shut`, `left` e `right`, `<chi>_mouth_<espressione>.gltf` per le prime cinque e `open`.

- `pepe/make_faces.py` li fa tutti da un disegno a lettere, una per cubo. Per un personaggio nuovo, il suo `make_<chi>.py` chiama
  `faces.take`, che toglie i tratti dalla testa e lascia `<chi>_face.json`, e si aggiunge una riga a `WHO` in `make_faces.py`. Copia
  anche `pepe/faces.luau`, quello da modificare, nella cartella di ogni personaggio.
- Nella mod: `F.setup("<chi>", { "angry", "scared" })` una volta (che faccia gli fa il primo colpo, poi gli altri), un
  `F.new(id)` per ognuno messo giù e `F.tick(facce)` a ogni tick. Da lì sbatte le palpebre, guarda di lato e sente i colpi da solo.
  `F.feel(faccia, "happy", tick)` gli dà un'espressione (0 tick: per sempre), `F.talk(faccia, tick)` gli muove la bocca.

**Un dialogo.** Copia `talk.luau`, `screen.luau` e `faces.luau` da `incontro`:

```luau
-- mod.conf: api = 2, side = both, depends = pepe
if core.side() == "client" then
    require("@self/screen")
    return
end
core.net.open()
local F, T = require("@self/faces"), require("@self/talk")
F.borrow("pepe", { "angry", "scared" })          -- una faccia registrata da un'altra mod

local faces: { F.Face } = {}
local function meet(player: number, id: number)  -- id: un pepe:pepe, da core.spawn_mob
    local face = F.new(id, "pepe")
    table.insert(faces, face)
    local actors = { pepe = { id = id, name = "Pepe", colour = "255,150,70",
                              voice = "pepe:pepe_talk", beat = 20, up = 1.1, face = face } }
    T.start(player, actors, {
        { who = "pepe", look = "happy", say = "State indietro!" },
        { ask = {
            { "È una bomba?", { { who = "pepe", look = "happy", say = "Quasi!" } } },
            { "No.", { { who = "pepe", look = "sad", say = "Peccato." } } },
        } },
        { who = "pepe", look = "plain", wait = 30 },
    }, function(scene, whole) end)                -- finita; whole: arrivata all'ultima battuta
end
core.event.on("core:net_message", function(ev) T.heard(ev.player, ev.text) end)
core.event.on("core:tick", function() F.tick(faces); T.tick() end)
```

- Un passo è una battuta (`who`, `look`, `say`; `to` un altro attore, o `"away"` per guardare altrove), un `ask` con quattro
  risposte al massimo, ognuna coi passi che la seguono, un `wait` in tick, o un `run` tuo.
- La sente anche chi è entro 9 nodi, e vede a chi tocca rispondere. Quello che la scena porta va dato a tutti loro:
  `for _, q in T.with(scene) do core.give_item(q, ...) end`, nel `run` di un passo o alla fine; non solo al `player` per cui è partita.
- `voice` è il mormorio che si sente mentre la battuta è detta, `beat` quanti tick dura, `up` quanto è in alto la bocca.
- Il clic sinistro mostra tutta la battuta, poi la prossima; i tasti da 1 a 4 scelgono. Oltre 7 nodi la prossima battuta
  aspetta, oltre 24 la scena finisce; dopo un minuto senza risposta vale la prima, o, se l'`ask` ha `silent = { passi }`, si dicono quei passi e la scena va avanti. I caratteri del gioco non hanno "…": scrivi tre punti.
- Quando parte lo decidi tu. `incontro/init.luau` la fa partire due minuti dopo che un giocatore entra nella sandbox, una
  volta ciascuno (`core.storage_set` sotto la sua chiave), e con un comando.

**Un posto a bordo.** `crew.luau` (lo stesso file in [`morsalto`](morsalto) e [`zattera`](zattera)) fa vivere i personaggi su
un ponte che si muove. Gli dici dove ci sta un corpo (`free(r, a)`, metri a destra e in avanti sul ponte) e da che parte è il
mare visto da lì (`sea(r, a)`); `C.tick` poi li fa passeggiare, li tiene distanti e li gira verso un giocatore che si avvicina.
Dopo, dai il posto di ognuno a `core.mob_ride(id, cosa, destra, su, avanti)`, a ogni tick: il motore li porta, e l'animazione
del passo parte da sola. Un `post` è un posto tutto suo: quello di Vela è il timone, dove `core.mob_act` le fa fare
l'animazione `helm`. Anche le mod dei personaggi li girano, quindi gira i tuoi in un gestore di `core:tick` con priorità 100, dopo di loro.

---

## 5. Provarlo

### 5.1 Il più veloce: nel gioco che usi

1. Collega l'add-on alla tua cartella delle mod, così ogni salvataggio si vede:

   ```sh
   ln -s "$PWD/mioaddon" ~/.cubes-and-portals/mods/mioaddon                                    # ogni mondo
   ln -s "$PWD/mioaddon" "$HOME/.local/share/cubes-and-portals/worlds/Prova/mods/mioaddon"     # un mondo
   ```

   (O il launcher: lascia cadere la cartella su Mod, "Collega a"; o lascia cadere una volta sola su
   Percorsi la cartella che contiene i tuoi add-on, e ognuno si carica.)
2. Avvia un mondo **nuovo** dal menù del titolo (un add-on di mondo forma solo le colonne non ancora
   fatte). Ne sei il proprietario: il catalogo creativo (C) ha ogni blocco e oggetto, e i comandi
   admin funzionano.
3. Guarda nel log: `mod 'mioaddon' 0.1.0 (api 1) loaded`, poi le tue righe di `print` e `core.log`
   come `[mod] mioaddon: ...`. Una mod che non si è caricata dice perché nella riga prima.
4. Cambia un file e salva: entro mezzo secondo la mod si **ricarica** senza riavviare (F5 ricarica
   tutte le mod). Una versione che non compila lascia girare l'ultima e mette l'errore nel log.
   Blocchi, stage e ricette nuovi vogliono un riavvio del mondo.

### 5.2 Un server e un client da riga di comando

Più veloce da ripetere, e il log nel terminale. Con una release i programmi sono in `$GAME`; dai
sorgenti, in `build/src/server/` e `build/src/client/`.

```sh
# un server: le mod del gioco, più il tuo add-on, un mondo buttato via ogni volta
rm -f /tmp/prova.world*
$GAME/cnp_server --listen 26000 --ticks 0 --portals --owner tester \
    --mods $GAME/mods --add-mod "$PWD/mioaddon" --world-file /tmp/prova.world

# in un altro terminale: un giocatore, il proprietario (un file chiave rende il nome suo)
$GAME/cnp_client --connect 127.0.0.1 --port 26000 --name tester --player-key /tmp/tester.key
```

- `--ticks 0` lo tiene acceso (senza, il server si ferma dopo 50 s). `--seed N` sceglie il mondo.
- `--add-mod DIR` aggiunge una mod; `--user-mods DIR` una cartella di mod, come fa il menù del
  titolo.
- In chat (T): `/mossling`, `/hunt`, i tuoi comandi; `/tp`, `/go` per un admin.

Varianti per ogni tipo:

| Per provare | Opzioni del server |
|---|---|
| un add-on di mondo | aggiungi `--add-mod "$PWD/flatland"` (prima il suo `enabled = true`); un `--world-file` nuovo ogni volta |
| un mondo con le sole tue mod | `--no-plaza --mods "$PWD/island/mods" --add-mod $GAME/mods/portal` |
| un pezzo del kart | `--mods $GAME/games/track/mods --textures $GAME/games/track/textures --add-mod "$PWD/kartflag"`, poi `/garage` in un kart |
| una specie | il server come sopra con `--add-mod "$PWD/mannequin"`; il client con `--addon-species mannequin` (o sceglila nella pagina dell'aspetto) |
| un texture pack | niente sul server; il client con `--textures $GAME/assets/textures --textures "$PWD/pastel"`, F7 |
| una stanza | un server di due stanze e un rooms file: docs/ADMIN.it.md del gioco, "Stanze avviate a server acceso", e la sezione 4.12 |

### 5.3 Una mod di prova: mettersi le cose davanti

Per vedere un add-on al lavoro senza camminarci fino, una seconda mod usa e getta può preparare la
scena quando il mondo è su -- come sono stati controllati gli esempi di questo repository:

```luau
-- probe/init.luau  (mod.conf: name = probe, depends = mioaddon)
local n = 0
core.event.on("core:tick", function()
    n += 1
    if n == 40 then                                  -- dopo due secondi
        core.set_block(40, 20, 42, core.node_id("mioaddon:brick"))
        print("mob", core.spawn_mob("mioaddon:beast", 40.5, 20, 40.5))
    end
    if n > 60 and n % 20 == 0 then                   -- tieni i giocatori a guardarlo
        for _, p in core.players() do core.player_place(p, 40.5, 20, 35.5, 0, -0.25, 1) end
    end
end)
```

Aggiungila con un secondo `--add-mod`, e non mandarla mai.

### 5.4 Senza guardare: giri scriptati e screenshot

Il client può giocare da solo per un po' e fare una foto, che è il modo di ricontrollare una
modifica più volte, o su una macchina che non stai guardando:

```sh
$GAME/cnp_client --connect 127.0.0.1 --port 26000 --name tester --player-key /tmp/tester.key \
    --play-seconds 30 --shot 25 --walk-path "40.5,52;40.5,44"
```

| opzione | cosa |
|---|---|
| `--play-seconds S` | gioca S secondi ed esce (tastiera e mouse ignorati: un giro scriptato) |
| `--shot T` | uno screenshot a T secondi in `bench/play.png` nella cartella da cui l'hai avviato |
| `--walk-path "x,z;x,z"` | cammina (o guida) attraverso quei punti |
| `--use-at x,y,z` | va fino a quel blocco e ci fa clic destro (salire su un kart) |
| `--click-at x,y,z` | ci va e tiene premuto il tasto sinistro (lo scava) |
| `--first-person` | tiene la telecamera all'occhio |

Su Linux un server X annidato tiene la finestra fuori dal tuo desktop:
`Xephyr :5 -screen 1920x1080 -ac -br -noreset &` e `DISPLAY=:5` prima del client.

E un server da solo, solo per gli errori: avvialo con `timeout 30`, poi cerca nella sua uscita le
righe della tua mod e `refused`, `error`, `register_mob(...)`.

### 5.5 Controllare il codice

- Nell'editor: luau-lsp col `docs/api.d.luau` del gioco segna un nome o un argomento sbagliato
  mentre scrivi; comincia ogni file con `--!strict`.
- Dai sorgenti del gioco: `tools/typecheck.sh /percorso/mioaddon/init.luau` controlla i tipi e
  compila il file come fa il gioco.

### 5.6 Modelli, immagini e suoni fatti da script

Gli script degli esempi vogliono `CNP_GAME` impostato al gioco (un checkout dei sorgenti per quelli
di Blender, che usano i suoi `tools/`):

```sh
flatpak run --env=CNP_GAME="$CNP_GAME" org.blender.Blender --background --python "$PWD/mossling/make_mossling.py"
CNP_GAME=... python3 mannequin/make_mannequin.py      # niente Blender
python3 decor/make_textures.py                         # Pillow
python3 fountain/make_sound.py                         # ffmpeg
```

(`blender --background --python ...` per un Blender che non è un flatpak.) Per guardare un modello
senza il gioco, fanne un render in Blender, o apri il `.gltf` in un visualizzatore glTF qualsiasi.

### 5.7 Prima di mandarlo, una lista

- [ ] Si carica in un mondo nuovo senza nient'altro di tuo: nessun errore, nessuna riga `refused`.
- [ ] Ogni nome è `<la tua mod>:...` e ogni file che nomina è nella sua cartella.
- [ ] Una creatura ha la sua animazione `death`; una specie tiene le ossa del robot.
- [ ] Le ricette non si scontrano con quelle del gioco (il log lo dice quando succede).
- [ ] Fa quello che dice dopo un riavvio del mondo (storage letto in `core:world_ready`).
- [ ] I suoni non saturano; le immagini sono 32 x 32.
- [ ] Nessun nome di un gioco commerciale, di un marchio o di un personaggio, né nei nomi, né nelle
  parole, né nell'aspetto.

---

## 6. Mandarlo

1. Fai un fork di questo repository, aggiungi la tua cartella, e una riga per lei nella tabella di
   `README.md`, `README.it.md` e `README.pt.md` (una riga ciascuno; scrivi quella inglese, e le altre
   se puoi).
2. Di' nella pull request cosa fa, come l'hai provato (5.2-5.4) e, per tutto ciò che è fatto da uno
   strumento, come è stato fatto. Uno script che fa un modello, un'immagine o un suono è benvenuto
   accanto.
3. Gli add-on qui sono MIT, come il gioco: manda solo ciò che hai fatto tu o che puoi condividere
   così, e di' da dove viene ogni parte (un modello di Meshy, una libreria di suoni).

Un file oltre i 5 MB circa che il gioco non carica (una scultura, un modello sorgente) resta fuori dal
repository: mettilo in `.gitignore` e di' da dove viene, come fa `lizard/meshy/`.
