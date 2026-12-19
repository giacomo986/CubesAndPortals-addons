--!strict
-- What each player sees of the breach Vela's scream tears in the sky:
-- "open id x y z ex ey ez" from the server puts it there, its middle at x y z
-- and facing ex ey ez, and timeline.luau says the rest. Over the mod's channel.
local T = require("./timeline")

type Breach = { x: number, y: number, z: number, ex: number, ey: number, ez: number, age: number }
local breaches: { [string]: Breach } = {}
local R, G, B = T.COLOUR[1], T.COLOUR[2], T.COLOUR[3]

-- The camera close on Vela at the stern ("shot x y z vx vz yaw", twenty times a
-- second): beside her, a little ahead, looking at her as she points the way.
-- Carried on between two lines at the ship's speed, so it does not stutter.
type Shot = { x: number, y: number, z: number, vx: number, vz: number, yaw: number }
local shot: Shot? = nil
local SIDE, AHEAD, UP, AIM = 2.2, 3.8, 0.9, 1.25   -- metres from her feet; AIM: the height looked at

core.event.on("core:net_message", function(ev)
    local w = string.split(ev.text, "\t")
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
            ex = tonumber(w[6]) or 0, ey = tonumber(w[7]) or 0, ez = tonumber(w[8]) or 0, age = 0,
        }
    elseif w[1] == "stop" then
        breaches[w[2] or ""] = nil
    end
end)

core.event.on("core:tick", function(ev)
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
    for id, b in breaches do
        b.age += ev.dt
        if b.age > T.SHUT_TO + 0.5 then breaches[id] = nil end
    end
end)

core.render.pass("incontro_vela:fx", 40, function()
    for _, b in breaches do
        local t = T.breach(b.age)
        -- Its light on the sky round it: faint while it is only a glimpse,
        -- strong once open, and a burst as she comes through.
        local open = math.clamp((t - 0.12) / 0.2, 0, 1) * (1 - math.clamp((t - 0.8) / 0.15, 0, 1))
        local glimpse = math.clamp(t / 0.14, 0, 1) * 0.35
        local burst = math.exp(-((b.age - T.TEAR) / 0.35) ^ 2)
        core.render.fx("glow", b.x, b.y, b.z, T.SIZE * 2.2, R, G, B, math.floor(255 * math.min(glimpse + 0.5 * open, 1)), 0)
        core.render.fx("breach", b.x, b.y, b.z, T.SIZE, R, G, B, 255, t, b.ex, b.ey, b.ez)
        if burst > 0.01 then
            core.render.fx("glow", b.x, b.y, b.z, T.SIZE * 1.5, 230, 255, 250, math.floor(190 * burst), 0)
        end
        -- The fabric trembling under the scream: sparks off the rim, more as it rises.
        if b.age > T.TURN_FROM and b.age < T.TEAR + 1 then
            local k = (b.age - T.TURN_FROM) / (T.TEAR - T.TURN_FROM)
            local spin = b.age * 1.7
            for n = 0, 3 do
                local a = spin + n * math.pi / 2
                -- A point on the rim: across the plane that faces ex, ey, ez.
                local nx, nz = b.ex - b.x, b.ez - b.z
                local l = math.max(math.sqrt(nx * nx + nz * nz), 0.001)
                local rx, rz = -nz / l, nx / l
                local px = b.x + rx * math.cos(a) * T.SIZE
                local py = b.y + math.sin(a) * T.SIZE
                local pz = b.z + rz * math.cos(a) * T.SIZE
                core.render.fx("sparks", px, py, pz, 1.5 + 2 * k, R, G, B, 255, (b.age * 2 + n * 0.25) % 1)
            end
        end
    end
end)

return nil
