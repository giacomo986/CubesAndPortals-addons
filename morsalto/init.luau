--!strict
-- morsalto: Captain Vela's flying ship. A prototype to sail her.
--
-- /morsalto brings her over whoever calls, where she flies round and round;
-- called again, she starts over there. "/morsalto sali" puts them on her deck,
-- "/morsalto scendi" back where they called her from, "/morsalto via" sends her
-- away. Anybody aboard takes the wheel with a right click on it (or
-- "/morsalto timone") and lets go with another; let go, she stays where she is.
-- "/morsalto equipaggio" takes the story's characters near the caller aboard,
-- "/morsalto sbarca" puts them down again; one called from her deck is on it.
-- Aboard they walk about, stop and look at the sea (crew.luau); Vela goes to
-- the wheel and stays there, or beside whoever takes it. Her own four sailors
-- (make_crew.py) come aboard with her and go with her: Bartolo the boatswain,
-- Nina the lookout at the bow, Ferro the gunner and Tappo the ship's boy with
-- his mop; "sbarca" leaves them aboard.
--
-- She is the engine's flying vehicle (core.craft, "rotor"), which is one box,
-- twenty metres long at most: the deck is its top. Rail, cabin, masts, bow and
-- wheel are boxes of the same kind with nothing drawn (SOLID), each driven
-- every tick to where it belongs on her.

if core.side() == "client" then
    -- The player's side: which keys are down, told while they are at the wheel.
    local KEYS: { [string]: { number } } = { key_w = { 1, 1 }, key_s = { 1, -1 }, key_d = { 2, 1 }, key_a = { 2, -1 },
                                             key_space = { 3, 1 }, key_shift = { 3, -1 } }
    local down: { [string]: boolean } = {}
    local helm, told = false, ""
    local before: number? = nil   -- the view they had

    core.event.on("core:net_message", function(ev)
        local on = ev.text == "helm"
        if on == helm then return end
        helm, down, told = on, {}, ""
        -- From behind, over the deck: at the eye there are only masts and sails.
        if on then
            before = core.view(0)
            core.view(20)
        else
            core.view(before or 0)
        end
    end)

    core.event.on("core:input", function(ev)
        if ev.action == "mouse_right" then
            if helm then ev.cancel = true end
            core.net.send(0, "use")   -- the server says whether it is the wheel
            return
        end
        local key = string.gsub(ev.action, "_up$", "")
        if not helm or KEYS[key] == nil then return end
        down[key] = key == ev.action
        local want = { 0, 0, 0 }
        for name, held in down do
            if held then want[KEYS[name][1]] += KEYS[name][2] end
        end
        local text = `{want[1]} {want[2]} {want[3]}`
        if text ~= told then
            told = text
            core.net.send(0, text)
        end
    end)
    return
end

core.net.open()
local C = require("@self/crew")
local HULL = core.register_model("morsalto:hull", "morsalto.gltf")
local RIG = core.register_model("morsalto:rig", "morsalto_rig.gltf")
local NOTHING = core.register_model("morsalto:nothing", "nothing.gltf")
local THING = "morsalto:ship"
core.ecs.component(THING, { "part" })   -- a thing needs a component to be one; its field is not used

local DECK = 4                       -- metres over the keel (make_morsalto.py's DECK)
local HALF_W, HALF_L = 3.1, 10       -- the box under it
-- What is solid besides: x to her right, up, ahead, turned by, half its width,
-- height and length. Not touching one another: the engine pushes apart
-- vehicles that do.
local SOLID: { { number } } = {
    { 0, DECK + 0.1, -11.4, 0, 3.3, 1.75, 2.1 },      -- the cabin
    { 0, DECK - 1, 11.6, 0, 2.3, 0.5, 1.5 },          -- the deck's end at the bow
    { 0, DECK + 0.1, 5.5, 0, 0.45, 4, 0.45 },         -- the masts
    { 0, DECK + 0.1, -1.5, 0, 0.45, 4, 0.45 },
    { 0, DECK + 0.1, -7.25, 0, 0.45, 4, 0.45 },
    { 0, DECK + 0.1, -4.8, 0, 0.6, 1.1, 0.25 },       -- the wheel
}
-- The rail, as straight stretches along her side from the cabin to the bow:
-- x, ahead, turned by, half its length. Higher than it is drawn, so nobody
-- goes over it by mistake.
local RAIL = { { 3.15, -2.62, 0, 6.58 }, { 3.02, 5.50, -0.084, 1.46 }, { 2.55, 8.25, -0.268, 1.25 }, { 1.71, 10.50, -0.460, 1.07 },
               { 0.71, 12.12, -0.687, 0.76 } }
for _, r in RAIL do
    for _, side in { 1, -1 } do
        table.insert(SOLID, { side * r[1], DECK + 0.1, r[2], side * r[3], 0.25, 0.8, r[4] })
    end
end

local ROUND, OVER = 28, 14           -- how wide she turns left to herself, and how high over the caller
local CRUISE, TOP, BACK = 4, 9, 3    -- metres a second: left to herself, driven, backwards
local PICK_UP, CLIMB = 2.5, 0.6      -- metres a second each second; how much of the engine's climb (6 m/s) she has
local TURN = 0.5                     -- radians a second at full wheel
local LEAN = 0.11                    -- radians (6 degrees) she leans into a turn at full wheel, less in a wider one
local SWAY = 1.2                     -- how quickly she leans and comes upright, each second
local LOOK = 30                      -- how far ahead she looks for hills
local HELM = -5.9                    -- where one stands at the wheel, this far ahead
local ABAFT, ASIDE = 2.5, 1.8        -- where on the deck one comes aboard
local LAG = 0.12                     -- seconds behind the server a player sees her
local REACH = 3.5                      -- from how far the wheel is taken

type Ship = {
    id: number, rig: number, parts: { number },
    x: number, y: number, z: number, up: number,   -- where she was called from, and how much higher she has to go for hills
    pilot: number?, keys: { number },
    turn: number,                                  -- radians a second she is turning
    lean: number,                                  -- radians she leans to her right
    still: boolean,                                -- let go of: she stays where she is
    crew: { [number]: C.Hand },                    -- the characters aboard (crew.luau)
    sailors: { [number]: string },                 -- of them, her own crew, by id: which of them
}

-- Her own crew (make_crew.py): they come with her and go with her. Where each
-- one is on the deck when she comes, a post that is theirs if any (right,
-- ahead, turned by), what they do standing still, and what they say to
-- whoever comes up to them.
type Sailor = { at: { number }, post: { number }?, idle: string?, lines: { string } }
local SAILORS: { [string]: Sailor } = {
    nostromo = { at = { 1.6, -1.5 }, lines = {
        "Bartolo (nostromo): Tieni le mani lontane dalle cime, o torni a casa con un dito in meno.",
        "Bartolo: Il vento fra i mondi non soffia mai due volte uguale. Lo dice la capitana, e ha ragione.",
        "Bartolo: Trent'anni di mare, e adesso navigo nell'aria. Il mio mare? Sparito, come la famiglia di lei.",
    } },
    vedetta = { at = { 0.8, 9.2 }, post = { 0, 10.4, 0 }, idle = "lookout", lines = {
        "Nina (vedetta): Niente squarci all'orizzonte... per ora.",
        "Nina: Da quassu' i portali si vedono prima che si aprano. Brillano come lucciole.",
        "Nina: Se avvisto una sentinella, sei il secondo a saperlo. Dopo la capitana.",
    } },
    cannoniere = { at = { -2, 3.6 }, lines = {
        "Ferro (cannoniere): I cannoni li carico io. Polvere di cristallo: il botto e' blu.",
        "Ferro: Questa lente me l'ha montata la capitana. Ci vedo attraverso il fumo... quasi.",
        "Ferro: Parla piu' forte. Le orecchie non sono piu' quelle di una volta.",
    } },
    mozzo = { at = { 1.6, 4.6 }, idle = "swab", lines = {
        "Tappo (mozzo): Attento, e' bagnato! L'ho appena lavato!",
        "Tappo: Un giorno avro' anch'io una nave tutta mia.",
        "Tappo: La capitana mi ha trovato in una citta' che cadeva a pezzi. Adesso la casa e' questa.",
    } },
}
for name in SAILORS do
    core.register_mob(`morsalto:{name}`, core.register_model(`morsalto:{name}`, `{name}.gltf`), 20, 2.0, "worker", 0)
end
local TALK, AGAIN = 2.2, 600   -- metres: how near one comes to be spoken to; ticks before the same one speaks again
local acting: { [number]: string } = {}   -- a sailor's clip, as last told
local spoke: { [number]: number } = {}    -- the tick a sailor last spoke
local said: { [number]: number } = {}     -- which line a sailor said last
local ticks = 0

local ships: { [number]: Ship } = {}   -- by the player who called her

local planted: { [number]: boolean } = {}   -- whose jump is taken (plant)
local hands: { [number]: Ship } = {}        -- who stood on which deck (keep_aboard)

local function wrap(a: number): number
    return math.atan2(math.sin(a), math.cos(a))
end

-- A place on her in the world's, her nose's tip and her lean counted.
local function on_her(p: CraftPose, x: number, up: number, ahead: number): (number, number, number)
    local s, c = math.sin(p.yaw), math.cos(p.yaw)
    local sr, cr = math.sin(p.roll), math.cos(p.roll)
    local right, high = x * cr + up * sr, up * cr - x * sr
    return p.x + c * right + s * ahead, p.y + high + ahead * math.sin(p.pitch), p.z + s * right - c * ahead
end

-- Where a player sees her: where she was LAG ago. Whoever is aboard is told
-- and put by this one.
local function seen(s: Ship): CraftPose?
    local now = core.craft.pose(s.id)
    if now == nil then return nil end
    local p: CraftPose = table.clone(now)
    p.x -= p.vx * LAG
    p.y -= p.vy * LAG
    p.z -= p.vz * LAG
    p.yaw -= s.turn * LAG
    return p
end

local function let_go(s: Ship)
    local p = s.pilot
    if p == nil then return end
    s.pilot, s.keys = nil, { 0, 0, 0 }
    if core.player_pos(p) == nil then return end
    core.ride(p, 0)
    core.net.send(p, "free")
    local pose = seen(s)
    if pose then
        local x, y, z = on_her(pose, 0, DECK + 0.3, HELM)
        core.player_place(p, x, y, z)
    end
end

local function take(s: Ship, player: number)
    if s.pilot then
        core.notice(player, "Al timone c'e' gia' qualcuno")
        return
    end
    -- Looking ahead and down a little, so that the view from behind is over the cabin.
    local pose = seen(s)
    if pose then
        local x, y, z = on_her(pose, 0, DECK + 0.3, HELM)
        core.player_place(player, x, y, z, math.sin(pose.yaw), -0.6, -math.cos(pose.yaw))
    end
    if not core.craft.seat(player, s.id, 0, DECK, HELM) then return end
    s.pilot, s.keys, s.still = player, { 0, 0, 0 }, true
    core.net.send(player, "helm")
    core.notice(player, "Al timone: {key:w} avanti, {key:s} indietro, {key:a} e {key:d} virano, {key:space} sale, {key:shift} scende. Clic destro per lasciarlo")
end

-- Where a place in the world is on her: to her right, ahead, and over the deck.
local function from_her(pose: CraftPose, x: number, y: number, z: number): (number, number, number)
    local dx, dz = x - pose.x, z - pose.z
    local sn, c = math.sin(pose.yaw), math.cos(pose.yaw)
    local sr, cr = math.sin(pose.roll), math.cos(pose.roll)
    local right, high = c * dx + sn * dz, y - pose.y
    return right * cr - high * sr, sn * dx - c * dz, high * cr + right * sr - DECK
end

-- Where a player is on a ship, the same way.
local function place_on(s: Ship, player: number): (number?, number, number)
    local x, y, z = core.player_pos(player)
    local pose = seen(s)
    if x == nil or y == nil or z == nil or pose == nil then return nil, 0, 0 end
    return from_her(pose, x, y, z)
end

-- The ship they are standing on, if any, and whether the wheel is in reach.
local function aboard(player: number): (Ship?, boolean)
    for _, s in ships do
        local right, ahead, up = place_on(s, player)
        if right and math.abs(right) < 4 and math.abs(ahead) < 14 and up > -1 and up < 4 then
            return s, right * right + (ahead + 4.8) ^ 2 < REACH * REACH
        end
    end
    return nil, false
end

-- Where somebody at this place on the deck may be at most: inside the rail and
-- the cabin's front, out of the masts and the wheel. `slack` is how far in they
-- may be before it counts.
local HALF = 0.3   -- of a body's width
local function kept(right: number, ahead: number, slack: number): (number, number)
    local r, a = right, math.clamp(ahead, -9.3 + HALF - slack, 11.6 + slack)
    for _, b in RAIL do
        if a < b[2] + b[4] + 0.05 then
            local most = math.max(b[1] + (a - b[2]) * math.tan(b[3]) - (0.25 + HALF) / math.cos(b[3]) + slack, 0)
            r = math.clamp(r, -most, most)
            break
        end
    end
    for n = 3, 6 do   -- SOLID's masts and wheel
        local b = SOLID[n]
        local w, l = b[5] + HALF - slack, b[7] + HALF - slack
        local x, z = r - b[1], a - b[3]
        if math.abs(x) < w and math.abs(z) < l then
            if w - math.abs(x) < l - math.abs(z) then r = b[1] + (if x < 0 then -w else w) else a = b[3] + (if z < 0 then -l else l) end
        end
    end
    return r, a
end

-- The characters who can be aboard, and where each goes when taken there. The
-- engine carries them (core.mob_ride); they turn and act as on the ground.
local PLACES: { [string]: { number } } = {
    ["vela:vela"] = { -1.4, -5.6 },          -- by her wheel
    ["pepe:pepe"] = { 1.6, 2 }, ["bruno:bruno"] = { -1.6, 2 },
    ["tobia:tobia"] = { -1.8, 7.6 }, ["lisandra:lisandra"] = { 1.4, 7.6 },
    ["morte:morte"] = { 0, 9.6 },
}
local NEAR = 16   -- metres
local AT_WHEEL = { 0, -5.44, 0 }   -- Vela's post: to her right, ahead, turned by
local ASIDE_OF_IT = { -1.4, -5.6, 0.5 }   -- while a player has the wheel

-- Where one of them can stand: as a player does, and not in what is drawn on
-- the deck with nothing solid in it, the hatch and the barrels (how far to her
-- right and ahead, and half its width).
local DRAWN = { { 0, 2.5, 1 }, { 2.25, 6.75, 0.5 }, { -2.25, 5.75, 0.5 }, { -2.25, -4.25, 0.5 } }
local deck: C.Deck = {
    step = 0.5, r = 3, a = 12,
    free = function(right: number, ahead: number): boolean
        local r, a = kept(right, ahead, -0.08)
        if math.abs(r - right) + math.abs(a - ahead) > 0.001 then return false end
        for _, d in DRAWN do
            if math.abs(right - d[1]) < d[3] + HALF and math.abs(ahead - d[2]) < d[3] + HALF then return false end
        end
        return true
    end,
    -- Over the rail, from beside it.
    sea = function(right: number, ahead: number): number?
        local side = if right < 0 then -1 else 1
        local r = kept(right + side * 0.5, ahead, -0.08)
        if math.abs(right) < 0.6 or math.abs(r - right) > 0.49 then return nil end
        return side * math.pi / 2
    end,
}

local steering: { [number]: boolean } = {}   -- Vela with her hands on the wheel

local function embark(s: Ship, id: number, right: number, ahead: number)
    for _, other in ships do other.crew[id] = nil end
    local r, a = kept(right, ahead, -0.1)
    -- Not into somebody who is there already.
    for _, at in s.crew do
        if math.abs(at.r - r) < 0.7 and math.abs(at.a - a) < 0.7 then r, a = kept(r, a + 1, -0.1) end
    end
    s.crew[id] = C.new(id, r, a)
end

-- Every tick: who is on the deck and not yet carried, what they do there
-- (crew.luau), and everybody's place, since she leans under them.
-- ponytail: up to 0.24.0-alpha.1 core.mob_ride takes no mod's thing (its id lost its
-- last digits on the way); there they are placed, by where she is going to be.
local function carry(s: Ship, pose: CraftPose, dt: number)
    for _, id in core.mob_ids(pose.x, pose.y + DECK, pose.z, NEAR, true) do
        if s.crew[id] or PLACES[core.mob_kind(id)] == nil then continue end
        local x, y, z = core.mob_pos(id)
        if x == nil then continue end
        local right, ahead, up = from_her(pose, x, y, z)
        -- One called by somebody on the deck comes out ahead of them, which may be past the rail: in the air.
        local out = math.abs(right) > 4 or math.abs(ahead) > 14
        if up > -1 and up < 2 and not (out and core.node_solid(core.get_block(math.floor(x), math.floor(y - 0.5), math.floor(z)))) then
            embark(s, id, right, ahead)
        end
    end
    local players = {}
    for _, p in core.players() do
        local right, ahead, up = place_on(s, p)
        if right and math.abs(up) < 2 then table.insert(players, { right, ahead }) end
    end
    for id, hand in s.crew do
        local kind = core.mob_kind(id)
        if kind == "" then
            s.crew[id] = nil
        elseif kind == "vela:vela" then
            -- The wheel is hers; a player who takes it has her beside them.
            local post = if s.pilot then ASIDE_OF_IT else AT_WHEEL
            if hand.post ~= post then hand.post, hand.to, hand.wait = post, {}, 0 end
        end
    end
    C.tick(deck, s.crew, players, dt, function(id)
        local who = string.match(core.mob_kind(id), "^%a+")
        local x, y, z = core.mob_pos(id)
        if who and x then core.play_sound(`{who}:step`, x, y, z) end
    end)
    -- Her crew: at their post or standing still, what they do there; a word to whoever comes up.
    for id, name in s.sailors do
        local hand, sailor = s.crew[id], SAILORS[name]
        if hand == nil then
            s.sailors[id] = nil
            continue
        end
        local still = #hand.to == 0
        local want = if sailor.idle and still and (sailor.post == nil or hand.there) then sailor.idle else ""
        if want ~= (acting[id] or "") then
            acting[id] = if want == "" then nil else want
            core.mob_act(id, want, "")
        end
        if not still or ticks - (spoke[id] or -AGAIN) < AGAIN then continue end
        for _, p in core.players() do
            local right, ahead, up = place_on(s, p)
            if right and math.abs(up) < 2 and (right - hand.r) ^ 2 + (ahead - hand.a) ^ 2 < TALK * TALK then
                said[id] = (said[id] or 0) % #sailor.lines + 1
                spoke[id] = ticks
                core.notice(p, sailor.lines[said[id]])
                break
            end
        end
    end
    local sr, cr = math.sin(pose.roll), math.cos(pose.roll)
    for id, at in s.crew do
        if core.mob_kind(id) == "vela:vela" then
            local helm = at.there and at.post == AT_WHEEL
            if helm ~= (steering[id] == true) then
                steering[id] = if helm then true else nil
                core.mob_act(id, if helm then "helm" else "", "")
            end
        end
        do
            local right, up = at.r * cr + DECK * sr, DECK * cr - at.r * sr
            if not core.mob_ride(id, s.id, right, up + at.a * math.sin(pose.pitch), at.a) then
                local x, y, z = on_her(pose, at.r, DECK, at.a)
                core.mob_place(id, x + pose.vx * dt, y + pose.vy * dt, z + pose.vz * dt)
            end
        end
    end
end

-- Everybody of the crew down where she was called from, side by side; her own
-- sailors stay aboard.
local function ashore(s: Ship)
    local n = 0
    for id in s.crew do
        if s.sailors[id] then continue end
        n += 1
        core.mob_ride(id, 0)
        if steering[id] then
            steering[id] = nil
            core.mob_act(id, "", "")
        end
        core.mob_place(id, s.x + (n - 1) % 3 - 1, s.y, s.z + 1 + (n - 1) // 3)
        s.crew[id] = nil
    end
end

-- Her sailors aboard as she comes, each where they belong.
local function man(s: Ship, pose: CraftPose)
    for name, sailor in SAILORS do
        local x, y, z = on_her(pose, sailor.at[1], DECK + 0.1, sailor.at[2])
        local id = core.spawn_mob(`morsalto:{name}`, x, y, z)
        if id == 0 then continue end
        embark(s, id, sailor.at[1], sailor.at[2])
        s.sailors[id] = name
        if sailor.post then s.crew[id].post = sailor.post end
    end
end

local function away(player: number)
    local s = ships[player]
    if s == nil then return end
    -- Whoever is aboard is put down where she was called from, not left up there to fall.
    if s.pilot then hands[s.pilot] = s end
    let_go(s)
    ships[player] = nil
    for p, on in hands do
        if on == s then
            hands[p] = nil
            if core.player_pos(p) then core.player_place(p, s.x, s.y, s.z) end
        end
    end
    ashore(s)
    for id in s.sailors do   -- hers go with her
        acting[id], spoke[id], said[id] = nil, nil, nil
        core.mob_remove(id)
    end
    for _, part in s.parts do core.ecs.kill(part) end
    core.ecs.kill(s.rig)
    core.ecs.kill(s.id)
end

local function thing(model: number, x: number, y: number, z: number, yaw: number): number
    local id = core.ecs.spawn(THING, x, y, z) or 0
    core.ecs.visible(id, true)
    core.ecs.model(id, model)
    core.ecs.set(id, "yaw", yaw)
    return id
end

local function come(player: number)
    away(player)   -- first: it may put them down
    local x, y, z = core.player_pos(player)
    local lx, _, lz = core.player_look(player)
    if x == nil or y == nil or z == nil or lx == nil then return end
    local flat = math.max(math.sqrt(lx * lx + lz * lz), 0.01)
    lx, lz = lx / flat, lz / flat
    -- Ahead of them, side on, going the way she will go round.
    local sx, sy, sz, yaw = x + lx * ROUND, y + OVER, z + lz * ROUND, math.atan2(-lz, -lx)
    local id, rig = thing(HULL, sx, sy, sz, yaw), thing(RIG, sx, sy, sz, yaw)
    core.craft.make(id, "rotor", 20000, HALF_W, DECK / 2, HALF_L, 0.1, TOP * 2, TURN)
    core.craft.mount(rig, id, 0, 0, 0)
    local s: Ship = { id = id, rig = rig, parts = {}, x = x, y = y, z = z, up = 0, pilot = nil, keys = { 0, 0, 0 }, turn = 0, lean = 0, still = false, crew = {}, sailors = {} }
    local at = core.craft.pose(id)
    if at == nil then return end
    for i, b in SOLID do
        local px, py, pz = on_her(at, b[1], b[2], b[3])
        s.parts[i] = thing(NOTHING, px, py, pz, yaw + b[4])
        core.craft.make(s.parts[i], "rotor", 10, b[5], b[6], b[7], 0.1, 80, 4)   -- ten kilos: she does not feel them
    end
    ships[player] = s
    man(s, at)
end

-- On her deck, beside the mainmast, towards the stern, looking ahead.
local function board(player: number, pose: CraftPose)
    local x, y, z = on_her(pose, ASIDE, DECK + 0.3, -ABAFT)
    core.player_place(player, x, y, z, math.sin(pose.yaw), 0, -math.cos(pose.yaw))
end

-- Her statuette: used on the ground it calls her, ahead of where one looks;
-- used again while she is there, it takes them aboard. It is not spent.
core.register_item("morsalto:statuette", 1)
core.register_model("morsalto:statuette_held", "statuette_held.gltf")
core.event.on("core:used", function(ev)
    if ev.cancel or ev.held ~= "morsalto:statuette" then return end
    ev.cancel = true
    local s = ships[ev.player]
    local pose = s and seen(s)
    if pose then
        board(ev.player, pose)
    else
        come(ev.player)
        core.notice(ev.player, "La Morsalto arriva. Usa di nuovo la statuina per salire a bordo")
    end
end)

core.command("morsalto", "[sali | timone | scendi | equipaggio | sbarca | via] -- the Morsalto flies over you; sali: on her deck, timone: at the wheel, scendi: back down, equipaggio: the characters near you aboard, sbarca: them back down, via: away", "admin")
local function order(ev: { player: number, args: string })
    local s = ships[ev.player]
    local pose = s and seen(s)
    if ev.args == "via" then
        away(ev.player)
    elseif ev.args == "" then
        come(ev.player)
    elseif s == nil or pose == nil then
        core.notice(ev.player, "Prima chiamala: /morsalto")
    elseif ev.args == "timone" then
        if s.pilot ~= ev.player then take(s, ev.player) end
    elseif ev.args == "equipaggio" then
        local x, y, z = core.player_pos(ev.player)
        if x == nil or y == nil or z == nil then return end
        local came = 0
        for _, id in core.mob_ids(x, y, z, NEAR, true) do
            local place = PLACES[core.mob_kind(id)]
            if place and s.crew[id] == nil then
                embark(s, id, place[1], place[2])
                came += 1
            end
        end
        if came == 0 then core.notice(ev.player, "Nessuno dei personaggi e' qui vicino") end
    elseif ev.args == "sbarca" then
        ashore(s)
    else
        if s.pilot == ev.player then let_go(s) end
        if ev.args == "sali" then
            board(ev.player, pose)
        elseif ev.args == "scendi" then
            hands[ev.player] = nil
            core.player_place(ev.player, s.x, s.y, s.z)
        end
    end
end
core.event.on("core:command", function(ev)
    if ev.name == "morsalto" then order(ev) end
end)
-- For the story's other mods, to call her or give her an order as the command does (and for a test).
core.event.define("morsalto:order", { fields = { player = "number", args = "string" }, cancellable = false })
core.event.on("morsalto:order", order)

core.event.on("core:net_message", function(ev)
    local mine: Ship? = nil
    for _, s in ships do
        if s.pilot == ev.player then mine = s end
    end
    if ev.text == "use" then
        if mine then
            let_go(mine)
        else
            local s, near = aboard(ev.player)
            if s and near then take(s, ev.player) end
        end
    elseif mine then
        -- From a player's machine: three numbers, each held to -1..1.
        local a, b, c = string.match(ev.text, "^(-?%d) (-?%d) (-?%d)$")
        if a and b and c then
            for i, v in { a, b, c } do mine.keys[i] = math.clamp(tonumber(v) or 0, -1, 1) end
        end
    end
end)

-- Who is aboard does not jump, on an engine that carries only who stands on her:
-- who is in the air she leaves behind, rail and all. The development version
-- carries them too. core.craft.place, which is as new, tells the two apart.
-- ponytail: 0.23.0-alpha.1 has it and does not carry; keep_aboard catches them.
-- And the engine lets a body out of a box it is already a hair inside, which a
-- ship under way does to who leans on her rail: who was on the deck and is into
-- something solid by more than SLACK is put back beside it. Flown up off it,
-- sent down or dead, one is nobody's hand.
local CARRIES = core.craft.place ~= nil
local TIP = 0.4   -- radians a rotor tips with its stick all the way over (the engine's kRotorTip)
local SLACK = 0.15
local SETTLE = 5                             -- ticks to leave them alone after that: their machine has to hear of it
local settling: { [number]: number } = {}
local function keep_aboard(player: number)
    local s = hands[player]
    if s == nil then return end
    local right, ahead, up = place_on(s, player)
    local pose = seen(s)
    if right == nil or pose == nil or up > 1.5 or math.abs(right) > 12 or math.abs(ahead) > 20 or s.pilot == player then
        hands[player] = nil
        return
    end
    local r, a = kept(right, ahead, SLACK)
    local left = settling[player] or 0
    settling[player] = if left > 1 then left - 1 else nil
    if left > 0 or (up > -0.6 and r == right and a == ahead) then return end
    settling[player] = SETTLE
    r, a = kept(right, ahead, -0.1)
    core.player_place(player, on_her(pose, r, DECK + 0.02, a))
end

local function plant()
    for _, p in core.players() do
        keep_aboard(p)
        local s = if next(ships) then aboard(p) else nil
        if s then
            local right, _, up = place_on(s, p)
            if right and math.abs(up) < 0.4 and s.pilot ~= p then hands[p] = s end
        end
        local on = s ~= nil and not CARRIES
        if on ~= (planted[p] == true) then
            planted[p] = if on then true else nil
            if on then core.body_movement(p, nil, nil, nil, 0) else core.body_movement(p) end
        end
    end
    for p in planted do
        if core.player_pos(p) == nil then planted[p], hands[p], settling[p] = nil, nil, nil end
    end
end

-- How fast ahead, which way to turn and how fast to rise (-1..1 both), left to herself.
local function alone(s: Ship, pose: CraftPose): (number, number, number)
    if s.still then return 0, 0, 0 end
    -- Round the place she was called to, keeping her distance from it.
    local dx, dz = pose.x - s.x, pose.z - s.z
    local far = math.max(math.sqrt(dx * dx + dz * dz), 0.01)
    dx, dz = dx / far, dz / far
    local pull = math.clamp((ROUND - far) / 10, -1, 1)
    local turn = wrap(math.atan2(-dz + dx * pull, -(dx + dz * pull)) - pose.yaw)
    -- Over what is in her way, and back down after it.
    local hill = core.raycast(pose.x, pose.y - 3, pose.z, math.sin(pose.yaw), 0, -math.cos(pose.yaw), LOOK)
    s.up = math.max(s.up + (if hill then 0.25 else -0.025), 0)
    return CRUISE, math.clamp(turn * 2, -1, 1), math.clamp((s.y + OVER + s.up - pose.y) * 0.3, -1, 1)
end

core.event.on("core:tick", function(ev)
    ticks += 1
    local dt = math.max(ev.dt, 0.001)
    plant()
    for player, s in ships do
        local pose = core.craft.pose(s.id)
        if pose == nil or core.player_pos(player) == nil then
            away(player)
            continue
        end
        if s.pilot and core.player_pos(s.pilot) == nil then let_go(s) end
        carry(s, pose, dt)
        local speed, turn, rise
        if s.pilot then
            speed, turn, rise = if s.keys[1] < 0 then -BACK else s.keys[1] * TOP, s.keys[2], s.keys[3] * CLIMB
        else
            speed, turn, rise = alone(s, pose)
        end
        -- Pushed along her nose and held from slipping sideways: the engine's own
        -- way, tipping the nose down, would tip the deck under who is on it.
        local fx, fz = math.sin(pose.yaw), -math.cos(pose.yaw)
        local now = pose.vx * fx + pose.vz * fz
        now += math.clamp(speed - now, -PICK_UP * dt, PICK_UP * dt)
        core.craft.push(s.id, fx * now - pose.vx, 0, fz * now - pose.vz)
        -- Into the turn, as a boat does, with her rail and all. Only where the
        -- engine's deck can lean with her (CARRIES).
        if CARRIES then s.lean += (turn * LEAN - s.lean) * math.min(SWAY * dt, 1) end
        local stick = s.lean / TIP
        core.craft.keys(s.id, 0, stick, rise, turn)
        s.turn = turn * TURN

        -- Each solid part to where it belongs when this tick is over.
        local after: CraftPose = table.clone(pose)
        after.x += fx * now * dt
        after.y += pose.vy * dt
        after.z += fz * now * dt
        after.yaw += turn * TURN * dt
        for i, b in SOLID do
            local is = core.craft.pose(s.parts[i])
            if is then
                local x, y, z = on_her(after, b[1], b[2], b[3])
                local vy = (y - is.y) / dt
                core.craft.push(s.parts[i], (x - is.x) / dt - is.vx, vy - is.vy, (z - is.z) / dt - is.vz)
                core.craft.keys(s.parts[i], 0, stick, vy / 6, wrap(after.yaw + b[4] - is.yaw) / dt / 4)
            end
        end
    end
end)

-- Last of all: each character's own mod turns it to whoever called it, twice a second.
core.event.on("core:tick", 100, function()
    for _, s in ships do
        local pose = core.craft.pose(s.id)
        if pose == nil then continue end
        for id, hand in s.crew do
            local x, _, z = core.mob_pos(id)
            local yaw = pose.yaw + hand.face
            if x then core.mob_face(id, x + math.sin(yaw) * 10, z - math.cos(yaw) * 10) end
        end
    end
end)
