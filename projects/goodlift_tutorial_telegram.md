# GoodLift: video tutorial per il gruppo Telegram (brief di Manuel, 29/12/2026)

Link: https://manuelferrante.it/goodlift (dominio attivo).
Formato: 1080x1920, 18 s, voce di Manuel (o solo testo + sfx leggeri se non c'e' la voce), sottotitoli standard.
Pubblico: i suoi atleti (ti conoscono: niente presentazioni). Telegram resta solo per il gruppo atleti.

## Montaggio
| Tempo | Cosa si vede | Testo a schermo / voce |
|---|---|---|
| 0-3 s | alzata vera che si ferma in buca, entra il logo GoodLift | "La tua alzata e' valida? Te lo dice GoodLift." |
| 3-7 s | griglia delle alzate, tocco su Squat (cerchio del tocco animato) | "Scegli l'alzata" + etichetta "VALE PER TUTTE E 6" |
| 7-11 s | "Registrati di lato o carica il video", poi l'analisi con le ripetizioni che compaiono una alla volta | "Di lato, tutto il corpo" |
| 11-16 s | verdetto GOOD LIFT / NO REP con le linee, il cursore che scorre, traiettoria, box velocita'/RPE | "VALIDITA' · BIOMECCANICA · TRAIETTORIA · RPE" |
| 16-18 s | link in sovrimpressione | "Provala gratis: link nel gruppo." |

Regole: verdetti, gradi, RPE = quelli che l'app da' davvero sul video usato. Niente "giudice ufficiale", niente
"precisione al 100%". Consiglio pratico a schermo per 1 s: "Apri in Safari o Chrome" (dal browser di Instagram la
fotocamera puo' non partire).

## Girato
Registrazioni dello schermo dell'app su un video vero (telefono fermo, di lato, corpo intero, un po' prima e dopo
l'alzata): griglia -> scelta squat -> caricamento -> analisi -> verdetto -> replay con cursore -> traiettoria -> RPE.
Le fa Claude dal browser se il sito e' raggiungibile dalla sessione; altrimenti Manuel registra lo schermo del
telefono (una sola registrazione continua, 40-60 s, poi taglio io).

## Messaggio Telegram (da incollare con il video)
Ragazzi, da oggi potete giudicare le vostre alzate con GoodLift: video di lato, tutto il corpo, e vi dice se e'
valida e perche', con traiettoria e RPE. Apritela da Safari o Chrome. Mandatemi i risultati! 💪
👉 https://manuelferrante.it/goodlift/?utm_source=telegram&utm_medium=gruppo

## Fatto (29/12): `projects/goodlift_tutorial.py` -> out/goodlift_tutorial/goodlift_tutorial.mp4 (19,6 s, muto + sfx)
Registrazione dello schermo fatta da Claude con `projects/goodlift_record.js` (Chromium headless, 1080x1920, cerchio
del tocco) sullo squat di lato IMG_7646. Verdetto reale dell'app: GOOD LIFT 97/100, femore 9° sotto il parallelo,
0,44 m/s, RPE 7,5. L'analisi nel video e' accelerata (in headless ci mette ~110 s, sul telefono molto meno).
IMG_7178 (squat nel rack) -> "Non riesco a giudicare": il montante copre anca e ginocchio in buca. Da ricordare per i
reel: scegliere riprese dove il rack non copre l'anca nel punto piu' basso.
Il sito chiama un archivio su script.google.com (non consentito in questa sessione): i test di Claude non finiscono
nell'archivio di Manuel.
