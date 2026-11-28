--!strict
-- kartflag: an example kart part, the starting point for your own.
--
-- A part is a model on the kart's rig (make_kartflag.py), worn on the kart's
-- bones: one of the parts the garage swaps -- wheel, nose, pods, pipes or wing
-- -- replaces the kart's bones of that name, a wing only adds. The track's
-- garage learns of it from track_game:kart_part once the world is ready; in a
-- room without the track nobody listens, and the model just waits.
core.register_model("kartflag:wing", "kartflag_wing.gltf")

core.event.on("core:world_ready", function()
    -- pcall: in a room without the track the event does not exist.
    pcall(core.event.emit, "track_game:kart_part", { part = "wing", variant = "flag", model = "kartflag:wing" })
end)
