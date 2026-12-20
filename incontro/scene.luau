--!strict
-- The first meeting with Pepe and Bruno, as Giacomo approved it (2026-12-14);
-- what they say to a player who answers nothing (`silent`), 2026-12-16.
-- Pepe is sure he is the one who broke the world, and says it without saying it.
local T = require("./talk")

-- Three full stops, never the one sign: the game's letters have none. `act` is init.luau's: Pepe
-- crouches with his bomb (kneel), puts it down lit (put), stands up (stand) and it goes off (boom),
-- leaving him a little black (2026-12-19).
return function(act: { [string]: (T.Scene) -> () }): { T.Step }
    return {
        { who = "bruno", to = "pepe", look = "scared", say = "Ti farai male, Pepe." },
        { who = "pepe", to = "bruno", look = "happy", say = "Questa volta no!" },
        { who = "pepe", look = "happy", wait = 22, run = act.kneel },
        { who = "pepe", look = "happy", wait = 12, run = act.put },
        { who = "pepe", to = "bruno", look = "happy", wait = 36, run = act.stand },
        { who = "pepe", to = "bruno", look = "scared", wait = 30, run = act.boom },
        { who = "pepe", to = "bruno", look = "angry", say = "...Quasi." },
        { who = "bruno", to = "pepe", look = "sad", say = "Quasi. Di nuovo." },
        { who = "pepe", look = "scared", say = "Ehi! C'è qualcuno. Da quanto sei lì?" },
        { ask = {
            { "Ho appena aperto gli occhi.", {
                { who = "bruno", look = "sad", say = "Hai lo sguardo di chi non ricorda niente." },
                { who = "pepe", look = "happy", say = "Meglio! Allora il botto non l'hai visto." },
            } },
            { "Che cos'era quel botto?", {
                { who = "pepe", look = "happy", say = "La prova numero quarantasette!" },
                { who = "bruno", to = "pepe", look = "plain", say = "Quarantotto." },
            } },
            { "Chi siete?", {
                { who = "pepe", look = "scared", say = "Prima tu!" },
                { who = "bruno", to = "pepe", look = "angry", say = "Pepe. Educazione." },
            } },
        }, silent = {
            { who = "pepe", look = "scared", say = "...Mi senti?" },
            { who = "bruno", to = "pepe", look = "sad", say = "Lascialo stare. Si è appena svegliato." },
            { who = "pepe", look = "happy", say = "Va bene, comincio io." },
        } },
        { who = "pepe", look = "happy", say = "Io sono Pepe, detto Miccia. Lui è Bruno." },
        { who = "bruno", to = "pepe", look = "plain", say = "Miccia ti ci chiami solo tu." },
        { who = "pepe", look = "happy", say = "Sto costruendo la bomba più forte di tutte!" },
        { ask = {
            { "Per far saltare cosa?", {
                { who = "pepe", look = "angry", say = "Niente! Per rimettere insieme." },
            } },
            { "Non è pericoloso?", {
                { who = "bruno", look = "happy", say = "Grazie. Glielo dico sempre." },
                { who = "pepe", look = "angry", say = "Ti ci metti anche tu?" },
            } },
        }, silent = {
            { who = "pepe", look = "sad", say = "Non mi chiedi a cosa serve? Nessuno me lo chiede mai." },
            { who = "bruno", to = "pepe", look = "plain", say = "Te lo chiedo io. Ogni giorno." },
        } },
        { who = "pepe", look = "plain", say = "Il mondo si è rotto in tanti pezzi. Se un botto li ha separati, uno più grosso li riattacca." },
        { who = "bruno", to = "pepe", look = "plain", say = "Non funziona così, Pepe." },
        { who = "pepe", to = "away", look = "sad", say = "Deve funzionare." },
        { who = "pepe", to = "away", look = "sad", wait = 40 },
        { who = "bruno", to = "pepe", look = "sad", say = "Pepe..." },
        { who = "pepe", to = "bruno", look = "happy", say = "Allora! Ci serve una miccia più lunga. Bruno, apri!" },
        { who = "bruno", to = "pepe", look = "plain", say = "Un attimo. Si deve scaldare." },
        { who = "pepe", look = "happy", say = "Con quello al polso apre i portali. Fattelo prestare!" },
        { who = "bruno", look = "angry", say = "No. Non lo presto a nessuno." },
        { who = "pepe", look = "happy", say = "Se senti un botto, siamo noi!" },
        { who = "bruno", look = "sad", say = "Se ne senti due, corri." },
    }
end
