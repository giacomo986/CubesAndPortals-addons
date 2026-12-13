--!strict
-- morte: Death, a skeleton in a hooded black robe, who makes the pacts. A prototype to look at it by.
--
-- The model (make_morte.py) has the robot's clips and "death". A "worker": the
-- engine walks it where this file says. /morte puts it down ahead of
-- whoever calls; it walks up, stops, says its line and keeps
-- looking at them. Called again, it starts over; it stays until the world
-- goes.
local MODEL = core.register_model("morte:morte", "morte.gltf")
--                 name         model  hp  speed fight
core.register_mob("morte:morte", MODEL, 20, 2.0, "worker", 0)

local LINE = "La Morte: Ogni patto ha un prezzo."
local FROM, TO = 7, 2.5   -- how far ahead it appears, and how near it stops

type Morte = { id: number, arrived: boolean }
local called: { [number]: Morte } = {}   -- by the player who called it

local function put(player: number, x: number, y: number, z: number): number
    local old = called[player]
    if old then core.mob_remove(old.id) end
    called[player] = nil
    local id = core.spawn_mob("morte:morte", x, y, z)
    if id == 0 then return 0 end
    called[player] = { id = id, arrived = false }
    return id
end

core.command("morte", "-- Morte walks up to you", "admin")
core.event.on("core:command", function(ev)
    if ev.name ~= "morte" then return end
    local x, y, z = core.player_pos(ev.player)
    local lx, _, lz = core.player_look(ev.player)
    if x == nil or lx == nil then return end
    local flat = math.max(math.sqrt(lx * lx + lz * lz), 0.01)
    lx, lz = lx / flat, lz / flat
    local id = put(ev.player, x + lx * FROM, y, z + lz * FROM)
    if id == 0 then return end
    core.mob_goto(id, math.floor(x + lx * TO), math.floor(y + 0.01), math.floor(z + lz * TO))
end)

-- The statuette does the same on the block it is used on; it is not spent.
core.register_item("morte:statuette", 1)
core.register_model("morte:statuette_held", "statuette_held.gltf")
core.event.on("core:used", function(ev)
    if ev.cancel or ev.held ~= "morte:statuette" then return end
    ev.cancel = true
    for y = ev.y + 1, ev.y + 2 do
        if core.node_solid(core.get_block(ev.x, y, ev.z)) then return end
    end
    put(ev.player, ev.x + 0.5, ev.y + 1, ev.z + 0.5)
end)

local tick = 0
core.event.on("core:tick", function()
    tick += 1
    if tick % 10 ~= 0 then return end   -- twice a second is enough to turn a head
    for player, morte in called do
        local x, _, z = core.player_pos(player)
        if core.mob_pos(morte.id) == nil then
            called[player] = nil
        elseif x ~= nil and not core.mob_going(morte.id) then
            core.mob_face(morte.id, x, z)
            if not morte.arrived then
                morte.arrived = true
                core.notice(player, LINE)
            end
        end
    end
end)
