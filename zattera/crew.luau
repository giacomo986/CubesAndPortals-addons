--!strict
-- A crew that lives on a moving deck: a short walk, a stop, a look at the sea
-- or at whoever is near. Everything here is in the deck's own frame (r to its
-- right, a ahead), so a turn or a lean changes nothing; whoever carries them
-- puts them there (core.mob_ride). The same file is in morsalto and zattera.
local C = {}

local PACE = 1.1             -- metres a second
local SPIN = 4.5             -- radians a second
local APART = 0.8            -- metres between two of them, or one and a player
local NOTICE = 2.6           -- metres: a player this near is looked at
local STAY = { 80, 240 }     -- ticks they stand somewhere
local STRIDE = 11            -- ticks between two steps

export type Hand = {
    id: number, r: number, a: number,
    face: number,                 -- radians from the bow, to the right
    to: { { number } },           -- what is left of the way
    look: number?,                -- where they turn to when there; nil is as they are
    wait: number,                 -- ticks before they set off again
    walked: number,               -- ticks walking
    post: { number }?,            -- a place that is theirs: r, a, face. They go there and stay
    there: boolean,               -- at their post
}
-- What a deck is: how fine a grid ways are sought on, how far it goes (r and a
-- to each side), where a body fits, and which way the sea is seen from there.
export type Deck = { step: number, r: number, a: number, free: (number, number) -> boolean, sea: (number, number) -> number? }

function C.new(id: number, r: number, a: number): Hand
    return { id = id, r = r, a = a, face = 0, to = {}, look = nil, wait = STAY[1], walked = 0, post = nil, there = false }
end

local function near(list: { { number } }, r: number, a: number, far: number): boolean
    for _, o in list do
        if (o[1] - r) ^ 2 + (o[2] - a) ^ 2 < far * far then return true end
    end
    return false
end

local function clear(d: Deck, taken: { { number } }, r: number, a: number, r2: number, a2: number): boolean
    local n = math.ceil(math.sqrt((r2 - r) ^ 2 + (a2 - a) ^ 2) / 0.15)
    for k = 1, n do
        local x, y = r + (r2 - r) * k / n, a + (a2 - a) * k / n
        if not d.free(x, y) or near(taken, x, y, APART) then return false end
    end
    return true
end

-- Where one can get to from here, a grid's point each, and how.
local function reach(d: Deck, h: Hand, taken: { { number } }): ({ { number } }, { [number]: number })
    local s, wide = d.step, 1000
    local function key(i: number, j: number): number return (i + 500) * wide + j + 500 end
    local i0, j0 = math.round(h.r / s), math.round(h.a / s)
    local seen: { { number } } = { { i0, j0 } }
    local from: { [number]: number } = { [key(i0, j0)] = 0 }
    local at = 1
    while at <= #seen do
        local i, j = seen[at][1], seen[at][2]
        for _, w in { { 1, 0 }, { -1, 0 }, { 0, 1 }, { 0, -1 } } do
            local x, y = i + w[1], j + w[2]
            if from[key(x, y)] == nil and math.abs(x * s) <= d.r and math.abs(y * s) <= d.a
                and d.free(x * s, y * s) and not near(taken, x * s, y * s, APART) then
                from[key(x, y)] = at
                table.insert(seen, { x, y })
            end
        end
        at += 1
    end
    local points: { { number } } = {}
    local back: { [number]: number } = {}
    for n, c in seen do
        points[n] = { c[1] * s, c[2] * s }
        back[n] = from[key(c[1], c[2])]
    end
    return points, back
end

-- The way to the nth of those points, its needless corners left out.
local function way(d: Deck, h: Hand, taken: { { number } }, points: { { number } }, back: { [number]: number }, n: number): { { number } }
    local all: { { number } } = {}
    while n > 0 do
        table.insert(all, 1, points[n])
        n = back[n]
    end
    local out: { { number } } = {}
    local r, a, k = h.r, h.a, 1
    while k <= #all do
        local far = k
        for m = #all, k + 1, -1 do
            if clear(d, taken, r, a, all[m][1], all[m][2]) then
                far = m
                break
            end
        end
        table.insert(out, all[far])
        r, a, k = all[far][1], all[far][2], far + 1
    end
    return out
end

local function set_off(d: Deck, h: Hand, taken: { { number } })
    h.wait = math.random(STAY[1], STAY[2])
    local points, back = reach(d, h, taken)
    local best = 0
    if h.post then
        local least = math.huge
        for n, p in points do
            local far = (p[1] - h.post[1]) ^ 2 + (p[2] - h.post[2]) ^ 2
            if far < least then best, least = n, far end
        end
        h.look = h.post[3]
        h.wait = 20
        h.to = way(d, h, taken, points, back, best)
        if least < (2 * d.step) ^ 2 then table.insert(h.to, { h.post[1], h.post[2] }) end
        return
    end
    -- To the side to look at the sea more often than not, and never far.
    local sea = math.random() < 0.65
    for _ = 1, 30 do
        local n = math.random(#points)
        local p = points[n]
        local far = math.sqrt((p[1] - h.r) ^ 2 + (p[2] - h.a) ^ 2)
        local out = d.sea(p[1], p[2])
        if far > 1.2 and far < 8 and (not sea or out) then
            h.to, h.look = way(d, h, taken, points, back, n), out
            return
        end
    end
end

local function turn(h: Hand, to: number, dt: number)
    local by = math.atan2(math.sin(to - h.face), math.cos(to - h.face))
    h.face += math.clamp(by, -SPIN * dt, SPIN * dt)
end

-- Every tick. `players` is where those on the deck are; `stepped` is called at each step.
function C.tick(d: Deck, hands: { [number]: Hand }, players: { { number } }, dt: number, stepped: (number) -> ())
    for id, h in hands do
        -- Where everybody else is, and where they are going to stop.
        local taken = table.clone(players)
        for other, o in hands do
            if other ~= id then
                table.insert(taken, { o.r, o.a })
                if #o.to > 0 then table.insert(taken, o.to[#o.to]) end
            end
        end
        h.there = false
        local next_ = h.to[1]
        if next_ then
            local dr, da = next_[1] - h.r, next_[2] - h.a
            local far = math.sqrt(dr * dr + da * da)
            local go = math.min(PACE * dt, far)
            if far < 0.02 then
                table.remove(h.to, 1)
                continue
            end
            local heading = math.atan2(dr, da)
            turn(h, heading, dt)
            -- Turned first, then off: nobody walks sideways. And not into somebody who has come in the way.
            if math.cos(heading - h.face) < 0.7 then continue end
            local r, a = h.r + dr / far * go, h.a + da / far * go
            for _, o in taken do
                local now = (o[1] - h.r) ^ 2 + (o[2] - h.a) ^ 2
                if now < APART * APART and (o[1] - r) ^ 2 + (o[2] - a) ^ 2 < now then
                    h.to, h.wait = {}, math.random(20, 60)
                    break
                end
            end
            if #h.to == 0 then continue end
            h.r, h.a = r, a
            h.walked += 1
            if h.walked % STRIDE == 0 then stepped(id) end
            continue
        end
        if h.post and (h.r - h.post[1]) ^ 2 + (h.a - h.post[2]) ^ 2 < 0.01 then
            h.there = true
            turn(h, h.post[3], dt)
            continue
        end
        h.wait -= 1
        local who: number? = nil
        for _, p in players do
            if (p[1] - h.r) ^ 2 + (p[2] - h.a) ^ 2 < NOTICE * NOTICE then who = math.atan2(p[1] - h.r, p[2] - h.a) end
        end
        local to = who or h.look
        if to then turn(h, to, dt) end
        if h.wait <= 0 then set_off(d, h, taken) end
    end
end

return C
