--!strict
-- treasure: an example minigame, the starting point for your own.
--
-- What it shows: a command (core.command, answered on core:command), a block
-- of its own, the world's tick (core:tick, dt in seconds) for something that
-- goes on by itself, words on a player's screen (core.notice), a right click
-- on a block (core:used), and a prize (core.give_item).
local CHEST = core.register_node("treasure:chest", 200, 150, 40, true, 6)
core.node_box(CHEST, 0.1, 0.0, 0.1, 0.9, 0.7, 0.9)

type Hunt = { x: number, y: number, z: number, last: number, said: number }
local hunts: { [number]: Hunt } = {}   -- by player
local PRIZES = { "core:glass", "torches:torch", "timber:planks" }
-- A number that changes from one hunt to the next: the ticks seen so far (a
-- mod has no clock and no math.random seeded for it).
local ticks = 0

-- The top of the ground at x, z: the first solid cell from high up, or nil
-- where the column is not loaded yet.
local function ground(x: number, z: number): number?
    if not core.loaded(x, 30, z) then return nil end
    for y = core.world_height() - 1, 1, -1 do
        if core.get_block(x, y, z) ~= 0 then return y + 1 end
    end
    return nil
end

core.command("hunt", "-- hide a treasure near you, then find it", "player")
core.event.on("core:command", function(ev)
    if ev.name ~= "hunt" then return end
    local px, _, pz = core.player_pos(ev.player)
    if px == nil then return end
    -- Somewhere 20 to 40 blocks away, picked from the ticks and where the
    -- player stands.
    local seed = math.floor(math.abs(px * 31 + pz * 17) + ticks)
    local angle = (seed % 360) * math.pi / 180
    local dist = 20 + seed % 21
    local x, z = math.floor(px + math.cos(angle) * dist), math.floor(pz + math.sin(angle) * dist)
    local y = ground(x, z)
    if y == nil then
        core.notice(ev.player, "Too far into the unknown: try again")
        return
    end
    core.set_block(x, y, z, CHEST)
    hunts[ev.player] = { x = x, y = y, z = z, last = dist, said = 0 }
    core.notice(ev.player, `A treasure is hidden {dist} blocks from here. Warmer or colder?`)
end)

core.event.on("core:tick", function(ev)
    ticks += 1
    for p, h in hunts do
        h.said += ev.dt
        if h.said < 2 then continue end   -- a word every two seconds, not every tick
        h.said = 0
        local x, _, z = core.player_pos(p)
        if x == nil then
            hunts[p] = nil   -- they left
            continue
        end
        local d = math.sqrt((x - h.x) ^ 2 + (z - h.z) ^ 2)
        local word = if d < 4 then "Right here!" elseif d < h.last - 0.5 then "Warmer" elseif d > h.last + 0.5 then "Colder" else "..."
        core.notice(p, string.format("%s (%d)", word, math.floor(d)))
        h.last = d
    end
end)

core.event.on("core:used", function(ev)
    if ev.id ~= CHEST then return end
    ev.cancel = true
    core.set_block(ev.x, ev.y, ev.z, 0)
    for p, h in hunts do
        if h.x == ev.x and h.y == ev.y and h.z == ev.z then hunts[p] = nil end
    end
    local prize = PRIZES[(ev.x + ev.z) % #PRIZES + 1]
    core.give_item(ev.player, prize, 8)
    core.notice(ev.player, `Found it! 8 {prize}`)
    core.chat(0, `{core.player_name(ev.player)} found a treasure`)
end)
