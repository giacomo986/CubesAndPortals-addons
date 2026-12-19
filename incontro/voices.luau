--!strict
-- Written by make_voices.py from <mod>/voice_draft/lines/lines.json: do not edit by hand.
-- For each character, a line's text -> its recorded sound and how many ticks it lasts.
local T = require("./talk")

local V: { [string]: { [string]: T.Line } } = {
    pepe = {
        ["Questa volta no!"] = { sound = "pepe:pepe_line01", ticks = 23 },
        ["...Quasi."] = { sound = "pepe:pepe_line02", ticks = 13 },
        ["Ehi! C'è qualcuno. Da quanto sei lì?"] = { sound = "pepe:pepe_line03", ticks = 57 },
        ["Meglio! Allora il botto non l'hai visto."] = { sound = "pepe:pepe_line04", ticks = 57 },
        ["La prova numero quarantasette!"] = { sound = "pepe:pepe_line05", ticks = 37 },
        ["Prima tu!"] = { sound = "pepe:pepe_line06", ticks = 17 },
        ["...Mi senti?"] = { sound = "pepe:pepe_line07", ticks = 21 },
        ["Va bene, comincio io."] = { sound = "pepe:pepe_line08", ticks = 32 },
        ["Io sono Pepe, detto Miccia. Lui è Bruno."] = { sound = "pepe:pepe_line09", ticks = 80 },
        ["Sto costruendo la bomba più forte di tutte!"] = { sound = "pepe:pepe_line10", ticks = 56 },
        ["Niente! Per rimettere insieme."] = { sound = "pepe:pepe_line11", ticks = 53 },
        ["Ti ci metti anche tu?"] = { sound = "pepe:pepe_line12", ticks = 26 },
        ["Non mi chiedi a cosa serve? Nessuno me lo chiede mai."] = { sound = "pepe:pepe_line13", ticks = 72 },
        ["Il mondo si è rotto in tanti pezzi. Se un botto li ha separati, uno più grosso li riattacca."] = { sound = "pepe:pepe_line14", ticks = 121 },
        ["Deve funzionare."] = { sound = "pepe:pepe_line15", ticks = 29 },
        ["Allora! Ci serve una miccia più lunga. Bruno, apri!"] = { sound = "pepe:pepe_line16", ticks = 91 },
        ["Con quello al polso apre i portali. Fattelo prestare!"] = { sound = "pepe:pepe_line17", ticks = 79 },
        ["Se senti un botto, siamo noi!"] = { sound = "pepe:pepe_line18", ticks = 41 },
    },
    bruno = {
        ["Ti farai male, Pepe."] = { sound = "bruno:bruno_line01", ticks = 25 },
        ["Quasi. Di nuovo."] = { sound = "bruno:bruno_line02", ticks = 30 },
        ["Hai lo sguardo di chi non ricorda niente."] = { sound = "bruno:bruno_line03", ticks = 39 },
        ["Quarantotto."] = { sound = "bruno:bruno_line04", ticks = 14 },
        ["Pepe. Educazione."] = { sound = "bruno:bruno_line05", ticks = 38 },
        ["Lascialo stare. Si è appena svegliato."] = { sound = "bruno:bruno_line06", ticks = 50 },
        ["Miccia ti ci chiami solo tu."] = { sound = "bruno:bruno_line07", ticks = 30 },
        ["Grazie. Glielo dico sempre."] = { sound = "bruno:bruno_line08", ticks = 39 },
        ["Te lo chiedo io. Ogni giorno."] = { sound = "bruno:bruno_line09", ticks = 38 },
        ["Non funziona così, Pepe."] = { sound = "bruno:bruno_line10", ticks = 28 },
        ["Pepe..."] = { sound = "bruno:bruno_line11", ticks = 9 },
        ["Un attimo. Si deve scaldare."] = { sound = "bruno:bruno_line12", ticks = 42 },
        ["No. Non lo presto a nessuno."] = { sound = "bruno:bruno_line13", ticks = 42 },
        ["Se ne senti due, corri."] = { sound = "bruno:bruno_line14", ticks = 27 },
    },
}

return V
