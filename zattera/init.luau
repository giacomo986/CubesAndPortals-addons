--!strict
-- zattera: a raft of real blocks, the first trial of core.craft.blocks.
--
-- /zattera brings it in front of whoever calls, where it flies slowly round;
-- "/zattera sali" puts them on it, "/zattera ferma" stops it and, said again,
-- sends it on, "/zattera via" sends it away. One for the whole world. Its
-- blocks, by name, and where it is are kept with the world.

local THING = "zattera:raft"
core.ecs.component(THING, { "part" })   -- a thing needs a component to be one; its field is not used

-- As it is made, from the bottom up: each line a row from left to right, the
-- nose first. Every letter is a block; a letter the world has no block for is
-- the one after it in KIND.
local KIND: { [string]: { string } } = {
    P = { "timber:planks", "core:dirt" },
    L = { "timber:log", "core:stone" },
    S = { "core:stone" },
    G = { "core:grass" },
    V = { "core:glass" },
}
local MADE = {
    { "..LLL..", ".LPPPL.", "LPPPPPL", "LPPPPPL", "LPPPPPL", "LPPPPPL", "LPP.PPL", "LPPPPPL", "LLLLLLL" },   -- the deck, with a hole
    { "..LLL..", ".L...L.", "S.....S", "S.....S", ".......", ".......", "S.....S", "SG...GS", "SVVVVVS" },   -- the sides, open in the middle
    { ".......", ".......", "S.....S", ".......", ".......", ".......", ".......", "......S", "SVVVVVS" },
    { ".......", ".......", ".......", ".......", ".......", ".......", "SPPPPPS", "SPPPPPS", "SPPPPPS" },   -- a roof at the stern
}

local AWAY, ROUND = 9, 9         -- how far in front it comes, and how wide it goes round
local SPEED, PICK_UP = 3, 2      -- metres a second, and a second each second
local TURN = 0.5                 -- radians a second at most
local LAG = 0.12                 -- seconds behind the server a player sees it
local KEEP = 20                  -- ticks between one keeping of its place and the next

type Grid = { w: number, h: number, l: number, names: { string } }   -- x fastest, then z, then y; "" for air
type Raft = { id: number, grid: Grid, x: number, y: number, z: number, still: boolean, turn: number, age: number }
local raft: Raft? = nil

local function wrap(a: number): number
    return math.atan2(math.sin(a), math.cos(a))
end

local function made(): Grid
    local g: Grid = { w = #MADE[1][1], h = #MADE, l = #MADE[1], names = {} }
    for _, layer in MADE do
        for _, row in layer do
            for letter in string.gmatch(row, ".") do
                local name = ""
                for _, n in KIND[letter] or {} do
                    if name == "" and core.node_id(n) ~= 0 then name = n end
                end
                table.insert(g.names, name)
            end
        end
    end
    return g
end

-- Kept as "w h l" and then runs, "count name", with a comma between.
local function keep_grid(g: Grid)
    local out = { `{g.w} {g.h} {g.l}` }
    local from = 1
    for i = 2, #g.names + 1 do
        if g.names[i] ~= g.names[from] then
            table.insert(out, `{i - from} {g.names[from]}`)
            from = i
        end
    end
    core.storage_set("grid", table.concat(out, ","))
end

local function kept_grid(): Grid?
    local parts = string.split(core.storage_get("grid"), ",")
    local w, h, l = string.match(parts[1], "^(%d+) (%d+) (%d+)$")
    if w == nil then return nil end
    local g: Grid = { w = tonumber(w) or 0, h = tonumber(h) or 0, l = tonumber(l) or 0, names = {} }
    for i = 2, #parts do
        local n, name = string.match(parts[i], "^(%d+) (.*)$")
        for _ = 1, tonumber(n) or 0 do table.insert(g.names, name or "") end
    end
    return if #g.names == g.w * g.h * g.l then g else nil
end

local function keep_place(s: Raft)
    local p = core.craft.pose(s.id)
    if p == nil then return end
    core.storage_set("place", string.format("%.3f %.3f %.3f %.4f %.3f %.3f %.3f %d", p.x, p.y, p.z, p.yaw, s.x, s.y, s.z, if s.still then 1 else 0))
end

local function away()
    if raft then core.ecs.kill(raft.id) end
    raft = nil
end

-- There, going round x, y, z.
local function put(g: Grid, at: { number }, x: number, y: number, z: number, still: boolean)
    away()
    local id = core.ecs.spawn(THING, at[1], at[2], at[3])
    if id == nil then return end
    core.ecs.visible(id, true)
    core.ecs.set(id, "yaw", at[4])
    core.craft.make(id, "rotor", 4000, g.w / 2, g.h / 2, g.l / 2, 0.1, SPEED * 2, TURN)
    local blocks = {}
    for i, name in g.names do blocks[i] = if name == "" then 0 else core.node_id(name) end
    if not core.craft.blocks(id, g.w, g.h, g.l, blocks) then
        core.ecs.kill(id)
        return
    end
    raft = { id = id, grid = g, x = x, y = y, z = z, still = still, turn = 0, age = 0 }
end

core.command("zattera", "[sali | ferma | via] -- a raft of real blocks comes; sali: onto it, ferma: stop or go on, via: away", "admin")
core.event.on("core:command", function(ev)
    if ev.name ~= "zattera" then return end
    local s = raft
    if ev.args == "" then
        local x, y, z = core.player_pos(ev.player)
        local lx, _, lz = core.player_look(ev.player)
        if x == nil or y == nil or z == nil or lx == nil then return end
        local flat = math.max(math.sqrt(lx * lx + lz * lz), 0.01)
        lx, lz = lx / flat, lz / flat
        local g = made()
        -- Side on, its floor a step over theirs.
        put(g, { x + lx * AWAY, y + 0.2, z + lz * AWAY, math.atan2(-lz, -lx) }, x + lx * (AWAY + ROUND), y + 0.2, z + lz * (AWAY + ROUND), false)
        keep_grid(g)
        if raft then keep_place(raft) end
    elseif s == nil then
        core.notice(ev.player, "Prima chiamala: /zattera")
    elseif ev.args == "via" then
        away()
        core.storage_set("grid", "")
        core.storage_set("place", "")
    elseif ev.args == "ferma" then
        s.still = not s.still
        keep_place(s)
    elseif ev.args == "sali" then
        local p = core.craft.pose(s.id)
        if p == nil then return end
        -- Where they see it: where it was LAG ago. On the deck's middle, looking ahead.
        local yaw = p.yaw - s.turn * LAG
        core.player_place(ev.player, p.x - p.vx * LAG, p.y + 1.1, p.z - p.vz * LAG, math.sin(yaw), 0, -math.cos(yaw))
    end
end)

local begun = false
core.event.on("core:tick", function(ev)
    if not begun then
        begun = true
        local g = kept_grid()
        local n: { number } = {}
        for v in string.gmatch(core.storage_get("place"), "%S+") do table.insert(n, tonumber(v) or 0) end
        if g and #n == 8 then put(g, n, n[5], n[6], n[7], n[8] == 1) end
    end
    local s = raft
    local pose = s and core.craft.pose(s.id)
    if s == nil or pose == nil then return end
    local dt = math.max(ev.dt, 0.001)

    local speed, turn = 0, 0.0
    if not s.still then
        local dx, dz = pose.x - s.x, pose.z - s.z
        local far = math.max(math.sqrt(dx * dx + dz * dz), 0.01)
        dx, dz = dx / far, dz / far
        local pull = math.clamp((ROUND - far) / 4, -1, 1)
        local to = math.atan2(-dz + dx * pull, -(dx + dz * pull))
        speed, turn = SPEED, math.clamp(wrap(to - pose.yaw) * 2, -1, 1)
    end
    -- Pushed along its nose and kept from slipping sideways: the engine's own
    -- way, tipping the nose down, would tip the deck under who is on it.
    local fx, fz = math.sin(pose.yaw), -math.cos(pose.yaw)
    local now = pose.vx * fx + pose.vz * fz
    now += math.clamp(speed - now, -PICK_UP * dt, PICK_UP * dt)
    core.craft.push(s.id, fx * now - pose.vx, 0, fz * now - pose.vz)
    s.turn = (turn :: number) * TURN
    core.craft.keys(s.id, 0, 0, math.clamp((s.y - pose.y) * 0.5, -1, 1), turn)

    s.age += 1
    if s.age % KEEP == 0 then keep_place(s) end
end)
