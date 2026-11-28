--!strict
-- mossling: an example creature, the starting point for your own.
--
-- A model (make_mossling.py: front +Y, feet at 0, clips idle, walk, run,
-- attack and death) and a kind of creature: the engine spawns it, walks it,
-- fights with it and plays its clips by name. "melee" comes out in the dark
-- (light 7 or less) near players and closes in to strike; "archer" shoots;
-- "pet" comes out by day and can be tamed; "worker" is spawned and driven by
-- its mod. docs/MODDING.md, "Creatures", has them all.
local MODEL = core.register_model("mossling:mossling", "mossling.gltf")

--                name                 model  hp  speed fight    dmg reach every
core.register_mob("mossling:mossling", MODEL, 8, 2.0, "melee", 1, 1.4, 1.2)

-- What it leaves when it dies: a stick, now and then.
core.mob_drop("mossling:mossling", "timber:stick", 1)

-- /mossling puts one in front of you, to look at it without waiting for night.
core.command("mossling", "-- a mossling in front of you", "admin")
core.event.on("core:command", function(ev)
    if ev.name ~= "mossling" then return end
    local x, y, z = core.player_pos(ev.player)
    local lx, _, lz = core.player_look(ev.player)
    if x == nil or lx == nil then return end
    core.spawn_mob("mossling:mossling", x + lx * 3, y, z + lz * 3)
end)
