--!strict
-- zattera: a raft of real blocks, the first trial of core.craft.blocks.
--
-- /zattera brings it in front of whoever calls, where it flies slowly round;
-- "/zattera sali" puts them on it, "/zattera ferma" stops it and, said again,
-- sends it on, "/zattera via" sends it away. "/zattera equipaggio" takes the
-- story's characters near the caller onto it, "/zattera sbarca" puts them down;
-- one called from its deck is on it. One raft for the whole world. Its blocks,
-- by name, and where it is are kept with the world.

local C = require("@self/crew")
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
type Raft = { id: number, grid: Grid, deck: C.Deck, x: number, y: number, z: number, still: boolean, turn: number, age: number,
             crew: { [number]: C.Hand } }   -- the characters on it, who walk about (crew.luau)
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

-- What is in the block at that place, `up` blocks over the raft's bottom; "" outside it.
local function at(g: Grid, right: number, ahead: number, up: number): string
    local x, z = math.floor(right + g.w / 2), math.floor(g.l / 2 - ahead)
    if x < 0 or x >= g.w or z < 0 or z >= g.l or up >= g.h then return "" end
    return g.names[up * g.w * g.l + z * g.w + x + 1]
end

local HALF = 0.3   -- of a body's width

-- A floor and room for a body. A metre a step: the middles of its cells.
local function deck_of(g: Grid): C.Deck
    return {
        step = 1, r = g.w / 2, a = g.l / 2,
        free = function(right: number, ahead: number): boolean
            for _, dx in { -HALF, HALF } do
                for _, dz in { -HALF, HALF } do
                    local r, a = right + dx, ahead + dz
                    if at(g, r, a, 0) == "" or at(g, r, a, 1) ~= "" or at(g, r, a, 2) ~= "" then return false end
                end
            end
            return true
        end,
        -- From beside the edge, where nothing is at the height of the eyes.
        sea = function(right: number, ahead: number): number?
            local side = if right < 0 then -1 else 1
            if math.abs(right) < 1 then return nil end
            if at(g, right + side, ahead, 2) ~= "" then return nil end
            if at(g, right + side, ahead, 0) ~= "" and at(g, right + side, ahead, 1) == "" then return nil end   -- deck still
            return side * math.pi / 2
        end,
    }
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
    raft = { id = id, grid = g, deck = deck_of(g), x = x, y = y, z = z, still = still, turn = 0, age = 0, crew = {} }
end

-- The characters who can be on it; the engine carries them (core.mob_ride).
local CREW = { ["vela:vela"] = true, ["tobia:tobia"] = true, ["lisandra:lisandra"] = true,
               ["pepe:pepe"] = true, ["bruno:bruno"] = true, ["morte:morte"] = true }
local NEAR = 12   -- metres

-- Puts one on the cell nearest to there that has a floor, room for a body and nobody on it.
local function embark(s: Raft, id: number, right: number, ahead: number)
    local free, near = s.deck.free, math.huge
    local best: { number }? = nil
    for r = -(s.grid.w // 2), s.grid.w // 2 do
        for a = -(s.grid.l // 2), s.grid.l // 2 do
            local far = (r - right) ^ 2 + (a - ahead) ^ 2
            if far >= near or not free(r, a) then continue end
            local taken = false
            for _, h in s.crew do taken = taken or (h.r - r) ^ 2 + (h.a - a) ^ 2 < 0.8 end
            if not taken then best, near = { r, a }, far end
        end
    end
    if best then s.crew[id] = C.new(id, best[1], best[2]) end
end

-- Every tick: who has come onto it and is not carried yet, and who is gone.
-- ponytail: up to 0.24.0-alpha.1 core.mob_ride takes no mod's thing (its id lost its
-- last digits on the way); there they are placed, by where it is going to be.
local function carry(s: Raft, pose: CraftPose, dt: number)
    for _, id in core.mob_ids(pose.x, pose.y + 1, pose.z, NEAR, true) do
        local x, y, z = core.mob_pos(id)
        if s.crew[id] or x == nil or not CREW[core.mob_kind(id)] then continue end
        local dx, dz, up = x - pose.x, z - pose.z, y - pose.y - 1
        local sn, c = math.sin(pose.yaw), math.cos(pose.yaw)
        local right, ahead = c * dx + sn * dz, sn * dx - c * dz
        -- One called by somebody on the deck comes out ahead of them, which may be past its side: in the air.
        local out = math.abs(right) > s.grid.w / 2 or math.abs(ahead) > s.grid.l / 2
        if up > -0.5 and up < 1.5 and not (out and core.node_solid(core.get_block(math.floor(x), math.floor(y - 0.5), math.floor(z)))) then
            embark(s, id, right, ahead)
        end
    end
    for id in s.crew do
        if core.mob_pos(id) == nil then s.crew[id] = nil end
    end
    local players = {}
    for _, p in core.players() do
        local x, y, z = core.player_pos(p)
        if x == nil or math.abs(y - pose.y - 1) > 2 then continue end
        local dx, dz = x - pose.x, z - pose.z
        local sn, c = math.sin(pose.yaw), math.cos(pose.yaw)
        table.insert(players, { c * dx + sn * dz, sn * dx - c * dz })
    end
    C.tick(s.deck, s.crew, players, dt, function(id)
        local who = string.match(core.mob_kind(id), "^%a+")
        local x, y, z = core.mob_pos(id)
        if who and x then core.play_sound(`{who}:step`, x, y, z) end
    end)
    for id, hand in s.crew do
        local right, ahead = hand.r, hand.a
        if not core.mob_ride(id, s.id, right, 1, ahead) then
            local sn, c = math.sin(pose.yaw), math.cos(pose.yaw)
            core.mob_place(id, pose.x + pose.vx * dt + c * right + sn * ahead, pose.y + pose.vy * dt + 1, pose.z + pose.vz * dt + sn * right - c * ahead)
        end
    end
end

core.command("zattera", "[sali | ferma | equipaggio | sbarca | via] -- a raft of real blocks comes; sali: onto it, ferma: stop or go on, equipaggio: the characters near you onto it, sbarca: them down in the middle of its round, via: away", "admin")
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
    elseif ev.args == "equipaggio" or ev.args == "sbarca" then
        local x, y, z = core.player_pos(ev.player)
        if x == nil or y == nil or z == nil then return end
        if ev.args == "sbarca" then
            local n = 0
            for id in s.crew do
                n += 1
                core.mob_ride(id, 0)
                core.mob_place(id, s.x + (n - 1) % 3 - 1, s.y, s.z + (n - 1) // 3)   -- what it goes round
            end
            s.crew = {}
            return
        end
        local came = 0
        for _, id in core.mob_ids(x, y, z, NEAR, true) do
            if CREW[core.mob_kind(id)] and s.crew[id] == nil then
                embark(s, id, 0, 2)
                came += 1
            end
        end
        if came == 0 then core.notice(ev.player, "Nessuno dei personaggi e' qui vicino") end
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
    carry(s, pose, dt)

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

-- Last of all: each character's own mod turns it to whoever called it, twice a second.
core.event.on("core:tick", 100, function()
    local s = raft
    local pose = s and core.craft.pose(s.id)
    if s == nil or pose == nil then return end
    for id, hand in s.crew do
        local x, _, z = core.mob_pos(id)
        local yaw = pose.yaw + hand.face
        if x then core.mob_face(id, x + math.sin(yaw) * 10, z - math.cos(yaw) * 10) end
    end
end)
