# Reel "Infortunio" (06/12/2026): analisi del materiale + brief per la chat editor

Riferimento: reel di marco_la_greca_ (Dgck1bRIPUL). Visti solo il primo fotogramma e la caption: atleta a terra dopo
lo squat, 💔 grande, racconto emotivo infortunio -> ripartenza, 98 commenti. Si prende lo stile (muto, scritte corte,
emoji, musica), mai le sue clip o le sue frasi.

## Materiale (Drive cartella "nuova" 1Ko5w_pQKPRjSpGm9DkB8uOMUMCLhHmxh, scaricato in `src_infortunio/`)
Tutti 1920x1080 ruotati = verticali, SDR bt709. Date dai metadati del telefono.
| File | Data | Durata | Contenuto |
|---|---|---|---|
| IMG_7840 | 05/10 | 14 s | squat pesante (dischi neri), discesa ~5,9-6,7, cede in buca, a terra 8,0-8,7, si rialza tenendosi al rack 9,3-11 |
| IMG_9126 | 18/11 | 28 s | squat pesante (dischi rossi/blu), piu' ripetizioni/singole pulite |
| IMG_9299 | 25/11 | 37 s | squat (dischi rossi), piu' ripetizioni |
| IMG_9305 | 25/11 | 37 s | squat (rossi + gialli); dopo la rack (~31-35) si piega in avanti appeso al bilanciere e scende a terra |
| IMG_9410 | 30/11 | 65 s | luce rossa, panca romana/45°, mani dietro la testa (obliqui/lombare) |
| IMG_9414 | 30/11 | 48 s | in ginocchio con elastico, anti-rotazione / rotazione del busto |
| IMG_9460 | 02/12 | 27 s | manubrio, piegamento in avanti/laterale (lombare) |
| IMG_9461 | 02/12 | 34 s | side bend con manubrio (obliqui) |
| IMG_9464 | 02/12 | 70 s | seduto, flessione del busto con manubrio (tipo jefferson curl) |
| IMG_9469 | 02/12 | 41 s | su panca/reverse hyper, busto in flessione con manubri |
| IMG_9473 | 02/12 | 106 s | rotazioni con bilanciere al landmine |
| IMG_9605 | 05/12 | 45 s | good morning con bilanciere (maglia fucsia) |
| IMG_9609 | 05/12 | 34 s | split squat con piede avanti sulla bosu, manubri (maglia fucsia STREETLIFTING) |
Manca: video delle 6 singole a 210 (se 9126 non lo e').

## Da confermare con Manuel (non inventare)
1. IMG_7840 (05/10) e' la singola a 180 in cui si e' fatto male?
2. IMG_9126 / 9299 / 9305 (18-25/11) = ritorno al carico? Quanti kg?
3. Nomi esatti degli esercizi di rehab (per l'eventuale regalo "commenta SCHIENA").

## Prompt per la chat editor (da incollare dopo le conferme)
Vedi la risposta in chat del 06/12: struttura 15 s, 4 blocchi (caduta 180 -> riabilitazione con i 3 punti da salvare ->
ripartenza -> chiusura a loop), CTA "Commenta SCHIENA", riga fisioterapista, copertina a terra con 💔.

## Insight V1 (06/12, ~1 giorno) e piano V2 (07/12)
V1 (muto, 15 s, montaggio in `projects/infortunio_reel.py` sul branch claude/cool-brown-fv04ht): 2.223 views, 1.803
persone, salti 36,5%, media 7 s su 15, like 0,6%, salv 0,3% (4 netti), 0 commenti netti, 11 visite profilo, 2 follow;
68,9% tab Reels; 25-34 48%, 35-44 16%, 18-24 22%; uomini 95%; Italia 97,5%.
Curva: scende senza pause da 0 a 7 s (100 -> 68% a 2,8 s, 35% a 7 s), poi piatta, crollo a ~12,5 s sulla CTA.
Cause: 0-3 s la caduta non si capisce (buio, montanti davanti, veloce) e prima si legge "6 singole a 210"; 3-8 s sei
clip da 0,8 s + 3 punti generici: non si capisce cosa fai ne' perche'; "Oggi si riparte" non e' vero (Manuel non si e'
mai fermato del tutto, ha fatto anche 180x4, non e' ancora tornato pesante); CTA dopo la media di visione.
Manuel: lo vuole rifare piu' professionale, che si veda bene l'infortunio e poi la parte di prevenzione.
V2: storia vera "a 180 la schiena si blocca -> non mi fermo, cambio cosa allenare -> 3 esercizi che restano fissi anche
senza dolore", con la voce di Manuel, ogni esercizio 2,5-3 s col nome e il perche', reel volutamente incompleto
(serie e ripetizioni a chi commenta SCHIENA), CTA a schermo dal 6° s. Mancano i nomi esatti dei 3 esercizi.
