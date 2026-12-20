--!strict
-- The great hall of Level 0 (Giacomo, 2026-12-20: "uno stanzone in cui ci stia
-- la nave"): where Vela's ship comes through the first time, in the backrooms.
-- Forty nodes across, eighty long and thirty-two high, papered like the rooms
-- round it, with a doorway three wide into each room along its walls; up
-- through the poolrooms over it, walled off from them. Lit by tubes in the
-- floor and the ceiling, and in rows up its walls, every four nodes.
--
-- Written once into the world by the server (core.set_block, a slice of it a
-- tick), so it is there in a world made before it too, and kept as done in
-- the mod's storage. It sits where the backrooms put no portal: their regions
-- (1, -2) to (2, 0) have none (games/backrooms, `site`), and it is in the
-- districts round the way in, which are always the old levels.
local H = {}

H.X1, H.X2 = 32, 72          -- its walls, on the rooms' grid of 8
H.Z1, H.Z2 = -48, 32
H.FLOOR = 20                 -- Level 0's floor: air from 21
H.TOP = 53                   -- its ceiling
local VERSION = "2"
local KEY = "salone"

-- Whether x, y, z is inside it, where one stands.
function H.inside(x: number, y: number, z: number): boolean
    return x > H.X1 + 1 and x < H.X2 and z > H.Z1 + 1 and z < H.Z2 and y > H.FLOOR + 0.5 and y < H.FLOOR + 6
end

function H.ready(): boolean
    return core.storage_get(KEY) == VERSION
end

local ids: { [string]: number }? = nil
local row = H.Z1   -- the slice of it to write next

local function block(x: number, y: number, z: number): number
    local b = ids :: { [string]: number }
    local wall = x == H.X1 or x == H.X2 or z == H.Z1 or z == H.Z2
    local lx, lz = (x - H.X1) % 8, (z - H.Z1) % 8
    if y == H.FLOOR or y == H.TOP then
        -- Tubes two long every four, as in a room's ceiling; carpet and tiles round them.
        if not wall and lx % 4 == 0 and (lz == 3 or lz == 4) then return b.tube end
        return if y == H.FLOOR then b.carpet else b.ceiling
    end
    if y < H.FLOOR or y > H.TOP then return -1 end
    if not wall then return 0 end
    local along = if x == H.X1 or x == H.X2 then lz else lx
    local corner = (x == H.X1 or x == H.X2) and (z == H.Z1 or z == H.Z2)
    if not corner and along >= 3 and along <= 5 and y <= H.FLOOR + 3 then return 0 end   -- a doorway
    if not corner and along % 4 <= 1 and y - H.FLOOR >= 5 and (y - H.FLOOR) % 4 == 1 then return b.tube end
    return b.wallpaper
end

-- Every tick on a server of the backrooms: one slice more, until it is all there.
function H.tick()
    if H.ready() then return end
    if ids == nil then
        local function id(name: string): number
            return core.node_id("backrooms:" .. name)
        end
        ids = { wallpaper = id("wallpaper"), carpet = id("carpet"), ceiling = id("ceiling"), tube = id("tube") }
    end
    local z = row
    for x = H.X1, H.X2 do
        for y = H.FLOOR, H.TOP do
            local b = block(x, y, z)
            -- A column not there yet answers nil, and takes the write when it comes.
            if b >= 0 and core.get_block(x, y, z) ~= b then core.set_block(x, y, z, b) end
        end
    end
    row += 1
    if row > H.Z2 then core.storage_set(KEY, VERSION) end
end

return H
