--!strict
-- tobia: Tobia, the cursed groom, pale and grave in a rusty tailcoat. A prototype to look at him by.
--
-- The model (make_tobia.py) has the robot's clips and "death". A "worker": the
-- engine walks him where this file says. /tobia puts him down ahead of
-- whoever calls; he walks up, stops, says nothing and keeps
-- looking at them. Called again, he starts over; he stays until the world
-- goes.
--
-- He cannot die, and every blow makes him laugh: upright and all but still, his
-- head to one side and his eyes on whoever called him, then one slow step
-- nearer. Longer each time; then he is grave again. A game before 0.23 has neither
-- core.mob_undying nor core.mob_blows: there only a player's hand makes him
-- laugh, and he dies.
--
-- Every blow also leaves a dying copy of him on the ground: it falls, drags
-- itself to whoever called him, holds them by the ankles, slowed and hurting,
-- and a few seconds later is dead.
local MODEL = core.register_model("tobia:tobia", "tobia.gltf")
--                 name         model  hp  speed fight
core.register_mob("tobia:tobia", MODEL, 20, 2.0, "worker", 0)
core.mob_say_every("tobia:tobia", 2)   -- the sounds, his voice and his steps: pepe/make_sounds.py
local STRIDE = 9   -- ticks (20 a second) between two steps

-- His face (faces.luau): it changes, and the body has none of its own. Struck,
-- he wears a mad one for as long as he laughs.
local F = require("@self/faces")
F.setup("tobia", {}, { "mad" })

-- The copy: his laughing face, and clips of its own (fall, crawl, grab, death).
local COPY = core.register_model("tobia:copy", "tobia_copy.gltf")
core.register_mob("tobia:copy", COPY, 6, 2.0, "worker", 0)
core.mob_say_every("tobia:copy", 0.3)

local FROM, TO = 7, 2.5   -- how far ahead he appears, and how near he stops

local LAUGH, MORE, MOST = 80, 24, 192   -- ticks (20 a second): the first laugh, what each blow adds, the longest
local CHUCKLE = 40   -- ticks between two chuckles while he laughs
local STILL, NEAR = 30, 1.8   -- ticks before he takes his step, and nearer than this he takes none
local STEP, PACE = 40, 0.5   -- ticks the step lasts (its clip's two seconds), metres a second

-- `laugh` is how many ticks of laughing are left, `blows` those he has had,
-- `step` the ticks until he steps nearer; below 0 he is stepping, down to -STEP.
type Tobia = { id: number, arrived: boolean, face: F.Face, blows: number, laugh: number, step: number }
local called: { [number]: Tobia } = {}   -- by the player who called him

-- How many copies there can be, his and everybody's: one more, and the oldest dies.
local MANY = 8
local FALL, LIFE = 22, 160         -- ticks falling, and from the blow to its death
local DRAG = 24                    -- ticks between two pulls of its arms, heard
local CRAWL, REACH = 0.6, 1.6      -- metres a second, and how near its hands reach
local HURT, EVERY, SLOW = 1, 20, 0.45   -- what a hold takes, every so many ticks, and the walk it leaves
type Copy = { id: number, prey: number, age: number, does: string }
local copies: { Copy } = {}   -- the oldest first
local held: { [number]: boolean } = {}   -- the players slowed by a hold

local function put(player: number, x: number, y: number, z: number): number
    local old = called[player]
    if old then core.mob_remove(old.id) end
    called[player] = nil
    local id = core.spawn_mob("tobia:tobia", x, y, z)
    if id == 0 then return 0 end
    called[player] = { id = id, arrived = false, face = F.new(id), blows = 0, laugh = 0, step = -STEP }
    if core.mob_undying then core.mob_undying(id, true) end
    return id
end

core.command("tobia", "[plain | happy | angry | scared | sad] -- Tobia walks up to you; with a look, he puts it on", "admin")
core.event.on("core:command", function(ev)
    if ev.name ~= "tobia" then return end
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
core.register_item("tobia:statuette", 1)
core.register_model("tobia:statuette_held", "statuette_held.gltf")
core.event.on("core:used", function(ev)
    if ev.cancel or ev.held ~= "tobia:statuette" then return end
    ev.cancel = true
    for y = ev.y + 1, ev.y + 2 do
        if core.node_solid(core.get_block(ev.x, y, ev.z)) then return end
    end
    put(ev.player, ev.x + 0.5, ev.y + 1, ev.z + 0.5)
end)

local function leave_copy(tobia: Tobia, player: number)
    local x, y, z = core.mob_pos(tobia.id)
    local px, _, pz = core.player_pos(player)
    if x == nil or px == nil then return end
    -- Beside him, now on one side and now on the other, where there is room.
    local far = math.max(math.sqrt((px - x) ^ 2 + (pz - z) ^ 2), 0.01)
    local side = if tobia.blows % 2 == 0 then 0.8 else -0.8
    local cx, cz = x - (pz - z) / far * side, z + (px - x) / far * side
    if core.get_block(math.floor(cx), math.floor(y + 0.5), math.floor(cz)) ~= 0 then cx, cz = x, z end
    local id = core.spawn_mob("tobia:copy", cx, y, cz)
    if id == 0 then return end
    core.mob_face(id, px, pz)
    core.mob_act(id, "fall", "")
    table.insert(copies, { id = id, prey = player, age = 0, does = "fall" })
    if #copies > MANY then core.mob_hurt(copies[1].id, 1000, x, z) end
end

-- One tick of a copy's life; false once it is over.
local function drags(copy: Copy, holds: { [number]: boolean }): boolean
    local x, _, z = core.mob_pos(copy.id)
    if x == nil then return false end
    copy.age += 1
    if copy.age >= LIFE then
        core.mob_hurt(copy.id, 1000, x, z)
        return false
    end
    local px, py, pz = core.player_pos(copy.prey)
    if copy.age < FALL then return true end
    local does = "crawl"
    if px ~= nil then
        local _, y = core.mob_pos(copy.id)
        local dx, dz = px - x, pz - z
        local far = math.sqrt(dx * dx + dz * dz)
        core.mob_face(copy.id, px, pz)
        if far > REACH then
            core.mob_velocity(copy.id, dx / far * CRAWL, 0, dz / far * CRAWL)
            if copy.age % DRAG == 0 then core.play_sound("tobia:drag", x, py, z) end
        elseif math.abs(py - (y or py)) < 1 then
            does = "grab"
            holds[copy.prey] = true
            if copy.age % EVERY == 0 and not core.peaceful() then core.damage(copy.prey, HURT) end
        end
    end
    if does ~= copy.does then
        copy.does = does
        core.mob_act(copy.id, does, "")
    end
    return true
end

local function drag_copies()
    local holds: { [number]: boolean } = {}
    for i = #copies, 1, -1 do
        if not drags(copies[i], holds) then table.remove(copies, i) end
    end
    for player in holds do
        if not held[player] then core.player_factors(player, SLOW, 1, 1, 1, "tobia:hold") end
    end
    for player in held do
        if not holds[player] then core.player_factors(player, 1, 1, 1, 1, "tobia:hold") end
    end
    held = holds
end

local function struck(tobia: Tobia, player: number, blows: number)
    for _ = 1, math.min(blows - tobia.blows, MANY) do
        tobia.blows += 1
        leave_copy(tobia, player)
    end
    tobia.blows = blows
    tobia.laugh = math.min(LAUGH + MORE * (blows - 1), MOST)
    tobia.step = STILL
    local x, y, z = core.mob_pos(tobia.id)
    if x == nil then return end
    F.feel(tobia.face, "mad", 0)
    core.mob_place(tobia.id, x, y, z)   -- wherever he was going, he stops
    core.mob_act(tobia.id, "laugh", "")
end

core.event.on("core:hit", function(ev)
    if core.mob_blows then return end   -- the tick below hears every blow
    for player, tobia in called do
        if tobia.id == ev.target and not ev.killed then struck(tobia, player, tobia.blows + 1) end
    end
end)

-- One tick of his laughing: his eyes on the player, and once, a step nearer.
local function laughs(tobia: Tobia, player: number)
    tobia.laugh -= 1
    if tobia.laugh % CHUCKLE == 0 and tobia.laugh > 0 then
        local cx, cy, cz = core.mob_pos(tobia.id)
        if cx then core.play_sound("tobia:chuckle", cx, cy + 1.6, cz) end
    end
    if tobia.laugh == 0 then
        F.feel(tobia.face, "plain", 0)
        core.mob_act(tobia.id, "", "")
        return
    end
    local x, y, z = core.mob_pos(tobia.id)
    local px, _, pz = core.player_pos(player)
    if x == nil or px == nil then return end
    local dx, dz = px - x, pz - z
    local far = math.sqrt(dx * dx + dz * dz)
    if tobia.step > -STEP then
        tobia.step -= 1
        if tobia.step == -1 and far > NEAR then
            core.mob_act(tobia.id, "stalk", "")
            core.play_sound("tobia:step", x, y, z)
        end
        if tobia.step < 0 and far > NEAR then
            core.mob_velocity(tobia.id, dx / far * PACE, 0, dz / far * PACE)
        elseif tobia.step < 0 then
            tobia.step = -STEP   -- near enough
        end
        if tobia.step == -STEP then core.mob_act(tobia.id, "laugh", "") end
    end
    core.mob_face(tobia.id, px, pz)
end

local tick = 0
core.event.on("core:tick", function()
    tick += 1
    local faces: { F.Face } = {}
    for _, tobia in called do table.insert(faces, tobia.face) end
    F.tick(faces)
    drag_copies()
    for player, tobia in called do
        local blows = if core.mob_blows then core.mob_blows(tobia.id) else 0
        if blows > tobia.blows then
            struck(tobia, player, blows)
        elseif tobia.laugh > 0 then
            laughs(tobia, player)
        end
    end
    if tick % STRIDE == 0 then
        for _, tobia in called do
            local x, y, z = core.mob_pos(tobia.id)
            if x and core.mob_going(tobia.id) then core.play_sound("tobia:step", x, y, z) end
        end
    end
    if tick % 10 ~= 0 then return end   -- twice a second is enough to turn a head
    for player, tobia in called do
        local x, _, z = core.player_pos(player)
        if core.mob_pos(tobia.id) == nil then
            called[player] = nil
        elseif x ~= nil and not core.mob_going(tobia.id) then
            core.mob_face(tobia.id, x, z)
            if not tobia.arrived then
                tobia.arrived = true
            end
        end
    end
end)
