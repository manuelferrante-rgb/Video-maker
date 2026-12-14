# Stato al 14/12/2026: passaggio alla nuova chat editor

Branch di lavoro: `claude/cool-brown-fv04ht` (commit e push qui, niente PR). Leggi prima `CLAUDE.md`.
La chat strategia lavora su `claude/festive-darwin-qzi04p`: da li' si prendono SOLO i file nuovi (brief) con
`git checkout origin/claude/festive-darwin-qzi04p -- <file>`. NON fare `git pull`/merge di quel branch: e' divergente e
cancellerebbe quasi tutti gli script. Quando un brief chiede di pushare anche li', si copia solo lo script nuovo con un
worktree temporaneo (`git worktree add <dir> origin/claude/festive-darwin-qzi04p`, commit, push `HEAD:claude/festive-darwin-qzi04p`).

## Fatto dal 10/12 al 14/12
| Reel | Script | Durata | Stato |
|---|---|---|---|
| Trazioni V2 "Ho smesso di andare a cedimento" | `trazioni_75_v2.py` | 11,4 s | consegnato 10/12 |
| Solo testo "Non ti serve una scheda nuova" | `testo_scheda.py` (copertina `cover_20nov.py scheda`) | 11,2 s, muto, loop | V8 consegnata 14/12 (pubblicazione 20:30) |

Testo scheda, versione finale (V8): squat 180x4 (`src_14dic/sq180x4.MOV`, Drive "nuova" id
`1Ku0byS3w6G_BTaOa5Xh9AcX4pD4btdSN`), 2,9-14,12 a tempo reale, zoom lento 1,0->1,07 su 3-5 s; inquadratura abbassata di
240 px con fascia nera piena #0E1014 in alto; blocchi su riquadri bianchi (Inter Black, parola chiave su arancio, pop):
0-3 "NON TI SERVE UNA / SCHEDA NUOVA.", 3-5 "Ti serve FINIRE / quella che hai.", 5-7,2 "Cambiarla ogni 3 settimane /
= RIPARTIRE da zero.", 7,2-fine "Commenta SCHEDA: ti mando la checklist 📩 / per capire se va FINITA o CAMBIATA";
etichetta fissa "COMMENTA SCHEDA 📩" in basso (y 1480) dal 6° s. IMG_9126 non e' piu' su Drive (l'id del brief e' un
omonimo di un altro account).

## Regole emerse in questi giorni (oltre a CLAUDE.md)
- Reel solo testo: max 2 righe per scritta; frasi brevi ~2 s, lunghe ~3 s, la prima almeno 3 s; la CTA non si toglie mai.
- Testi e etichette mai sulla faccia; nel feed il reel e' tagliato 4:5 (visibile y ~285-1635): etichette fisse dentro
  quella fascia e x < 900 (pulsanti a destra).
- Tagli audio: controllare la fine della parola con l'ASR a piu' punti di taglio e sull'energia (script tipo
  `chk.py`: ASR del pezzo isolato).
- Loop: confrontare a occhio il primo e l'ultimo fotogramma (il confronto automatico sbaglia con lo sfondo fermo).

## Prossimi video (da `projects/stato_10dic.md` e dal piano settimanale)
- Panca "150 kg: la spinta parte dai piedi" (serve panca di lato + piedi in primo piano, CTA "piedi PIATTI o in PUNTA?").
- "Il ritorno #1" dopo l'infortunio (servono kg e girato).
- Squat tecnico (tema da definire con Manuel).
- MOLTO IMPORTANTE: reel GoodLift (squat 200 kg, profondita') appena l'app e' pronta.
- Report settimanale automatico il lunedi' alle 9:13.
