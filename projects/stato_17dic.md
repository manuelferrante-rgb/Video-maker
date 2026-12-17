# Stato al 17/12/2026: passaggio alla nuova chat editor

Branch di lavoro: `claude/cool-brown-fv04ht` (commit e push qui, niente PR). Leggi prima `CLAUDE.md`, poi
`projects/stato_14dic.md` (regole emerse, reel trazioni traiettoria, panca leg drive, addome V1-V4).
I brief della chat strategia stanno su `claude/festive-darwin-qzi04p`: prendi SOLO i file nuovi con
`git fetch origin claude/festive-darwin-qzi04p && git checkout origin/claude/festive-darwin-qzi04p -- <file>`.
MAI `git pull`/merge di quel branch (divergente: cancellerebbe gli script), anche se Manuel scrive "git pull".

## Fatto dal 14/12 al 17/12
| Reel | Script | Stato |
|---|---|---|
| Panca "Spingi come se fosse una leg extension" | `panca_legdrive.py` | V2 consegnata 14/12 (18,1 s) |
| Addome V1/V2 (selfie allo specchio in apertura) | `addome.py v1|v2` | bocciate: 63% / 73% di salti |
| Addome V3 corta/lunga (apertura squat 200 kg) | `addome_v3.py corta|lunga` | corta pubblicata: 44% di salti, media 4 s; archiviata |
| Addome V4 (lunga, trial) | `addome_v4.py` | CONSEGNATA e approvata 17/12 ("resto tutto perfetto") |

## Addome V4, versione finale (8,5 s, voce 1,15x, nessun silenzio >= 0,08 s, -14 LUFS, loop)
- Squat 200 kg IMG_6947 (Drive cartella addome 1v35UYwKGfgUFYo07FdaJdYZtvN8Acj0r, id 1p1D7AtRoqiec146wQA2l4MWNw1v2L_AX),
  3a ripetizione da 19,0; colore scelto da Manuel = SOLO tonemap hable (filtro esatto in `addome_v3.HABLE`); pre-render
  `src_addome/sq200_cut.mp4` (ritaglio fisso 1860x3307 da x 200 y 0, lanczos). "200 KG" da solo fino a 1 s, poi
  "L'ADDOME CHE REGGE 200 KG". Sottotitoli dal PRIMO fotogramma (Manuel: "partono in ritardo").
- Addome allo specchio (distanza B, zoom 2,8, scelta da Manuel fra 3 screen) fino alla parola "estetica".
- Esercizi (ordine di Manuel): russian twist ("ma anche rinforzo") -> sit-up GHD dall'allungamento dietro al parallelo +
  GHD con manubrio ("360 gradi") -> pallof press con mani alte e rotazione ("torsioni") -> side hyper ("flessioni") ->
  plank zavorrato ("isometria") -> side bend con manubrio + leg raises a 90 gradi (CTA). Niente good morning ne' Jefferson.
- TORSIONI/FLESSIONI/ISOMETRIA impilati a SINISTRA (x da 70, y 336/436/536), l'ultimo arancio, restano fino alla fine.
- CTA "SCRIVI ADDOME NEI COMMENTI" a y 1450 dal momento in cui dice "Scrivimi ADDOME".
- Voce: V2 + chiusura dalla V1 (nella V2 si sente "Scrimi"). Esercizi rimasti fuori: landmine twist, good morning,
  Jefferson curl, GHD schiena, flesso-estensione IMG_9464 (non scaricata, id 1HkuCidBXmesuK8hpptSqdyAJvf0EOg39).
- Da fare se Manuel lo chiede: copertina e caption dell'addome.

## Regole emerse in questi giorni (oltre a CLAUDE.md e stato_14dic)
- Quando un'inquadratura non e' chiara (zoom, frame), manda 3 screen con le opzioni e fai scegliere.
- Clip "a tempo": Manuel indica il momento preciso del movimento (es. leg raises a 90 gradi, pallof con mani alte):
  controlla sempre con una striscia a 5-10 fps prima di scegliere il secondo.
- Titoli fissi e CTA non devono mai coprire facce o la parte del corpo di cui si parla: se serve, sposta l'inquadratura
  della clip (centro dello zoom), non il testo.
- `vo.layout` accetta una velocita' per pezzo (float tra i flag), `tl_kit.build` la prende come 5o campo della voce.
- I file sorgente (`src_*`) sono gitignored: riscaricali da Drive con gli id (curl drive.usercontent ... &confirm=t).

## Prossimi video
- Panca "150 kg: la spinta parte dai piedi"; "Il ritorno #1" dopo l'infortunio; squat tecnico; GoodLift appena l'app e' pronta.
- Report settimanale automatico il lunedi' alle 9:13.
