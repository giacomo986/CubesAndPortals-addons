--!strict
-- fountain: an example sound, the starting point for your own.
--
-- A sound is an .ogg beside this file, named "<mod>:<file>": water.ogg is
-- "fountain:water". core.play_sound plays one once at a place; core.sound_loop
-- keeps one going round until it is stopped -- heard by whoever is within its
-- range, players who come later too, and through portals. A loop is not kept
-- in the world file, so the fountains are (core.storage) and their water is
-- started again when the server starts.
local FOUNTAIN = core.register_node("fountain:fountain", 150, 150, 160, true, 0)
core.node_box(FOUNTAIN, 0.0, 0.0, 0.0, 1.0, 0.25, 1.0)     -- the floor of the basin
core.node_box(FOUNTAIN, 0.0, 0.25, 0.0, 1.0, 0.6, 0.12)    -- its four walls
core.node_box(FOUNTAIN, 0.0, 0.25, 0.88, 1.0, 0.6, 1.0)
core.node_box(FOUNTAIN, 0.0, 0.25, 0.12, 0.12, 0.6, 0.88)
core.node_box(FOUNTAIN, 0.88, 0.25, 0.12, 1.0, 0.6, 0.88)
core.node_box(FOUNTAIN, 0.42, 0.25, 0.42, 0.58, 0.9, 0.58)  -- the spout
core.recipe_shaped("fountain:fountain", 1, "core:stone - core:stone", "core:stone core:stone core:stone")

local places: { [string]: boolean } = {}   -- "x y z" of every fountain
local loops: { [string]: number } = {}     -- "x y z" -> its loop's id, once going

local function key(x: number, y: number, z: number): string
    return `{x} {y} {z}`
end

local function start(x: number, y: number, z: number)
    places[key(x, y, z)] = true
    local id = core.sound_loop("fountain:water", x + 0.5, y + 0.5, z + 0.5, 12, 0.6)
    if id ~= 0 then loops[key(x, y, z)] = id end
end

local function save()
    local list = {}
    for k in places do table.insert(list, k) end
    core.storage_set("fountains", table.concat(list, ";"))
end

core.event.on("core:world_ready", function()
    for _, k in string.split(core.storage_get("fountains"), ";") do
        local w = string.split(k, " ")
        if #w == 3 then start(tonumber(w[1]) :: number, tonumber(w[2]) :: number, tonumber(w[3]) :: number) end
    end
end)

core.event.on("core:placed", function(ev)
    if ev.id ~= FOUNTAIN then return end
    start(ev.x, ev.y, ev.z)
    save()
end)

core.event.on("core:broken", function(ev)
    local k = key(ev.x, ev.y, ev.z)
    if not places[k] then return end
    local id = loops[k]
    if id ~= nil then core.sound_loop_stop(id) end
    places[k], loops[k] = nil, nil
    save()
end)
