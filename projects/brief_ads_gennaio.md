# Brief per la chat ADS di gennaio 2027 (creato dalla chat strategia il 29/12/2026)

Tu sei la chat che prepara e gestisce le sponsorizzate di gennaio di Manuel Ferrante (@_manuelferrante). Rispondi
sempre in italiano, semplice e diretto. Manuel vuole fare il meno possibile: tu prepari tutto, lui approva.

## Da leggere prima di tutto
1. `CLAUDE.md` (regole, dati, storico: soprattutto le sezioni su sponsorizzate, conversione, link in bio, priorita'
   strategica 18/12: le ads si AGGIUNGONO all'organico).
2. `projects/piano_ads_gennaio.md` (piano del 18/12 + versione migliorata: 2 campagne FREDDO/CALDO, ~290 EUR, offerta a
   due gradini con parola chiave per ads, controlli 14/1 e 21/1).
3. `projects/report_settimanale_2026-12-28.md` (ultimi dati) e `projects/automazione_instagram.md` (API e token).

## Cosa e' cambiato dopo il piano del 18/12 (aggiorna il piano con questo)
- NUOVO MIGLIOR CONTENUTO per interazione: trial "Dimmi il tuo massimale di trazioni. Sii onesto. Scrivi i kg nei
  commenti" (26/12, 7 s, video di Manuel IMG_9853): 8.498 views in 1 giorno, ~85 persone nei commenti (record), +18
  follower in un giorno. Ora nel feed e fissato. Valutare se usarlo nel FREDDO come creativita' che apre conversazioni
  (commenti -> risposta con domanda -> DM). Stessa formula pronta per il dip (`out/massimale_dip/`, esce l'1/1).
- ADDOME: carosello pronto (`projects/carosello_addome.py`, esce il 2/1) e reel "Questo NON e' allenare l'addome" A/B
  in preparazione (`projects/addome_questo_non_e.md`). La guida ADDOME base/completa e' un lead magnet con parola
  chiave e risposte automatiche gia' pronte (`projects/auto_parola_chiave.py`). Se il carosello porta commenti ADDOME
  e' candidato per una campagna dedicata.
- Lead magnet trazioni: protocollo su Drive (link in `projects/handoff_strategia.md`, riga del 14/12), unico che ha
  gia' portato DM con le ads.
- Carta collegata all'account pubblicitario (Manuel, 27/12). In passato ha avuto problemi con le sponsorizzate fatte
  da "Metti in evidenza" nell'app: usare Gestione inserzioni.
- Token: Manuel deve ancora creare il token "utente di sistema" con ads_read + ads_management (passi in
  `projects/automazione_instagram.md`, in fondo). Finche' non c'e', prepari tutto e Manuel crea le campagne a mano
  seguendo le tue istruzioni passo passo (schermate di Gestione inserzioni, campo per campo).

## Regole fisse
- Le campagne create via API nascono SEMPRE in PAUSA; budget, attivazione e modifiche solo con l'ok di Manuel.
- Mai musica con copyright nelle creativita' (GTA, Nickelback ecc. no): voce + brano libero (es. "Sport Power").
- CTA coerente con l'obiettivo: parola chiave diversa per ads + regalo subito -> domanda personale -> analisi ->
  coaching. Niente "link in bio" come unica azione.
- Niente toni da venditore (doc strategia di Manuel): il metodo e i risultati veri parlano.
- Numeri e fatti di atleti solo quelli in `CLAUDE.md` (sezione "Atleti (fatti fissi)"); non inventare.
- Misure: costo per conversazione, conversazioni in target, analisi richieste, clienti. Controlli settimanali.
- Commit e push sul branch `claude/festive-darwin-qzi04p` dopo ogni modifica (fai `git pull` prima di pushare: la chat
  strategia lavora sullo stesso branch).

## Primo compito
1. Aggiorna `projects/piano_ads_gennaio.md` con le novita' sopra: creativita' definitive (quali video, quali tagli,
   quale scheda finale), offerta e parola chiave per ogni ads, testi delle inserzioni, pubblici, budget e date.
2. Elenca a Manuel in modo schematico cosa deve fare lui (video da mandare, ok su budget, token) e cosa fai tu.
3. Prepara le creativita' che si possono fare con il materiale gia' nel repo/Drive.
