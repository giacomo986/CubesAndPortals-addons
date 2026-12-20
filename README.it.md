# Add-on di Cubes and Portals

*[Read in English](README.md) · [Leia em português](README.pt.md)*

**[La guida](GUIDE.it.md)**: cosa può essere un add-on, come si fa ogni tipo e come provarlo.

Add-on per [Cubes and Portals](https://github.com/giacomo986/CubesAndPortals): skin, specie e altre mod fatte fuori dal gioco.
Stanno qui, in un repository a parte rispetto al gioco.

Quello che c'è qui **non fa parte del gioco**: arriva con il launcher, non con il gioco, e un giocatore può spegnere quello che vuole.
Ogni cartella è una mod fatta come la manderebbe qualcuno da fuori del progetto, tenuta qui
per provare la strada dei contributi -- installata nella cartella delle mod del giocatore,
caricata accanto a quelle del gioco, e giocata -- prima che qualcosa passi nelle `mods/` del gioco. Un nuovo add-on è una cartella qui, con una riga nella tabella qui sotto.

Il launcher del gioco (dopo la 0.24.0-alpha.1) li scarica da solo e li carica in ogni mondo, tranne le cartelle scritte in [`examples`](examples): un esempio, o una prova, va scritto anche lì.

| Add-on | Cos'è |
|---|---|
| [`lizard`](lizard) | L'uomo lucertola, una specie per il giocatore: fatto con Meshy, cubi sullo scheletro del robot, una coda che scodinzola, tre stili e, a cubetti e su misura, gli accessori del robot, le armature, gli zaini e ciò che si indossa nell'arpg |
| [`fox`](fox) | L'uomo volpe, una specie per il giocatore: cubetti sullo scheletro del robot, una coda folta che scodinzola, due stili (benda sull'occhio, faretra) e, a cubetti e su misura, gli accessori del robot, le armature, gli zaini e ciò che si indossa nell'arpg |
| [`mannequin`](mannequin) | **Esempio.** Un corpo semplice sullo scheletro del robot, già riggato, color legno e senza animazioni: il punto di partenza per una specie tua |
| [`flatland`](flatland) | **Esempio.** Un mondo piatto: erba all'altezza della piazza, strade di pietra ogni 128 blocchi con lampioni, una casetta di pietra e vetro a ogni incrocio: il punto di partenza per un mondo tuo |
| [`decor`](decor) | **Esempio.** Blocchi propri: mattoni, piastrelle, una lanterna, un tavolo e un vaso, ognuno con la sua immagine accanto alla mod, e le ricette |
| [`mossling`](mossling) | **Esempio.** Una creatura: un modello fatto in Blender con le sue animazioni (`death` compresa) e un tipo che esce al buio e morde |
| [`tape`](tape) | **Esempio.** Un oggetto: un metro con la sua immagine, una ricetta e cosa fa un clic destro |
| [`treasure`](treasure) | **Esempio.** Un minigioco: `/hunt` nasconde un forziere vicino a te e dice fuocherello o acqua finché non lo apri |
| [`pastel`](pastel) | **Esempio.** Un texture pack: i blocchi base in toni pastello (non una mod: una cartella di immagini) |
| [`kartflag`](kartflag) | **Esempio.** Un pezzo del kart: una bandiera su un'asta, da scegliere nel garage della pista come alettone |
| [`fountain`](fountain) | **Esempio.** Un suono: un blocco fontana con l'acqua che gorgoglia, il suono fatto da uno script |
| [`island`](island) | **Esempio.** Una stanza: un'isola sospesa nel cielo, un mondo che il server avvia dal suo rooms file |

## I personaggi della storia e i loro mezzi

Prototipi, per guardare i personaggi della storia e provare i due mezzi. Si provano tutti con un
comando (da admin) o, tranne la zattera, con una statuina del catalogo creativo. Chiamato, un personaggio
ti raggiunge, dice una battuta e continua a guardarti; chiamato di nuovo, ricomincia.

| Add-on | Cos'è | Comandi |
|---|---|---|
| [`vela`](vela) | La capitana Vela Morsalto, con un braccio d'ottone e una gamba di legno. Il suo viso cambia: sbatte le palpebre, guarda di lato, parla, sorride, si arrabbia o si spaventa se colpita | `/vela`, `/vela plain\|happy\|angry\|scared\|sad` |
| [`tobia`](tobia) | Tobia, lo sposo maledetto. Non può morire: un colpo lo fa ridere, e lascia una sua copia morente che si trascina verso di te | `/tobia` |
| [`lisandra`](lisandra) | Lisandra, la sposa maledetta, con la sua falce | `/lisandra` |
| [`pepe`](pepe) | Pepe "Miccia" | `/pepe` |
| [`bruno`](bruno) | Bruno, il grande amico di Pepe, con un congegno al polso | `/bruno` |
| [`incontro`](incontro) | Il primo incontro con Pepe e Bruno, il primo dialogo della storia (in italiano): venti secondi dopo che un giocatore entra nella sandbox la prima volta scoppia una bomba lì vicino e i due arrivano, parlano e se ne vanno da un portale, una volta per giocatore. Vuole `pepe` e `bruno` | `/incontro` lo rivede |
| [`incontro_vela`](incontro_vela) | Il primo arrivo della capitana Vela: un sibilo lontano cresce fino al suo urlo, che assottiglia il tessuto tra i mondi; nel cielo si squarcia un varco, ne esce la Morsalto e la camera si avvicina a Vela a poppa che indica la via. Richiede `vela` e `morsalto`. Vela parla con la sua voce, in italiano, inglese o portoghese | `/incontro_vela`, `/incontro_vela it\|en\|pt` |
| [`morte`](morte) | La Morte, che stringe i patti, con una clessidra appesa alla mano | `/morte` |
| [`morsalto`](morsalto) | La nave volante di Vela: si cammina sul ponte mentre vola, e si prende il timone con un clic destro | `/morsalto`, poi `sali`, `timone`, `scendi`, `equipaggio` (a bordo i personaggi vicini a te), `sbarca` (li fa scendere), `via` |
| [`zattera`](zattera) | Una zattera di blocchi veri che vola | `/zattera`, poi `sali`, `ferma` (si ferma o riparte), `equipaggio`, `sbarca`, `via` |

Pepe, Bruno, Lisandra, Tobia e la Morte cambiano faccia come Vela, con le stesse parole: `/pepe happy`. La volpe e la lucertola, come i corpi del gioco, sbattono le palpebre, parlano, dormono e sentono i colpi con un gioco che lo sa fare (dopo la 0.24.0-alpha.1).

**Un dialogo tuo**: `incontro` è fatto per essere riusato. Copia `talk.luau` (la metà del server), `screen.luau` (quella del giocatore) e `faces.luau`, e scrivi la scena come un elenco di battute, ognuna con chi la dice e con che faccia, risposte da scegliere e pause, come fa `incontro/scene.luau`. Il clic sinistro va avanti, i tasti da 1 a 4 scelgono; chi si allontana un po' viene aspettato, chi va lontano la fa finire. Come si fa, con un esempio: [la guida, 4.14](GUIDE.it.md#414-un-personaggio-della-storia--da-pepe-e-incontro), che spiega anche le facce e la vita a bordo.

Un personaggio chiamato mentre sei sul ponte compare lì, e viaggia con il mezzo. A bordo
passeggiano, si fermano, guardano il mare o te; sulla Morsalto Vela va al timone e governa, e ti sta
accanto quando lo prendi tu. I personaggi sono
costruiti cubo per cubo in Blender (`make_<nome>.py`, con `pepe/people.py`); voci, passi, grida e
risate sono sintetizzati da `pepe/make_sounds.py`, senza alcuna registrazione. Nel primo incontro
(`incontro`) Pepe e Bruno dicono le battute ad alta voce, con voci italiane fatte con Qwen3-TTS (`pepe/pepe_lineNN.ogg`,
`bruno/bruno_lineNN.ogg`; quale va con quale battuta: `incontro/make_voices.py`). Fa anche
quelli della volpe e della lucertola: passi su terra, pietra e legno, un grido quando sono colpite, l'ultimo, e un verso
per una riga in chat o `/call`, che sente chiunque sia vicino (con un gioco che li suona, dopo 0.24.0-alpha.1).

## Partire da un esempio

Gli esempi sono fatti per essere copiati: copia la cartella, dai a lei e a tutto quello che porta il
suo nome un nome tuo (a-z e 0-9), e cambiala.

- **Una specie** da [`mannequin`](mannequin): rinomina `mannequin` ovunque -- cartella, `mod.conf`,
  `init.luau`, i due `.gltf` e il `.bin` che ognuno nomina -- e cambia la mesh in Blender (importa il
  `.gltf`; tieni l'armatura, i nomi delle ossa e i pesi; esporta glTF con lo skin e senza
  animazioni). Il client ci suona le animazioni del robot per nome d'osso. Stili, un pezzo sempre
  indossato (una coda) e accessori su misura seguono i nomi nel suo `init.luau`; `fox/` e `lizard/`
  li hanno tutti. `make_mannequin.py` rifà il manichino dal robot del gioco.
- **Un mondo** da [`flatland`](flatland): uno stage (`core.register_mapgen`) scrive tutto il terreno,
  poi quello che aggiungi, ogni cosa dentro una colonna di 32 x 32. Un add-on di mondo sostituisce il
  terreno, quindi va nella cartella delle mod di **un** mondo, non in quella di tutti:
  `~/.local/share/cubes-and-portals/worlds/<mondo>/mods/` (o la pagina Mod del launcher, quel
  mondo). Il suo `init.luau` dice cosa cambiare per primo.
- **Blocchi** da [`decor`](decor): `core.register_node`, e un'immagine `<mod>_<blocco>.png` (32 x 32)
  accanto a `init.luau`; `_top`, `_bottom`, `_side` danno a una faccia la sua. `core.node_box` fa una
  forma che non è un cubo. `make_textures.py` le disegna. Le immagini accanto a una mod vogliono il
  gioco da 0.21.0-alpha.5 in poi; prima i suoi blocchi sono del loro colore.
- **Una creatura** da [`mossling`](mossling): un modello con le animazioni che il motore suona per
  nome (`idle`, `walk`, `run`, `attack` o `shoot`, e sempre `death`), poi `core.register_mob`.
  `make_mossling.py` lo costruisce in Blender con gli aiuti del gioco.
- **Un oggetto** da [`tape`](tape): `core.register_item`, un'immagine col suo nome, una ricetta, e
  `core:used` per un clic destro con l'oggetto in mano.
- **Un minigioco** da [`treasure`](treasure): un comando, il tick, parole sullo schermo, un premio.
- **Un texture pack** da [`pastel`](pastel): una cartella di immagini coi nomi dei blocchi. Non è
  una mod: `cnp_client --textures <gioco>/assets/textures --textures pastel`, e **F7** passa da un
  pack all'altro mentre giochi.
- **Un pezzo del kart** da [`kartflag`](kartflag): un modello sullo scheletro del kart, annunciato
  al garage della pista con `track_game:kart_part` (pezzo `wheel`, `nose`, `pods`, `pipes` o
  `wing`). Serve il gioco da 0.21.0-alpha.5 in poi.
- **Un suono** da [`fountain`](fountain): un `.ogg` accanto alla mod, suonato una volta da
  `core.play_sound` o tenuto in giro da `core.sound_loop`. `make_sound.py` lo fa in Python puro e
  ffmpeg.
- **Una stanza** da [`island`](island): un mondo suo su un server di più stanze, avviato dal rooms
  file del server. Una sezione come questa lì dentro, poi un portale fra stanze (`portal:frame`,
  docs/ADMIN.it.md del gioco) o `/go island` ci porta:

  ```
  [room island]
  world-file worlds/island.world
  no-plaza
  mods /percorso/CubesAndPortals-addons/island/mods
  add-mod /percorso/CubesAndPortals/mods/portal
  ```

## Provarne uno

Va messo nella cartella delle mod del giocatore, `~/.cubes-and-portals/mods` (Windows:
`%APPDATA%/cubes-and-portals/mods`), come farebbe un giocatore:

- col launcher: si trascina la cartella dell'add-on sulla sua finestra, poi "Aggiungi a" (viene copiata); oppure
- mentre ci si lavora, un collegamento, così una modifica si vede subito:

  ```sh
  ln -s "$PWD/lizard" ~/.cubes-and-portals/mods/lizard
  ```

Poi si avvia un mondo dal menù del titolo, o `tools/track.sh` del gioco: tutti e due danno le mod del giocatore
al sandbox e alle sale tascabili, e un add-on il cui `mod.conf` dice `rooms = all` a tutte le stanze
del server. Una specie compare nella pagina dell'aspetto (Personaggio) dopo quelle del gioco. Per
toglierla si cancella il collegamento o la copia ("Remove" nella pagina delle mod del launcher), o la
si spegne per un mondo dalla sua pagina delle mod.

## Cos'è un add-on

Una mod come le altre ([docs/MODDING.it.md](https://github.com/giacomo986/CubesAndPortals/blob/main/docs/MODDING.it.md)): una cartella con `mod.conf` e
`init.luau`, i suoi file accanto, niente fuori dalla sua cartella. Una specie per il giocatore è un
corpo `robot:robot_<nome>` e le sue braccia in prima persona `robot:robot_<nome>_arms`, con
`rooms = all` perché sia disegnata in ogni mondo; i suoi stili, il pezzo che porta sempre e la sua
versione degli accessori seguono gli stessi nomi ([docs/MODDING.it.md](https://github.com/giacomo986/CubesAndPortals/blob/main/docs/MODDING.it.md),
"Colori e accessori del giocatore").

Quello che l'ha fatta -- uno script di Blender, un sorgente Meshy -- può stare nella sua cartella. Un
sorgente grande resta fuori dal repository (`.gitignore`): `lizard/meshy/lizard.glb` pesa 16,6 MB.
Quello della volpe è piccolo (`fox/meshy/`: l'immagine a cui si ispira, 1 MB, e il modello che ne
fece Meshy, 2,7 MB, com'era prima) e resta.
