--!strict
-- incontro_vela: the first time a player meets Captain Vela (docs/STORY.md in
-- the game), as Giacomo told it on 2026-12-19. A whistle, far off, grows and
-- grows and turns into Vela's scream: the scream wears thin the fabric between
-- the worlds so that a whole ship can come through. A breach shows in the sky,
-- tears open at the top of it, and the Morsalto sails out, Vela at the stern
-- with her brass arm out ahead and her cutlass drawn, showing the way. The ship stops over the
-- player, side on; Vela swings down to them on a rope, takes them for the one
-- who saved her and talks (scene.luau, with incontro's talk.luau and
-- screen.luau), swings back up, screams again and the ship sails off into a
-- second breach. /incontro_vela plays it, ahead of where one looks.
--
-- In the backrooms (as Giacomo chose on 2026-12-19) it is the player's first
-- time there, lost on Level 0: the first time they walk into its great hall
-- (hall.luau, 2026-12-20), the breach tears at its far end and the Morsalto
-- sails out into it, the whole of her under its ceiling; Vela swings down,
-- talks, and repays her debt at once: she takes hold of the player, screams,
-- and the world gives way round them; they are at the way out, by the portal
-- home, and the ship sails off into a breach of her own, Vela back aboard.
--
-- The timing is timeline.luau's; the breach in the sky, the rope and the close
-- shot are the player's machine's (fx.luau); the sounds are make_sounds.py's.
if core.side() == "client" then
    require("@self/screen")
    require("@self/fx")
    return
end

core.net.open()
local T = require("@self/timeline")
local F = require("@self/faces")
local Talk = require("@self/talk")
local V = require("@self/voices")   -- her recorded lines, and the words of them, by vela/voce/make_voce.py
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
local YARD = { 1.5, 12.5, -7.25 }        -- where her rope is tied: the mizzen's yard, on her right
local DOWN_AT = 3.2                      -- nodes from the player she lands
local TALK_FOR = 900                     -- ticks she waits for the player to come near, before she gives up
local MURMUR = 33                        -- ticks vela_mormorio.ogg lasts: for a line with no recording
-- Her screams, vela/voce/make_urlo.py's: long takes, each played once from its
-- start, as a loop stopped in the silence at its end, to follow her and carry
-- far; how many ticks that is. Cut short, one fades for CUT_SHORT ticks.
local URLO: { [string]: number } = { vela_urlo = 272, vela_urlo_via = 222, vela_urlo_muro = 102 }
local CUT_SHORT = 14
local NEAR = 6                           -- nodes: near enough to talk
-- Her guns, once she is there and until the player is away: what fights
-- within this many nodes of the player (in the hall, inside it), one shot
-- each, one shot every this many ticks.
local GUN_RANGE = 40
local GUN_EVERY = 24
-- Her scream holds still what fights within this many nodes of the player,
-- from when it starts until the player is away: core.mob_pose, renewed.
local FREEZE_RANGE = 48
local FREEZE_FOR = 1.5
-- In the backrooms' great hall: the breach this far in from its far wall, as
-- big as fits under its ceiling; her keel this high over its floor (her masts
-- clear its ceiling by five), turning this much side on to the player; the
-- seconds one is in it before she comes.
local Hall = require("@self/hall")
local HALL_IN = 7
local HALL_SIZE = 12
local HALL_KEEL = 2.5
local HALL_TURN = 0.35
local HALL_FOR = 3
local HALL_SIGHT = 0.5                   -- how much the breach's light lets the player see there (fx.luau)
-- Where she leaves them: the way in, four steps in front of the portal home in
-- the room at the origin of Level 0 (games/backrooms: P0 at 4.5 22 2.6), looking at it.
local HOME = { 4.5, 21, 6.6 }

type Arrival = {
    player: number, at: number,                     -- ticks since it began
    c: { number }, u: { number },                   -- the breach's middle, and the way she comes out of it (flat, one long)
    x: number, y: number, z: number, yaw: number,   -- her keel
    yaw0: number, yaw1: number, speed: number,
    ship: number?, rig: number?, vela: number?, face: F.Face?,
    sibilo: number, urlo: number, breach: number,
    hush: number, loud: number,                      -- the tick her scream is over, and how loud it is
    shot: boolean,                                   -- the player's camera is on Vela
    -- After the arrival: what she is doing, since which tick; the ends of her swing.
    phase: "arrive" | "wait" | "down" | "talk" | "up" | "leave" | "grab" | "carry",
    since: number, from: { number }?, to: { number }?, out: number,
    talking: boolean,
    hall: boolean,                                    -- in the backrooms' great hall
    pfrom: { number }?, carried: boolean,             -- the player, as she carries them off
    away: number,                                     -- the tick they were put at the way out
    gun: number,                                      -- the tick her guns may fire again
    even: boolean,                                    -- her goodbye to them is said
    with: { number },                                 -- the others who heard her out: carried off as well
}
local arrivals: { [number]: Arrival } = {}   -- by the player it is for
local breaches = 0
-- Of a player: the room keeps who has met her by their name.
local function seen_by(player: number): string return "visto:" .. core.player_name(player) end
-- The player, and in the hall whoever else is in it: all of them see by the breach's light.
local function crowd(a: Arrival): { number }
    local list = { a.player }
    for _, q in core.players() do
        local x, y, z = core.player_pos(q)
        if q ~= a.player and a.hall and x and y and z and Hall.inside(x, y, z) then table.insert(list, q) end
    end
    return list
end
-- Each player's language for her voice and her words: Italian, as the scene is
-- written, or the one said with "/incontro_vela en". The server is not told
-- which one the game is in (the engine's TODO.md, "Story"): when it is, here.
local langs: { [number]: string } = {}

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
    if a.out ~= 0 then core.net.send(0, "stop\t" .. a.out) end
    core.net.send(0, "rope_off")
    Talk.stop(a.player)
    if a.shot then core.net.send(a.player, "eye") end
    if a.hall then core.net.send(0, "sight\t0") end
    if a.vela then core.mob_ride(a.vela, 0); core.mob_remove(a.vela) end
    if a.rig then core.ecs.kill(a.rig) end
    if a.ship then core.ecs.kill(a.ship) end
end

-- The whistle starts and the breach shows: its middle c, the ship to come out
-- of it heading u (flat, one long) and to end up turned to yaw1.
local function start(player: number, c: { number }, ux: number, uz: number, yaw1: number, hall: boolean)
    local old = arrivals[player]
    if old then finish(old) end
    local yaw0 = yaw_of(ux, uz)
    breaches += 1
    local a: Arrival = {
        player = player, at = 0, c = c, u = { ux, uz },
        x = c[1] - ux * LENGTH, y = c[2] - MIDDLE, z = c[3] - uz * LENGTH, yaw = yaw0,
        with = {}, yaw0 = yaw0, yaw1 = yaw1, speed = T.SPEED,
        sibilo = core.sound_loop("incontro_vela:vela_sibilo", c[1], c[2], c[3], RANGE, 0.02),
        urlo = 0, hush = 0, loud = 1, breach = breaches, shot = false,
        phase = "arrive", since = 0, out = 0, talking = false, hall = hall, carried = false, away = 0, gun = 0, even = false,
    }
    core.sound_loop_pitch(a.sibilo, 0.5)
    local open = string.format("open\t%d\t%.2f\t%.2f\t%.2f\t%.2f\t%.2f\t%.2f", a.breach, c[1], c[2], c[3], c[1] + ux, c[2], c[3] + uz)
    -- In the hall, as big as its ceiling lets it be, and the ship cut as far round.
    if hall then open ..= string.format("\thall\t%d\t%d", HALL_SIZE, HALL_SIZE) end
    core.net.send(0, open)
    arrivals[player] = a
end

local function begin(player: number): boolean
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
    start(player, c, ux, uz, yaw0 + wrap(yaw_of(rx, rz) - yaw0) * TURN, false)
    return true
end

-- In the backrooms' great hall: the breach at the end of it away from the
-- player, down the middle; she comes out along it and stops beside them, her
-- right side (her rope's) turned a little to them.
local function begin_hall(player: number): boolean
    local x, _, z = core.player_pos(player)
    if x == nil or z == nil then return false end
    local mx, mz = (Hall.X1 + Hall.X2) / 2 + 0.5, (Hall.Z1 + Hall.Z2) / 2
    local uz = if z > mz then 1 else -1
    local cz = if uz > 0 then Hall.Z1 + 1 + HALL_IN else Hall.Z2 - HALL_IN
    local c = { mx, Hall.FLOOR + 1 + HALL_KEEL + MIDDLE, cz }
    local yaw0 = yaw_of(0, uz)
    local right = (x - c[1]) * math.cos(yaw0) + (z - c[3]) * math.sin(yaw0)
    start(player, c, 0, uz, yaw0 + (if right > 0 then -HALL_TURN else HALL_TURN), true)
    return true
end

-- Vela up on the rail at the stern.
local function aboard(a: Arrival, id: number)
    if a.ship then core.mob_ride(id, a.ship :: number, STERN[1], STERN[2], STERN[3]) end
end

-- Out of the breach: the ship, with Vela at her stern, screaming still.
local function come_through(a: Arrival)
    local ship, rig = thing(HULL, a.x, a.y, a.z, a.yaw), thing(RIG, a.x, a.y, a.z, a.yaw)
    a.ship, a.rig = ship, rig
    if ship == 0 or rig == 0 then return end
    -- In the hall she is no machine: one would hit its wall, which her stern is
    -- still beyond as she comes out. The mod moves her as a thing (sail).
    if not a.hall then
        core.craft.make(ship, "rotor", 20000, 3.1, 2, 10, 0.1, 18, 0.5)
        core.craft.mount(rig, ship, 0, 0, 0)
    end
    local id = core.spawn_mob("vela:vela", a.x, a.y + STERN[2], a.z)
    if id == 0 then return end
    a.vela = id
    aboard(a, id)
    core.mob_act(id, "point", "incontro_vela:sabre")
    local face = F.new(id, "vela")
    a.face = face
    F.feel(face, "angry", 0)
    -- Her mouth wide open while the scream lasts: faces.luau changes only what changed.
    core.mob_wear(id, 2, core.model_id("vela:mouth_open"))
    face.mouth = "open"
    core.play_sound("incontro_vela:vela_squarcio", a.c[1], a.c[2], a.c[3])
    -- In the hall the breach's light fills it, all the way up to her.
    if a.hall then for _, q in crowd(a) do core.net.send(q, string.format("sight\t%.2f\t%.1f", HALL_SIGHT, 2)) end end
end

-- A place on the ship in the world's: to her right, up from the keel, ahead.
local function on_ship(a: Arrival, right: number, up: number, ahead: number): (number, number, number)
    local sn, c = math.sin(a.yaw), math.cos(a.yaw)
    return a.x + c * right + sn * ahead, a.y + up, a.z + sn * right - c * ahead
end

-- She screams, from x, y, z.
local function scream(a: Arrival, take: string, x: number, y: number, z: number)
    if a.urlo ~= 0 then core.sound_loop_stop(a.urlo) end
    a.urlo = core.sound_loop("incontro_vela:" .. take, x, y, z, RANGE, 1)
    a.hush, a.loud = a.at + URLO[take], 1
end

-- Every tick: the scream where she is, for as long as it lasts.
local function screaming(a: Arrival)
    if a.urlo == 0 then return end
    if a.at >= a.hush then
        core.sound_loop_stop(a.urlo)
        a.urlo = 0
        return
    end
    core.sound_loop_gain(a.urlo, a.loud * math.clamp((a.hush - a.at) / CUT_SHORT, 0, 1))
    -- Once she has carried the player off, it rings on round them, not her.
    if a.vela and a.away == 0 then
        local vx, vy, vz = core.mob_pos(a.vela)
        if vx then core.sound_loop_move(a.urlo, vx, vy + 1.6, vz) end
    end
end

-- Where her keel is this tick. Arriving: at her speed along her heading,
-- slowing and turning to a stop. Then bobbing on the air while Vela is down;
-- going: off ahead, faster and faster, into the breach she tears there.
local function sail(a: Arrival, s: number, dt: number)
    local out = s - T.TEAR
    local speed, rise = T.SPEED, 0
    if a.phase == "arrive" then
        if out > T.CRUISE then
            local k = math.min((out - T.CRUISE) / T.BRAKE, 1)
            speed = T.SPEED * (1 - k)
            a.yaw = a.yaw0 + wrap(a.yaw1 - a.yaw0) * ease(k)
        end
    elseif a.phase == "leave" then
        speed = math.clamp(2 * ((a.at - a.since) / 20 - 1.5), 0, T.OUT_TOP)
    else
        speed = 0
        rise = math.cos(out * 0.5 * math.pi) * 0.15   -- a gentle swell
    end
    a.speed = speed
    a.x += math.sin(a.yaw) * speed * dt
    a.z -= math.cos(a.yaw) * speed * dt
    a.y += rise * dt
    if a.ship == nil then return end
    if a.hall then
        for _, id in { a.ship, a.rig } do
            if id then
                core.ecs.set(id, "x", a.x)
                core.ecs.set(id, "y", a.y)
                core.ecs.set(id, "z", a.z)
                core.ecs.set(id, "yaw", a.yaw)
            end
        end
    else
        core.craft.place(a.ship, a.x, a.y, a.z, a.yaw, speed)
    end
end

-- Her guns: the creature that fights nearest the player, if there is one, by
-- the gunport on the side towards it, as near abreast of it as her guns go.
-- Crystal powder: one shot kills (fx.luau draws it, make_sounds.py's bang).
local function guns(a: Arrival)
    if a.ship == nil or a.away ~= 0 or a.at < a.gun then return end
    local px, py, pz = core.player_pos(a.player)
    if px == nil or py == nil or pz == nil then return end
    for _, id in core.mob_ids(px, py, pz, GUN_RANGE) do
        if id == a.vela then continue end
        local mx, my, mz = core.mob_pos(id)
        if mx == nil or my == nil or mz == nil then continue end
        if a.hall and not (mx > Hall.X1 and mx < Hall.X2 and mz > Hall.Z1 and mz < Hall.Z2) then continue end
        local sn, c = math.sin(a.yaw), math.cos(a.yaw)
        local dx, dz = mx - a.x, mz - a.z
        local side = if dx * c + dz * sn >= 0 then 3.1 else -3.1
        local gx, gy, gz = on_ship(a, side, 3.2, math.clamp(dx * sn - dz * c, -7, 7))
        core.net.send(0, string.format("cannon\t%.2f\t%.2f\t%.2f\t%.2f\t%.2f\t%.2f", gx, gy, gz, mx, my + 0.9, mz))
        core.play_sound("incontro_vela:vela_cannonata", gx, gy, gz)
        core.mob_hurt(id, 1000, gx, gz)
        a.gun = a.at + GUN_EVERY
        return
    end
end

-- What her scream holds still, every second: the creatures that fight near the
-- player stand where they are, neither strike nor shoot, a frost on them (fx.luau).
local function freeze(a: Arrival)
    if a.away ~= 0 or a.at % 20 ~= 0 then return end
    local px, py, pz = core.player_pos(a.player)
    if px == nil or py == nil or pz == nil then return end
    for _, id in core.mob_ids(px, py, pz, FREEZE_RANGE) do
        if id == a.vela then continue end
        local mx, my, mz = core.mob_pos(id)
        if mx and my and mz then
            core.mob_pose(id, "idle", FREEZE_FOR)
            core.net.send(0, string.format("frost\t%.2f\t%.2f\t%.2f", mx, my, mz))
        end
    end
end

-- The height of a floor with room to stand, within four nodes of `y`.
local function floor_at(x: number, y: number, z: number): number?
    local cx, cy, cz = math.floor(x), math.floor(y + 0.01), math.floor(z)
    for _, d in { 0, 1, -1, 2, -2, 3, -3, 4, -4 } do
        local h = cy + d
        if core.node_solid(core.get_block(cx, h - 1, cz)) and not core.node_solid(core.get_block(cx, h, cz))
            and not core.node_solid(core.get_block(cx, h + 1, cz)) then
            return h
        end
    end
    return nil
end

-- Her swing on the rope, k of the way from `from` to `to`: down low through the
-- middle, as a rope swings. The rope from the yard to her hand.
local function swing(a: Arrival, k: number)
    local f, t = a.from, a.to
    if f == nil or t == nil or a.vela == nil then return end
    k = ease(k)
    local cx, cy, cz = (f[1] + t[1]) / 2, math.min(f[2], t[2]) + 0.3, (f[3] + t[3]) / 2
    local u = 1 - k
    local x = u * u * f[1] + 2 * u * k * cx + k * k * t[1]
    local y = u * u * f[2] + 2 * u * k * cy + k * k * t[2]
    local z = u * u * f[3] + 2 * u * k * cz + k * k * t[3]
    core.mob_place(a.vela, x, y, z)
    core.mob_face(a.vela, x + (t[1] - f[1]), z + (t[3] - f[3]))
    local yx, yy, yz = on_ship(a, YARD[1], YARD[2], YARD[3])
    core.net.send(0, string.format("rope\t%.2f\t%.2f\t%.2f\t%.2f\t%.2f\t%.2f", yx, yy, yz, x, y + 1.9, z))
end


-- Down to the player: from the stern to the ground before them, between them and the ship.
local function go_down(a: Arrival)
    local px, py, pz = core.player_pos(a.player)
    if a.vela == nil then return end
    local vx, vy, vz = core.mob_pos(a.vela)
    if px == nil or py == nil or pz == nil or vx == nil or vy == nil or vz == nil then return end
    local dx, dz = a.x - px, a.z - pz
    local l = math.max(math.sqrt(dx * dx + dz * dz), 0.01)
    local lx, lz = px + dx / l * DOWN_AT, pz + dz / l * DOWN_AT
    local ly = floor_at(lx, py, lz) or py
    core.mob_ride(a.vela :: number, 0)
    a.from, a.to = { vx, vy, vz }, { lx, ly, lz }
    a.phase, a.since = "down", a.at
end

-- Back up to the stern, the way she came.
local function go_up(a: Arrival)
    if a.phase ~= "talk" or a.vela == nil then return end
    local vx, vy, vz = core.mob_pos(a.vela)
    if vx == nil or vy == nil or vz == nil then return end
    core.mob_act(a.vela, "point", "incontro_vela:sabre")
    a.from = { vx, vy, vz }
    a.to = { on_ship(a, STERN[1], STERN[2], STERN[3]) }
    a.phase, a.since = "up", a.at
end

-- In the hall: she takes hold of the player, her cutlass pointing at the breach.
local function grab(a: Arrival)
    if a.phase ~= "talk" or a.vela == nil then return end
    local vx, vy, vz = core.mob_pos(a.vela)
    local px, py, pz = core.player_pos(a.player)
    if vx == nil or vy == nil or vz == nil or px == nil or py == nil or pz == nil then return end
    core.mob_act(a.vela, "point", "incontro_vela:sabre")
    a.pfrom = { px, py, pz }
    core.mob_face(a.vela, a.c[1], a.c[3])
    a.phase, a.since, a.carried = "grab", a.at, true
end

-- The player held where they stand, looking at her.
local function hold(a: Arrival)
    local f = a.pfrom
    if f == nil or a.vela == nil then return end
    local vx, vy, vz = core.mob_pos(a.vela)
    if vx == nil or vy == nil or vz == nil then return end
    local dx, dz = vx - f[1], vz - f[3]
    local l = math.max(math.sqrt(dx * dx + dz * dz), 0.01)
    core.player_place(a.player, f[1], f[2], f[3], dx / l, -0.1, dz / l)
end

-- Carried off: her scream, the world white round them, the player at the way
-- out by the portal home; Vela back aboard, as far as anybody saw, and the
-- ship away (leave). `t`: seconds since she took hold of them.
local function carry(a: Arrival, t: number)
    if t >= T.CARRY_SCREAM and a.urlo == 0 and a.carried and a.vela then
        local vx, vy, vz = core.mob_pos(a.vela)
        scream(a, "vela_urlo_muro", vx or a.x, (vy or a.y) + 1.6, vz or a.z)
        core.mob_wear(a.vela, 2, core.model_id("vela:mouth_open"))
        if a.face then
            F.feel(a.face, "angry", 0)
            a.face.mouth = "open"
        end
    end
    if a.carried then
        if t >= T.CARRY_FLASH and t - 1 / 20 < T.CARRY_FLASH then
            for _, q in { a.player, table.unpack(a.with) } do
                local px, py, pz = core.player_pos(q)
                local lx, ly, lz = core.player_look(q)
                if px and lx then
                    core.net.send(q, string.format("flash\t%.2f\t%.2f\t%.2f", px + lx * 0.6, py + 1.6 + ly * 0.6, pz + lz * 0.6))
                end
            end
            core.play_sound("incontro_vela:vela_squarcio", a.c[1], a.c[2], a.c[3])
        end
        if t >= T.CARRY_AWAY then
            a.carried = false
            core.player_place(a.player, HOME[1], HOME[2], HOME[3], 0, -0.1, -1)
            for i, q in a.with do   -- beside them, one each side
                if core.player_pos(q) then core.player_place(q, HOME[1] + (if i % 2 == 1 then 0.8 else -0.8), HOME[2], HOME[3] + (i - 1) // 2 * 0.8, 0, -0.1, -1) end
                core.net.send(q, "sight\t0")
            end
            a.away = a.at
            core.net.send(a.player, "sight\t0")
            -- What is left of the scream rings on round them, under what she says.
            if a.urlo ~= 0 then
                core.sound_loop_move(a.urlo, HOME[1], HOME[2] + 1.6, HOME[3])
                a.loud = 0.35
            end
            -- And Vela back at the stern, her cutlass out ahead: the ship goes,
            -- the breach she leaves by showing at once.
            if a.vela then
                aboard(a, a.vela)
                core.mob_act(a.vela, "point", "incontro_vela:sabre")
            end
            a.phase, a.since = "leave", a.at - math.floor((T.OUT_OPEN - 0.5) * 20)
        else
            hold(a)
        end
    end
end

-- Her goodbye, once their own screen has them at the way out: said at once, it
-- was heard from where they had been, too far off.
local function goodbye(a: Arrival)
    if a.away == 0 or a.even or (a.at - a.away) / 20 < T.CARRY_EVEN - T.CARRY_AWAY then return end
    a.even = true
    local v, even = V[langs[a.player] or "it"], "Siamo pari. Quella è la tua porta."
    for _, q in { a.player, table.unpack(a.with) } do core.notice(q, "Vela: " .. (v.words[even] or even)) end
    if v.lines[even] then core.play_sound(v.lines[even].sound, HOME[1], HOME[2] + 1.6, HOME[3]) end
end

-- The scene: her cutlass put away, and her statuette given, when the lines say so.
local function sheathe(s: Talk.Scene)
    local a = arrivals[s.player]
    if a and a.vela then core.mob_act(a.vela, "", "") end
end
local function give(s: Talk.Scene)
    for _, q in Talk.with(s) do core.give_item(q, "morsalto:statuette", 1) end
end
local scene = require("@self/scene")
local STEPS: { Talk.Step } = scene(sheathe, give)
local STEPS_HALL: { Talk.Step } = scene(sheathe, give, true)

local function talk(a: Arrival)
    local face = a.face
    if a.vela == nil or face == nil then return end
    local v = V[langs[a.player] or "it"]
    local actors: { [string]: Talk.Actor } = {
        vela = { id = a.vela, name = "Vela", colour = "110,215,200", voice = "incontro_vela:vela_mormorio", beat = MURMUR, up = 1.6, face = face, lines = v.lines },
    }
    a.talking = true
    local player = a.player
    Talk.start(player, actors, if a.hall then STEPS_HALL else STEPS, function(s, whole)
        if arrivals[player] ~= a then return end
        for _, q in Talk.with(s) do
            if q == player or not whole then continue end
            table.insert(a.with, q)
            if a.hall then core.storage_set(seen_by(q), "1") end   -- met her, with them
        end
        if a.hall then grab(a) else go_up(a) end
    end, v.words)
end

-- Away: she screams again from the stern, a breach tears open ahead and the
-- ship sails into it, faster and faster. `t`: seconds since she was back aboard.
local function leave(a: Arrival, t: number)
    goodbye(a)
    -- Out of the hall she goes as she came in the sky, but with no scream: hers
    -- rings on round the player still.
    if t >= T.OUT_SCREAM and a.urlo == 0 and t < T.OUT_GONE and a.vela and not a.hall then
        local vx, vy, vz = core.mob_pos(a.vela)
        scream(a, "vela_urlo_via", vx or a.x, (vy or a.y) + 1.6, vz or a.z)
        core.mob_wear(a.vela, 2, core.model_id("vela:mouth_open"))
        if a.face then
            F.feel(a.face, "angry", 0)
            a.face.mouth = "open"
        end
    end
    if t >= T.OUT_OPEN and a.out == 0 then
        -- Ahead of where her keel was when she set off, masts and all.
        local fx, fz = math.sin(a.yaw), -math.cos(a.yaw)
        local cx, cy, cz = a.x + fx * T.OUT_AHEAD, a.y + MIDDLE, a.z + fz * T.OUT_AHEAD
        breaches += 1
        a.out = breaches
        a.c = { cx, cy, cz }
        local open = string.format("open\t%d\t%.2f\t%.2f\t%.2f\t%.2f\t%.2f\t%.2f\tout", a.out, cx, cy, cz, cx + fx, cy, cz + fz)
        if a.hall then open ..= string.format("\t%d\t%d\t200", HALL_SIZE, HALL_SIZE) end
        core.net.send(0, open)
    end
    if t >= T.OUT_FLASH and t - 1 / 20 < T.OUT_FLASH then
        core.play_sound("incontro_vela:vela_squarcio", a.c[1], a.c[2], a.c[3])
    end
    if t >= T.OUT_GONE and a.ship then
        if a.vela then core.mob_ride(a.vela, 0); core.mob_remove(a.vela); a.vela = nil; a.face = nil end
        if a.rig then core.ecs.kill(a.rig); a.rig = nil end
        core.ecs.kill(a.ship)
        a.ship = nil
    end
    if t >= T.OUT_SHUT + 0.6 then finish(a) end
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
    -- Her scream, out of it: it climbs until the world gives way, dies off as
    -- the stern comes through, and rings on.
    if s >= T.TURN_FROM and a.hush == 0 then scream(a, "vela_urlo", a.c[1], a.c[2], a.c[3]) end
    if s >= T.HUSH and s - 1 / 20 < T.HUSH and a.face then
        a.face.mouth = ""   -- her mouth shut again: faces.luau puts the look's back on
    end
end

-- The backrooms' room of a server ("backrooms", not the deep ones), or a server
-- of the backrooms alone.
local function backrooms(): boolean
    local room = core.room()
    return room == "backrooms" or (room == "" and core.node_id("backrooms:ceiling") ~= 0)
end

local function play(player: number)
    if backrooms() then
        local x, y, z = core.player_pos(player)
        if x and y and z and Hall.inside(x, y, z) and begin_hall(player) then
            core.notice(player, "Un sibilo, in fondo al salone. Sempre più forte...")
        else
            core.notice(player, string.format("Arriva nel salone di Level 0: x da %d a %d, z da %d a %d.",
                Hall.X1, Hall.X2, Hall.Z1, Hall.Z2))
        end
    elseif begin(player) then
        core.notice(player, "Un sibilo, lontano. Sempre più forte...")
    end
end

-- In the backrooms: the great hall built, a slice a tick; and by itself, the
-- first time a player has been in it for HALL_FOR seconds. Once a player, by
-- their name.
local inside: { [number]: number } = {}
local ticks = 0
local function hall_tick()
    if not backrooms() then return end
    Hall.tick()
    ticks += 1
    if ticks % 10 ~= 0 or not Hall.ready() then return end
    for _, a in arrivals do if a.hall then return end end   -- she is in it: whoever comes in now meets her there
    for _, p in core.players() do
        local x, y, z = core.player_pos(p)
        local key = seen_by(p)
        if arrivals[p] or x == nil or y == nil or z == nil or not Hall.inside(x, y, z) or core.storage_get(key) ~= "" then
            inside[p] = nil
            continue
        end
        inside[p] = (inside[p] or 0) + 0.5
        if inside[p] >= HALL_FOR and begin_hall(p) then
            core.storage_set(key, "1")
            inside[p] = nil
            core.notice(p, "Un sibilo, in fondo al salone. Sempre più forte...")
            return   -- one ship, for all who are in the hall
        end
    end
end
core.command("incontro_vela", "[it | en | pt] -- Vela's arrival: her scream tears the sky and her ship comes through", "admin")
core.event.on("core:command", function(ev)
    if ev.name ~= "incontro_vela" then return end
    if V[ev.args] then langs[ev.player] = ev.args end
    play(ev.player)
end)
-- For the story's other mods, to play it when its moment comes (and for a test).
core.event.define("incontro_vela:play", { fields = { player = "number" }, cancellable = false })
core.event.on("incontro_vela:play", function(ev) play(ev.player) end)
-- Dead in the middle of it: it ends, and comes again the next time they are
-- in the hall (they had not met her yet).
core.event.on("core:died", function(ev)
    local a = arrivals[ev.player]
    if a == nil then return end
    finish(a)
    if a.hall then core.storage_set(seen_by(ev.player), "") end
end)
-- The player's answers, and their clicks on through her lines (screen.luau).
core.event.on("core:net_message", function(ev) Talk.heard(ev.player, ev.text) end)

core.event.on("core:tick", function(ev)
    local dt = math.max(ev.dt, 0.001)
    local faces: { F.Face } = {}
    for _, a in arrivals do
        if a.face then table.insert(faces, a.face) end
    end
    F.tick(faces)
    Talk.tick()
    hall_tick()
    for _, a in table.clone(arrivals) do
        local s = a.at / 20
        a.at += 1
        if core.player_pos(a.player) == nil then
            finish(a)
            continue
        end
        if a.phase == "arrive" or a.phase == "wait" then sound(a, s) end
        screaming(a)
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
        local since = (a.at - a.since) / 20
        if s >= T.TURN_FROM then freeze(a) end
        if a.phase ~= "arrive" and a.phase ~= "leave" then guns(a) end
        if a.phase == "arrive" and s >= T.TEAR + T.CRUISE + T.BRAKE then
            a.phase, a.since = "wait", a.at
            if a.face then F.feel(a.face, "happy", 0) end   -- there: a grin
        elseif a.phase == "wait" and since >= T.WAIT then
            go_down(a)
        elseif a.phase == "down" then
            swing(a, since / T.SWING)
            if since >= T.SWING and a.vela and a.to then
                -- Down, with a thump of her wooden leg, in a cloud of dust; the cutlass still out.
                local t = a.to
                core.net.send(0, "rope_off")
                core.net.send(0, string.format("dust\t%.2f\t%.2f\t%.2f", t[1], t[2], t[3]))
                core.play_sound("vela:peg", t[1], t[2], t[3])
                core.play_sound("vela:step", t[1], t[2], t[3])
                core.mob_act(a.vela, "", "incontro_vela:sabre")
                a.phase, a.since, a.talking = "talk", a.at, false
            end
        elseif a.phase == "talk" and not a.talking and a.vela then
            local px, py, pz = core.player_pos(a.player)
            local vx, vy, vz = core.mob_pos(a.vela)
            if px and vx and math.sqrt((px - vx) ^ 2 + (py - vy) ^ 2 + (pz - vz) ^ 2) <= NEAR then
                talk(a)
            elseif a.at - a.since > TALK_FOR then
                if a.hall then grab(a) else go_up(a) end
            end
        elseif a.phase == "grab" then
            hold(a)
            if since >= T.GRAB then a.phase, a.since = "carry", a.at end
        elseif a.phase == "carry" then
            carry(a, since)
        elseif a.phase == "up" then
            a.to = { on_ship(a, STERN[1], STERN[2], STERN[3]) }
            swing(a, since / T.SWING)
            if since >= T.SWING and a.vela and a.ship then
                core.net.send(0, "rope_off")
                aboard(a, a.vela)
                a.phase, a.since = "leave", a.at
            end
        elseif a.phase == "leave" then
            leave(a, since)
        end
    end
end)

-- Last of all, as morsalto does: Vela looks where she points, the way the ship goes.
core.event.on("core:tick", 100, function()
    for _, a in arrivals do
        if a.vela and (a.phase == "arrive" or a.phase == "wait" or a.phase == "leave" or a.phase == "carry") then
            local x, _, z = core.mob_pos(a.vela)
            if x then core.mob_face(a.vela, x + math.sin(a.yaw) * 10, z - math.cos(a.yaw) * 10) end
        end
    end
end)
