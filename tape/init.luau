--!strict
-- tape: an example item, the starting point for your own.
--
-- core.register_item(name, max_stack) declares a thing to hold that is not a
-- block (a block is an item already). Its picture is tape_tape.png beside this
-- file, 32 x 32, by its name with the colon an underscore. A right click on a
-- block with it in hand is core:used, with the cell, the player and `held`;
-- ev.cancel = true says this mod answered and nothing else should happen.
core.register_item("tape:tape", 1)
core.recipe_shaped("tape:tape", 1, "- core:stone -", "timber:stick timber:stick timber:stick")

-- Where each player clicked first, until their second click.
type Mark = { x: number, y: number, z: number }
local first: { [number]: Mark } = {}

core.event.on("core:used", function(ev)
    if ev.held ~= "tape:tape" then return end
    ev.cancel = true
    local a = first[ev.player]
    if a == nil then
        first[ev.player] = { x = ev.x, y = ev.y, z = ev.z }
        core.notice(ev.player, `From {ev.x} {ev.y} {ev.z}: now click the other end`)
        return
    end
    first[ev.player] = nil
    local dx, dy, dz = math.abs(ev.x - a.x), math.abs(ev.y - a.y), math.abs(ev.z - a.z)
    local far = math.sqrt(dx * dx + dy * dy + dz * dz)
    core.notice(ev.player, string.format("%.1f blocks apart; a box between them is %d x %d x %d = %d blocks",
                                         far, dx + 1, dy + 1, dz + 1, (dx + 1) * (dy + 1) * (dz + 1)))
end)
