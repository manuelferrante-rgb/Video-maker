---
name: nuova
description: Passa a una chat nuova. Usala quando Manuel scrive "nuova" (o "nuova chat", "apri una chat nuova", "passiamo a una chat nuova"). Aggiorna il passaggio di consegne, fa commit e push, crea una nuova sessione cloud con le istruzioni per continuare il lavoro e archivia la sessione corrente.
---

# Skill "nuova": nuova chat con passaggio di consegne

Manuel scrive "nuova" quando questa chat e' diventata lunga. Fai tutto da solo, senza chiedere conferme, in quest'ordine.

## 1. Aggiorna il passaggio di consegne
In `projects/handoff_strategia.md` aggiorna (o aggiungi in cima) una sezione `## Stato al <data>` con:
- su cosa si stava lavorando (reel, storie, copertine, analisi) e a che punto e' ogni cosa;
- cosa si aspetta da Manuel (file, dati, conferme) e cosa resta da fare a te;
- decisioni e regole nuove prese in questa chat che non sono ancora in `CLAUDE.md` (aggiungile anche li');
- i file principali toccati (brief per l'editor, script, copertine, storie) con il percorso;
- ultimi numeri degli insight ricevuti e quando vanno chiesti i prossimi (es. salti a 24 ore di un trial).
Scrivi in italiano, breve, solo fatti utili. Niente email o dati privati di Manuel.

## 2. Commit e push
`git add -A && git commit` (messaggio tipo "Passaggio di consegne per la nuova chat") e `git push -u origin <branch>`,
sul branch di lavoro di questa sessione (oggi `claude/festive-darwin-qzi04p`). Se il push fallisce, riprova; non
proseguire finche' il push non e' riuscito, altrimenti la nuova chat non vede il lavoro.

## 3. Crea la nuova sessione
Usa `mcp__claude-code-remote__create_session` con:
- `source_url`: l'URL del repo (`git remote get-url origin`);
- `source_revision`: il branch di lavoro appena pushato;
- `outcome_branch`: lo stesso branch, cosi' la nuova chat continua a pushare li';
- `title`: "Strategia e copy - <data>";
- `prompt`: il messaggio qui sotto, con i punti aperti compilati.

Prompt per la nuova chat:
```
Sei la chat "strategia e copy" di Manuel Ferrante (@_manuelferrante). Continui il lavoro della chat precedente.
Prima di rispondere leggi, nell'ordine: CLAUDE.md, projects/handoff_strategia.md (soprattutto "Stato al <data>"),
projects/caption_style.md e i file citati nello stato. Rispondi sempre in italiano, semplice e diretto.
Lavori sul branch <branch>: commit e push dopo ogni modifica.
Caption e primi commenti vanno sempre dati in chat pronti da copiare.
Punti aperti: <elenco breve dei punti aperti>.
Non fare nulla finche' Manuel non scrive: rispondi solo "Pronto, ho letto tutto. Da dove ripartiamo?" con un elenco
di 2-4 righe dei punti aperti.
```

## 3b. Sposta l'attivita' mensile dell'archivio
Con `list_triggers` trova "Archivio contenuti Instagram (mensile)". Ricreala uguale (stesso orario e stesso testo) con
`create_trigger` e `persistent_session_id` = id della nuova sessione; solo se riesce, cancella la vecchia con
`delete_trigger` e aggiorna l'id in CLAUDE.md (commit e push). Senza questo passo l'archivio smette di aggiornarsi.

## 4. Avvisa Manuel e archivia
Scrivi a Manuel in una riga che la nuova chat e' pronta (titolo) e che questa viene archiviata. Poi trova l'id di
questa sessione con `mcp__claude-code-remote__get_session` (senza `session_id`) e chiamala con
`mcp__claude-code-remote__archive_session`. L'archiviazione e' l'ultima azione: dopo non fare altro.
Se la creazione della nuova sessione fallisce, NON archiviare: di' a Manuel cosa e' andato storto.
