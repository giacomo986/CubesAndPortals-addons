--!strict
-- What each player sees of the breach Vela's scream tears in the sky:
-- "open id x y z ex ey ez" from the server puts it there, its middle at x y z
-- and facing ex ey ez, and timeline.luau says the rest. Over the mod's channel.
-- After them, "out" for the breach she leaves by (or "hall", for one in the
-- backrooms' great hall), and then its hole's size, how far round it the ship
-- is cut and how deep.
local T = require("./timeline")

type Breach = { x: number, y: number, z: number, ex: number, ey: number, ez: number, age: number, out: boolean,
                size: number }
local breaches: { [string]: Breach } = {}
local R, G, B = T.COLOUR[1], T.COLOUR[2], T.COLOUR[3]

-- The camera close on Vela at the stern ("shot x y z vx vz yaw", twenty times a
-- second): beside her, a little ahead, looking at her as she points the way.
-- Carried on between two lines at the ship's speed, so it does not stutter.
type Shot = { x: number, y: number, z: number, vx: number, vz: number, yaw: number }
local shot: Shot? = nil
-- The rope Vela swings on ("rope x y z x2 y2 z2": from the yard to her hand,
-- "rope_off"), and the dust where she lands ("dust x y z").
local rope: { number }? = nil
type Puff = { x: number, y: number, z: number, dx: number, dz: number, size: number, age: number, life: number }
local puffs: { Puff } = {}
-- The world giving way round the player as Vela carries them off ("flash x y z":
-- a point just ahead of their eye): white, and gone.
local flash: { x: number, y: number, z: number, age: number }? = nil
local FLASH_FOR = 1.6

-- The breach's light filling the backrooms' great hall ("sight amount
-- seconds"): the player sees in its dark at least this much (core.night_sight),
-- got to over that many seconds. Her ship and Vela hang in mid-air there, out
-- of reach of its lamps.
local sight, sight_to, sight_rate = 0, 0, 0

-- The Morsalto's guns ("cannon x y z x2 y2 z2": from a gunport to what it
-- hits): crystal powder, the flash blue, the ball a streak, smoke both ends.
type Bang = { x: number, y: number, z: number, x2: number, y2: number, z2: number, age: number }
local bangs: { Bang } = {}
local FLY, BANG_FOR = 0.22, 1.1   -- seconds the ball takes, and the whole of it
-- A creature her scream holds still ("frost x y z", each second it lasts):
-- a cold glow round it and sparks, for a little over the second.
local frosts: { { x: number, y: number, z: number, age: number } } = {}
local FROST_FOR = 1.2

local SIDE, AHEAD, UP, AIM = 3.4, 2.0, 0.9, 1.25   -- metres from her feet; AIM: the height looked at

core.event.on("core:net_message", function(ev)
    local w = string.split(ev.text, "\t")
    if w[1] == "rope" and #w >= 7 then
        rope = { tonumber(w[2]) or 0, tonumber(w[3]) or 0, tonumber(w[4]) or 0, tonumber(w[5]) or 0, tonumber(w[6]) or 0, tonumber(w[7]) or 0 }
        return
    elseif w[1] == "rope_off" then
        rope = nil
        return
    elseif w[1] == "flash" and #w >= 4 then
        flash = { x = tonumber(w[2]) or 0, y = tonumber(w[3]) or 0, z = tonumber(w[4]) or 0, age = 0 }
        return
    elseif w[1] == "sight" then
        sight_to = math.clamp(tonumber(w[2]) or 0, 0, 1)
        local secs = tonumber(w[3] or "") or 0
        sight_rate = if secs > 0 then math.abs(sight_to - sight) / secs else math.huge
        return
    elseif w[1] == "frost" and #w >= 4 then
        table.insert(frosts, { x = tonumber(w[2]) or 0, y = tonumber(w[3]) or 0, z = tonumber(w[4]) or 0, age = 0 })
        return
    elseif w[1] == "cannon" and #w >= 7 then
        local n = {}
        for i = 2, 7 do n[i - 1] = tonumber(w[i]) or 0 end
        table.insert(bangs, { x = n[1], y = n[2], z = n[3], x2 = n[4], y2 = n[5], z2 = n[6], age = 0 })
        return
    elseif w[1] == "dust" and #w >= 4 then
        local x, y, z = tonumber(w[2]) or 0, tonumber(w[3]) or 0, tonumber(w[4]) or 0
        for n = 1, 12 do
            local a = n / 12 * math.pi * 2
            table.insert(puffs, { x = x, y = y + 0.1, z = z, dx = math.cos(a) * 1.6, dz = math.sin(a) * 1.6,
                                  size = 0.25 + math.random() * 0.15, age = 0, life = 0.8 + math.random() * 0.5 })
        end
        return
    end
    if w[1] == "shot" and #w >= 7 then
        shot = { x = tonumber(w[2]) or 0, y = tonumber(w[3]) or 0, z = tonumber(w[4]) or 0,
                 vx = tonumber(w[5]) or 0, vz = tonumber(w[6]) or 0, yaw = tonumber(w[7]) or 0 }
        return
    elseif w[1] == "eye" then
        shot = nil
        core.fixed_view(0, 0, 0, 0)
        return
    end
    if w[1] == "open" and #w >= 8 then
        breaches[w[2]] = {
            x = tonumber(w[3]) or 0, y = tonumber(w[4]) or 0, z = tonumber(w[5]) or 0,
            ex = tonumber(w[6]) or 0, ey = tonumber(w[7]) or 0, ez = tonumber(w[8]) or 0, age = 0, out = w[9] == "out",
            size = tonumber(w[10] or "") or T.SIZE,
        }
        -- The ship is cut where it passes: not yet out of the other world, or
        -- already in it. Coming out, that is behind the breach; going, beyond it.
        local b = breaches[w[2]]
        local k = if b.out then 1 else -1
        local C = T.COLOUR
        core.render.slice(tonumber(w[2]) or 0, b.x, b.y, b.z, k * (b.ex - b.x), k * (b.ey - b.y), k * (b.ez - b.z),
            tonumber(w[11] or "") or T.SIZE, C[1], C[2], C[3],
            tonumber(w[12] or "") or (if b.out then 200 else 0))   -- what went in stays gone
    elseif w[1] == "stop" then
        breaches[w[2] or ""] = nil
        core.render.slice(tonumber(w[2]) or 0)
    end
end)

core.event.on("core:tick", function(ev)
    if sight ~= sight_to then
        local step = sight_rate * ev.dt
        sight = if math.abs(sight_to - sight) <= step then sight_to else sight + math.sign(sight_to - sight) * step
        core.night_sight(sight)
    end
    local s = shot
    if s then
        s.x += s.vx * ev.dt
        s.z += s.vz * ev.dt
        local fx, fz = math.sin(s.yaw), -math.cos(s.yaw)   -- her ahead
        local rx, rz = math.cos(s.yaw), math.sin(s.yaw)    -- her right
        local cx, cy, cz = s.x + rx * SIDE + fx * AHEAD, s.y + AIM + UP, s.z + rz * SIDE + fz * AHEAD
        local lx, ly, lz = s.x - cx, s.y + AIM - cy, s.z - cz
        local far = math.sqrt(lx * lx + ly * ly + lz * lz)
        local yaw = math.deg(math.atan2(lx, -lz))
        local pitch = math.clamp(math.deg(math.asin(-ly / far)), 10, 89)
        core.fixed_view(s.x, s.y + AIM, s.z, far, yaw, pitch, 45, 0)
    end
    for i = #frosts, 1, -1 do
        frosts[i].age += ev.dt
        if frosts[i].age >= FROST_FOR then table.remove(frosts, i) end
    end
    for i = #bangs, 1, -1 do
        local b = bangs[i]
        local was = b.age
        b.age += ev.dt
        if was < FLY and b.age >= FLY then   -- where it lands, a burst of smoke
            for n = 1, 8 do
                local a = n / 8 * math.pi * 2
                table.insert(puffs, { x = b.x2, y = b.y2 - 0.8, z = b.z2, dx = math.cos(a) * 2.2, dz = math.sin(a) * 2.2,
                                      size = 0.4 + math.random() * 0.3, age = 0, life = 0.7 + math.random() * 0.5 })
            end
        end
        if b.age >= BANG_FOR then table.remove(bangs, i) end
    end
    for i = #puffs, 1, -1 do
        local p = puffs[i]
        p.age += ev.dt
        p.x += p.dx * ev.dt * (1 - p.age / p.life)
        p.z += p.dz * ev.dt * (1 - p.age / p.life)
        p.y += 0.3 * ev.dt
        if p.age >= p.life then table.remove(puffs, i) end
    end
    local f = flash
    if f then
        f.age += ev.dt
        if f.age >= FLASH_FOR then flash = nil else core.sky_flash(1 - f.age / FLASH_FOR) end
    end
    for id, b in breaches do
        b.age += ev.dt
        if b.age > (if b.out then T.OUT_SHUT - T.OUT_OPEN else T.SHUT_TO) + 0.5 then
            breaches[id] = nil
            core.render.slice(tonumber(id) or 0)
        end
    end
end)

core.render.pass("incontro_vela:fx", 40, function()
    local r = rope
    if r then   -- a line of little boxes, sagging a little
        local dx, dy, dz = r[4] - r[1], r[5] - r[2], r[6] - r[3]
        local n = math.clamp(math.floor(math.sqrt(dx * dx + dy * dy + dz * dz) / 0.12), 2, 200)
        for i = 0, n do
            local k = i / n
            local sag = math.sin(k * math.pi) * 0.4
            core.render.box(r[1] + dx * k, r[2] + dy * k - sag, r[3] + dz * k, 0.07, 0.07, 0.07, 150, 120, 80, 255)
        end
    end
    for _, p in puffs do
        local k = p.age / p.life
        core.render.fx("smoke", p.x, p.y, p.z, p.size * (1 + k * 1.5), 150, 140, 120, 200, k)
    end
    for _, f in frosts do
        local k = f.age / FROST_FOR
        local fade = math.min(k / 0.15, 1) * math.min((1 - k) / 0.15, 1)
        core.render.fx("glow", f.x, f.y + 1, f.z, 1.6, R, G, B, math.floor(150 * fade), 0)
        core.render.fx("sparks", f.x, f.y + 1, f.z, 1.2, 200, 245, 255, math.floor(255 * fade), k)
    end
    for _, b in bangs do
        local k = b.age
        if k < 0.3 then   -- the muzzle: blue, and gone
            core.render.fx("glow", b.x, b.y, b.z, 2.6, 110, 190, 255, math.floor(255 * (1 - k / 0.3)), 0)
        end
        core.render.fx("smoke", b.x, b.y, b.z, 0.8 + k * 1.6, 170, 175, 190, math.floor(200 * (1 - k / BANG_FOR)), k / BANG_FOR)
        if k < FLY then
            local q = k / FLY
            local x, y, z = b.x + (b.x2 - b.x) * q, b.y + (b.y2 - b.y) * q, b.z + (b.z2 - b.z) * q
            core.render.fx("glow", x, y, z, 0.9, 200, 235, 255, 255, 0)
            core.render.box(x, y, z, 0.22, 0.22, 0.22, 30, 30, 34, 255)
        elseif k < FLY + 0.5 then
            local q = (k - FLY) / 0.5
            core.render.fx("glow", b.x2, b.y2, b.z2, 1.5 + 2.5 * q, 120, 200, 255, math.floor(255 * (1 - q)), 0)
        end
    end
    local f = flash
    if f then   -- up fast, held, and off
        local k = f.age / FLASH_FOR
        local a = math.clamp(k / 0.12, 0, 1) * (1 - math.clamp((k - 0.45) / 0.55, 0, 1))
        core.render.fx("glow", f.x, f.y, f.z, 6, 235, 255, 250, math.floor(255 * a), 0)
        core.render.fx("glow", f.x, f.y, f.z, 2.5, 255, 255, 255, math.floor(255 * a), 0)
    end
    for _, b in breaches do
        local t = if b.out then T.breach_out(b.age) else T.breach(b.age)
        local tear = if b.out then T.OUT_FLASH - T.OUT_OPEN else T.TEAR
        -- Its light on the sky round it: faint while it is only a glimpse,
        -- strong once open, and a burst as she comes through.
        local open = math.clamp((t - 0.12) / 0.2, 0, 1) * (1 - math.clamp((t - 0.8) / 0.15, 0, 1))
        local glimpse = math.clamp(t / 0.14, 0, 1) * 0.35
        local burst = math.exp(-((b.age - tear) / 0.35) ^ 2)
        core.render.fx("glow", b.x, b.y, b.z, b.size * 2.2, R, G, B, math.floor(255 * math.min(glimpse + 0.5 * open, 1)), 0)
        core.render.fx("breach", b.x, b.y, b.z, b.size, R, G, B, 255, t, b.ex, b.ey, b.ez)
        if burst > 0.01 then
            core.render.fx("glow", b.x, b.y, b.z, b.size * 1.5, 230, 255, 250, math.floor(190 * burst), 0)
        end
        -- The fabric trembling under the scream: sparks off the rim, more as it rises.
        local from = if b.out then 0 else T.TURN_FROM
        if b.age > from and b.age < tear + 1 then
            local k = math.clamp((b.age - from) / (tear - from), 0, 1)
            local spin = b.age * 1.7
            for n = 0, 3 do
                local a = spin + n * math.pi / 2
                -- A point on the rim: across the plane that faces ex, ey, ez.
                local nx, nz = b.ex - b.x, b.ez - b.z
                local l = math.max(math.sqrt(nx * nx + nz * nz), 0.001)
                local rx, rz = -nz / l, nx / l
                local px = b.x + rx * math.cos(a) * b.size
                local py = b.y + math.sin(a) * b.size
                local pz = b.z + rz * math.cos(a) * b.size
                core.render.fx("sparks", px, py, pz, (1.5 + 2 * k) * math.min(b.size / T.SIZE * 2, 1), R, G, B, 255, (b.age * 2 + n * 0.25) % 1)
            end
        end
    end
end)

return nil
