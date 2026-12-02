# Passaggio di consegne per la nuova chat editor (02/12/2026)

Leggi prima, in quest'ordine: `CLAUDE.md` (tutte le regole e gli insight), `projects/prompt_ai_montaggio.md`,
`projects/prompt_ai_copy.md`, `projects/caption_style.md`. Branch di lavoro: `claude/cool-brown-fv04ht` (contiene anche
tutto quello che c'era su `claude/festive-darwin-qzi04p`; quando Manuel aggiorna quel branch, fai il merge).

## Come lavoro (motore attuale)
- Reel parlati nuovi: `projects/tl_kit.py` (timeline, clip con zoom, split a due video, testi, sfx, loudness -14 con
  limiter) + `projects/vo.py` (voce a pezzi rifilati, pause tolte anche dentro le frasi `min_gap`, volume uguale per
  frase, karaoke `kara_pages`/`kara_layer`, Manuel in camera a jump cut `cam_shots`). Trascrizione a blocchi:
  `projects/trascrivi_blocchi.py`. Modelli completi: `aria_pancia.py` (ultimo), `tira_giu.py`, `eli_martina.py`,
  `panca_palmo.py`.
- Copertine: `cover_aria_pancia.py` / `cover_tira_giu.py` (Manuel scontornato a mezzo busto senza bordo bianco, fondo
  con l'alzata), serie "Due atleti, una scelta": `cover_eli_martina.py` (etichetta di serie fissa `serie_label()`),
  `serie_label_cover.py` per aggiungerla a copertine esistenti.
- Controllo prima di ogni consegna: contact sheet, primo/ultimo fotogramma (loop), ritrascrizione dell'audio finale,
  silenzi > 0,15 s, livello -14 LUFS.

## Regole dette in chat che contano di piu' (gia' in CLAUDE.md)
- Una sola versione per reel, ~14-15 s; voce 1,1x (1,15-1,2x se lungo), nessuna pausa; sottotitoli sempre (anche nel
  gancio); domanda a schermo dal 7° s; scheda numerata che resta; finale a loop sul primo fotogramma.
- Alzate a velocita' reale, mai rallentate; zoom solo di focus, lievi; dal zoom stretto si torna larghi con TAGLIO
  NETTO, mai zoom all'indietro.
- Niente linee sui corpi (bocciate), tranne quella che segue la schiena se Manuel la chiede; meglio puntini, anelli,
  indicatori a lato (es. `force_gauge`).
- Nessun effetto "horror" sul primo fotogramma; sfx leggeri.
- Caption: chiusura adatta al soggetto (se e' Manuel e non un atleta: "Ogni settimana un dettaglio che uso nei miei
  allenamenti e con i miei atleti, e il perche'."). Commento fissato con la stessa domanda del reel.

## Stato
Consegnati e chiusi: tempo in palestra, panca linea sul palmo, trazioni 30 s, Strava squat, tira giu' la sbarra,
ogni corpo ha la sua alzata (+ copertine tacco/dip con etichetta di serie), l'aria in pancia (01/12, con caption e
commento fissato). Nessun lavoro in sospeso.
File sorgente in `src_*` e uscite in `out/` NON sono nel repo (gitignored): in una nuova sessione vanno riscaricati
da Drive (cartella parlati `1QHzJwYsUyXiTqqHcIZhj9Rsb44N-_rtc`) se serve rimettere mano a un reel vecchio.
