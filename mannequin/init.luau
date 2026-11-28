--!strict
-- mannequin: an example species, the starting point for your own.
--
-- A species is two models registered under the robot's name:
--   "robot:robot_<name>"       the body, on the robot's skeleton
--   "robot:robot_<name>_arms"  the arms seen in first person
-- The look page (Character) offers it after the game's own species, and
-- everybody sees whoever picked it drawn with it, in every room (mod.conf's
-- `rooms = all`). Neither model needs clips: the client plays the robot's on
-- them, bone by bone by name -- so keep the bones and their names.
--
-- Optional, by the same names (see fox/ and lizard/ for each):
--   "robot:robot_<name>_worn"          always worn (a tail on bones of its own)
--   "robot:robot_<name>_style_<style>" up to three styles to pick from
--   "robot:robot_<name>_hat_<style>"   a style that is a hat
--   "robot:robot_<name>_<extra>"       the robot's extras (cap, tophat,
--                                      headphones, scarf, bowtie, medal)
--                                      fitted to this body; else the robot's own
core.register_model("robot:robot_mannequin", "robot_mannequin.gltf")
core.register_model("robot:robot_mannequin_arms", "robot_mannequin_arms.gltf")
