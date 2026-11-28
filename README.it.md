# Add-on di Cubes and Portals

*[Read in English](README.md) · [Leia em português](README.pt.md)*

Add-on per [Cubes and Portals](https://github.com/giacomo986/CubesAndPortals): skin, specie e altre mod fatte fuori dal gioco.
Stanno qui, in un repository a parte rispetto al gioco.

Quello che c'è qui **non fa parte del gioco**: nessun mondo lo carica se un giocatore non lo installa.
Ogni cartella è una mod fatta come la manderebbe qualcuno da fuori del progetto, tenuta qui
per provare la strada dei contributi -- installata nella cartella delle mod del giocatore,
caricata accanto a quelle del gioco, e giocata -- prima che qualcosa passi nelle `mods/` del gioco. Un nuovo add-on è una cartella qui, con una riga nella tabella qui sotto.

| Add-on | Cos'è |
|---|---|
| [`lizard`](lizard) | L'uomo lucertola, una specie per il giocatore: fatto con Meshy, cubi sullo scheletro del robot, una coda che scodinzola, tre stili e gli accessori del robot fatti su misura |
| [`fox`](fox) | L'uomo volpe, una specie per il giocatore: fatto con Meshy, facce a colore piatto sullo scheletro del robot, una coda folta che scodinzola, due stili (benda sull'occhio, faretra) e gli accessori del robot fatti su misura |
| [`mannequin`](mannequin) | **Esempio.** Un corpo semplice sullo scheletro del robot, già riggato, color legno e senza animazioni: il punto di partenza per una specie tua |
| [`flatland`](flatland) | **Esempio.** Un mondo piatto: erba all'altezza della piazza, strade di pietra ogni 128 blocchi con lampioni, una casetta di pietra e vetro a ogni incrocio: il punto di partenza per un mondo tuo |

## Partire da un esempio

I due esempi sono fatti per essere copiati: copia la cartella, dai a lei e a tutto quello che porta il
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
Quello della volpe è piccolo (`fox/meshy/`: l'immagine da cui è fatta, 1 MB, e il modello di Meshy,
2,7 MB) e resta.
