--!strict
-- What is seen of a bomb that fails and of a portal closing on somebody, on
-- each player's machine: "puff x y z" and "portal x y z" over the mod's channel.
type Puff = { x: number, y: number, z: number, dx: number, dz: number, rise: number, size: number, grey: number, age: number, life: number }
type Flash = { x: number, y: number, z: number, portal: boolean, age: number, life: number }
local puffs: { Puff } = {}
local flashes: { Flash } = {}

core.event.on("core:net_message", function(ev)
    local w = string.split(ev.text, "\t")
    if w[1] ~= "puff" and w[1] ~= "portal" then return end
    local x, y, z = tonumber(w[2]) or 0, tonumber(w[3]) or 0, tonumber(w[4]) or 0
    local portal = w[1] == "portal"
    table.insert(flashes, { x = x, y = y, z = z, portal = portal, age = 0, life = if portal then 0.9 else 0.35 })
    for _ = 1, if portal then 0 else 14 do
        table.insert(puffs, {
            x = x + (math.random() - 0.5) * 0.3, y = y + (math.random() - 0.5) * 0.3, z = z + (math.random() - 0.5) * 0.3,
            dx = (math.random() - 0.5) * 0.9, dz = (math.random() - 0.5) * 0.9, rise = 0.3 + math.random() * 0.5,
            size = 0.2 + math.random() * 0.2, grey = 45 + math.random(60), age = 0, life = 1.2 + math.random(),
        })
    end
end)

core.event.on("core:tick", function(ev)
    for i = #puffs, 1, -1 do
        local p = puffs[i]
        p.age += ev.dt
        p.x, p.y, p.z = p.x + p.dx * ev.dt, p.y + p.rise * ev.dt, p.z + p.dz * ev.dt
        if p.age >= p.life then table.remove(puffs, i) end
    end
    for i = #flashes, 1, -1 do
        flashes[i].age += ev.dt
        if flashes[i].age >= flashes[i].life then table.remove(flashes, i) end
    end
end)

core.render.pass("incontro:fx", 40, function()
    for _, f in flashes do
        local k = f.age / f.life
        if f.portal then
            core.render.fx("vortex", f.x, f.y, f.z, 1.3, 90, 190, 255, 255, k)
            core.render.fx("glow", f.x, f.y, f.z, 1.0, 120, 210, 255, 160, k)
        else
            core.render.fx("glow", f.x, f.y, f.z, 0.8, 255, 190, 90, 255, k)
            core.render.fx("sparks", f.x, f.y, f.z, 0.8, 255, 170, 60, 255, k)
        end
    end
    for _, p in puffs do
        local k = p.age / p.life
        core.render.fx("smoke", p.x, p.y, p.z, p.size * (1 + k * 1.5), p.grey, p.grey, p.grey + 4, 220, k)
    end
end)

return nil
