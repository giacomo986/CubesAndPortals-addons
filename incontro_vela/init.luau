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
-- time there, lost on Level 0 for a while: the breach tears on the wall ahead
-- of them and the Morsalto's bow smashes through it and sticks; Vela jumps
-- down, talks, and repays her debt at once: she takes hold of the player,
-- screams, and the world gives way round them; they are at the way out, by the
-- portal home, and the ship backs off through the wall, which mends.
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
-- In the backrooms: a wall this far ahead, her keel this far under the floor
-- (the rooms are five nodes high), Vela on the rail at her bow.
local WALL_NEAR, WALL_FAR = 7, 14
local SINK = 3.25
local BOW = { 0, 6.0, 11.6 }
local TIP, SPRIT = 12.5, 7               -- from her keel's middle to the bow, and the bowsprit beyond
local CUT = 9                            -- how far round the breach's line the ship is cut
local LOST_FOR = 45                      -- seconds lost on Level 0 before she comes, the first time
-- Where she leaves them: the way in, four steps in front of the portal home in
-- the room at the origin of Level 0 (games/backrooms: P0 at 4.5 22 2.6), looking at it.
local HOME = { 4.5, 21, 6.6 }

type Wall = {
    dx: number, dz: number,              -- from the player to the wall, along x or along z
    cell: { number },                    -- the wall's cell on their line: x, z
    floor: number,                       -- the room's first cell of air
    stop: { number },                    -- her keel where she sticks: x, z
    gone: number,                        -- metres she goes back to be all through again
    kept: { { number } },                -- the wall's blocks taken out: x, y, z, id
}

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
    wall: Wall?,                                      -- in the backrooms: through a wall
    pfrom: { number }?, carried: boolean,             -- the player, as she carries them off
    even: boolean,                                    -- her goodbye to them is said
}
local arrivals: { [number]: Arrival } = {}   -- by the player it is for
local breaches = 0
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

-- The wall as it was, in a cloud of dust.
local function mend(a: Arrival)
    local w = a.wall
    if w == nil or #w.kept == 0 then return end
    for _, k in w.kept do core.set_block(k[1], k[2], k[3], k[4]) end
    w.kept = {}
    for h = 0, 4, 2 do core.net.send(0, string.format("dust\t%.2f\t%.2f\t%.2f", a.c[1], w.floor + h, a.c[3])) end
end

local function finish(a: Arrival)
    arrivals[a.player] = nil
    mend(a)
    if a.sibilo ~= 0 then core.sound_loop_stop(a.sibilo) end
    if a.urlo ~= 0 then core.sound_loop_stop(a.urlo) end
    core.net.send(0, "stop\t" .. a.breach)
    if a.out ~= 0 then core.net.send(0, "stop\t" .. a.out) end
    core.net.send(0, "rope_off")
    Talk.stop(a.player)
    if a.shot then core.net.send(a.player, "eye") end
    if a.vela then core.mob_ride(a.vela, 0); core.mob_remove(a.vela) end
    if a.rig then core.ecs.kill(a.rig) end
    if a.ship then core.ecs.kill(a.ship) end
end

-- In the backrooms: the wall ahead of the player, along x or z, WALL_NEAR to
-- WALL_FAR nodes off and as high as the room; the breach on its face, her bow
-- to come through it at them.
local function begin_wall(player: number): boolean
    local x, y, z = core.player_pos(player)
    local lx, _, lz = core.player_look(player)
    if x == nil or y == nil or z == nil or lx == nil or lz == nil then return false end
    local dx, dz = 0, 0
    if math.abs(lx) > math.abs(lz) then dx = if lx > 0 then 1 else -1 else dz = if lz > 0 then 1 else -1 end
    local f = math.floor(y + 0.01)
    local cx, cz = math.floor(x), math.floor(z)
    local function solid(bx: number, by: number, bz: number): boolean
        return core.node_solid(core.get_block(bx, by, bz))
    end
    for i = 1, WALL_FAR do
        local bx, bz = cx + dx * i, cz + dz * i
        -- Under a room's ceiling all the way, not in a hall open to the level above:
        -- her bowsprit goes up into it.
        if not solid(bx, f + 1, bz) and not solid(bx, f + 5, bz) then return false end
        if solid(bx, f + 1, bz) then
            if i < WALL_NEAR or not (solid(bx, f, bz) and solid(bx, f + 2, bz) and solid(bx, f + 3, bz)) then
                return false
            end
            for l = -3, 3 do   -- a wall as wide as her bow, not a pillar
                if not solid(bx + (if dx == 0 then l else 0), f + 2, bz + (if dz == 0 then l else 0)) then return false end
            end
            -- The face towards the player, their line through its middle.
            local c = {
                if dx ~= 0 then bx + (if dx < 0 then 1 else 0) else cx + 0.5,
                f + 2.5,
                if dz ~= 0 then bz + (if dz < 0 then 1 else 0) else cz + 0.5,
            }
            local away = math.abs(if dx ~= 0 then c[1] - x else c[3] - z)
            local into = math.clamp(away - 5, 1.5, 4)   -- the bow's tip into the room
            local ux, uz = -dx, -dz
            local old = arrivals[player]
            if old then finish(old) end
            breaches += 1
            local yaw = yaw_of(ux, uz)
            local a: Arrival = {
                player = player, at = 0, c = c, u = { ux, uz },
                x = c[1] - ux * (TIP + SPRIT), y = f - SINK, z = c[3] - uz * (TIP + SPRIT), yaw = yaw,
                yaw0 = yaw, yaw1 = yaw, speed = T.WALL_SPEED,
                sibilo = core.sound_loop("incontro_vela:vela_sibilo", c[1], c[2], c[3], RANGE, 0.02),
                urlo = 0, hush = 0, loud = 1, breach = breaches, shot = false,
                phase = "arrive", since = 0, out = 0, talking = false, carried = false, even = false,
                wall = {
                    dx = dx, dz = dz, cell = { bx, bz }, floor = f,
                    stop = { c[1] + ux * (into - TIP), c[3] + uz * (into - TIP) },
                    gone = into + SPRIT + 1, kept = {},
                },
            }
            core.sound_loop_pitch(a.sibilo, 0.5)
            core.net.send(0, string.format("open\t%d\t%.2f\t%.2f\t%.2f\t%.2f\t%.2f\t%.2f\twall\t%.2f\t%d\t%d",
                a.breach, c[1], c[2], c[3], c[1] + ux, c[2], c[3] + uz, T.WALL_SIZE, CUT, 40))
            arrivals[player] = a
            return true
        end
    end
    return false
end

-- The hole her bow makes: the wall's cells round the breach, kept to be put back.
local function carve(a: Arrival)
    local w = a.wall
    if w == nil then return end
    for deep = 0, 1 do
        for l = -3, 3 do
            for h = 0, if math.abs(l) == 3 then 3 else 4 do
                local x = w.cell[1] + w.dx * deep + (if w.dx == 0 then l else 0)
                local z = w.cell[2] + w.dz * deep + (if w.dz == 0 then l else 0)
                local y = w.floor + h
                local id = core.get_block(x, y, z)
                if id and id ~= 0 then
                    table.insert(w.kept, { x, y, z, id })
                    core.set_block(x, y, z, 0)
                end
            end
        end
    end
    for h = 0, 4, 2 do core.net.send(0, string.format("dust\t%.2f\t%.2f\t%.2f", a.c[1], w.floor + h, a.c[3])) end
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
        urlo = 0, hush = 0, loud = 1, breach = breaches, shot = false,
        phase = "arrive", since = 0, out = 0, talking = false, carried = false, even = false,
    }
    core.sound_loop_pitch(a.sibilo, 0.5)
    core.net.send(0, string.format("open\t%d\t%.2f\t%.2f\t%.2f\t%.2f\t%.2f\t%.2f", a.breach, c[1], c[2], c[3], c[1] + ux, c[2], c[3] + uz))
    arrivals[player] = a
    return true
end

-- Out of the breach: the ship, with Vela at her stern, screaming still.
local function come_through(a: Arrival)
    -- A thing's model is drawn facing the other way from a machine's at the
    -- same yaw: through a wall she is a thing, turned round to come bow first.
    local turn = if a.wall then math.pi else 0
    local ship, rig = thing(HULL, a.x, a.y, a.z, a.yaw + turn), thing(RIG, a.x, a.y, a.z, a.yaw + turn)
    a.ship, a.rig = ship, rig
    if ship == 0 or rig == 0 then return end
    -- Through a wall she is no machine: one would hit the wall and the floor
    -- she is stuck in. The mod moves her as a thing (sail_wall).
    if not a.wall then
        core.craft.make(ship, "rotor", 20000, 3.1, 2, 10, 0.1, 18, 0.5)
        core.craft.mount(rig, ship, 0, 0, 0)
    end
    local at = if a.wall then BOW else STERN
    local id = core.spawn_mob("vela:vela", a.x, a.y + at[2], a.z)
    if id == 0 then return end
    a.vela = id
    if a.wall then core.mob_ride(id, ship, -at[1], at[2], -at[3]) else core.mob_ride(id, ship, at[1], at[2], at[3]) end
    core.mob_act(id, "point", "incontro_vela:sabre")
    local face = F.new(id, "vela")
    a.face = face
    F.feel(face, "angry", 0)
    -- Her mouth wide open while the scream lasts: faces.luau changes only what changed.
    core.mob_wear(id, 2, core.model_id("vela:mouth_open"))
    face.mouth = "open"
    core.play_sound("incontro_vela:vela_squarcio", a.c[1], a.c[2], a.c[3])
    carve(a)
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
    if a.vela then
        local vx, vy, vz = core.mob_pos(a.vela)
        if vx then core.sound_loop_move(a.urlo, vx, vy + 1.6, vz) end
    end
end

-- Where her keel is this tick. Arriving: at her speed along her heading,
-- slowing and turning to a stop. Then bobbing on the air while Vela is down;
-- going: off ahead, faster and faster, into the breach she tears there.
-- Through the wall: her bow comes on at speed and stops dead, stuck; the crash
-- cuts her scream short. Carrying the player off: back the way she came.
local function sail_wall(a: Arrival, w: Wall, dt: number)
    local ux, uz = a.u[1], a.u[2]
    if a.phase == "arrive" then
        local left = (w.stop[1] - a.x) * ux + (w.stop[2] - a.z) * uz
        local step = T.WALL_SPEED * dt
        if left <= step then
            a.x, a.z, a.speed = w.stop[1], w.stop[2], 0
            a.phase, a.since = "wait", a.at
            core.net.send(0, string.format("dust\t%.2f\t%.2f\t%.2f", a.c[1] + ux * 3, w.floor, a.c[3] + uz * 3))
            core.play_sound("vela:peg", a.c[1] + ux * 3, w.floor, a.c[3] + uz * 3)
            if a.sibilo ~= 0 then core.sound_loop_stop(a.sibilo); a.sibilo = 0 end
            a.hush = math.min(a.hush, a.at + CUT_SHORT)
            if a.face then
                a.face.mouth = ""
                F.feel(a.face, "happy", 0)
            end
        else
            a.x += ux * step
            a.z += uz * step
            a.speed = T.WALL_SPEED
        end
    elseif a.phase == "carry" then
        local t = (a.at - a.since) / 20
        a.speed = -math.clamp(3 * (t - T.CARRY_AWAY), 0, T.WALL_SPEED)
        a.x += ux * a.speed * dt
        a.z += uz * a.speed * dt
    else
        a.speed = 0
    end
    for _, id in { a.ship, a.rig } do
        if id then
            core.ecs.set(id, "x", a.x)
            core.ecs.set(id, "y", a.y)
            core.ecs.set(id, "z", a.z)
        end
    end
end

local function sail(a: Arrival, s: number, dt: number)
    local w = a.wall
    if w then
        sail_wall(a, w, dt)
        return
    end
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
    if a.ship then core.craft.place(a.ship, a.x, a.y, a.z, a.yaw, speed) end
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
    local w = a.wall
    if w then cy = math.min(math.max(f[2], t[2]) + 0.6, w.floor + 3.0) end   -- a jump, under the ceiling
    local u = 1 - k
    local x = u * u * f[1] + 2 * u * k * cx + k * k * t[1]
    local y = u * u * f[2] + 2 * u * k * cy + k * k * t[2]
    local z = u * u * f[3] + 2 * u * k * cz + k * k * t[3]
    core.mob_place(a.vela, x, y, z)
    core.mob_face(a.vela, x + (t[1] - f[1]), z + (t[3] - f[3]))
    if w then return end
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
    local near = if a.wall then 2.5 else DOWN_AT
    local lx, lz = px + dx / l * near, pz + dz / l * near
    if a.wall then   -- towards the bow, not her keel's middle back in the wall
        local bx, _, bz = on_ship(a, 0, 0, TIP)
        dx, dz = bx - px, bz - pz
        l = math.max(math.sqrt(dx * dx + dz * dz), 0.01)
        lx, lz = px + dx / l * near, pz + dz / l * near
    end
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

-- In the backrooms: she takes hold of the player, her cutlass pointing at the breach.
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
-- out by the portal home; the ship backs off through the wall, the breach
-- shuts and the wall mends. `t`: seconds since they were both on the bow.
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
            local px, py, pz = core.player_pos(a.player)
            local lx, ly, lz = core.player_look(a.player)
            if px and lx then
                core.net.send(a.player, string.format("flash\t%.2f\t%.2f\t%.2f", px + lx * 0.6, py + 1.6 + ly * 0.6, pz + lz * 0.6))
            end
            core.play_sound("incontro_vela:vela_squarcio", a.c[1], a.c[2], a.c[3])
        end
        if t >= T.CARRY_AWAY then
            a.carried = false
            core.player_place(a.player, HOME[1], HOME[2], HOME[3], 0, -0.1, -1)
            -- And Vela with them no more: back aboard, as far as anybody saw.
            if a.vela then core.mob_remove(a.vela); a.vela = nil; a.face = nil end
            -- What is left of the scream rings on round them, under what she says.
            if a.urlo ~= 0 then
                core.sound_loop_move(a.urlo, HOME[1], HOME[2] + 1.6, HOME[3])
                a.loud = 0.35
            end
        else
            hold(a)
        end
    end
    -- Her goodbye, once their own screen has them there: said at once, it was
    -- heard from where they had been, too far off.
    if not a.carried and not a.even and t >= T.CARRY_EVEN then
        a.even = true
        local v, even = V[langs[a.player] or "it"], "Siamo pari. Quella è la tua porta."
        core.notice(a.player, "Vela: " .. (v.words[even] or even))
        if v.lines[even] then core.play_sound(v.lines[even].sound, HOME[1], HOME[2] + 1.6, HOME[3]) end
    end
    local w = a.wall
    if w and a.ship then
        local back = (w.stop[1] - a.x) * a.u[1] + (w.stop[2] - a.z) * a.u[2]
        if back >= w.gone or t >= T.CARRY_GONE then
            if a.vela then core.mob_ride(a.vela, 0); core.mob_remove(a.vela); a.vela = nil; a.face = nil end
            if a.rig then core.ecs.kill(a.rig); a.rig = nil end
            core.ecs.kill(a.ship)
            a.ship = nil
            core.net.send(0, "shut\t" .. a.breach)
            mend(a)
            a.since = a.at - math.floor(T.CARRY_GONE * 20)   -- from here, the breach's last two seconds
        end
    end
    if a.ship == nil and t >= T.CARRY_GONE + 2.5 then finish(a) end
end

-- The scene: her cutlass put away, and her statuette given, when the lines say so.
local function sheathe(s: Talk.Scene)
    local a = arrivals[s.player]
    if a and a.vela then core.mob_act(a.vela, "", "") end
end
local function give(s: Talk.Scene)
    core.give_item(s.player, "morsalto:statuette", 1)
end
local scene = require("@self/scene")
local STEPS: { Talk.Step } = scene(sheathe, give)
local STEPS_WALL: { Talk.Step } = scene(sheathe, give, true)

local function talk(a: Arrival)
    local face = a.face
    if a.vela == nil or face == nil then return end
    local v = V[langs[a.player] or "it"]
    local actors: { [string]: Talk.Actor } = {
        vela = { id = a.vela, name = "Vela", colour = "110,215,200", voice = "incontro_vela:vela_mormorio", beat = MURMUR, up = 1.6, face = face, lines = v.lines },
    }
    a.talking = true
    local player = a.player
    Talk.start(player, actors, if a.wall then STEPS_WALL else STEPS, function()
        if arrivals[player] ~= a then return end
        if a.wall then grab(a) else go_up(a) end
    end, v.words)
end

-- Away: she screams again from the stern, a breach tears open ahead and the
-- ship sails into it, faster and faster. `t`: seconds since she was back aboard.
local function leave(a: Arrival, t: number)
    if t >= T.OUT_SCREAM and a.urlo == 0 and t < T.OUT_GONE and a.vela then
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
        core.net.send(0, string.format("open\t%d\t%.2f\t%.2f\t%.2f\t%.2f\t%.2f\t%.2f\tout", a.out, cx, cy, cz, cx + fx, cy, cz + fz))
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
        if begin_wall(player) then
            core.notice(player, "Un sibilo, dietro il muro. Sempre più forte...")
        else
            core.notice(player, "Guarda un muro tra 7 e 14 passi: è lì che arriva.")
        end
    elseif begin(player) then
        core.notice(player, "Un sibilo, lontano. Sempre più forte...")
    end
end

-- In the backrooms, by itself: the first time a player is lost on Level 0
-- (its rooms' floors at 20, air from 21 to 25) for LOST_FOR seconds, as soon as
-- they look at a wall at the right distance. Once a player, by their name.
local lost: { [number]: number } = {}
local ticks = 0
local function lost_tick()
    ticks += 1
    if ticks % 10 ~= 0 or not backrooms() then return end
    for _, p in core.players() do
        local _, y = core.player_pos(p)
        local key = "visto:" .. core.player_name(p)
        if arrivals[p] or y == nil or y < 21 or y >= 26 or core.storage_get(key) ~= "" then continue end
        lost[p] = (lost[p] or 0) + 0.5
        if lost[p] >= LOST_FOR and begin_wall(p) then
            core.storage_set(key, "1")
            lost[p] = nil
            core.notice(p, "Un sibilo, dietro il muro. Sempre più forte...")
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
    lost_tick()
    for _, a in table.clone(arrivals) do
        local s = a.at / 20
        a.at += 1
        if core.player_pos(a.player) == nil then
            finish(a)
            continue
        end
        if a.phase == "arrive" or (a.phase == "wait" and not a.wall) then sound(a, s) end
        screaming(a)
        if s >= T.TEAR and a.ship == nil then come_through(a) end
        if a.ship then sail(a, s, dt) end
        -- Close on her as the stern comes through: where she is, how fast the ship goes and which way.
        if a.vela and not a.wall and s >= T.SHOT_FROM and s < T.SHOT_TO then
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
        local jump = if a.wall then T.WALL_JUMP else T.SWING
        if a.phase == "arrive" and not a.wall and s >= T.TEAR + T.CRUISE + T.BRAKE then
            a.phase, a.since = "wait", a.at
            if a.face then F.feel(a.face, "happy", 0) end   -- there: a grin
        elseif a.phase == "wait" and since >= (if a.wall then T.WALL_WAIT else T.WAIT) then
            go_down(a)
        elseif a.phase == "down" then
            swing(a, since / jump)
            if since >= jump and a.vela and a.to then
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
                if a.wall then grab(a) else go_up(a) end
            end
        elseif a.phase == "grab" then
            hold(a)
            if since >= jump then a.phase, a.since = "carry", a.at end
        elseif a.phase == "carry" then
            carry(a, since)
        elseif a.phase == "up" then
            a.to = { on_ship(a, STERN[1], STERN[2], STERN[3]) }
            swing(a, since / T.SWING)
            if since >= T.SWING and a.vela and a.ship then
                core.net.send(0, "rope_off")
                core.mob_ride(a.vela, a.ship, STERN[1], STERN[2], STERN[3])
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
