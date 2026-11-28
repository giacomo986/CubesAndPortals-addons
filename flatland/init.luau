--!strict
-- flatland: an example world, the starting point for your own.
--
-- core.mapgen_core(false) turns the engine's hills off, and one stage
-- (core.register_mapgen) writes the whole ground instead: bedrock, stone,
-- dirt and grass, its top at y 19 so a body walks at y 20 -- the plaza's
-- height, the one every portal of the sandbox stands at. Then a few things,
-- each inside one column of 32 x 32 so it is written whole (a stage writes only
-- inside its own column; a structure across two must be written by both):
--   roads of stone five wide every 128 blocks, both ways,
--   a lamp every 16 blocks along them,
--   a small hut of stone and glass beside each crossing but the one at 0 0.
-- Everything is a function of x and z: the same world on every machine, which
-- is what a stage must be (no clocks, no math.random).
--
-- The game's other mods still run their stages on this ground (ore under it,
-- trees and villages on it). To leave one out in this world, name it in the
-- world's mods.conf:   off = trees, villages

local TOP = 19          -- the grass; air from 20 up
local ROAD_EVERY = 128  -- blocks between roads
local ROAD_W = 5        -- a road's width
local LAMP_EVERY = 16

local AIR = 0
local BEDROCK = core.node_id("core:bedrock")
local STONE = core.node_id("core:stone")
local DIRT = core.node_id("core:dirt")
local GRASS = core.node_id("core:grass")
local GLASS = core.node_id("core:glass")
-- A block of its own: a lamp, its light the colour of the block.
local LAMP = core.register_node("flatland:lamp", 255, 220, 150, true, 14)

core.mapgen_core(false)

-- Where x falls on the grid of roads: 0..ROAD_W-1 on a road.
local function along(v: number): number
    return v % ROAD_EVERY
end

core.register_mapgen("flatland:ground", function(ctx)
    for x = ctx.min_x, ctx.max_x do
        for z = ctx.min_z, ctx.max_z do
            core.set_block(x, 0, z, BEDROCK)
            for y = 1, TOP - 4 do
                core.set_block(x, y, z, STONE)
            end
            for y = TOP - 3, TOP - 1 do
                core.set_block(x, y, z, DIRT)
            end
            local road = along(x) < ROAD_W or along(z) < ROAD_W
            core.set_block(x, TOP, z, if road then STONE else GRASS)
            -- A lamp on a post at the road's edge, every LAMP_EVERY.
            if along(x) == ROAD_W and along(z) % LAMP_EVERY == 8 and along(z) >= ROAD_W then
                core.set_block(x, TOP + 1, z, STONE)
                core.set_block(x, TOP + 2, z, STONE)
                core.set_block(x, TOP + 3, z, LAMP)
            end
        end
    end
end)

-- A hut 7 x 7 in the corner past each crossing (x and z just over a road),
-- inside the column the crossing is in. Not at 0 0, near the plaza.
core.register_mapgen("flatland:huts", function(ctx)
    local x0 = ctx.min_x - along(ctx.min_x) + ROAD_W + 2
    local z0 = ctx.min_z - along(ctx.min_z) + ROAD_W + 2
    if x0 < ctx.min_x or x0 + 6 > ctx.max_x or z0 < ctx.min_z or z0 + 6 > ctx.max_z then
        return
    end
    if x0 - ROAD_W - 2 == 0 and z0 - ROAD_W - 2 == 0 then
        return
    end
    for x = x0, x0 + 6 do
        for z = z0, z0 + 6 do
            local wall = x == x0 or x == x0 + 6 or z == z0 or z == z0 + 6
            core.set_block(x, TOP, z, STONE)   -- the floor
            for y = TOP + 1, TOP + 3 do
                local door = z == z0 and x == x0 + 3 and y <= TOP + 2
                local window = wall and y == TOP + 2 and (x == x0 + 1 or x == x0 + 5 or z == z0 + 3)
                core.set_block(x, y, z, if door then AIR elseif window then GLASS elseif wall then STONE else AIR)
            end
            core.set_block(x, TOP + 4, z, STONE)   -- the roof
        end
    end
    core.set_block(x0 + 3, TOP + 3, z0 + 3, LAMP)   -- a lamp inside, under the roof
end)
