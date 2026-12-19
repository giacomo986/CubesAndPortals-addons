--!strict
-- incontro_vela: the first time a player meets Captain Vela (docs/STORY.md in
-- the game), as Giacomo told it on 2026-12-19. A whistle, far off, grows and
-- grows and turns into Vela's scream: the scream wears thin the fabric between
-- the worlds so that a whole ship can come through. A breach shows in the sky,
-- tears open at the top of it, and the Morsalto sails out, Vela at the stern
-- with her brass arm out ahead and her cutlass drawn, showing the way. The ship stops over the
-- player, side on, and after a while sails off. Only the arrival, so far:
-- /incontro_vela plays it, ahead of where one looks.
--
-- The timing is timeline.luau's; the breach in the sky is the player's machine's
-- (fx.luau); the sounds are make_sounds.py's.
if core.side() == "client" then
    require("@self/fx")
    return
end

core.net.open()
local T = require("@self/timeline")
local F = require("@self/faces")
F.borrow("vela", { "angry", "angry", "scared" })
local HULL, RIG = core.model_id("morsalto:hull"), core.model_id("morsalto:rig")
local THING = "incontro_vela:ship"
core.ecs.component(THING, { "part" })
core.register_item("incontro_vela:sabre", 1)   -- drawn in her brass fist: make_sabre.py
core.register_model("incontro_vela:sabre_held", "sabre_held.gltf")

local AHEAD, ASIDE, HIGH = 50, -10, 7    -- nodes from the player: where the breach is, and her keel over them
local MIDDLE = 6                         -- the breach's middle over her keel: masts and all go through
local COME_TO = { 20, 8 }                -- she comes out heading for here: ahead of the player, to their right
local TURN = 0.6                         -- of the way from there to side on, as she stops (1 is fully)
local STERN = { 1.7, 8.25, -12.9 }       -- where Vela stands: up on the rail at the stern, over the cabin (make_morsalto.py)
local LENGTH = 13                        -- from her keel's middle to beyond the bow
local RANGE = 170                        -- nodes the whistle and the scream carry

type Arrival = {
    player: number, at: number,                     -- ticks since it began
    c: { number }, u: { number },                   -- the breach's middle, and the way she comes out of it (flat, one long)
    x: number, y: number, z: number, yaw: number,   -- her keel
    yaw0: number, yaw1: number, speed: number,
    ship: number?, rig: number?, vela: number?, face: F.Face?,
    sibilo: number, urlo: number, breach: number,
    shot: boolean,                                   -- the player's camera is on Vela
}
local arrivals: { [number]: Arrival } = {}   -- by the player it is for
local breaches = 0

local function ease(k: number): number
    k = math.clamp(k, 0, 1)
    return k * k * (3 - 2 * k)
end

local function yaw_of(dx: number, dz: number): number   -- a body's yaw: 0 towards -z
    return math.atan2(dx, -dz)
end

local function wrap(a: number): number
    return math.atan2(math.sin(a), math.cos(a))
end

local function thing(model: number, x: number, y: number, z: number, yaw: number): number
    local id = core.ecs.spawn(THING, x, y, z) or 0
    core.ecs.visible(id, true)
    core.ecs.model(id, model)
    core.ecs.set(id, "yaw", yaw)
    return id
end

local function finish(a: Arrival)
    arrivals[a.player] = nil
    if a.sibilo ~= 0 then core.sound_loop_stop(a.sibilo) end
    if a.urlo ~= 0 then core.sound_loop_stop(a.urlo) end
    core.net.send(0, "stop\t" .. a.breach)
    if a.shot then core.net.send(a.player, "eye") end
    if a.vela then core.mob_ride(a.vela, 0); core.mob_remove(a.vela) end
    if a.rig then core.ecs.kill(a.rig) end
    if a.ship then core.ecs.kill(a.ship) end
end

local function begin(player: number): boolean
    local old = arrivals[player]
    if old then finish(old) end
    local x, y, z = core.player_pos(player)
    local lx, _, lz = core.player_look(player)
    if x == nil or y == nil or z == nil or lx == nil or lz == nil then return false end
    local flat = math.max(math.sqrt(lx * lx + lz * lz), 0.01)
    local fx, fz = lx / flat, lz / flat
    local rx, rz = -fz, fx   -- to their right
    local c = { x + fx * AHEAD + rx * ASIDE, y + HIGH + MIDDLE, z + fz * AHEAD + rz * ASIDE }
    local tx, tz = x + fx * COME_TO[1] + rx * COME_TO[2], z + fz * COME_TO[1] + rz * COME_TO[2]
    local ux, uz = tx - c[1], tz - c[3]
    local ul = math.max(math.sqrt(ux * ux + uz * uz), 0.01)
    ux, uz = ux / ul, uz / ul
    -- Side on to the player at the end: turned towards their right, as she was going.
    local yaw0 = yaw_of(ux, uz)
    local yaw1 = yaw0 + wrap(yaw_of(rx, rz) - yaw0) * TURN
    breaches += 1
    local a: Arrival = {
        player = player, at = 0, c = c, u = { ux, uz },
        x = c[1] - ux * LENGTH, y = c[2] - MIDDLE, z = c[3] - uz * LENGTH, yaw = yaw0,
        yaw0 = yaw0, yaw1 = yaw1, speed = T.SPEED,
        sibilo = core.sound_loop("incontro_vela:vela_sibilo", c[1], c[2], c[3], RANGE, 0.02),
        urlo = 0, breach = breaches, shot = false,
    }
    core.sound_loop_pitch(a.sibilo, 0.5)
    core.net.send(0, string.format("open\t%d\t%.2f\t%.2f\t%.2f\t%.2f\t%.2f\t%.2f", a.breach, c[1], c[2], c[3], c[1] + ux, c[2], c[3] + uz))
    arrivals[player] = a
    return true
end

-- Out of the breach: the ship, with Vela at her stern, screaming still.
local function come_through(a: Arrival)
    a.ship = thing(HULL, a.x, a.y, a.z, a.yaw)
    a.rig = thing(RIG, a.x, a.y, a.z, a.yaw)
    if a.ship == 0 or a.rig == 0 then return end
    core.craft.make(a.ship, "rotor", 20000, 3.1, 2, 10, 0.1, 18, 0.5)
    core.craft.mount(a.rig, a.ship, 0, 0, 0)
    local id = core.spawn_mob("vela:vela", a.x, a.y + STERN[2], a.z)
    if id == 0 then return end
    a.vela = id
    core.mob_ride(id, a.ship, STERN[1], STERN[2], STERN[3])
    core.mob_act(id, "point", "incontro_vela:sabre")
    local face = F.new(id, "vela")
    a.face = face
    F.feel(face, "angry", 0)
    -- Her mouth wide open while the scream lasts: faces.luau changes only what changed.
    core.mob_wear(id, 2, core.model_id("vela:mouth_open"))
    face.mouth = "open"
    core.play_sound("incontro_vela:vela_squarcio", a.c[1], a.c[2], a.c[3])
end

-- Where her keel is this tick: at her speed along her heading, slowing and
-- turning to a stop; then bobbing on the air; then off and up.
local function sail(a: Arrival, s: number, dt: number)
    local out = s - T.TEAR
    local stop = T.CRUISE + T.BRAKE
    local speed, rise = T.SPEED, 0
    if out > T.CRUISE and out <= stop then
        local k = (out - T.CRUISE) / T.BRAKE
        speed = T.SPEED * (1 - k)
        a.yaw = a.yaw0 + wrap(a.yaw1 - a.yaw0) * ease(k)
    elseif out > stop and out <= stop + T.HOLD then
        speed = 0
        rise = math.cos((out - stop) * 0.5 * math.pi) * 0.15   -- a gentle swell
    elseif out > stop + T.HOLD then
        local k = out - stop - T.HOLD
        speed, rise = math.min(1.5 * k, 11), math.min(0.4 * k, 2)
    end
    a.speed = speed
    a.x += math.sin(a.yaw) * speed * dt
    a.z -= math.cos(a.yaw) * speed * dt
    a.y += rise * dt
    if a.ship then core.craft.place(a.ship, a.x, a.y, a.z, a.yaw, speed) end
end

local function sound(a: Arrival, s: number)
    -- The whistle: louder and higher, up to the note the scream starts on.
    if a.sibilo ~= 0 then
        local k = math.clamp(s / T.SWELL, 0, 1)
        local gain = (0.02 + 0.98 * k * k) * (1 - ease((s - T.TURN_FROM) / (T.TURN_TO - T.TURN_FROM)))
        core.sound_loop_pitch(a.sibilo, 0.5 + 0.5 * k ^ 1.5)
        if s >= T.TURN_TO then
            core.sound_loop_stop(a.sibilo)
            a.sibilo = 0
        else
            core.sound_loop_gain(a.sibilo, math.clamp(gain, 0, 1))
        end
    end
    -- Her scream, out of it, climbing until the world gives way, and dying off.
    if a.urlo == 0 and s >= T.TURN_FROM and s < T.HUSH then
        a.urlo = core.sound_loop("incontro_vela:vela_urlo", a.c[1], a.c[2], a.c[3], RANGE, 0.01)
    end
    if a.urlo ~= 0 then
        local up = ease((s - T.TURN_FROM) / (T.TEAR - T.TURN_FROM))
        local down = 1 - ease((s - T.HUSH + 1.3) / 1.3)   -- full until the stern is through
        core.sound_loop_pitch(a.urlo, 1 + 0.18 * up + 0.04 * (1 - down))
        if s >= T.HUSH then
            core.sound_loop_stop(a.urlo)
            a.urlo = 0
            if a.face then a.face.mouth = "" end   -- her mouth shut again: faces.luau puts the look's back on
        else
            core.sound_loop_gain(a.urlo, math.clamp(math.min(ease((s - T.TURN_FROM) / (T.TURN_TO - T.TURN_FROM)), down), 0.01, 1))
            if a.vela then
                local vx, vy, vz = core.mob_pos(a.vela)
                if vx then core.sound_loop_move(a.urlo, vx, vy + 1.6, vz) end
            end
        end
    end
end

local function play(player: number)
    if begin(player) then core.notice(player, "Un sibilo, lontano. Sempre più forte...") end
end
core.command("incontro_vela", "-- Vela's arrival: her scream tears the sky and her ship comes through", "admin")
core.event.on("core:command", function(ev)
    if ev.name == "incontro_vela" then play(ev.player) end
end)
-- For the story's other mods, to play it when its moment comes (and for a test).
core.event.define("incontro_vela:play", { fields = { player = "number" }, cancellable = false })
core.event.on("incontro_vela:play", function(ev) play(ev.player) end)

core.event.on("core:tick", function(ev)
    local dt = math.max(ev.dt, 0.001)
    local faces: { F.Face } = {}
    for _, a in arrivals do
        if a.face then table.insert(faces, a.face) end
    end
    F.tick(faces)
    for _, a in table.clone(arrivals) do
        local s = a.at / 20
        a.at += 1
        if core.player_pos(a.player) == nil then
            finish(a)
            continue
        end
        sound(a, s)
        if s >= T.TEAR and a.ship == nil then come_through(a) end
        if a.ship then sail(a, s, dt) end
        -- Close on her as the stern comes through: where she is, how fast the ship goes and which way.
        if a.vela and s >= T.SHOT_FROM and s < T.SHOT_TO then
            local vx, vy, vz = core.mob_pos(a.vela)
            if vx and vy and vz then
                a.shot = true
                core.net.send(a.player, string.format("shot\t%.3f\t%.3f\t%.3f\t%.3f\t%.3f\t%.4f", vx, vy, vz,
                    math.sin(a.yaw) * a.speed, -math.cos(a.yaw) * a.speed, a.yaw))
            end
        elseif a.shot and s >= T.SHOT_TO then
            a.shot = false
            core.net.send(a.player, "eye")
        end
        if a.face and s >= T.TEAR + T.CRUISE + T.BRAKE and a.face.look == "angry" then
            F.feel(a.face, "happy", 0)   -- there: a grin
        end
        if s >= T.TEAR + T.CRUISE + T.BRAKE + T.HOLD + T.LEAVE then finish(a) end
    end
end)

-- Last of all, as morsalto does: Vela looks where she points, the way the ship goes.
core.event.on("core:tick", 100, function()
    for _, a in arrivals do
        if a.vela then
            local x, _, z = core.mob_pos(a.vela)
            if x then core.mob_face(a.vela, x + math.sin(a.yaw) * 10, z - math.cos(a.yaw) * 10) end
        end
    end
end)
