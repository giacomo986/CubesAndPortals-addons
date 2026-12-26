--!strict
-- incontro: the player's first meeting with Pepe and Bruno (docs/STORY.md in
-- the game). Once for each player, twenty seconds after the page of the awakening
-- (mods/keys shows it three seconds after they come into the sandbox), the two
-- come out of a rift torn in the air, walk up, play the scene (scene.luau) with
-- talk.luau and go off through another, which Bruno opens. /incontro plays it again.
if core.side() == "client" then
    require("@self/screen")
    require("@self/fx")
    return
end

core.net.open()
local F = require("@self/faces")
local T = require("@self/talk")
local V = require("@self/voices")   -- the recorded lines, by make_voices.py
F.borrow("pepe", { "angry", "scared" })
F.borrow("bruno", { "scared", "angry" })
core.register_item("incontro:bomb", 1)   -- in Pepe's hand: make_bomb.py
core.register_model("incontro:bomb_held", "bomb_held.gltf")
local SOOT: { number } = {}   -- make_soot.py: from just after the bang to almost clean
for n = 1, 6 do SOOT[n] = core.register_model(`incontro:pepe_soot_{n}`, `pepe_soot_{n}.gltf`) end
local ON_SOOT = 3             -- core.mob_wear's slot: the face has 1 and 2
local FADES = 10 * 20         -- ticks each look of the soot stays: gone a minute after the bang

local FROM, TO, APART = 11, 3.6, 0.75   -- nodes: where they appear, where they stop, each to his side
local NEAR = 5.5                       -- nodes: they begin to talk no farther than this
local PACE = 9                         -- ticks between two steps
local COMING, AWAY = 900, 110          -- ticks they follow the player before giving up, and walk off before they are gone
local AFTER = (3 + 20) * 20            -- ticks in the sandbox before they come by themselves
local AGAIN = 100                      -- ticks before another try, where there was no room for them
local RIFT = 1.3                       -- nodes: half a rift's height (fx.luau), a door they walk through
local OPENING, OUT = 12, 50            -- ticks: a rift tearing open before they step out, and staying open after
local IN = 14                          -- ticks the rift stays after they are gone into it

-- `since`: the tick they were put down, or set off again. `rift`: the one open
-- for them, if any; `from`, `to`: where they step out of it and walk to.
type Pair = { actors: { [string]: T.Actor }, state: "arriving" | "coming" | "talking" | "going", since: number,
    rift: number?, from: { { number } }?, to: { { number } }? }
local pairs_of: { [number]: Pair } = {}   -- by the player they came for
local here: { [number]: number } = {}     -- ticks each player has been here, until they have met
local now = 0

local function met(player: number): string   -- what is kept of a player: at most 64 bytes
    local key = string.gsub(core.player_key(player), ":", "")
    return string.sub(if key ~= "" then key else "name:" .. core.player_name(player), 1, 64)
end

local function tell(what: string, x: number, y: number, z: number)
    core.net.send(0, string.format("%s\t%.2f\t%.2f\t%.2f", what, x, y, z))
end

-- Things to do some ticks from now.
local later: { { at: number, fn: () -> () } } = {}
local function after(ticks: number, fn: () -> ())
    table.insert(later, { at = now + ticks, fn = fn })
end

-- A rift torn open, its middle at x, y, z and its foot on the floor; and shut.
local rifts = 0
local function rift_open(x: number, y: number, z: number): number
    rifts += 1
    core.net.send(0, string.format("rift_open\t%d\t%.2f\t%.2f\t%.2f\t%.2f", rifts, x, y, z, RIFT))
    core.play_sound("incontro:portal", x, y, z)
    return rifts
end
local function rift_close(id: number)
    core.net.send(0, "rift_close\t" .. id)
end

-- A creature that is no more is drawn falling dead: these go out of sight
-- first, under the ground, and are taken away from there.
local sunk: { { id: number, at: number } } = {}
local function sink(id: number)
    local x, y, z = core.mob_pos(id)
    if x then core.mob_place(id, x, y - 60, z) end
    table.insert(sunk, { id = id, at = now + 20 })
end

local function remove(player: number)
    local p = pairs_of[player]
    if p == nil then return end
    pairs_of[player] = nil
    T.stop(player)
    if p.rift then rift_close(p.rift) end
    for _, a in p.actors do sink(a.id) end
end

-- The height of a floor with room to stand, within three nodes of `y`.
local function floor_at(x: number, y: number, z: number): number?
    local cx, cy, cz = math.floor(x), math.floor(y + 0.01), math.floor(z)
    for _, d in { 0, 1, -1, 2, -2, 3, -3 } do
        local h = cy + d
        if core.node_solid(core.get_block(cx, h - 1, cz)) and not core.node_solid(core.get_block(cx, h, cz))
            and not core.node_solid(core.get_block(cx, h + 1, cz)) then
            return h
        end
    end
    return nil
end

-- Where the two stand `far` from the player that way (dx, dz is one long), if there is room for both.
local function places(x: number, y: number, z: number, dx: number, dz: number, far: number): { { number } }?
    local out = {}
    for _, side in { -APART, APART } do
        local ax, az = x + dx * far - dz * side, z + dz * far + dx * side
        local h = floor_at(ax, y, az)
        if h == nil then return nil end
        table.insert(out, { ax, h, az })
    end
    return out
end

local function walk(actors: { [string]: T.Actor }, to: { { number } })
    for i, who in { "pepe", "bruno" } do
        core.mob_goto(actors[who].id, math.floor(to[i][1]), to[i][2], math.floor(to[i][3]))
    end
end

-- Whether they came: not where there is no floor for them and no way to the
-- player, in the air, on the water or in a hole.
local function call(player: number): boolean
    remove(player)
    local x, y, z = core.player_pos(player)
    local lx, _, lz = core.player_look(player)
    if x == nil or lx == nil then return false end
    local ahead = math.atan2(lz, lx)
    for _, turn in { 0, 1, -1, 2, -2, 3, -3, 4 } do   -- ahead if they can, or as near to it as there is room
        local a = ahead + turn * math.pi / 4
        local dx, dz = math.cos(a), math.sin(a)
        local from, to = places(x, y, z, dx, dz, FROM), places(x, y, z, dx, dz, TO)
        if from == nil or to == nil then continue end
        local f, t = from[2], to[2]
        local way = core.find_path(math.floor(f[1]), f[2], math.floor(f[3]), math.floor(t[1]), t[2], math.floor(t[3]))
        local n = #way
        if n < 3 or way[n - 2] ~= math.floor(t[1]) or way[n] ~= math.floor(t[3]) then continue end
        local pepe = core.spawn_mob("pepe:pepe", from[1][1], from[1][2], from[1][3])
        local bruno = core.spawn_mob("bruno:bruno", f[1], f[2], f[3])
        if pepe == 0 or bruno == 0 then
            if pepe ~= 0 then core.mob_remove(pepe) end
            if bruno ~= 0 then core.mob_remove(bruno) end
            return false
        end
        local actors: { [string]: T.Actor } = {   -- the beats are as long as the sounds
            pepe = { id = pepe, name = "Pepe", colour = "255,150,70", voice = "pepe:pepe_talk", beat = 20, up = 1.1, face = F.new(pepe, "pepe"), lines = V.pepe },
            bruno = { id = bruno, name = "Bruno", colour = "120,190,255", voice = "bruno:bruno_talk", beat = 37, up = 1.6, face = F.new(bruno, "bruno"), lines = V.bruno },
        }
        core.mob_act(pepe, "", "incontro:bomb")
        -- Seen and heard first: a rift tears open where they will appear, and
        -- they wait out of sight under the ground until it is wide; then
        -- they step out of it in the smoke of one of Pepe's bombs, and a line
        -- says so -- nobody stands waiting for a scene, and two boys walking
        -- up from behind went unnoticed. It is the bang the player asks about
        -- ("Che cos'era quel botto?").
        for _, id in { pepe, bruno } do
            local mx, my, mz = core.mob_pos(id)
            if mx then core.mob_place(id, mx, my - 60, mz) end
        end
        local rx, ry, rz = (from[1][1] + f[1]) / 2, math.min(from[1][2], f[2]) + RIFT, (from[1][3] + f[3]) / 2
        pairs_of[player] = { actors = actors, state = "arriving", since = now, rift = rift_open(rx, ry, rz), from = from, to = to }
        return true
    end
    return false
end

-- Which way from the player they are, one long, and how far.
local function apart(player: number, p: Pair): (number, number, number)
    local x, _, z = core.player_pos(player)
    local ax, _, az = core.mob_pos(p.actors.pepe.id)
    local bx, _, bz = core.mob_pos(p.actors.bruno.id)
    if x == nil or ax == nil or bx == nil then return 1, 0, math.huge end
    local dx, dz = (ax + bx) / 2 - x, (az + bz) / 2 - z
    local far = math.max(math.sqrt(dx * dx + dz * dz), 0.01)
    return dx / far, dz / far, far
end

-- Off through a rift Bruno opens a few steps beyond them, away from the
-- player; or, with no room there, right where they stand.
local function go(player: number)
    local p = pairs_of[player]
    if p == nil then return end
    p.state, p.since = "going", now
    for _, a in p.actors do F.feel(a.face, "plain", 0) end
    local x, y, z = core.player_pos(player)
    local _, _, far = apart(player, p)
    local dx, dz = apart(player, p)
    if x and far < math.huge then
        for _, step in { 3, 2.5, 2, 1.5 } do
            local to = places(x, y, z, dx, dz, far + step)
            if to then
                p.rift = rift_open((to[1][1] + to[2][1]) / 2, math.min(to[1][2], to[2][2]) + RIFT, (to[1][3] + to[2][3]) / 2)
                return walk(p.actors, to)
            end
        end
    end
    local ax, ay, az = core.mob_pos(p.actors.pepe.id)
    local bx, by, bz = core.mob_pos(p.actors.bruno.id)
    if ax and bx then p.rift = rift_open((ax + bx) / 2, math.min(ay, by) + RIFT, (az + bz) / 2) end
end

-- The bomb Pepe puts down in the scene, by the player it is played to: where it lies, lit.
local bombs: { [number]: { number } } = {}
local STEPS = require("@self/scene")({
    -- Down on his heels, the bomb still in his hand.
    kneel = function(s)
        core.mob_act(s.actors.pepe.id, "crouch_idle", "incontro:bomb")
    end,
    -- On the ground before him, between him and the player: fx.luau draws it and its fuse.
    put = function(s)
        local pepe = s.actors.pepe.id
        core.mob_act(pepe, "crouch_idle")
        local x, y, z = core.mob_pos(pepe)
        local px, _, pz = core.player_pos(s.player)
        if x == nil or px == nil then return end
        local d = math.max(math.sqrt((px - x) ^ 2 + (pz - z) ^ 2), 0.01)
        x, z = x + (px - x) / d * 0.45, z + (pz - z) / d * 0.45
        bombs[s.player] = { x, y, z }
        tell("bomb", x, y, z)
    end,
    stand = function(s)
        core.mob_act(s.actors.pepe.id, "")
    end,
    -- It goes off where it lies, and Pepe, too near, is left a little black (make_soot.py).
    boom = function(s)
        local pepe = s.actors.pepe.id
        local b = bombs[s.player]
        bombs[s.player] = nil
        if b == nil then
            local px, py, pz = core.mob_pos(pepe)
            if px == nil then return end
            b = { px, py, pz }
        end
        local x, y, z = b[1], b[2], b[3]
        tell("boom", x, y + 0.25, z)
        core.play_sound("incontro:puff", x, y + 0.25, z)
        core.mob_act(pepe, "")
        for n = 1, #SOOT + 1 do   -- it fades, a look every ten seconds, and is gone
            after((n - 1) * FADES, function()
                if core.mob_pos(pepe) then core.mob_wear(pepe, ON_SOOT, SOOT[n] or 0) end
            end)
        end
    end,
})

core.command("incontro", "-- the first meeting with Pepe and Bruno", "admin")
core.event.on("core:command", function(ev)
    if ev.name == "incontro" and not call(ev.player) then
        core.notice(ev.player, "Qui non c'è spazio per Pepe e Bruno.")
    end
end)
core.event.on("core:net_message", function(ev) T.heard(ev.player, ev.text) end)

-- Somebody close by has them, or is about to: they meet them there, together, and not a second pair of them after.
local function with_others(player: number): boolean
    local x, _, z = core.player_pos(player)
    if x == nil then return false end
    for q in pairs_of do
        local qx, _, qz = core.player_pos(q)
        if q ~= player and qx and (qx - x) ^ 2 + (qz - z) ^ 2 < 24 * 24 then return true end
    end
    return false
end

-- Those who have not met them yet, here long enough.
local HOME = core.room() == "" or core.room() == "sandbox"
local function wait_for_them()
    -- Kept for those not here now as well: out through a portal and back,
    -- the wait goes on from where it was.
    local still: { [number]: number } = table.clone(here)
    for _, player in core.players() do
        local t = here[player] or if core.storage_get(met(player)) == "" then 0 else -1
        if t >= 0 and pairs_of[player] == nil then
            t += 1
            if t >= AFTER and (with_others(player) or not call(player)) then t = AFTER - AGAIN end
        end
        still[player] = t
    end
    here = still
end

core.event.on("core:tick", function()
    now += 1
    if HOME then wait_for_them() end
    local faces: { F.Face } = {}
    for _, p in pairs_of do
        for _, a in p.actors do table.insert(faces, a.face) end
    end
    F.tick(faces)
    T.tick()
    for i = #later, 1, -1 do
        if now >= later[i].at then
            local fn = later[i].fn
            table.remove(later, i)
            fn()
        end
    end
    for i = #sunk, 1, -1 do
        if now >= sunk[i].at then
            core.mob_remove(sunk[i].id)
            table.remove(sunk, i)
        end
    end
    for player, p in table.clone(pairs_of) do
        local going, gone = false, core.player_pos(player) == nil
        for who, a in p.actors do
            local x, y, z = core.mob_pos(a.id)
            if x == nil then
                gone = true
            elseif core.mob_going(a.id) then
                going = true
                if now % PACE == 0 then core.play_sound(`{who}:step`, x, y, z) end
            end
        end
        if gone then
            remove(player)
        elseif p.state == "arriving" then
            if now - p.since >= OPENING and p.from and p.to then
                -- Out of the rift, in the smoke of the bang, and on to the player.
                for i, who in { "pepe", "bruno" } do
                    core.mob_place(p.actors[who].id, p.from[i][1], p.from[i][2], p.from[i][3])
                end
                local f = p.from
                local bx, by, bz = (f[1][1] + f[2][1]) / 2, math.min(f[1][2], f[2][2]) + 1, (f[1][3] + f[2][3]) / 2
                tell("puff", bx, by, bz)
                core.play_sound("incontro:puff", bx, by, bz)
                core.notice(player, "Un botto, qui vicino. E due voci che litigano.")
                walk(p.actors, p.to)
                local rift = p.rift
                if rift then after(OUT, function() rift_close(rift) end) end
                p.state, p.since, p.rift = "coming", now, nil
            end
        elseif p.state == "going" and (now - p.since > AWAY or (not going and now - p.since > 16)) then
            -- Into the rift: a burst where each goes, and it shuts behind them.
            for _, a in p.actors do
                local x, y, z = core.mob_pos(a.id)
                if x then tell("portal", x, y + 0.9, z) end
            end
            local rift = p.rift
            p.rift = nil
            if rift then after(IN, function() rift_close(rift) end) end
            remove(player)
        elseif p.state == "coming" then
            local dx, dz, far = apart(player, p)
            if far <= NEAR and not going then
                p.state = "talking"
                T.start(player, p.actors, STEPS, function(s, whole)
                    -- Met, to the end or left halfway; not by who went out of the game. By those who heard it with them, if to the end.
                    for _, q in T.with(s) do
                        if core.player_pos(q) == nil or q ~= player and not whole then continue end
                        core.storage_set(met(q), "1")
                        here[q] = -1
                    end
                    go(player)
                end)
            elseif now - p.since > COMING then
                here[player] = math.min(here[player] or -1, 0)   -- another twenty seconds
                go(player)
            elseif not going and now % 10 == 0 then   -- the player has walked on: after them
                local x, y, z = core.player_pos(player)
                local to = if x then places(x, y, z, dx, dz, TO) else nil
                if to then walk(p.actors, to) end
            end
        end
    end
end)
