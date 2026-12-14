--!strict
-- bruno: Bruno, Pepe's big friend, with a contraption on his left wrist. A prototype to look at him by.
--
-- The model (make_bruno.py) has the robot's clips and "death". A "worker": the
-- engine walks him where this file says. /bruno puts him down ahead of
-- whoever calls; he walks up, stops, says his line and keeps
-- looking at them. Called again, he starts over; he stays until the world
-- goes.
local MODEL = core.register_model("bruno:bruno", "bruno.gltf")
--                 name         model  hp  speed fight
core.register_mob("bruno:bruno", MODEL, 20, 2.0, "worker", 0)
core.mob_say_every("bruno:bruno", 2)   -- the sounds, his voice and his steps: pepe/make_sounds.py
local PACE = 9   -- ticks (20 a second) between two steps

-- His face (faces.luau): it changes, and the body has none of its own.
local F = require("@self/faces")
F.setup("bruno", { "scared", "angry" })

local LINE = "Bruno: Ti farai male, Pepe."
local FROM, TO = 7, 2.5   -- how far ahead he appears, and how near he stops

type Bruno = { id: number, arrived: boolean, face: F.Face }
local called: { [number]: Bruno } = {}   -- by the player who called him

local function put(player: number, x: number, y: number, z: number): number
    local old = called[player]
    if old then core.mob_remove(old.id) end
    called[player] = nil
    local id = core.spawn_mob("bruno:bruno", x, y, z)
    if id == 0 then return 0 end
    called[player] = { id = id, arrived = false, face = F.new(id) }
    return id
end

core.command("bruno", "[plain | happy | angry | scared | sad] -- Bruno walks up to you; with a look, he puts it on", "admin")
core.event.on("core:command", function(ev)
    if ev.name ~= "bruno" then return end
    local here = called[ev.player]
    if here and table.find(F.LOOKS, ev.args) then
        F.feel(here.face, ev.args, 0)
        return
    end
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
core.register_item("bruno:statuette", 1)
core.register_model("bruno:statuette_held", "statuette_held.gltf")
core.event.on("core:used", function(ev)
    if ev.cancel or ev.held ~= "bruno:statuette" then return end
    ev.cancel = true
    for y = ev.y + 1, ev.y + 2 do
        if core.node_solid(core.get_block(ev.x, y, ev.z)) then return end
    end
    put(ev.player, ev.x + 0.5, ev.y + 1, ev.z + 0.5)
end)

local tick = 0
core.event.on("core:tick", function()
    tick += 1
    local faces: { F.Face } = {}
    for _, bruno in called do table.insert(faces, bruno.face) end
    F.tick(faces)
    if tick % PACE == 0 then
        for _, bruno in called do
            local x, y, z = core.mob_pos(bruno.id)
            if x and core.mob_going(bruno.id) then core.play_sound("bruno:step", x, y, z) end
        end
    end
    if tick % 10 ~= 0 then return end   -- twice a second is enough to turn a head
    for player, bruno in called do
        local x, _, z = core.player_pos(player)
        local mx, my, mz = core.mob_pos(bruno.id)
        if mx == nil then
            called[player] = nil
        elseif x ~= nil and not core.mob_going(bruno.id) then
            core.mob_face(bruno.id, x, z)
            if not bruno.arrived then
                bruno.arrived = true
                core.notice(player, LINE)
                core.play_sound("bruno:bruno_talk", mx, my + 1.6, mz)
                F.talk(bruno.face, 37)   -- as long as the sound
                F.feel(bruno.face, "sad", 100)
            end
        end
    end
end)
