--!strict
-- Faces that change. The source is pepe/faces.luau; pepe/make_faces.py copies it
-- into each character's folder, so that every add-on stands on its own.
--
-- A character's body has no eyes, brows or mouth: it wears a look for the eyes
-- and one for the mouth (<who>_eyes_<look>.gltf, <who>_mouth_<look>.gltf), which
-- this puts on and changes. By itself a face blinks, looks aside now and then,
-- and shows what each blow does to it.
local ON_EYES, ON_MOUTH = 1, 2             -- core.mob_wear's slots
local SHUT = 3                             -- ticks (20 a second) a blink lasts
local BLINK_FROM, BLINK_TO = 40, 110       -- between one and the next
local HURT_FOR = 50                        -- how long a blow stays on a face

local LOOKS = { "plain", "happy", "angry", "scared", "sad" }

-- `look` until tick `till` (0: for good), talking until tick `talks`.
export type Face = { id: number, who: string, look: string, till: number, talks: number, blink: number, blows: number, eyes: string, mouth: string }

local F = { LOOKS = LOOKS }
type Looks = { eyes: { [string]: number }, mouths: { [string]: number }, struck: { string } }
local WHO: { [string]: Looks } = {}   -- whose face, by name
local own = ""                        -- the one this mod's setup registered last
local now = 0

-- Once, as the mod loads: the models, with any look of its own besides the
-- common ones; `blows` is how it takes the first blow, the second, and the rest.
function F.setup(who: string, blows: { string }, more: { string }?)
    local l: Looks = { eyes = {}, mouths = {}, struck = blows }
    WHO[who], own = l, who
    local function add(look: string, eyes: boolean, mouth: boolean)
        if eyes then l.eyes[look] = core.register_model(`{who}:eyes_{look}`, `{who}_eyes_{look}.gltf`) end
        if mouth then l.mouths[look] = core.register_model(`{who}:mouth_{look}`, `{who}_mouth_{look}.gltf`) end
    end
    for _, look in LOOKS do add(look, true, true) end
    for _, look in { "shut", "left", "right" } do add(look, true, false) end
    for _, look in more or {} do add(look, true, true) end
    add("open", false, true)
end

-- The same for a face another mod registers (`depends` on it): a scene's.
function F.borrow(who: string, blows: { string })
    local l: Looks = { eyes = {}, mouths = {}, struck = blows }
    WHO[who] = l
    for _, look in LOOKS do
        l.eyes[look], l.mouths[look] = core.model_id(`{who}:eyes_{look}`), core.model_id(`{who}:mouth_{look}`)
    end
    for _, look in { "shut", "left", "right" } do l.eyes[look] = core.model_id(`{who}:eyes_{look}`) end
    l.mouths.open = core.model_id(`{who}:mouth_open`)
end

function F.feel(f: Face, look: string, ticks: number)
    f.look = look
    f.till = if ticks > 0 then now + ticks else 0
end

function F.talk(f: Face, ticks: number)
    f.talks = now + ticks
end

-- Only what changed is put on. A look of its own (a mad laugh) neither blinks nor talks.
local function show(f: Face)
    if f.till > 0 and now >= f.till then F.feel(f, "plain", 0) end
    if now >= f.blink + SHUT then f.blink = now + math.random(BLINK_FROM, BLINK_TO) end
    local eyes, mouth = f.look, f.look
    if table.find(LOOKS, f.look) then
        local at = now + f.id * 37   -- not all of them at once
        if eyes == "plain" and at % 240 < 26 then eyes = if at % 480 < 240 then "left" else "right" end
        if now >= f.blink and eyes ~= "scared" then eyes = "shut" end
        if now < f.talks and now // 3 % 2 == 0 then mouth = "open" end
    end
    if eyes ~= f.eyes then
        f.eyes = eyes
        core.mob_wear(f.id, ON_EYES, WHO[f.who].eyes[eyes])
    end
    if mouth ~= f.mouth then
        f.mouth = mouth
        core.mob_wear(f.id, ON_MOUTH, WHO[f.who].mouths[mouth])
    end
end

-- For one just made: it is never seen without a face. `who` is a borrowed one's.
function F.new(id: number, who: string?): Face
    local f: Face = { id = id, who = who or own, look = "plain", till = 0, talks = 0, blink = now + BLINK_FROM, blows = 0, eyes = "", mouth = "" }
    show(f)
    return f
end

-- Every tick, with all the faces there are.
function F.tick(faces: { Face })
    now += 1
    for _, f in faces do
        local blows = if core.mob_blows then core.mob_blows(f.id) else 0
        if blows > f.blows then
            f.blows = blows
            local struck = WHO[f.who].struck
            if #struck > 0 then F.feel(f, struck[math.min(blows, #struck)], HURT_FOR) end
        end
        show(f)
    end
end

return F
