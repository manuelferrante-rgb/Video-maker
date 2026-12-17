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
| Trazioni "Ti allontani dalla sbarra" | `trazioni_traiettoria.py` (brief `brief_editor_trazioni_traiettoria.md`) | 17,1 s, -14 LUFS, loop | V4 consegnata 14/12 sera, copertina e caption NON ancora fatte |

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

## Trazioni "Ti allontani dalla sbarra" (14/12 sera, V4)
Girato in `src_14dic_traz/` (gitignored: riscaricare da Drive con gli id del brief; `fin2.mov` = IMG_9902 mandato in
chat, rimuxato con la traccia AAC: `ffmpeg -i IMG_9902.mov -map 0:v:0 -map 0:a:1 -c copy fin2.mov`; la clip originale
NON e' su Drive, se serve chiederla a Manuel). Struttura approvata dopo 3 giri di correzioni (dettagli in CLAUDE.md):
gancio solo atleti a tutto schermo (Arianna | ragazzo, C arancio vs linea dritta, titolo); "traiettoria inefficiente"
Arianna a tutto schermo; "allungherai la strada" split grafico/Manuel; "fermi alla fronte" atleta a tutto schermo;
rialzo (Nicolo' fino al mento sopra la sbarra, Giacomo ripetizione intera) e link in bio in split; "Ti diro' se anche tu
stai facendo..." Manuel a tutto schermo con ponte sugli atleti del gancio (loop). CTA fissa y 1450 dal 7 s.
Da fare se Manuel lo chiede: copertina (metodo standard `cover_panca_v2.py`), caption (`caption_style.md`).

## Regole emerse il 14/12 sera
- Manuel in split: scala 1, testa sotto la linea dello split con la fronte intera; niente fasce/linee ai lati di nessun
  video (i B-roll riempiono il riquadro).
- Tagli: per sapere dove INIZIA la parola successiva decodificare con l'ASR da vari punti di partenza (l'ASR che
  finisce sul taglio inventa la parola dopo). Quando una frase non si taglia pulita, Manuel puo' mandare una ripresa nuova.
- Le indicazioni di Manuel in chat valgono piu' del brief della strategia quando sono in conflitto (dirlo nel messaggio).

## Panca "Spingi come se fosse una leg extension" (14/12 sera, `projects/panca_legdrive.py`)
Brief `projects/brief_editor_panca_legdrive.md` (preso dal branch strategia con checkout del solo file). 18,4 s a 1,1x,
-14 LUFS. Panche in `src_panca_ld/` (le clip sono verticali una volta ruotate, non orizzontali come diceva il brief:
riempiono senza bande). Gancio 9430 a tutto schermo con zoom 1,05->1,3 su gambe/piedi e freccia arancio piedi->testa,
titolo I PIEDI IN PANCA; split 9326 rip. 1 con freccia; split animazione leg extension (etichetta in alto a destra);
split 9690 zoomato con frecce spalle/petto + PETTO VERSO IL MENTO; 9326 rip. 2 a tutto schermo (zoom 1,2);
Manuel a tutto schermo su link in bio; taglio dopo "drive" (108,34), ponte = 9430 0,15 s prima del gancio.
Manuel nello split scala 1,1 (occhi ~1144): il mento entro 1400 non e' compatibile con la fronte intera, la CTA sta
sulla barba sotto la bocca (come trazioni). Frase 2 detta "assetto corretto... ti permette" (non "permetta").
Correzioni di Manuel (14/12 sera): su "Ti diro' se stai usando un ottimo leg drive" c'e' GIA' la panca del gancio
(9430 dai fotogrammi prima del primo, zoom lento 1,0->1,05 fino al 1o fotogramma, titolo che rientra negli ultimi 0,4 s):
il loop si ricollega; freccia del gancio DRITTA piedi->spalle (la spinta), quella che segue il corpo resta nello split;
"Trova un assetto... in avanti" a 1,2x (velocita' per pezzo: float tra i flag di `vo.layout`, `vo.spd`, tl_kit accetta
la velocita' come 5o campo della voce); frecce che si disegnano con una "penna" luminosa sulla punta + micro zoom
1,0->1,07 sulla panca nello split. 18,1 s.

## Reel ADDOME (16/12, `projects/addome.py v1|v2`, brief `projects/brief_editor_addome.md`)
Due trial: V1 5,6 s (addome -> 6 esercizi -> CTA dal 3 s), V2 9,5 s (addome -> 360 gradi -> TORSIONI/FLESSIONI/
ISOMETRIA -> CTA). Voce a 1,03x con tutte le pause tagliate: con le frasi registrate le durate escono piu' corte del
brief (7/13 s). La chiusura della V2 e' presa dalla V1 (nella take V2 si sente "Scrimi"). Addome zoom 3,0->3,1 su
(605,1140): piu' largo si vede il bordo dello specchio. Sottotitoli del gancio a y 470 (sopra l'addome), poi 1310.

## Addome V3 (17/12, `projects/addome_v3.py corta|lunga`)
Dopo V1 63% / V2 73% di salti: apre sullo squat 200 kg (IMG_6947, Drive cartella addome, 3a ripetizione da 18,7) con
colore scelto da Manuel (tonemap hable, filtro esatto in HABLE) e ritaglio fisso 1860x3307 da x 200 y 0 (pre-render
`src_addome/sq200_cut.mp4`), "200 KG" + "L'ADDOME CHE REGGE 200 KG" fissi; addome zoom 3,8 senza telefono; CTA
"COMMENTA ADDOME: TE LA MANDO" (39 px: piu' grande esce da x 120-900). Corta 5,8 s, lunga 9,8 s (voce 1,0x senza pause:
piu' lunghe di cosi' non vengono). Lunga: CTA sul pallof (sul side hyper copriva la faccia).

## Addome V4 (17/12, `projects/addome_v4.py`) - LUNGA come trial (corta V3 archiviata: 44% di salti, media 4 s)
Voce 1,15x, nessun silenzio >= 0,08 s (misurato a -25 e -30 dB): 8,5 s (10-11 non si raggiunge senza rimettere aria).
Squat da 19,0; "200 KG" da solo fino a 1 s, poi "L'ADDOME CHE REGGE 200 KG" (solo sullo squat, non nel ponte).
Addome distanza B su tutta "non solo estetica, ma anche rinforzo" (~1,6 s). TORSIONI/FLESSIONI/ISOMETRIA impilati
(y 336/436/536, l'ultimo arancio) fino alla fine; CTA "SCRIVI ADDOME NEI COMMENTI" sul GHD (sul pallof i titoli
coprivano la faccia).
