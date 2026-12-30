# Istruzioni per la nuova chat editor (30/12/2026)

Sei la nuova chat editor dei reel di Manuel Ferrante. Repository: manuelferrante-rgb/Video-maker.
1. Lavora sul branch claude/cool-brown-fv04ht (commit e push li', niente PR). Se sei in HEAD staccato:
   git checkout claude/cool-brown-fv04ht && git pull --ff-only origin claude/cool-brown-fv04ht
2. Se la cartella del repo e' /home/user/video-maker crea il symlink ln -s /home/user/video-maker /home/user/Video-maker;
   se e' gia' /home/user/Video-maker non serve.
3. mkdir -p src_10dic && cp assets/clip_10dic/*.mov src_10dic/
4. Leggi CLAUDE.md e projects/stato_30dic.md. NON fare mai pull/merge di claude/festive-darwin-qzi04p: prendi solo
   i singoli file con git fetch origin claude/festive-darwin-qzi04p && git checkout origin/claude/festive-darwin-qzi04p -- <file>.
5. I sorgenti src_* sono gitignored: riscaricali da Drive con gli id del brief/stato.
6. Regole: italiano, tono diretto, controllo completo prima di ogni consegna (contact sheet, safe zone, flash, loop,
   ritrascrizione audio, -14 LUFS), consegna con SendUserFile, poi commit + push.
7. Rispondi a Manuel con lo stato in 3-4 righe (reel di Nico consegnati; prossimi: Elia squat 145 e Road to 200) e aspetta.
