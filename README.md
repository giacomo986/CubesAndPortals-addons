# Cubes and Portals add-ons

*[Leggi in italiano](README.it.md) · [Leia em português](README.pt.md)*

Add-ons for [Cubes and Portals](https://github.com/giacomo986/CubesAndPortals): skins, species and other mods made outside the game.
They live here, in a repository of their own, apart from the game.

What is here is **not part of the game**: no world loads it unless a player installs it. Each folder
is a mod made the way somebody outside the project would send one, kept here to try
the way contributions come in -- installed into a player's mods folder, loaded beside the game's
own, and played -- before anything is taken into the game's `mods/`. A new add-on is a folder here, with a line in the table below.

| Add-on | What it is |
|---|---|
| [`lizard`](lizard) | The lizard man, a species for the player: made with Meshy, cubes on the robot's skeleton, a tail that wags, three styles and the robot's accessories fitted to it |
| [`fox`](fox) | The fox man, a species for the player: made with Meshy, flat-coloured facets on the robot's skeleton, a bushy tail that wags, two styles (eye patch, quiver) and the robot's extras made to measure |
| [`mannequin`](mannequin) | **Example.** A plain body on the robot's skeleton, already rigged, in wood colours and without clips: the starting point for a species of your own |
| [`flatland`](flatland) | **Example.** A flat world: grass at the plaza's height, stone roads every 128 blocks with lamps, a hut of stone and glass at each crossing: the starting point for a world of your own |

## Starting from an example

The two examples are made to be copied: copy the folder, give it and everything named after it a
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
(`fox/meshy/`: the picture it was made from, 1 MB, and Meshy's model, 2.7 MB) and stays.
