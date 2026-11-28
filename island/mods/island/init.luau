--!strict
-- island: an example themed room, the starting point for your own.
--
-- A room is a world of its own on a server of several (games/ in the game are
-- all rooms). This one turns the engine's ground off and writes a single
-- island where a player arrives -- 64 64, the spawn of a world without a
-- plaza -- its grass at y 19, so a body stands at 20, and nothing else: below
-- and around it, sky. Each column of 32 x 32 writes its own part of the island,
-- from a shape that is a function of x and z alone, so the island comes out
-- whole in whatever order its columns are made.
local CX, CZ = 64, 64   -- the island's middle: where a player arrives
local R = 24            -- its radius at the top
local TOP = 19

local STONE = core.node_id("core:stone")
local DIRT = core.node_id("core:dirt")
local GRASS = core.node_id("core:grass")
local SAND = core.node_id("core:sand")
local GLASS = core.node_id("core:glass")
local LIGHT = core.register_node("island:light", 255, 240, 200, true, 15)

core.mapgen_core(false)
-- And a sky without the sea of clouds under it would be a long fall: the clouds
-- low, between 2 and 6, so an island floats over them.
core.cloud_sea(2, 6)

-- How far down the island reaches under (x, z): deep in the middle, a lip at
-- the edge, and a little wobble so it is not a perfect cone. nil: not island.
local function depth(x: number, z: number): number?
    local d = math.sqrt((x - CX) ^ 2 + (z - CZ) ^ 2)
    if d > R then return nil end
    local wobble = math.sin(x * 0.7) * 1.5 + math.cos(z * 0.5) * 1.5
    return math.floor((R - d) * 0.6 + 2 + wobble)
end

core.register_mapgen("island:island", function(ctx)
    for x = ctx.min_x, ctx.max_x do
        for z = ctx.min_z, ctx.max_z do
            local deep = depth(x, z)
            if deep ~= nil then
                local d = math.sqrt((x - CX) ^ 2 + (z - CZ) ^ 2)
                for y = TOP - deep, TOP - 3 do core.set_block(x, y, z, STONE) end
                for y = TOP - 2, TOP - 1 do core.set_block(x, y, z, DIRT) end
                core.set_block(x, TOP, z, if d > R - 2.5 then SAND else GRASS)   -- a beach round the edge
            end
        end
    end
    -- The lighthouse, at the island's east edge, if it is in this column.
    local lx, lz = CX + R - 5, CZ
    if lx >= ctx.min_x and lx + 2 <= ctx.max_x and lz - 1 >= ctx.min_z and lz + 1 <= ctx.max_z then
        for y = TOP + 1, TOP + 10 do
            for dx = 0, 2 do
                for dz = -1, 1 do
                    local wall = dx ~= 1 or dz ~= 0
                    local door = dx == 0 and dz == 0 and y <= TOP + 2
                    core.set_block(lx + dx, y, lz + dz, if door then 0 elseif wall then STONE else 0)
                end
            end
        end
        for dx = 0, 2 do
            for dz = -1, 1 do
                core.set_block(lx + dx, TOP + 11, lz + dz, GLASS)
                core.set_block(lx + dx, TOP + 13, lz + dz, STONE)
            end
        end
        for dx = 0, 2 do   -- the lantern room: glass round the light
            for dz = -1, 1 do
                core.set_block(lx + dx, TOP + 12, lz + dz, if dx == 1 and dz == 0 then LIGHT else GLASS)
            end
        end
    end
end)
