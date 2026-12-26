# Making an add-on: the guide

*[Leggi in italiano](GUIDE.it.md) · [Leia em português](GUIDE.pt.md)*

What an add-on for [Cubes and Portals](https://github.com/giacomo986/CubesAndPortals) can be, how
to make each kind, and how to try it before you send it. The examples in this repository are the
starting points: each section names the one to copy.

The full reference is the game's: [docs/MODDING.md](https://github.com/giacomo986/CubesAndPortals/blob/main/docs/MODDING.md)
explains every part of the modding interface, and [docs/API.md](https://github.com/giacomo986/CubesAndPortals/blob/main/docs/API.md)
lists all 300 functions with their arguments. This guide is the map; those are the territory.

**Contents**

1. [What you need](#1-what-you-need)
2. [What an add-on is](#2-what-an-add-on-is)
3. [What you can make](#3-what-you-can-make)
4. [How to make each kind](#4-how-to-make-each-kind)
5. [Trying it](#5-trying-it)
6. [Sending it](#6-sending-it)

---

## 1. What you need

- **The game.** A release (launcher, `.tar.gz`, AppImage or flatpak: see the game's README) or a
  build from source. An unpacked `.tar.gz`, and each version the launcher installs
  (`~/.local/share/cubes-and-portals/versions/<version>/`), hold `cnp_client`, `cnp_server`,
  `cnp_modpack` and the game's `mods/`, `games/` and `assets/`. This guide
  calls that folder, or a checkout of the game's source, **`$GAME`**.
- **A text editor.** Add-ons are written in [Luau](https://luau.org), a typed Lua. For checking as
  you type: the Luau Language Server (luau-lsp, a VS Code extension among others) pointed at the
  game's `docs/api.d.luau`, which describes every `core.*` function.
- **For models:** Blender (4.x; the scripts here run it in the background). **For pictures:**
  any image editor, or Python with Pillow. **For sounds:** an `.ogg` from anywhere, or Python and
  ffmpeg.
- **A copy of this repository**, beside the game's if you use the example scripts:

  ```sh
  git clone https://github.com/giacomo986/CubesAndPortals-addons.git
  export CNP_GAME=/path/to/the/game    # what the scripts here read; see 5.6
  ```

### 1.1 The folders the game reads

| Where | What |
|---|---|
| `~/.cubes-and-portals/mods/` (Windows `%APPDATA%/cubes-and-portals/mods/`) | your mods, loaded in every world you start from the title screen (its sandbox and pocket halls; every room for a mod that says `rooms = all`) |
| `~/.local/share/cubes-and-portals/worlds/<world>/mods/` | mods for that one world only |
| `~/.cubes-and-portals/mods.conf`, `<world>/mods.conf` | `off = name, other` turns mods off everywhere, or in one world |
| `~/.local/share/cubes-and-portals/game.log` | what the game said the last time it ran |
| `~/.local/share/cubes-and-portals/worlds/<world>/server.log` | what that world's server said: every mod's messages and errors |

The launcher's **Mods** page does the same with clicks: it adds a folder or a `.cnpmod` dropped on
its window (copied, or **linked** so every save is seen), lists what each mod needs, turns them on
and off, everywhere or in one world. Its **Paths** page opens these folders and the log, and keeps
**more folders of mods** loaded in every world (`~/.cubes-and-portals/mod_paths`): drop this whole
repository on it and every add-on here loads -- `flatland` excepted, which is off as it comes
(`enabled = false`) so it does not flatten every world. (The game from 0.21.0-alpha.5 on.)

---

## 2. What an add-on is

A **folder** with a `mod.conf`, an `init.luau` and the files they name beside them:

```
myaddon/
  mod.conf          what it is
  init.luau         what it does
  myaddon_thing.png pictures, models (.gltf + .bin), sounds (.ogg) it uses
```

Two kinds are not mods: a **texture pack** is only a folder of pictures (section 4.9), and a
**room** is a folder of mods a server starts as a world of its own (4.12).

### 2.1 mod.conf

```
# comments start with #
name = myaddon          # required: a-z, 0-9 and _; also the namespace of everything it registers
version = 0.1.0
api = 1                 # the mod interface it is written for
description = One line saying what it is.
entry = init.luau       # the file loaded (the default)
depends =               # mods that must load first: depends = decor, timber
capabilities =          # empty for nearly everything; see below
```

And, when needed:

| key | when |
|---|---|
| `rooms = all` | the mod must be in every room of a server, not only where it was given: a species, a kart part, anything a player carries from world to world |
| `side = both` | the mod also runs on the player's machine, to draw on the screen (`core.hud`), hear keys (`core:input`) or draw in the world (`core.render`); `client` runs only there |
| `capabilities = os` | `os.clock`, `os.date`, `os.time`: a mod that reads the clock. `debug` gives the `debug` table. Nothing else is granted: no files, no network, no programs |
| `memory_kb`, `interrupt_budget` | a mod that needs more than 32 MB or very long calls |

**An unknown key, or a capability nobody grants, stops the mod from loading**, with the reason in
the log: a typo is never read as "nothing".

### 2.2 Names

- Everything a mod registers is called `<mod>:<name>`: `decor:brick_red`, `mossling:mossling`.
  Look up the game's with `core.node_id("core:stone")`, `core.model_id("track_core:kart")`.
- A file is named after what uses it, the colon an underscore: `decor:brick_red` wears
  `decor_brick_red.png`. A model and a sound are named in the call that registers or plays them.
- Strings the player reads go through `core.notice` and `core.chat`. The game translates its own
  (assets/lang); an add-on writes its words in one language, English for those sent here.

### 2.3 Where the code runs

A mod runs **on the server** unless it says otherwise: it registers blocks, items, creatures and
models, writes the world, answers events. The server is the authority: what a player's machine
claims, the server checks. `side = both` adds a half on the player's machine, which only draws and
listens (it registers nothing and writes nothing) and talks to the server half on the mod's channel
(`core.net`). `core.side()` says which half is running.

### 2.4 Events

A mod reacts to what happens with `core.event.on(name, function(ev) ... end)`. The ones most add-ons
use:

| event | fields | when |
|---|---|---|
| `core:world_ready` | -- | the world file is read: start what needs the world (and `core.storage_get`) |
| `core:tick` | `dt` | twenty times a second: timers, things that go on by themselves |
| `core:used` | `x, y, z, id, player, held` | a right click on a block; `ev.cancel = true` says you answered it |
| `core:pre_place`, `core:placed` | `x, y, z, id, player` | before (cancellable) and after a block is put down |
| `core:pre_break`, `core:broken` | `x, y, z, id, player` | before (cancellable) and after one is dug |
| `core:command` | `player, name, args` | a `/command` the mod declared with `core.command` |
| `core:hit`, `core:hurt`, `core:died` | ... | fights |
| `core:ui_click` | `panel, id, player, text` | a button of a panel |

A mod can define its own with `core.event.define` and emit them for others: that is how
`kartflag` tells the track's garage about its part. The whole table is in MODDING.md, "Typed event
bus".

### 2.5 What it remembers

- `core.storage_set(key, value)` / `core.storage_get(key)`: strings, the mod's own, kept in the
  world file. Read them from `core:world_ready` on.
- `core.shared_storage_*`: the same, one for every room of a server (what belongs to a player
  wherever they are).
- `core.meta_set(x, y, z, key, value)`: what one cell remembers; it goes when the cell is dug.
- Anything else lives as long as the server runs, and through a hot reload only by `on_save` and
  `on_load` (MODDING.md, "State that survives reload").

---

## 3. What you can make

Everything below is possible from an add-on today, with the function to start from and the example
to copy.

| You want | Start from | Example |
|---|---|---|
| **Blocks**: coloured or with pictures, lamps, glass, liquids, shapes that are not cubes, doors, ladders, conveyors, falling blocks, blocks that turn | `core.register_node`, `node_box`, `node_glass`, `node_liquid`, `node_door`, `node_climbable`, `node_conveyor`, `node_falls`, `node_model` | [`decor`](decor) |
| **Items and tools**: things to hold, tools that dig faster or harder blocks, wear out, place a block | `core.register_item`, `core:used` | [`tape`](tape) |
| **Recipes** for the crafting grid | `core.recipe_shaped`, `recipe_shapeless` | [`decor`](decor), [`tape`](tape) |
| **Creatures**: monsters (melee, archers), animals that can be tamed, sheared, bred, workers a mod drives | `core.register_mob`, `spawn_mob`, `mob_tame`, `mob_drop`, `mob_goto`, `mob_act` | [`mossling`](mossling) |
| **A species**: who the player is, with styles, fitted accessories, faces and sounds | `core.register_model("robot:robot_<name>")` | [`mannequin`](mannequin), [`fox`](fox), [`lizard`](lizard) |
| **A story's character**: a face that changes, a dialogue with answers, a life aboard a machine | `faces.luau`, `talk.luau`, `crew.luau` (4.14) | [`pepe`](pepe), [`incontro`](incontro), [`morsalto`](morsalto) |
| **Things a player wears**: hats, armour, a pack, drawn on their skeleton | `core.player_wear`, `mob_wear` | API.md, `core.player_wear` |
| **World generation**: flat worlds, structures, ores, caves, whole new worlds | `core.register_mapgen`, `mapgen_core`, `terrain_height`, `biome`, `world_sky`, `cloud_sea` | [`flatland`](flatland), [`island`](island) |
| **A room**: a world of its own on a server, reached by a portal | a folder of mods and a rooms file | [`island`](island) |
| **Games and rules**: commands, timers, scores, prizes, areas | `core.command`, `core:tick`, `notice`, `chat`, `give_item`, `storage_*` | [`treasure`](treasure) |
| **Windows and panels**: buttons, labels, items, models in a box | `core.ui_define`, `ui_button`, `ui_label`, `ui_item`, `ui_model`, `ui_show`; `core.page_register` for a page of text | MODDING.md, the game's `mods/console` |
| **Containers**: chests, machines with slots | `core.container_make`, `container_show` | the game's `mods/chest`, `mods/furnace` |
| **On the screen**: a HUD, keys of your own | `side = both`, `core.hud.*`, `core:input`, `core.register_key` | MODDING.md, "On the screen and from the keys" |
| **In the world, drawn**: boxes, models, light effects, words, camera screens | `side = both`, `core.render.pass`, `render.box`, `render.model`, `render.fx`, `render.text` | MODDING.md, "Drawing" |
| **Sounds and music** | an `.ogg`, `core.play_sound`, `core.sound_loop` | [`fountain`](fountain) |
| **Movement**: speed, jump, gliding, flying, swimming, size, how a body moves | `core.movement`, `body_movement`, `body_glide`, `body_scale`, `player_launch` | MODDING.md, "How a body moves" |
| **Vehicles**: karts, boats, carts, mounts, machines with their own physics | `core.body_drive`, `body_boat`, `body_cart`, `body_mount`, `core.craft.*` | the game's `games/track`, `mods/boats`, `games/front` |
| **Kart parts** for the track's garage | a model on the kart's rig, `track_game:kart_part` | [`kartflag`](kartflag) |
| **Portals**: opening, linking, moving, turning, scaling ones, one-way windows | `core.portal_open`, `portal_link`, `portal_move`, `portal_scale`, `portal_window` | MODDING.md, the API list |
| **A texture pack**: the look of every block | a folder of pictures | [`pastel`](pastel) |
| **Talking between the two halves** of a mod, or to another server | `core.net.open`, `net.send`, `core:net_message`; `core.fed_send` | MODDING.md, "A channel per mod" |

### 3.1 What an add-on cannot do (yet)

These need a change in the game itself, which is welcome as a contribution there:

- **Read or write files, open network connections, run programs**: refused on purpose (the
  capabilities `fs`, `net:http`, `exec`, `native`). A mod keeps what it needs in `core.storage`.
- **Run on the player's machine without a server half** to talk to: a client-only mod draws and
  listens, nothing more (TODO.md OPEN-49 in the game).
- **List the models, blocks or items other mods registered** by pattern: a mod asks by name
  (`core.model_id`, `core.node_id`, `core.item_id`).
- **Change the engine's own rules**: physics constants, the renderer, the network protocol, the
  world's size limits.
- **Add variants to a list a game mod keeps fixed**, unless that game mod offers an event for it
  (as `track_game:kart_part` does for the garage).

When something you want is missing, open an issue on the game's repository saying what the add-on
would do with it.

---

## 4. How to make each kind

Each kind starts the same way: **copy the example's folder, rename it and every name in it after
your add-on (a-z, 0-9), then change it.** Below, what to change and what to watch.

### 4.1 Blocks — from [`decor`](decor)

```luau
local BRICK = core.register_node("myaddon:brick", 150, 60, 50)          -- r, g, b
local LAMP  = core.register_node("myaddon:lamp", 250, 210, 120, true, 14) -- solid, light 0..15
core.node_box(LAMP, 0.3, 0.0, 0.3, 0.7, 0.5, 0.7)                        -- not a cube: boxes, 0..1
```

- The **picture** is `myaddon_brick.png`, 32 x 32, beside `init.luau`; `myaddon_brick_top.png`,
  `_bottom`, `_side` give faces their own. Without one the block is its colour. (Pictures beside a
  mod: the game from 0.21.0-alpha.5 on.)
- `register_node`'s further arguments: `turn` (how a placed block faces: `"upright"`, `"facing"`,
  `"wallmounted"`...), `dig_level` (which tool it needs), `hardness` (how long it takes).
- A block is an item already: it can be held, placed, given and crafted.
- A block that is a **model**: `core.node_model(id, model)`. A liquid: `core.node_liquid`. Glass
  that tints light: `core.node_glass`.

### 4.2 Items and tools — from [`tape`](tape)

```luau
core.register_item("myaddon:wand", 1)   -- name, how many in a slot (1 for a tool)
core.event.on("core:used", function(ev)
    if ev.held ~= "myaddon:wand" then return end
    ev.cancel = true
    core.notice(ev.player, `You pointed at {ev.x} {ev.y} {ev.z}`)
end)
```

- Picture: `myaddon_wand.png`, 32 x 32, transparent where there is nothing.
- `register_item(name, max_stack, places, dig_level, dig_speed, ...)`: a tool digs blocks up to
  its `dig_level`, `dig_speed` times faster than a hand; the remaining arguments (durability, what
  it wears out on) are in API.md, `core.register_item`.
- Seen in the hand as a model: register `<mod>:<item>_held` (a `.gltf`), as the game's
  `mods/archery` does.

### 4.3 Recipes

```luau
core.recipe_shaped("myaddon:lamp", 1,        -- makes, how many
    "-          core:glass  -",               -- up to three rows; "-" is an empty square
    "core:glass torches:torch core:glass")
core.recipe_shapeless("myaddon:dust", 4, "core:sand core:stone")
```

A shape another mod already uses is **refused** and said in the log (`the same shape is already
made by ...`): pick another. Name the game's items exactly; `core.item_count()` and the creative
catalogue (C, for the world's owner) list them.

### 4.4 Creatures — from [`mossling`](mossling)

```luau
local MODEL = core.register_model("myaddon:beast", "beast.gltf")
--                name             model  hp  speed fight    dmg reach every
core.register_mob("myaddon:beast", MODEL, 12, 2.4, "melee",  2,  1.6,  1.0)
```

- The **model**: front +Y, feet at 0 (Blender's axes; the export turns them), a skeleton, and
  clips named as the engine plays them: `idle`, `walk`, `run`, `jump_loop`, `swim`, `attack` (melee)
  or `shoot` (archer), `sit` (a pet), and **always `death`** -- a clip that plays once and holds its
  last pose, about a second. The server writes a warning for a creature without it.
- `make_mossling.py` builds one from boxes with the game's `tools/make_pet_models.py`: a list of
  boxes each tied to a bone, a list of bones, clips as keys of rotations and positions, and
  `tip_over` for the death. Change the boxes, the bones and the keys.
- **Kinds**: `"melee"` and `"archer"` come out in the dark near players; `"pet"` comes out by day,
  is tamed with `core.mob_tame` (an item, and a model with a collar -- which needs its own `death`);
  `"worker"` never comes out alone: the mod spawns it and drives it (`mob_goto`, `mob_act`).
- `core.mob_drop(kind, item, count)` for what it leaves. `core.spawn_mob(kind, x, y, z)` puts one
  down now (the example's `/mossling` command does, to look at it by day).
- **Sounds**: `<kind>_say.ogg`, `_hurt`, `_death`, `_attack`, `_shoot` beside `init.luau`, and (a game after
  0.24.0-alpha.1) its steps after its model: `<model>_step_dirt.ogg`, `_step_stone`, `_step_wood`.

### 4.5 A species — from [`mannequin`](mannequin)

- Two models under the robot's name: `robot:robot_<name>` (the body) and
  `robot:robot_<name>_arms` (the arms seen in first person), and `rooms = all`.
- **Keep the robot's skeleton**: the bones, their names and the weights. The game plays the robot's
  clips on a species by bone name, so the files carry no clips.
- In Blender: import `robot_mannequin.gltf`, change the mesh (sculpt, replace, add pieces parented
  to bones), keep the armature, export **glTF Separate** with skinning and **without animations**.
- Optional, by name: `_worn` (always worn, a tail on bones of its own), `_style_<s>` and
  `_hat_<s>` (up to three styles), `_<extra>` for the robot's six extras fitted to the body. `fox`
  and `lizard` have them all.
- **A face that changes** (a game after 0.24.0-alpha.1): the pieces `robot:robot_<name>_eyes_<look>` (`shut`, `left`,
  `right`, `hurt`, `scared`, `sad`, `angry`, `happy`) and `robot:robot_<name>_mouth_<look>` (`open`, and any of the last
  five), each a thin layer over the head. The client puts them on by itself; one you leave out is not shown. The game's
  `tools/make_faces.py`, given this repository's folder, makes the fox's and the lizard's.
- **Sounds** (the same game): `<name>_step_dirt.ogg`, `_step_stone`, `_step_wood`, `_hurt`, `_death` and `_say` (the
  chat and `/call`) beside `init.luau`, in a mod that has the species' own name. Nothing to register; instead of a missing step
  or blow the game's plain one is heard. `python3 pepe/make_sounds.py fox lizard` makes those two's.

### 4.6 A world — from [`flatland`](flatland)

```luau
core.mapgen_core(false)                       -- no hills of the engine's
core.register_mapgen("myaddon:ground", function(ctx)
    for x = ctx.min_x, ctx.max_x do
        for z = ctx.min_z, ctx.max_z do
            core.set_block(x, 19, z, GRASS)   -- a body stands at y 20, the plaza's height
        end
    end
end)
```

Four rules, from MODDING.md "Generating a part of the world":

1. A stage runs **once per column** of 32 x 32, the whole height, when somebody first comes near.
   It writes only inside its column: a structure across two columns is written by both, each its
   half. Easiest: keep each thing inside one column.
2. **Deterministic**: the same seed gives the same world on every machine. No clock, no unseeded
   `math.random`: work from `x`, `z` and `ctx.seed`.
3. Register stages **while the mod loads**, not later.
4. Stages run in mod order, and see what earlier ones wrote. With `mapgen_core(false)` the game's
   other mods still run theirs: turn off the ones you do not want (`off = trees, villages` in the
   world's `mods.conf`) or start the world with only your mods (4.12).

A world add-on replaces the ground, so it goes in **one world's** mods folder, not in everyone's;
`flatland` comes with `enabled = false` -- set it to `true` in that copy.

### 4.7 A game, a command, a timer — from [`treasure`](treasure)

```luau
core.command("score", "-- your score", "player")   -- name, help, who may (guest .. owner)
core.event.on("core:command", function(ev)
    if ev.name ~= "score" then return end
    core.notice(ev.player, `Score: {core.storage_get("score:" .. core.player_name(ev.player))}`)
end)
```

- Something every few seconds: count `ev.dt` in `core:tick`, as the example's warmer/colder does.
- Words: `core.notice` (on the screen, a few seconds), `core.chat` (a line in the chat; player 0 is
  everybody).
- Prizes: `core.give_item(player, item, count)` says how many fit.
- Permissions: `core.command`'s third argument, `core.has_perm`, `core.role`.

### 4.8 Panels, pages, HUD

- A **panel** (server side): `core.ui_define(name, w, h)`, then `ui_label`, `ui_button`, `ui_item`,
  `ui_model`, `ui_field`, and `core.ui_show(panel, true, player)`; a click arrives as `core:ui_click`.
- A **page** of text: `core.page_register(name, title)` and `core.page_show(player, name, markup)`
  (`# title`, `## subtitle`, plain lines).
- A **HUD** drawn every frame needs `side = both`: on the client half, `core.hud.pass(name, order,
  function() core.hud.text(...) end)`; the server half sends what to show with `core.net.send`.

### 4.9 A texture pack — from [`pastel`](pastel)

- A folder of 32 x 32 pictures named after the blocks: `core_stone.png`, `core_grass_top.png`.
  What the pack has not got comes from the next pack, then the block's colour.
- Not a mod and not installed in the mods folder: the client wears it with
  `cnp_client --textures $GAME/assets/textures --textures pastel` and **F7** goes from one pack to
  the next while you play. A server can wear one for everybody (`cnp_server --textures`).
- More (a sheet mapping names, packs over the wire): the game's docs/TEXTURE_PACKS.md.

### 4.10 A kart part — from [`kartflag`](kartflag)

- A model made **on the kart's rig** (`make_kartflag.py` imports the game's kart and uses
  `tools/make_kart_parts.py`): a part named `wheel`, `nose`, `pods` or `pipes` replaces the kart's
  bones of that name; `wing` only adds.
- `tint_1`, `tint_2`, `tint_3` materials take the colours the player paints in the garage.
- Announced from `core:world_ready` with
  `pcall(core.event.emit, "track_game:kart_part", { part = "wing", variant = "flag", model = "kartflag:wing" })`,
  and `rooms = all` so the track's room loads it. (The game from 0.21.0-alpha.5 on.)

### 4.11 Sounds — from [`fountain`](fountain)

- An `.ogg` beside the mod (mono is best; 44.1 or 48 kHz), named `<mod>:<file>` in the call:
  `water.ogg` is `"fountain:water"`.
- Once, at a place: `core.play_sound("myaddon:ding", x, y, z)`. Going round:
  `core.sound_loop(name, x, y, z, range, gain)` until `core.sound_loop_stop(id)`. A loop is not
  saved: start it again from `core:world_ready`.
- Keep the level under full scale (the example peaks at -6 dBFS): sounds add up.

### 4.12 A room — from [`island`](island)

- A folder holding a `mods/` folder (like the game's `games/<world>/mods`), given to a room of a
  server by its **rooms file** -- the file `--rooms-file` names, `rooms.conf` beside the worlds of
  a world started from the title screen:

  ```
  [room island]
  world-file worlds/island.world
  no-plaza
  mods /path/to/CubesAndPortals-addons/island/mods
  add-mod /path/to/the/game/mods/portal
  ```

- The room starts when something leads to it: a portal between rooms (`portal:frame`, set up as
  the game's docs/ADMIN.md says), `/go island` for an admin, or `/room start island`. It stops a
  minute after the last player leaves.
- Load only the mods the room needs: the game's mods expect its usual ground, and on another one
  they build in the air.

### 4.13 Models in general

- glTF 2.0, **Separate** (`.gltf` + `.bin`, and its images beside them), metres. A material's colour
  or its base-colour picture is what is drawn; materials named `tint_1..3` take the colours the
  game paints (a player's look, a kart's paint).
- Animated: a skeleton, clips as NLA tracks named as above, exported with "Always sample animations".
- A held item `<mod>:<item>_held`; a block model by `core.node_model`; a creature by
  `core.register_mob`; anything else drawn by a `side = both` mod with `core.render.model`.

### 4.14 A story's character — from [`pepe`](pepe) and [`incontro`](incontro)

A creature of kind `"worker"`, with three things made to be copied. They are plain Luau, with nothing of the characters'
in the engine.

**A face.** The body is made with no eyes, brows or mouth; it wears a model for the eyes and one for the mouth
(`core.mob_wear`, slots 1 and 2), made on its own rig: `<who>_eyes_<look>.gltf` for `plain`, `happy`, `angry`, `scared`, `sad`, `shut`,
`left` and `right`, `<who>_mouth_<look>.gltf` for the first five and `open`.

- `pepe/make_faces.py` makes them all from a drawing in letters, one a cube. For a new character, let its `make_<who>.py`
  call `faces.take`, which takes the features off the head and leaves `<who>_face.json`, and add a line to `WHO` in `make_faces.py`. It also
  copies `pepe/faces.luau`, the one to change, into each character's folder.
- In the mod: `F.setup("<who>", { "angry", "scared" })` once (what the first blow does to it, then the others), a
  `F.new(id)` for each one put down and `F.tick(faces)` at every tick. It then blinks, looks aside and takes a blow by itself.
  `F.feel(face, "happy", ticks)` gives it a look (0 ticks: for good), `F.talk(face, ticks)` moves its mouth.

**A dialogue.** Copy `talk.luau`, `screen.luau` and `faces.luau` from `incontro`:

```luau
-- mod.conf: api = 2, side = both, depends = pepe
if core.side() == "client" then
    require("@self/screen")
    return
end
core.net.open()
local F, T = require("@self/faces"), require("@self/talk")
F.borrow("pepe", { "angry", "scared" })          -- a face another mod registers

local faces: { F.Face } = {}
local function meet(player: number, id: number)  -- id: a pepe:pepe, from core.spawn_mob
    local face = F.new(id, "pepe")
    table.insert(faces, face)
    local actors = { pepe = { id = id, name = "Pepe", colour = "255,150,70",
                              voice = "pepe:pepe_talk", beat = 20, up = 1.1, face = face } }
    T.start(player, actors, {
        { who = "pepe", look = "happy", say = "Stand back!" },
        { ask = {
            { "Is it a bomb?", { { who = "pepe", look = "happy", say = "Nearly!" } } },
            { "No.", { { who = "pepe", look = "sad", say = "Pity." } } },
        } },
        { who = "pepe", look = "plain", wait = 30 },
    }, function(scene, whole) end)                -- over; whole: played to its last line
end
core.event.on("core:net_message", function(ev) T.heard(ev.player, ev.text) end)
core.event.on("core:tick", function() F.tick(faces); T.tick() end)
```

- A step is a line (`who`, `look`, `say`; `to` another actor, or `"away"` to look aside), an `ask` of four answers
  at most, each with the steps that follow it, a `wait` in ticks, or a `run` of your own.
- Whoever is within 9 nodes hears it too, and sees whose turn it is to answer. Give what the scene brings to all of them:
  `for _, q in T.with(scene) do core.give_item(q, ...) end`, in a step's `run` or at the end; not to the `player` it was started for.
- `voice` is the murmur played while a line is said, `beat` how many ticks it lasts, `up` how high the mouth is.
- A left click shows the whole line, then the next; 1 to 4 choose. Past 7 nodes the next line waits, past 24 the scene
  ends; after a minute without an answer the first is taken, or, when the `ask` has `silent = { steps }`, those steps are played and the scene goes on. The game's letters have no "…": write three full stops.
- When it starts is yours to say. `incontro/init.luau` does it two minutes after a player comes into the sandbox, once
  each (`core.storage_set` under their key), and with a command.

**A place aboard.** `crew.luau` (the same file in [`morsalto`](morsalto) and [`zattera`](zattera)) makes characters live on
a deck that moves. Say where a body fits (`free(r, a)`, metres to the deck's right and ahead) and which way the sea is
from there (`sea(r, a)`); `C.tick` then walks each about, keeps them apart and turns them to a player who comes near.
After it, give each one's place to `core.mob_ride(id, thing, right, up, ahead)`, every tick: the engine carries them, and the
walking clip plays by itself. A `post` is a place of one's own: Vela's is the wheel, where `core.mob_act` plays her `helm`
clip. The characters' own mods turn them too, so turn yours in a `core:tick` handler of priority 100, after them.

---

## 5. Trying it

### 5.1 The quickest: in the game you play

1. Link the add-on into your mods folder, so every save is seen:

   ```sh
   ln -s "$PWD/myaddon" ~/.cubes-and-portals/mods/myaddon            # every world
   ln -s "$PWD/myaddon" "$HOME/.local/share/cubes-and-portals/worlds/Test/mods/myaddon"   # one world
   ```

   (Or the launcher: drop the folder on Mods, "Link to"; or drop the folder holding your add-ons on
   Paths, once, and every add-on in it loads.)
2. Start a **new** world from the title screen (a world add-on only shapes columns not made yet).
   You are its owner: the creative catalogue (C) has every block and item, and admin commands work.
3. Look in the log: `mod 'myaddon' 0.1.0 (api 1) loaded`, then your `print` and `core.log` lines as
   `[mod] myaddon: ...`. A mod that did not load says why on the line before.
4. Change a file and save: within half a second the mod is **reloaded** without restarting (F5
   reloads every mod). A version that does not compile leaves the last one running and puts the
   error in the log. New blocks, stages and recipes need a restart of the world.

### 5.2 A server and a client from the command line

Faster to repeat, and the log in your terminal. With a release, the programs are in
`$GAME`; from source, in `build/src/server/` and `build/src/client/`.

```sh
# a server: the game's mods, plus your add-on, a world thrown away each time
rm -f /tmp/test.world*
$GAME/cnp_server --listen 26000 --ticks 0 --portals --owner tester \
    --mods $GAME/mods --add-mod "$PWD/myaddon" --world-file /tmp/test.world

# in another terminal: a player, the owner (a key file makes the name theirs)
$GAME/cnp_client --connect 127.0.0.1 --port 26000 --name tester --player-key /tmp/tester.key
```

- `--ticks 0` keeps it running (without it the server stops after 50 s). `--seed N` picks the world.
- `--add-mod DIR` adds one mod; `--user-mods DIR` a folder of them, as the title screen does.
- In the chat (T): `/mossling`, `/hunt`, your commands; `/tp`, `/go` for an admin.

Variants for each kind:

| To try | Server flags |
|---|---|
| a world add-on | add `--add-mod "$PWD/flatland"` (its `enabled = true` first); a fresh `--world-file` each time |
| a world with your mods only | `--no-plaza --mods "$PWD/island/mods" --add-mod $GAME/mods/portal` |
| a kart part | `--mods $GAME/games/track/mods --textures $GAME/games/track/textures --add-mod "$PWD/kartflag"`, then `/garage` in a kart |
| a species | the server as above with `--add-mod "$PWD/mannequin"`; the client with `--addon-species mannequin` (or pick it on the look page) |
| a texture pack | nothing on the server; the client with `--textures $GAME/assets/textures --textures "$PWD/pastel"`, F7 |
| a room | a server of two rooms and a rooms file: the game's docs/ADMIN.md, "Rooms started while the server runs", and section 4.12 |

### 5.3 A test mod: putting things in front of you

To see an add-on at work without walking to it, a second, throw-away mod can arrange the scene
after the world is up -- the way this repository's examples were checked:

```luau
-- probe/init.luau  (mod.conf: name = probe, depends = myaddon)
local n = 0
core.event.on("core:tick", function()
    n += 1
    if n == 40 then                                  -- two seconds in
        core.set_block(40, 20, 42, core.node_id("myaddon:brick"))
        print("mob", core.spawn_mob("myaddon:beast", 40.5, 20, 40.5))
    end
    if n > 60 and n % 20 == 0 then                   -- keep the players looking at it
        for _, p in core.players() do core.player_place(p, 40.5, 20, 35.5, 0, -0.25, 1) end
    end
end)
```

Add it with a second `--add-mod`, and never send it.

### 5.4 Without looking: scripted runs and screenshots

The client can play by itself for a while and take a picture, which is how to check a change
again and again, or on a machine where you are not watching:

```sh
$GAME/cnp_client --connect 127.0.0.1 --port 26000 --name tester --player-key /tmp/tester.key \
    --play-seconds 30 --shot 25 --walk-path "40.5,52;40.5,44"
```

| flag | what |
|---|---|
| `--play-seconds S` | play S seconds and leave (keyboard and mouse ignored: a scripted run) |
| `--shot T` | a screenshot at T seconds into `bench/play.png` in the folder you started from |
| `--walk-path "x,z;x,z"` | walk (or drive) through those points |
| `--use-at x,y,z` | walk up to that block and right click it (get in a kart) |
| `--click-at x,y,z` | walk up to it and hold the left button (dig it) |
| `--first-person` | keep the camera at the eye |

On Linux a nested X server keeps the window off your desktop:
`Xephyr :5 -screen 1920x1080 -ac -br -noreset &` and `DISPLAY=:5` before the client.

And a server alone, for errors only: run it with `timeout 30`, then read its output for your mod's
lines and for `refused`, `error`, `register_mob(...)`.

### 5.5 Checking the code

- In the editor: luau-lsp with the game's `docs/api.d.luau` marks a wrong name or argument as you
  type; begin each file with `--!strict`.
- From the game's source: `tools/typecheck.sh /path/to/myaddon/init.luau` checks the types and
  compiles the file the way the game does.

### 5.6 Models, pictures and sounds made by scripts

The examples' scripts need `CNP_GAME` set to the game (a source checkout for the Blender ones,
which use its `tools/`):

```sh
flatpak run --env=CNP_GAME="$CNP_GAME" org.blender.Blender --background --python "$PWD/mossling/make_mossling.py"
CNP_GAME=... python3 mannequin/make_mannequin.py      # no Blender
python3 decor/make_textures.py                         # Pillow
python3 fountain/make_sound.py                         # ffmpeg
```

(`blender --background --python ...` for a Blender that is not a flatpak.) To look at a model
without the game, render it in Blender, or open the `.gltf` in any glTF viewer.

### 5.7 Before sending it, a checklist

- [ ] It loads on a fresh world with nothing else of yours: no error, no `refused` line.
- [ ] Every name is `<your mod>:...` and every file it names is in its folder.
- [ ] A creature has its `death` clip; a species keeps the robot's bones.
- [ ] Recipes do not clash with the game's (the log says so when they do).
- [ ] It does what it says after a restart of the world (storage read in `core:world_ready`).
- [ ] Sounds are not clipping; pictures are 32 x 32.
- [ ] No name of a commercial game, brand or character, in names, words or looks.

---

## 6. Sending it

1. Fork this repository, add your folder, and a row for it in the table of `README.md`,
   `README.it.md` and `README.pt.md` (a line each; write the English one, and the others if you can).
2. Say in the pull request what it does, how you tried it (5.2-5.4) and, for anything made by a
   tool, how it was made. A script that makes a model, a picture or a sound is welcome beside it.
3. Add-ons here are MIT, like the game: send only what you made or may share under it, and name
   where any part came from (a Meshy model, a sound library).

A file over about 5 MB that the game does not load (a sculpt, a source model) stays out of the
repository: `.gitignore` it and say where it came from, as `lizard/meshy/` does.
