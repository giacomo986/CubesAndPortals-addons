# Cubes and Portals add-ons

*[Leggi in italiano](README.it.md) · [Leia em português](README.pt.md)*

**[The guide](GUIDE.md)**: what an add-on can be, how to make each kind, and how to try it.

Add-ons for [Cubes and Portals](https://github.com/giacomo986/CubesAndPortals): skins, species and other mods made outside the game.
They live here, in a repository of their own, apart from the game.

What is here is **not part of the game**: it comes with the launcher, not with the game, and a player can turn any of it off. Each folder
is a mod made the way somebody outside the project would send one, kept here to try
the way contributions come in -- installed into a player's mods folder, loaded beside the game's
own, and played -- before anything is taken into the game's `mods/`. A new add-on is a folder here, with a line in the table below.

The game's launcher (after 0.24.0-alpha.1) fetches them by itself and loads them in every world, but for the folders named in [`examples`](examples): an example, or a test, is named there too.

| Add-on | What it is |
|---|---|
| [`lizard`](lizard) | The lizard man, a species for the player: made with Meshy, cubes on the robot's skeleton, a tail that wags, three styles and, made to his measure in small cubes, the robot's extras, the armour, the packs and what is worn in the arpg |
| [`fox`](fox) | The fox man, a species for the player: small cubes on the robot's skeleton, a bushy tail that wags, two styles (eye patch, quiver) and, made to his measure in small cubes, the robot's extras, the armour, the packs and what is worn in the arpg |
| [`mannequin`](mannequin) | **Example.** A plain body on the robot's skeleton, already rigged, in wood colours and without clips: the starting point for a species of your own |
| [`flatland`](flatland) | **Example.** A flat world: grass at the plaza's height, stone roads every 128 blocks with lamps, a hut of stone and glass at each crossing: the starting point for a world of your own |
| [`decor`](decor) | **Example.** Blocks of their own: bricks, tiles, a lantern, a table and a pot, each with its picture beside the mod, and recipes |
| [`mossling`](mossling) | **Example.** A creature: a model made in Blender with its clips (`death` included) and a kind that comes out in the dark and bites |
| [`tape`](tape) | **Example.** An item: a measuring tape with its picture, a recipe and what a right click with it does |
| [`treasure`](treasure) | **Example.** A minigame: `/hunt` hides a chest near you and says warmer or colder until you open it |
| [`pastel`](pastel) | **Example.** A texture pack: the basic blocks in pastel tones (not a mod: a folder of pictures) |
| [`kartflag`](kartflag) | **Example.** A kart part: a flag on a pole, picked in the track's garage as a wing |
| [`fountain`](fountain) | **Example.** A sound: a fountain block with water babbling in it, the sound made by a script |
| [`island`](island) | **Example.** A room: one island floating in the sky, a world a server starts from its rooms file |

## The story's characters and their vehicles

Prototypes, to look at the story's characters and to try the two vehicles. All of them are tried with a
command (an admin's) or, but for the raft, with a statuette in the creative catalogue. Called, a character walks
up to you, says a line and keeps looking at you; called again, starts over.

| Add-on | What it is | Commands |
|---|---|---|
| [`vela`](vela) | Captain Vela Morsalto, with an arm of brass and a leg of wood. Her face changes: she blinks, looks aside, talks, smiles, is angry or scared when struck | `/vela`, `/vela plain\|happy\|angry\|scared\|sad` |
| [`tobia`](tobia) | Tobia, the cursed groom. He cannot die: a blow makes him laugh, and leaves a dying copy of him that drags itself to you | `/tobia` |
| [`lisandra`](lisandra) | Lisandra, the cursed bride, with her scythe | `/lisandra` |
| [`pepe`](pepe) | Pepe "Miccia" | `/pepe` |
| [`bruno`](bruno) | Bruno, Pepe's big friend, with a contraption on his wrist | `/bruno` |
| [`incontro`](incontro) | The first meeting with Pepe and Bruno, the story's first dialogue (in Italian): twenty seconds after a player first comes into the sandbox a failed bomb goes off nearby and the two walk up, talk and go off through a portal, once for each player. Needs `pepe` and `bruno` | `/incontro` plays it again |
| [`incontro_vela`](incontro_vela) | Captain Vela's first arrival: a whistle far off grows into her scream, which wears thin the fabric between the worlds; a breach tears open in the sky, the Morsalto sails out of it and the camera closes on Vela at the stern, pointing the way. Needs `vela` and `morsalto`. Vela speaks with her own voice, in Italian, English or Portuguese | `/incontro_vela`, `/incontro_vela it\|en\|pt` |
| [`morte`](morte) | Death, who makes the pacts, with an hourglass hanging from its hand | `/morte` |
| [`morsalto`](morsalto) | Vela's flying ship: walk on her deck while she flies, take her wheel with a right click | `/morsalto`, then `sali` (aboard), `timone` (the wheel), `scendi` (down), `equipaggio` (the characters near you aboard), `sbarca` (them down), `via` (away) |
| [`zattera`](zattera) | A raft of real blocks that flies | `/zattera`, then `sali` (onto it), `ferma` (stop, or go on), `equipaggio`, `sbarca`, `via` |

Pepe, Bruno, Lisandra, Tobia and Death change face as Vela does, and take the same words: `/pepe happy`. The fox and the lizard, like the game's own bodies, blink, talk, sleep and feel a blow with a game that knows how (after 0.24.0-alpha.1).

**A dialogue of your own**: `incontro` is made to be reused. Copy `talk.luau` (the server's half), `screen.luau` (the player's) and `faces.luau`, and write the scene as a list of lines, each with who says it and with what face, answers to choose and pauses, as `incontro/scene.luau` does. A left click goes on, 1 to 4 choose; who walks off a little is waited for, who goes far ends it. How, with an example: [the guide, 4.14](GUIDE.md#414-a-storys-character--from-pepe-and-incontro), which also explains the faces and the life aboard.

A character called while you are on the deck comes out on it, and goes with it. Aboard
they walk about, stop, and look at the sea or at you; on the Morsalto Vela goes to the wheel and steers, and
stands beside you when you take it. The command words are
Italian. The characters are built cube by cube in Blender (`make_<name>.py`, with `pepe/people.py`); their
voices, steps, cries and laughs are synthesised by `pepe/make_sounds.py`, with no recording in them. In the first meeting
(`incontro`) Pepe and Bruno say their lines aloud, in Italian voices made with Qwen3-TTS (`pepe/pepe_lineNN.ogg`,
`bruno/bruno_lineNN.ogg`; which goes with which line: `incontro/make_voices.py`). It makes the fox's and the
lizard's as well: steps on dirt, stone and wood, a cry when struck, a last one, and a call for a line in the chat or
`/call`, which everybody near hears (with a game that plays them, after 0.24.0-alpha.1).

## Starting from an example

The examples are made to be copied: copy the folder, give it and everything named after it a
name of your own (a-z and 0-9), and change it.

- **A species** from [`mannequin`](mannequin): rename `mannequin` everywhere -- folder, `mod.conf`,
  `init.luau`, the two `.gltf` files and the `.bin` each names -- and change the mesh in Blender
  (import the `.gltf`; keep the armature, its bone names and the weights; export glTF with the skin
  and without animations). The client plays the robot's clips on it by bone name. Styles, a piece
  always worn (a tail) and fitted accessories follow the names in its `init.luau`; `fox/` and
  `lizard/` have them all. `make_mannequin.py` makes the mannequin again from the game's robot.
- **A world** from [`flatland`](flatland): one stage (`core.register_mapgen`) writes the whole ground,
  then whatever you add, each thing inside one column of 32 x 32. A world add-on replaces the
  ground, so it goes in **one world's** mods folder, not in everyone's:
  `~/.local/share/cubes-and-portals/worlds/<world>/mods/` (or the launcher's Mods page, that
  world). Its `init.luau` says what to change first.
- **Blocks** from [`decor`](decor): `core.register_node`, and a picture `<mod>_<block>.png` (32 x 32)
  beside `init.luau`; `_top`, `_bottom`, `_side` give a face its own. `core.node_box` makes a shape
  that is not a cube. `make_textures.py` draws them. Pictures beside a mod need the game from
  0.21.0-alpha.5 on; before, its blocks are their colour.
- **A creature** from [`mossling`](mossling): a model with the clips the engine plays by name
  (`idle`, `walk`, `run`, `attack` or `shoot`, and always `death`), then `core.register_mob`.
  `make_mossling.py` builds it in Blender with the game's helpers.
- **An item** from [`tape`](tape): `core.register_item`, a picture by its name, a recipe, and
  `core:used` for a right click with it in hand.
- **A minigame** from [`treasure`](treasure): a command, the tick, words on the screen, a prize.
- **A texture pack** from [`pastel`](pastel): a folder of pictures named after the blocks. Not a
  mod: `cnp_client --textures <game>/assets/textures --textures pastel`, and **F7** goes from one
  pack to the next while you play.
- **A kart part** from [`kartflag`](kartflag): a model on the kart's rig, announced to the track's
  garage with `track_game:kart_part` (part `wheel`, `nose`, `pods`, `pipes` or `wing`). Needs the
  game from 0.21.0-alpha.5 on.
- **A sound** from [`fountain`](fountain): an `.ogg` beside the mod, played once by
  `core.play_sound` or kept going by `core.sound_loop`. `make_sound.py` makes it in pure Python
  and ffmpeg.
- **A room** from [`island`](island): a world of its own on a server of several rooms, started
  from the server's rooms file. A section like this one in it, then a portal between rooms
  (`portal:frame`, docs/ADMIN.md in the game) or `/go island` leads there:

  ```
  [room island]
  world-file worlds/island.world
  no-plaza
  mods /path/to/CubesAndPortals-addons/island/mods
  add-mod /path/to/CubesAndPortals/mods/portal
  ```

## Trying one

Put it in the player's mods folder, `~/.cubes-and-portals/mods` (Windows:
`%APPDATA%/cubes-and-portals/mods`), as a player would:

- with the launcher: drop the add-on's folder on its window, then "Add to" (it is copied); or
- while working on it, a link, so a change is seen at once:

  ```sh
  ln -s "$PWD/lizard" ~/.cubes-and-portals/mods/lizard
  ```

Then start a world from the title screen, or `tools/track.sh` in the game: both give the player's mods to the
sandbox and the pocket halls, and an add-on whose `mod.conf` says `rooms = all` to every room of the
server. A species shows on the look page (Character) after the game's own. To take it away, remove
the link or the copy ("Remove" on the launcher's mods page), or turn it off for one world from its
mods page.

## What an add-on is

A mod like any other ([docs/MODDING.md](https://github.com/giacomo986/CubesAndPortals/blob/main/docs/MODDING.md)): a folder with `mod.conf` and
`init.luau`, its files beside them, nothing outside its folder. A species for the player is a body
`robot:robot_<name>` and its first-person arms `robot:robot_<name>_arms`, with `rooms = all` so it is
drawn in every world; its styles, the piece it always wears and its own fit of the accessories
follow the same names ([docs/MODDING.md](https://github.com/giacomo986/CubesAndPortals/blob/main/docs/MODDING.md), "The player's colours and accessories").

What made it -- a Blender script, a Meshy source -- may live in its folder too. A large source is
kept out of the repository (`.gitignore`): `lizard/meshy/lizard.glb` is 16.6 MB. The fox's is small
(`fox/meshy/`: the picture he is drawn after, 1 MB, and the model Meshy made of it, 2.7 MB, which he was before) and stays.
