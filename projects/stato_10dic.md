# Stato al 10/12/2026: passaggio alla nuova chat editor

Branch di lavoro: `claude/cool-brown-fv04ht`. Leggi prima `CLAUDE.md` (regole, stile, feedback di Manuel, insight).

## Fatto in questa chat (09-10/12): 4 reel montati e approvati
| Reel | Script | Durata | CTA a schermo | Stato |
|---|---|---|---|---|
| Dip "+100 kg: non spingo me stesso" | `dip_100.py` | 10,9 s | TU DOVE TI PIANTI: BASSO O CHIUSURA? | approvato, pubblicato il 09/12 |
| Trazioni "Da 3 trazioni a +75 kg" | `trazioni_75.py` | 15,8 s | COMMENTA TRAZIONI / PROGRAMMA GRATIS | consegnato |
| Infortunio V2 "3 esercizi che non tolgo piu'" | `infortunio_v2.py` | 18,6 s | COMMENTA RINFORZO / TI MANDO LA GUIDA CON GLI ESERCIZI + riga fisioterapista | consegnato |
| Fissato "Inizia qui" | `inizia_qui.py` | 19,0 s, niente loop | SCRIVIMI ANALISI (grande sull'ultima frase) | consegnato; ultima modifica: riquadro PALESTRA con l'atleta (`up3`), faccia sempre dentro |

- Caption, commento fissato e copertine dei 4 reel: li fa un'ALTRA chat partendo da `projects/consegna_10dic/README.md`
  (parlato, scritte, CTA, anteprime, contact sheet, ID Drive). Inizia qui: caption "Scrivimi ANALISI in DM per info sul
  coaching 📩" (decisione di Manuel).
- B-roll usati: `projects/broll_usati.md` (non riusare gli stessi pezzi).

## Materiale
- Sorgenti dei 4 reel: Drive (ID in `projects/consegna_10dic/README.md`), da scaricare in `src_9dic/` se servono.
- I video mandati in chat il 10/12 (NON su Drive) sono nel repo in `assets/clip_10dic/`: `IMG_7840.mov` (risalita in
  cui la schiena si spezza, 180 kg), `up1.mov` (panca in garage, "casa"), `up2.mov` (trazioni al parco, atleta),
  `up3.mov` (atleta al muscle up zavorrato in palestra). Gli script li leggono da `src_10dic/`: per rimontare,
  `mkdir -p src_10dic && cp assets/clip_10dic/*.mov src_10dic/`.
- Motore: `projects/tl_kit.py` (timeline) + `projects/vo.py` (voce, tagli, karaoke). Helper di controllo usati: ASR di
  ogni pezzo di voce, contact sheet con i secondi, fotogrammi con le guide della safe zone (y 300-1580, colonna pulsanti
  x > 960 y 1100-1650), loudness -14, silenzi > 0,15 s.

## Regole di stile ribadite da Manuel in questa chat (valgono sempre)
- Animazioni solo a META' schermo (split: animazione sopra, Manuel o B-roll sotto); B-roll alternati intero/meta'.
- Titoli da y ~300 in giu', mai sotto i pulsanti di Instagram; sottotitoli sotto il mento, mai su bocca o faccia;
  pagine dei sottotitoli = frasi di senso compiuto, la prima pagina parte esattamente con la voce.
- Tagli audio puliti: niente mezze parole ne' inizio della parola dopo; UNA take per frase (le giunzioni tra take si
  sentono spezzate). Niente pause, 1,1x, -14 LUFS, sfx leggeri.
- Loop: il ponte parte prima della voce finale e il movimento continua nel primo fotogramma.
- Alzate a velocita' reale e inquadratura intera (eccezione: la caduta dell'infortunio, chiesta da Manuel). Sempre
  movimento, mai fotogrammi fermi. Niente emoji "cuore spezzato".
- Nei riquadri/B-roll di atleti: la FACCIA sempre dentro l'inquadratura. Se Manuel parla di atleti, non mostrare lui.
- Quando Manuel chiede una correzione puntuale ("cambia solo questo"), non toccare nient'altro.
- Atleti senza nomi e senza kg se non confermati; l'ok degli atleti c'e' sempre.

## Prossimi video (da `projects/report_settimanale_2026-12-07.md`, piano 08-12/12, e da CLAUDE.md)
Regole fisse: alzata in movimento + numero nel primo fotogramma; risposta entro 5 s; 13-15 s; scelta a due risposte A
SCHERMO entro il 6° s; "Salvalo" a voce; finale a loop; una sola versione per reel; trial alle 16.
Ancora da fare:
- Testo fisso "Non ti serve una scheda nuova. Ti serve finire quella che hai." su squat IMG_9126 (niente da registrare),
  CTA "Tu: la FINISCI o la CAMBI?".
- Panca: i piedi ("150 kg di panca: la spinta parte dai piedi."), serve panca di lato + piedi in primo piano;
  CTA "Tu: piedi PIATTI o in PUNTA?".
- Il ritorno #1 ("Un mese fa a 180 la schiena si e' bloccata. Oggi: [kg] di squat."): servono kg e girato.
- Squat tecnico: da definire con Manuel.
- MOLTO IMPORTANTE per Manuel: reel GoodLift (squat 200 kg, profondita', "commenta GOODLIFT e ti mando l'app") appena
  l'app e' pronta.
- In coda: recupero tra le serie (serve il dato reale dei minuti).
Lunedi' 14/12 (9:13) parte il report settimanale automatico con il nuovo piano.
