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
"precisione al 100%". Niente Safari/Chrome a schermo ne' nei testi: Manuel 30/12, da Instagram funziona.

## Girato
Registrazioni dello schermo dell'app su un video vero (telefono fermo, di lato, corpo intero, un po' prima e dopo
l'alzata): griglia -> scelta squat -> caricamento -> analisi -> verdetto -> replay con cursore -> traiettoria -> RPE.
Le fa Claude dal browser se il sito e' raggiungibile dalla sessione; altrimenti Manuel registra lo schermo del
telefono (una sola registrazione continua, 40-60 s, poi taglio io).

## Messaggio Telegram (da incollare con il video)
Ragazzi, da oggi potete giudicare le vostre alzate con GoodLift: video di lato, tutto il corpo, e vi dice se e'
valida e perche', con traiettoria e RPE. Mandatemi i risultati! 💪
👉 https://manuelferrante.it/goodlift/?utm_source=telegram&utm_medium=gruppo

## Fatto (29/12): `projects/goodlift_tutorial.py` -> out/goodlift_tutorial/goodlift_tutorial.mp4 (19,6 s, muto + sfx)
Registrazione dello schermo fatta da Claude con `projects/goodlift_record.js` (Chromium headless, 1080x1920, cerchio
del tocco) sullo squat di lato IMG_7646. Verdetto reale dell'app: GOOD LIFT 97/100, femore 9° sotto il parallelo,
0,44 m/s, RPE 7,5. L'analisi nel video e' accelerata (in headless ci mette ~110 s, sul telefono molto meno).
IMG_7178 (squat nel rack) -> "Non riesco a giudicare": il montante copre anca e ginocchio in buca. Da ricordare per i
reel: scegliere riprese dove il rack non copre l'anca nel punto piu' basso.
Il sito chiama un archivio su script.google.com (non consentito in questa sessione): i test di Claude non finiscono
nell'archivio di Manuel.

## V2 (30/12, idea di Manuel): `projects/goodlift_promo.py` -> out/goodlift_promo/goodlift_promo.mp4 (20,4 s)
Voce di Manuel (voce.m4a, pause tagliate, 1,1x) + musica originale `sfx/make_goodlift_music.py` (suspense -> impatto
sul logo -> ostinato -> impatto sulla chiusura), sfx leggeri, -14 LUFS. Gancio: trazione al mento, panca al petto, squat
in buca fermati + "DUBBI SULLA TUA ALZATA?" -> "CI PENSA GOODLIFT" -> scelta e caricamento veloci -> 3 verdetti veri
-> cursore / traiettoria / RPE su tutte e tre -> "PROVALA" + link + dito in giu'. Niente "gratis", niente "link nel
gruppo", niente Safari/Chrome (Manuel). Trazioni analizzate sul taglio 3,5-14 s: sul video intero l'app contava 8
ripetizioni (contava anche le fasi appeso).
Script letto: "Hai dubbi sulla tua alzata? Ci pensa GoodLift. / Scegli l'alzata e carica il video. / Ti dice se e'
valida, ripetizione per ripetizione, e perche'. / Vai avanti e indietro, vedi la traiettoria del bilanciere e l'RPE
stimato. / Provala, il link e' qui sotto."

## V3 (30/12, feedback di Manuel sulla V2): stesso file `projects/goodlift_promo.py` (V2 = goodlift_promo_v1.py)
Problemi V2: musica alta e meccanica; app scattosa e sgranata (il Chromium in cloud non riproduce il replay in tempo
reale: persona ferma, linee che sparivano); scritte in basso sopra i contenuti; scritte non sincronizzate con la voce.
Soluzioni: `projects/goodlift_capture.js` cattura il replay fotogramma per fotogramma (seek a passi di 1/30 s,
screenshot 1620x2880, poi ritagli fino a 1,5x senza perdere qualita'); immagini guidate dalla voce; una scritta alla
volta in riquadro morbido sotto il contenuto (y ~1660), su due righe se lunga; intro con cerchio sul punto chiave e
VALIDA?/NO REP? che si alternano; dito che trascina il cursore avanti e indietro; traiettoria mostrata sullo squat
(sulla panca l'app disegna solo pochi punti sul disco); musica v2 senza batteria (pad + piano + riverbero) a ~-28 dB,
14 dB sotto la voce, ferma su "Provala". Squat a 1080p: GOOD LIFT 98, femore 10 sotto, 0,45 m/s RPE 7,5.
Trazioni (2a rip.): 0,61 m/s RPE 5; panca (2a rip.): fermo 0,2 s, 0,33 m/s RPE 7, occhio ai comandi.
