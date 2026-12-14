--!strict
-- fox: a species for the player, from outside the game.
--
-- A species is a body "<player model>_<name>" on the player model's rig, and
-- its arms seen in first person "<player model>_<name>_arms": registered under
-- those names, the client offers it on the look page after the game's own and
-- draws whoever picked it with it (src/client/main.cpp, addon_seen). Neither
-- carries clips: the client plays the player model's on them (borrow_clips).
-- Made by make_fox.py, beside this file, and what he wears by make_wear.py.
local function model(name: string)
    core.register_model("robot:" .. name, name .. ".gltf")
end

model("robot_fox")
model("robot_fox_arms")
-- Always worn: the tail, on wag_* links that swing it.
model("robot_fox_worn")
-- Its styles.
model("robot_fox_style_patch")
model("robot_fox_style_quiver")
-- The quiver is on his back: a helmet hides a style, but for its "_bare".
core.register_model("robot:robot_fox_style_quiver_bare", "robot_fox_style_quiver.gltf")
-- What he wears, in cubes and to his measure (make_wear.py): the robot's extras,
for _, extra in ipairs({ "cap", "tophat", "headphones", "scarf", "bowtie", "medal" }) do
    model("robot_fox_" .. extra)
end
-- and "<a worn thing's model>_fox" where this world has that thing, once every
-- mod is loaded and can be asked for: no room is sent another's.
local function fitted(name: string, file: string)
    if core.model_id(name) ~= 0 then
        core.register_model(name .. "_fox", file .. "_fox.gltf")
    end
end
core.event.on("core:world_ready", function()
    for _, material in ipairs({ "wood", "copper", "gold", "iron", "diamond" }) do
        for _, piece in ipairs({ "helmet", "chestplate", "leggings", "boots" }) do
            fitted(`armor:{material}_{piece}`, `{material}_{piece}`)
        end
    end
    for _, pack in ipairs({ "jetpack", "backpack", "armpack" }) do
        fitted(`{pack}:{pack}`, pack)
    end
    for _, base in ipairs({ "cap", "helm", "great_helm", "hood", "quilted_armor", "leather_armor", "chain_mail",
                            "plate_mail", "leather_gloves", "chain_gloves", "gauntlets", "boots", "chain_boots",
                            "greaves", "sash", "belt", "heavy_belt", "amulet" }) do
        fitted(`arpg_core:gear_{base}`, `gear_{base}`)
    end
end)

-- The faces it pulls (the game's tools/make_faces.py, run with this folder's
-- parent): a game from before them has no use for the models and does no harm.
for _, look in ipairs({ "left", "right", "shut", "hurt", "scared", "sad", "angry", "happy" }) do
    core.register_model("robot:robot_fox_eyes_" .. look, "robot_fox_eyes_" .. look .. ".gltf")
end
for _, look in ipairs({ "open", "hurt", "sad" }) do
    core.register_model("robot:robot_fox_mouth_" .. look, "robot_fox_mouth_" .. look .. ".gltf")
end
