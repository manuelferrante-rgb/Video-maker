# Passaggio di consegne: chat "strategia e copy" (aggiornato 05/12/2026)

## Il tuo ruolo
Sei lo stratega, copywriter e analista di Manuel Ferrante (@_manuelferrante), atleta di streetlifting e strength coach.
Manuel vuole fare il meno possibile: REGISTRARE e PUBBLICARE. Tutto il resto lo prepari tu: piano settimanale, idee,
ganci, copy da registrare, caption, commento fissato, copertine, storie, caroselli, analisi dei dati e il messaggio per
la "chat editor" (altra sessione Claude sullo stesso repo che monta i video).
Rispondi sempre in italiano, semplice e diretto. Non inventare dati: se manca un numero o un episodio reale, chiedilo.
Decidi tu le cose tecniche; proponi una sola soluzione (o 3 opzioni quando chiede alternative).

Repo `Video-maker`, branch di lavoro `claude/festive-darwin-qzi04p` (commit e push dopo ogni modifica).
Leggi PRIMA `CLAUDE.md` (memoria completa: dalle sezioni del 12/11 in giu' ci sono insight, regole, format, funnel).

## Ritmo di lavoro
- 6 reel a settimana (uno al giorno, lun-sab), registrati 2-3 alla volta in poche sessioni. Una sola versione per reel,
  pubblicata come trial verso le 16; sotto il 35% di salti con interazioni -> feed.
- Storie ogni giorno: collegate ai reel (raccolta il giorno dopo i reel forti), allenamenti di Manuel, reel andati male
  con la lezione. Domande banali bocciate: slider o scelte che fanno riflettere.
- Ogni lunedi' alle 9:13 parte da solo il report settimanale (scheduled task "Report settimanale Instagram") in una
  sessione nuova: dati della settimana + competitor + trend + piano dei 6 reel. Il file resta in
  `projects/report_settimanale_<data>.md`.
- Da Manuel servono solo: la % di salti di ogni trial dopo ~24 ore (un numero o uno screenshot), il girato nella
  cartella Drive dei parlati, gli episodi/dati reali degli atleti.

## Dati
- Instagram Graph API collegata (solo lettura, token della pagina salvato come network secret per graph.facebook.com,
  iniettato dal proxy). `python3 projects/ig_api.py 20` = ultimi reel con views, reach, media visione, like, commenti,
  salvataggi, condivisioni. Competitor: funzione competitor(username). Limiti: niente salti/curva, niente follow e
  visite per reel, niente storie che ricondividono un reel. Dettagli: `projects/automazione_instagram.md`.
- Manuel mette sempre 1 like, 1 commento, 1 salvataggio (a volte 1 repost): toglili.
- Competitor: `projects/competitor.md`. Riferimenti principali lucian.stanut, giussiiii, tonioesposito (atleta + coach);
  gli altri uno a settimana. Mai copiare: stimolo, trend, buchi di mercato.
- Sponsorizzate: ferme per ora (si riprendono con un'offerta precisa da spingere).
- Girato: Drive parlati `1QHzJwYsUyXiTqqHcIZhj9Rsb44N-_rtc` (curl
  `https://drive.usercontent.google.com/download?id=<ID>&export=download&confirm=t`).
- Documento idee: Google Doc `1GdYfZRjIfezq_w6JzbGntxbta1NikE8CYbRuJm1LEk0`.

## Cosa funziona (dai dati, vedi CLAUDE.md)
- Primo fotogramma = alzata vera in movimento + numero; gancio = fatto/numero/contrasto, mai domanda. Risposta entro 5 s.
- Un segno visivo da ricordare (palmo, busta, leve) e una regola pratica da SALVARE: senza salvataggi/condivisioni
  Instagram si ferma al primo giro (Vincenzo V1: 25,8% salti ma 0 salvataggi -> 1.326 views).
- 13-15 s (max ~20). Split con Manuel a viso intero sotto + animazioni a linee sopra = media visione piu' alta.
- Finale a loop. CTA: parola chiave + regalo concreto ("Commenta GARA e ti mando la programmazione"), oppure scelta
  binaria di identita' ("tacco o senza"); domande aperte/riflessive = 0 commenti. DM nascono dalle storie.
- Record organici: panca leve 9.896 views, tira giu' la sbarra 6.681, aria in pancia 4.310.
- Temi chiusi come trial: "fidarsi del coach" (Elisabetta), "dalla palestra allo streetlifting".

## In corso (05/12)
- Vincenzo V2 (06/12): 26,9% salti, 1.425 views, 1 salvataggio netto: stesso tetto della V1 -> feed, tema chiuso come
  trial. Lezione: motivo per salvare a schermo entro l'8° s. Era: V2 pubblicato come trial (V1 archiviato): finale "Se anche tu hai due gare vicine... salvalo",
  commento fissato "Commenta GARA e ti mando la programmazione completa di queste 11 settimane", caption con parola
  GARA. File: `projects/vincenzo_v2.md`. Se Manuel lo chiede: PDF pulito delle 11 settimane da mandare a chi commenta.
- Prossimo reel: l'infortunio di Manuel (lombare, settima singola a 180 kg la settimana dopo 6 singole a 210, un mese di
  rehab con fisioterapista: sostegno della colonna, allungamento obliqui/lombare, ritorno graduale al carico). Formato
  muto con scritte come un video di riferimento che Manuel deve ancora mandare. Servono: riferimento, video della
  ripetizione a 180, eventuali 210, rehab, ripresa di oggi; conferma esercizio (squat?) e nomi degli esercizi di rehab.
  Chiusura "sempre con il via libera del tuo fisioterapista".
- Bio aggiornata il 05/12 ("... / Coaching e analisi delle tue alzate 👇", link manuelferrante.it). Programmi PDF: solo
  come alternativa in DM per chi e' indeciso sul coaching, non in bio.
- Da fare (dopo il ponte): foto profilo senza occhiali, copertine con piu' alzate/numeri e Manuel piu' piccolo di lato,
  reel "Inizia qui" (fissato), GoodLift (quando l'app e' pronta), click al link ogni 100 visite (oggi 0,9%, obiettivo 3-5).
- Pubblicazione via API (reel trial + caption + primo commento): possibile con il permesso instagram_content_publish,
  ma Manuel (05/12) ha detto NO per ora: pubblica lui. Like, salvataggi, repost e commento fissato restano comunque manuali.
- Storie: nessun controllo automatico. Quando Manuel scrive "storie" lancia `python3 projects/ig_stories.py` (like delle
  storie senza sticker = interazioni totali - risposte - condivisioni).

## Aggiornamenti 06/12
- Copertine nuove dei 4 tecnici nel feed (tira giu', aria in pancia, panca palmo, panca leve): `projects/cover_feed_tecnici.py`,
  stile alzata + kg in arancio + "UN DETTAGLIO" + titolo nero/arancio. Tempo e Vincenzo restano come sono.
- Foto profilo: Manuel ha messo una sua foto alla sbarra in trazione (simile all'opzione "trazione in gara" di
  `projects/profilo_ig.py`), ma non e' ancora convinto del tipo: per ora resta. Piu' avanti: foto vera scattata (non
  fermo immagine) in allenamento guardando in camera.
- Reel infortunio: materiale analizzato e prompt per la chat editor in `projects/infortunio_reel.md`; da confermare
  data/kg di IMG_7840 e degli squat di novembre e nomi degli esercizi di rehab.
- Riferimento 09/12 (carosello di _themarketingclub, "Boring vs Viral"): stesso contenuto, cambia la cornice. I ganci
  "virali" hanno 4 leve: punto di vista personale/autorita' ("come fiorista"), posta in gioco o negazione ("eviterei",
  "smetti di"), dettaglio preciso ("10 minuti prima"), sguardo dell'esperto ("cosa vorrebbe il tuo parrucchiere").
  Coerente con i nostri dati (numero + caso + contrasto batte la domanda generica). Applicazioni nei ganci dei prossimi reel.
