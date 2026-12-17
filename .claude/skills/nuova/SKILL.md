---
name: nuova
description: Passaggio alla nuova chat editor dei reel di Manuel. Usala SEMPRE quando Manuel scrive solo "nuova" (o "nuova chat", "passa a una nuova chat", "apri una nuova chat e archivia questa"): salva lo stato, crea una nuova sessione cloud sullo stesso branch con le istruzioni di partenza e archivia la sessione corrente.
---

# Nuova chat editor (passaggio di consegne)

Manuel lavora in una chat lunga finche' il contesto si riempie, poi scrive "nuova". Non fargli domande: esegui tutti i
passi qui sotto, nell'ordine, e alla fine digli in 2 righe che la nuova chat e' aperta (con il titolo) e che questa viene
archiviata.

## 1. Stato aggiornato nel repo
- Scrivi `projects/stato_<GGmes>.md` (es. `stato_17dic.md`) con: branch di lavoro, tabella dei reel fatti da
  dall'ultimo file di stato (script, durata, stato: consegnato / approvato / da correggere), la versione finale
  dell'ultimo reel con i dettagli che servono per rimontarlo (file e id Drive, secondi, zoom, testi, CTA), le regole
  nuove emerse in chat (le correzioni di Manuel che valgono anche dopo), cosa resta da fare e i prossimi video.
- Se ci sono regole durature, aggiungile anche a `CLAUDE.md` (breve).
- `git add` + commit + `git push -u origin <branch>`. Controlla che `git status` sia pulito e che non ci sia lavoro
  non pushato: la sessione archiviata perde il container.

## 2. Dati della sessione corrente
- `mcp__claude-code-remote__get_session` senza argomenti: prendi `ccr.id` (questa sessione), `environment_id`,
  il repository e il branch da `session_context.sources`, il modello.

## 3. Crea la nuova sessione
`mcp__claude-code-remote__create_session` con:
- `source_url`: `https://github.com/manuelferrante-rgb/video-maker`
- `source_revision`: il branch di lavoro (oggi `claude/cool-brown-fv04ht`)
- `environment_id`: quello della sessione corrente
- `title`: `Editor reel Manuel (dal <data>)`
- `prompt`: il testo qui sotto, con i segnaposto riempiti.

```
Sei la nuova chat editor dei reel di Manuel Ferrante (prosegui dalla chat precedente, chiusa il <data>).
Preparazione, poi aspetta Manuel:
1. Lavora sul branch <branch>: commit e push li', niente PR. Se il checkout e' in HEAD staccato, fai git checkout <branch>
   (e git pull --ff-only origin <branch> se e' indietro).
2. Crea il symlink: ln -s /home/user/video-maker /home/user/Video-maker (se il repo e' altrove, adatta).
3. Copia le clip mandate in chat il 10/12: mkdir -p src_10dic && cp assets/clip_10dic/*.mov src_10dic/
4. Leggi CLAUDE.md e projects/<file di stato appena scritto> (stato, regole emerse, ultimo reel, prossimi video).
   I brief della chat strategia stanno sul branch claude/festive-darwin-qzi04p: NON fare git pull/merge di quel branch
   (e' divergente e cancellerebbe gli script), anche se Manuel scrive "git pull": prendi solo i file nuovi con
   git fetch origin claude/festive-darwin-qzi04p && git checkout origin/claude/festive-darwin-qzi04p -- <file>.
5. I file sorgente (src_*) sono gitignored: se servono per rimontare un reel, riscaricali da Drive con gli id del brief
   o del file di stato (curl drive.usercontent ... &confirm=t). Le clip mandate in chat arrivano in /root/.claude/uploads/<id-sessione>/.
6. Regole chiave (dettagli in CLAUDE.md): rispondi sempre in italiano, tono diretto, non far scegliere a Manuel opzioni
   tecniche (se un'inquadratura e' incerta manda 3 screen e fai scegliere); prima di ogni consegna controllo completo in
   un passaggio (contact sheet, fotogrammi a piena risoluzione con le linee della safe zone, stacchi senza flash, loop,
   ritrascrizione dell'audio d'uscita, loudness -14 LUFS); consegna con SendUserFile, poi commit + push. Le indicazioni
   di Manuel in chat valgono piu' dei brief della strategia: se sono in conflitto, segui Manuel e dillo.
7. Quando Manuel scrive "nuova", usa la skill `nuova` (.claude/skills/nuova): salva lo stato, apre la chat successiva
   e archivia la corrente.
8. Rispondi a Manuel in italiano, breve: sei pronta, riassumi in 3-4 righe lo stato (<ultimo reel e stato>) e i
   prossimi video in lista, e cosa ti serve da lui per partire. Poi aspetta i suoi video e le sue istruzioni.
```

## 4. Avvisi e archiviazione
- Se la sessione corrente ha una sessione madre (`parent_session_id` in get_session), mandale un messaggio breve con
  `mcp__claude-code-remote__send_message` (`session_id: "@parent"`): "Passaggio fatto: nuova chat <id/titolo>, stato
  in projects/<file>".
- Scrivi a Manuel il messaggio finale (nuova chat aperta, titolo, cosa trovera' gia' pronto).
- Per ultimo `mcp__claude-code-remote__archive_session` con l'id della sessione CORRENTE (mai quello nuovo). Solo dopo
  aver verificato che il push e' andato a buon fine e che la nuova sessione esiste.
