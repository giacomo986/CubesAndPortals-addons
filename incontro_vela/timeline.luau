--!strict
-- When each thing happens in Vela's arrival, in seconds from the first sound:
-- the server's half (init.luau) and the player's (fx.luau) count from the same
-- start, each on its own clock.
local T = {}

T.SWELL = 8.0          -- the whistle grows from nothing to its top
T.TURN_FROM = 6.5      -- and turns into her scream
T.TURN_TO = 9.5
T.TEAR = 11.5          -- the world gives way: the flash, and the bow through it
T.HUSH = 16.8          -- her scream is over: the whole ship is through
T.CRUISE = 3.6         -- seconds the ship keeps her speed out of it, all of her through
T.BRAKE = 5.0          -- seconds she slows to a stop, turning side on
T.SHUT_FROM = 16.5     -- the breach closes behind her
T.SHUT_TO = 18.5
T.WAIT = 1.5           -- seconds she hangs there before Vela comes down
T.SWING = 1.8          -- seconds of Vela's swing on a rope, down to the player or back up

-- Going, from when Vela is back at the stern: she screams again, a breach
-- tears open ahead of the ship, she sails into it and it shuts behind her.
T.OUT_SCREAM = 1.0     -- her scream begins
T.OUT_OPEN = 2.0       -- the breach shows ahead
T.OUT_FLASH = 4.5      -- torn open
T.OUT_GONE = 10.0      -- the stern through: the ship and Vela are taken away
T.OUT_SHUT = 12.0      -- the breach shut
T.OUT_AHEAD = 24       -- metres from the keel's middle to the breach's
T.OUT_TOP = 9          -- m/s she sails into it

T.SHOT_FROM = 15.6     -- the camera on Vela, close, as the stern comes out of the breach
T.SHOT_TO = 19.8       -- and back to the eye

-- In the backrooms (init.luau's `wall`): the breach on a wall, the bow through
-- it, and Vela carrying the player off. Seconds from when she has hold of them.
T.WALL_SIZE = 3.4      -- nodes: the breach's hole on a wall, five nodes high
T.WALL_SPEED = 9       -- m/s the bow comes through the wall, and stops dead
T.WALL_WAIT = 1.2      -- seconds stuck in the wall before Vela jumps down
T.WALL_JUMP = 0.9      -- seconds of her jump down, and of the pair's back up
T.CARRY_SCREAM = 0.5   -- she screams, the player in her arm
T.CARRY_FLASH = 2.6    -- the world gives way round them: white
T.CARRY_AWAY = 2.9     -- and they are somewhere else (the player); the ship backs off
T.CARRY_EVEN = 4.0     -- her goodbye, as the scream rings off
T.CARRY_GONE = 7.5     -- the ship all back through: the breach shuts, the wall mends

T.SPEED = 7            -- m/s through the breach
T.SIZE = 15            -- nodes: the radius of the breach's hole
T.COLOUR = { 90, 230, 210 }   -- Vela's: the sea

-- How far through its life the engine's "breach" light is (0..1, its own
-- marks: rim lit by .12, open from .12 to .32, a flash at .483, shut by .95):
-- only its rim and its cracks while the whistle grows, a glimpse; torn open
-- by the scream; open while the ship comes through; then shut.
function T.breach(s: number): number
    local function lerp(a: number, b: number, k: number): number
        return a + (b - a) * math.clamp(k, 0, 1)
    end
    if s < T.SWELL then return lerp(0, 0.14, s / T.SWELL) end
    if s < T.TEAR then return lerp(0.14, 0.483, (s - T.SWELL) / (T.TEAR - T.SWELL)) end
    if s < T.SHUT_FROM then return lerp(0.483, 0.8, (s - T.TEAR) / (T.SHUT_FROM - T.TEAR)) end
    return lerp(0.8, 1, (s - T.SHUT_FROM) / (T.SHUT_TO - T.SHUT_FROM))
end

-- The same for the breach she leaves by, from when it shows: quicker, no glimpse.
function T.breach_out(s: number): number
    local open, flash, gone, shut = 0, T.OUT_FLASH - T.OUT_OPEN, T.OUT_GONE - T.OUT_OPEN, T.OUT_SHUT - T.OUT_OPEN
    if s < flash then return 0.483 * math.clamp((s - open) / flash, 0, 1) end
    if s < gone then return 0.483 + (0.8 - 0.483) * (s - flash) / (gone - flash) end
    return 0.8 + 0.2 * math.clamp((s - gone) / (shut - gone), 0, 1)
end

return T
