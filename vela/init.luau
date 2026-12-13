--!strict
-- vela: Captain Vela Morsalto, with an arm of brass and a leg of wood. A prototype to look at her by.
--
-- The model (make_vela.py) has the robot's clips and "death". A "worker": the
-- engine walks her where this file says. /vela puts her down ahead of
-- whoever calls; she walks up, stops, says her line and keeps
-- looking at them. Called again, she starts over; she stays until the world
-- goes.
local MODEL = core.register_model("vela:vela", "vela.gltf")
--                 name         model  hp  speed fight
core.register_mob("vela:vela", MODEL, 20, 2.0, "worker", 0)

local LINE = "Vela: Tu! Ti devo la vita."
local FROM, TO = 7, 2.5   -- how far ahead she appears, and how near she stops

type Vela = { id: number, arrived: boolean }
local called: { [number]: Vela } = {}   -- by the player who called her

local function put(player: number, x: number, y: number, z: number): number
    local old = called[player]
    if old then core.mob_remove(old.id) end
    called[player] = nil
    local id = core.spawn_mob("vela:vela", x, y, z)
    if id == 0 then return 0 end
    called[player] = { id = id, arrived = false }
    return id
end

core.command("vela", "-- Vela walks up to you", "admin")
core.event.on("core:command", function(ev)
    if ev.name ~= "vela" then return end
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
core.register_item("vela:statuette", 1)
core.register_model("vela:statuette_held", "statuette_held.gltf")
core.event.on("core:used", function(ev)
    if ev.cancel or ev.held ~= "vela:statuette" then return end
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
    for player, vela in called do
        local x, _, z = core.player_pos(player)
        if core.mob_pos(vela.id) == nil then
            called[player] = nil
        elseif x ~= nil and not core.mob_going(vela.id) then
            core.mob_face(vela.id, x, z)
            if not vela.arrived then
                vela.arrived = true
                core.notice(player, LINE)
            end
        end
    end
end)
