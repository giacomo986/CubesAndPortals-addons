--!strict
-- decor: an example pack of blocks, the starting point for your own.
--
-- core.register_node(name, r, g, b, solid, light) declares a block and hands
-- back its id; the colour is what it looks like where no picture is found. A
-- block is also an item: it can be held, placed, given and crafted.
--
-- Its picture is a PNG beside this file named after the block, the colon an
-- underscore: decor:brick_red -> decor_brick_red.png, 32 x 32. A face of its
-- own takes _top, _bottom or _side (decor_table_top.png). A world's texture
-- pack, when it has a file of that name, wins. make_textures.py draws these.
local BRICK_RED = core.register_node("decor:brick_red", 150, 60, 50)
local BRICK_BLUE = core.register_node("decor:brick_blue", 60, 80, 140)
local TILES = core.register_node("decor:tiles", 220, 215, 200)
-- Light 14, the colour of the block: a lamp.
local LANTERN = core.register_node("decor:lantern", 250, 210, 120, true, 14)
-- Not a cube: boxes in the cell, 0..1 on each axis. A body stands on them and
-- a ray finds them; the rest of the cell is air.
local TABLE = core.register_node("decor:table", 160, 110, 60, true, 0)
local POT = core.register_node("decor:pot", 180, 90, 50, true, 0)

core.node_box(LANTERN, 0.3, 0.0, 0.3, 0.7, 0.5, 0.7)
core.node_box(LANTERN, 0.4, 0.5, 0.4, 0.6, 0.6, 0.6)

core.node_box(TABLE, 0.0, 0.85, 0.0, 1.0, 1.0, 1.0)   -- the top
for _, c in { { 0.05, 0.05 }, { 0.8, 0.05 }, { 0.05, 0.8 }, { 0.8, 0.8 } } do
    core.node_box(TABLE, c[1], 0.0, c[2], c[1] + 0.15, 0.85, c[2] + 0.15)   -- the legs
end

core.node_box(POT, 0.25, 0.0, 0.25, 0.75, 0.45, 0.75)
core.node_box(POT, 0.2, 0.45, 0.2, 0.8, 0.55, 0.8)   -- the rim

-- Recipes, from what the game has: "-" is an empty square. A recipe naming an
-- item this world does not have is refused and said in the log.
core.recipe_shaped("decor:brick_red", 4, "core:stone core:sand", "core:sand core:stone")
core.recipe_shaped("decor:brick_blue", 4, "core:stone core:glass", "core:glass core:stone")
core.recipe_shapeless("decor:tiles", 4, "core:sand core:sand core:stone")
core.recipe_shaped("decor:lantern", 1, "- core:glass -", "core:glass torches:torch core:glass")
core.recipe_shaped("decor:table", 1, "decor:tiles decor:tiles decor:tiles", "timber:stick - timber:stick")
core.recipe_shaped("decor:pot", 2, "core:dirt - core:dirt", "- core:dirt -")

core.log(`decor: {BRICK_RED} {BRICK_BLUE} {TILES} {LANTERN} {TABLE} {POT}`)
