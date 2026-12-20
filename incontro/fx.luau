--!strict
-- What is seen, on each player's machine, of a bomb that fails ("puff x y z"),
-- of Pepe's bomb put down lit ("bomb x y z", where it lies) and going off ("boom x y z"),
-- of somebody stepping into a rift ("portal x y z") and of the rifts Pepe and
-- Bruno come and go through: "rift_open id x y z size" tears one open, upright,
-- `size` half its height, and "rift_close id" shuts it. Over the mod's channel.
type Puff = { x: number, y: number, z: number, dx: number, dz: number, rise: number, size: number, grey: number, age: number, life: number }
type Flash = { x: number, y: number, z: number, kind: "puff" | "portal" | "open" | "shut" | "boom", size: number, age: number, life: number }
-- `age` seconds since it was torn open; `shut` seconds since it began to close, or nil.
type Rift = { x: number, y: number, z: number, size: number, age: number, shut: number? }
-- A mote of light the rift draws in, spiralling: from `far` away at `turn`, `up` over its middle.
type Mote = { rift: Rift, turn: number, spin: number, far: number, up: number, age: number, life: number }

local OPENING, CLOSING = 0.7, 0.8   -- seconds: the shader's t goes 0..0.5 and 0.5..1 in them
local LONGEST = 30                  -- seconds a rift stays if its close never comes
local R, G, B = 110, 200, 255       -- Bruno's portals: his colour

local puffs: { Puff } = {}
local bombs: { { x: number, y: number, z: number, age: number } } = {}
local BOMB = core.model_id("incontro:bomb_held")
local BOMB_UP, FUSE_UP = 0.28, 0.44  -- metres: the held model's fist above the ground with the ball on it, its fuse's end
local BOMB_LIFE = 10                 -- seconds one lies there if its boom never comes
local flashes: { Flash } = {}
local rifts: { [string]: Rift } = {}
local motes: { Mote } = {}

local function flash(x: number, y: number, z: number, kind: "puff" | "portal" | "open" | "shut" | "boom", size: number, life: number)
    table.insert(flashes, { x = x, y = y, z = z, kind = kind, size = size, age = 0, life = life })
end

local function smoke(x: number, y: number, z: number, n: number, spread: number)
    for _ = 1, n do
        table.insert(puffs, {
            x = x + (math.random() - 0.5) * 0.3, y = y + (math.random() - 0.5) * 0.3, z = z + (math.random() - 0.5) * 0.3,
            dx = (math.random() - 0.5) * spread, dz = (math.random() - 0.5) * spread, rise = 0.3 + math.random() * 0.5,
            size = 0.2 + math.random() * 0.2, grey = 45 + math.random(60), age = 0, life = 1.2 + math.random(),
        })
    end
end

core.event.on("core:net_message", function(ev)
    local w = string.split(ev.text, "\t")
    local what = w[1]
    if what == "rift_close" then
        local r = rifts[w[2] or ""]
        if r and r.shut == nil then r.shut = 0 end
        return
    end
    if what == "rift_open" then
        local x, y, z, size = tonumber(w[3]) or 0, tonumber(w[4]) or 0, tonumber(w[5]) or 0, tonumber(w[6]) or 1.3
        rifts[w[2] or ""] = { x = x, y = y, z = z, size = size, age = 0 }
        return
    end
    if what ~= "puff" and what ~= "portal" and what ~= "bomb" and what ~= "boom" then return end
    local x, y, z = tonumber(w[2]) or 0, tonumber(w[3]) or 0, tonumber(w[4]) or 0
    if what == "bomb" then
        table.insert(bombs, { x = x, y = y, z = z, age = 0 })
    elseif what == "boom" then   -- the one that lay there gone, a bigger bang than a puff
        for i = #bombs, 1, -1 do
            local b = bombs[i]
            if (b.x - x) ^ 2 + (b.z - z) ^ 2 < 1 then table.remove(bombs, i) end
        end
        flash(x, y, z, "puff", 1.5, 0.45)
        flash(x, y - 0.2, z, "boom", 1.8, 0.5)
        smoke(x, y, z, 30, 1.4)
    elseif what == "portal" then
        flash(x, y, z, "portal", 1, 0.6)
    else
        flash(x, y, z, "puff", 0.8, 0.35)
        smoke(x, y, z, 14, 0.9)
    end
end)

-- How far through the shader's life a rift is: 0..0.5 opening, 0.5 open, ..1 shut.
local function rift_t(r: Rift): number
    if r.shut then return 0.5 + 0.5 * math.min(r.shut / CLOSING, 1) end
    return 0.5 * math.min(r.age / OPENING, 1)
end

core.event.on("core:tick", function(ev)
    local dt = ev.dt
    for i = #puffs, 1, -1 do
        local p = puffs[i]
        p.age += dt
        p.x, p.y, p.z = p.x + p.dx * dt, p.y + p.rise * dt, p.z + p.dz * dt
        if p.age >= p.life then table.remove(puffs, i) end
    end
    for i = #bombs, 1, -1 do
        bombs[i].age += dt
        if bombs[i].age >= BOMB_LIFE then table.remove(bombs, i) end
    end
    for i = #flashes, 1, -1 do
        flashes[i].age += dt
        if flashes[i].age >= flashes[i].life then table.remove(flashes, i) end
    end
    for id, r in rifts do
        local was = r.age
        r.age += dt
        if r.shut then r.shut += dt elseif r.age > LONGEST then r.shut = 0 end
        -- Torn wide: a shock wave on the ground and sparks thrown off.
        if was < OPENING * 0.75 and r.age >= OPENING * 0.75 then
            flash(r.x, r.y - r.size + 0.05, r.z, "open", r.size * 2.6, 0.9)
        end
        if r.shut and r.shut - dt < CLOSING * 0.9 and r.shut >= CLOSING * 0.9 then
            flash(r.x, r.y - r.size + 0.05, r.z, "shut", r.size * 1.8, 0.7)
        end
        if r.shut and r.shut >= CLOSING then
            rifts[id] = nil
        elseif r.shut == nil and r.age > OPENING * 0.5 then
            -- Open, it draws the air in: motes from round about.
            for _ = 1, if math.random() < dt * 30 then 1 else 0 do
                table.insert(motes, {
                    rift = r, turn = math.random() * math.pi * 2, spin = (if math.random() < 0.5 then -1 else 1) * (1.5 + math.random() * 2),
                    far = r.size * (1.4 + math.random() * 1.4), up = (math.random() - 0.5) * r.size * 1.6,
                    age = 0, life = 0.9 + math.random() * 0.7,
                })
            end
        end
    end
    for i = #motes, 1, -1 do
        local m = motes[i]
        m.age += dt
        m.turn += m.spin * dt * (1 + m.age / m.life * 3)
        if m.age >= m.life or m.rift.shut then table.remove(motes, i) end
    end
end)

core.render.pass("incontro:fx", 40, function()
    for _, r in rifts do
        local t = rift_t(r)
        local open = if r.shut then 1 - math.min(r.shut / CLOSING, 1) else math.min(r.age / OPENING, 1)
        -- Its light on what is round it, then the door itself, then a little
        -- bloom over its middle: added light, where the door is mixed.
        core.render.fx("glow", r.x, r.y, r.z, r.size * 2.2, R, G, B, math.floor(110 * open), 0)
        core.render.fx("rift", r.x, r.y, r.z, r.size, R, G, B, 255, t)
        core.render.fx("glow", r.x, r.y, r.z, r.size * 0.7, 200, 170, 255, math.floor(70 * open), 0)
    end
    for _, m in motes do
        local k = m.age / m.life
        local far = m.far * (1 - k) ^ 1.6
        local r = m.rift
        local x, y, z = r.x + math.cos(m.turn) * far, r.y + m.up * (1 - k), r.z + math.sin(m.turn) * far
        core.render.fx("glow", x, y, z, 0.05 + 0.07 * (1 - k), 170, 225, 255, math.floor(255 * math.min(k * 4, 1)), 0)
    end
    for _, f in flashes do
        local k = f.age / f.life
        if f.kind == "portal" then   -- somebody gone into a rift: a burst, and a streak up
            core.render.fx("glow", f.x, f.y, f.z, 1.1, 170, 225, 255, 255, k)
            core.render.fx("sparks", f.x, f.y, f.z, 0.9, R, G, B, 255, k)
            core.render.fx("streak", f.x, f.y - 0.9, f.z, 0.12, 220, 240, 255, 255, k, f.x, f.y + 1.6, f.z)
        elseif f.kind == "open" then
            core.render.fx("ring", f.x, f.y, f.z, f.size, R, G, B, 255, k)
            core.render.fx("sparks", f.x, f.y + f.size * 0.38, f.z, f.size * 0.6, 180, 230, 255, 255, k)
        elseif f.kind == "boom" then   -- a shock wave along the ground
            core.render.fx("ring", f.x, f.y, f.z, f.size, 255, 160, 70, 255, k)
        elseif f.kind == "shut" then
            core.render.fx("ring", f.x, f.y, f.z, f.size, 160, 120, 255, 255, k)
            core.render.fx("sparks", f.x, f.y + f.size * 0.55, f.z, f.size * 0.5, 220, 240, 255, 255, k)
        else
            core.render.fx("glow", f.x, f.y, f.z, f.size, 255, 190, 90, 255, k)
            core.render.fx("sparks", f.x, f.y, f.z, f.size, 255, 170, 60, 255, k)
        end
    end
    for _, b in bombs do   -- lying there, its fuse spitting
        if BOMB ~= 0 then core.render.model(BOMB, b.x, b.y + BOMB_UP, b.z, 0, 1) end
        local t = (b.age * 4) % 1
        core.render.fx("sparks", b.x, b.y + FUSE_UP, b.z, 0.12, 255, 200, 90, 255, t)
        core.render.fx("glow", b.x, b.y + FUSE_UP, b.z, 0.18 + 0.05 * math.sin(b.age * 23), 255, 170, 60, 200, 0)
    end
    for _, p in puffs do
        local k = p.age / p.life
        core.render.fx("smoke", p.x, p.y, p.z, p.size * (1 + k * 1.5), p.grey, p.grey, p.grey + 4, 220, k)
    end
end)

return nil
