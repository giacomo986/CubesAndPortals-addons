--!strict
-- What Vela says the first time, down from her ship (docs/STORY.md: she takes
-- the player for the engineer's copy that saved her; it was not them, and she
-- does not know: the doubt is sown here and no more). A first draft, 2026-12-19.
-- Three full stops, never the one sign: the game's letters have none.
local T = require("./talk")

-- `sheathe`: the cutlass back in its scabbard; `give`: her statuette in the player's bag.
-- `wall`: in the backrooms, the bow stuck through a wall: the end is hers to
-- repay at once, carrying the player off (init.luau), not a goodbye.
return function(sheathe: (T.Scene) -> (), give: (T.Scene) -> (), wall: boolean?): { T.Step }
    local ending: { T.Step } = if wall then {
        { who = "vela", look = "plain", say = "Ti devo la vita. E i debiti, io, li pago subito." },
        { who = "vela", look = "angry", say = "Questo posto ti mangia vivo. Ti porto fuori." },
        { who = "vela", look = "happy", say = "Tieniti forte. E tappati le orecchie." },
    } else {
        { who = "vela", to = "away", look = "sad", say = "Ti devo la vita. Non lo dimentico." },
        { who = "vela", look = "happy", say = "E adesso tappati le orecchie." },
    }
    local steps: { T.Step } = {
        { who = "vela", look = "happy", say = "Tu! Ti devo la vita." },
        { ask = {
            { "Ci conosciamo?", {
                { who = "vela", look = "scared", say = "Non ricordi? Il fumo, il ponte in fiamme..." },
                { who = "vela", look = "plain", say = "Mi hai tirata fuori tu, dai rottami." },
            } },
            { "Non sono io.", {
                { who = "vela", look = "angry", say = "Stessa faccia, stessa giacca. Non si mente a un pirata." },
                { who = "vela", look = "sad", say = "...O forse sei solo stanco. Lo ero anch'io." },
            } },
            { "Chi sei?", {
                { who = "vela", look = "happy", say = if wall then "Capitana Vela Morsalto. E quella nel muro è la Morsalto."
                    else "Capitana Vela Morsalto. E quella lassù è la Morsalto." },
            } },
        }, silent = {
            { who = "vela", look = "plain", say = "Muto come quella notte. Neanche allora hai detto una parola." },
        } },
        { who = "vela", look = "plain", wait = 10, run = sheathe },
        { who = "vela", to = "away", look = "sad", say = "Una sentinella si è presa la mia famiglia. E ha lasciato me a morire." },
        { who = "vela", look = "plain", say = "Poi sei arrivato tu. Uno come te, con quegli occhi." },
        { who = "vela", look = "plain", wait = 30 },
        { who = "vela", look = "scared", say = "...Eri più alto, però. O forse no." },
        { who = "vela", look = "happy", say = "La nave porta il loro nome. E io do la caccia alle sentinelle, mondo dopo mondo." },
        { ask = {
            { "Sentinelle?", {
                { who = "vela", look = "angry", say = "Le bestie che fanno la guardia ai pezzi del mondo. Conosco i loro nidi." },
            } },
            { "Posso aiutarti?", {
                { who = "vela", look = "happy", say = "Sei tu che hai bisogno di aiuto. Si vede da qui." },
            } },
        }, silent = {
            { who = "vela", look = "plain", say = "Non sei di molte parole, eh?" },
        } },
        { who = "vela", look = "plain", say = "La Morsalto va dove i portali non arrivano. Isole staccate, pezzi persi tra un mondo e l'altro." },
        { who = "vela", look = "happy", say = "Tieni. Quando ti serve un passaggio, chiamala.", run = give },
    }
    for _, s in ending do table.insert(steps, s) end
    return steps
end
