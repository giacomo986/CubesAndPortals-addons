--!strict
-- lizard: a species for the player, from outside the game.
--
-- A species is a body "<player model>_<name>" on the player model's rig, and
-- its arms seen in first person "<player model>_<name>_arms": registered under
-- those names, the client offers it on the look page after the game's own and
-- draws whoever picked it with it (src/client/main.cpp, addon_seen). Neither
-- carries clips: the client plays the player model's on them (borrow_clips).
-- Made by make_lizard.py, beside this file, and what he wears by make_wear.py.
local function model(name: string)
    core.register_model("robot:" .. name, name .. ".gltf")
end

model("robot_lizard")
model("robot_lizard_arms")
-- Always worn: the tail, on wag_* links that swing it.
model("robot_lizard_worn")
-- Its styles: "_hat_" ones come off under a hat.
model("robot_lizard_hat_crest")
model("robot_lizard_style_frill")
model("robot_lizard_style_spikes")
-- The spikes are down his back and the frill round his neck: a helmet hides a
-- style, but for its "_bare".
for _, style in ipairs({ "frill", "spikes" }) do
    core.register_model(`robot:robot_lizard_style_{style}_bare`, `robot_lizard_style_{style}.gltf`)
end
-- What he wears, in cubes and to his measure (make_wear.py): the robot's extras,
for _, extra in ipairs({ "cap", "tophat", "headphones", "scarf", "bowtie", "medal" }) do
    model("robot_lizard_" .. extra)
end
-- and "<a worn thing's model>_lizard" where this world has that thing, once every
-- mod is loaded and can be asked for: no room is sent another's.
local function fitted(name: string, file: string)
    if core.model_id(name) ~= 0 then
        core.register_model(name .. "_lizard", file .. "_lizard.gltf")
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
for _, look in ipairs({ "shut", "hurt", "scared", "sad", "angry", "happy" }) do
    core.register_model("robot:robot_lizard_eyes_" .. look, "robot_lizard_eyes_" .. look .. ".gltf")
end
for _, look in ipairs({ "open", "hurt" }) do
    core.register_model("robot:robot_lizard_mouth_" .. look, "robot_lizard_mouth_" .. look .. ".gltf")
end
