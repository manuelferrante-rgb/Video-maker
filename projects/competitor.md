# Competitor (lista di Manuel, 05/12/2026) - letti con business_discovery (like e commenti, NON views)
Riferimenti principali (Manuel 05/12): lucian.stanut (il piu' vicino: atleta + coach), giussiiii e tonioesposito (molto in target). Gli altri (filippo_dalbero, accademiaitalianaforza, vikings_veneto) sono generali: solo in breve, uno alla volta.
Interesse: non copiare, ma capire cosa fanno, trend virali, buchi di mercato, curiosita' del cliente target. Gli hashtag
non distribuiscono piu': si usano solo come sonda per trovare i post top di nicchia; le parole chiave non sono cercabili
via API (si usano ricerca web, commenti e DM).
"Virale" = like oltre ~3 volte la mediana del suo account negli ultimi 25 post.
| Account | Follower | Mediana like | Post migliori recenti |
|---|---|---|---|
| filippo_dalbero | 95.490 | 376 | 18x: citazione forte di un altro coach dal suo podcast (6.750 like, 109 comm); 6x: "Stacco rumeno: ecco come devi farlo!" |
| accademiaitalianaforza | 38.692 | 349 | 2,7x: errore in uscita dalla buca nello squat; 2,5x: "arrivare in buca chiusi"; "cosa definisce un vero squat?" |
| lucian.stanut | 25.023 | 111 | 5,3x: aggiustamenti tecnici; 3,9x: propria alzata "ancora da sistemare la stabilita' a carichi alti" |
| tonioesposito | 15.997 | 136 | 4,1x: "MEZZO CHILO. E' questa la differenza tra vincere e perdere lo Sheffield"; 3,2x: "Due Sheffield, un solo anno, due vittorie" (27 comm) |
| vikings_veneto | 14.438 | 241 | 3x: "POLVERIZZA il record italiano di stacco con 233 kg" (atleta + record) |
| giussiiii | 3.121 | 169 | 3,9x: Euros 2026 (128 comm); 3,1x: "150 kg." (122 comm) |
Lettura: tra i competitor esplodono (a) caso reale con numero e posta in gioco (mezzo chilo, record, 233 kg, 150 kg),
(b) tecnica pratica su un errore preciso dello squat/stacco, (c) frasi forti di persone autorevoli. Le gare e i record
degli atleti portano commenti (community che tifa). Coerente con i dati di Manuel: numero + caso + un dettaglio tecnico.
Script: `projects/ig_api.py` -> competitor(username).

## Aggiornamento 07/12 (report settimanale)
- lucian.stanut 25.030 follower, mediana 124: virali "aggiustamenti tecnici" (587) e propria alzata pesante (444);
  parola chiave in commento con reel incompleto ("Commenta Dip per il video completo": 23 commenti).
- tonioesposito 16.019, mediana 135: storytelling su atleti famosi (Larratt 1.785 like, 13x), record con numero in apertura.
- giussiiii 3.128: carosello guida ai punti deboli, preparazione gara (9-14 commenti).
- Prossimo a rotazione: filippo_dalbero.

## Aggiornamento 14/12 (report settimanale)
- lucian.stanut: nessun post oltre 3x la mediana; "Commenta Dip" porta commenti (29) ma meno like della media.
- giussiiii: reel generico sul dolore, 0 commenti; Manuel sullo stesso tema con la propria storia: 4 contatti.
- tonioesposito: Larratt 25x la mediana, storie di atleti famosi + dato/studio; ormai quasi solo braccio di ferro.
- filippo_dalbero (rotazione): fermo da due settimane. Prossimo a rotazione: accademiaitalianaforza.
- Buco: atleta che solleva pesante, si e' fatto male davvero e mostra come continua forte (serie "Forte senza farti male").

## Ricerca di mercato 14/12 (street, cali, PL, palestra; anche esteri)
Vedi `projects/registrazione_14dic.md`, sezione "Aggiunta 14/12 sera". In sintesi: dolore + esercizi pratici
(squat_university, e3rehab) e "come sono arrivato a X kg" (lucian) sono i temi sopra 3x; routine a N esercizi
(thenx) porta salvataggi. Account non leggibili via API (non business o nome sbagliato): streetliftingitalia,
projectinvictus, barbellmedicine, stefi_cohen, quaglia.liftz, final.rep.

## Nuovo competitor (Manuel 26/12): edoardo_sw - il piu' vicino come FORMATO
21.656 follower, 536 post. Bio: "Ti spiego il perche', non solo il come / Calisthenics e streetlifting / 300+ percorsi
seguiti online / Candidati al coaching". Ultimi 25 post (fino al 23/12): ~3 a settimana, meta' reel meta' caroselli,
mediana ~860 like, commenti 26-88.
- Reel di biomeccanica con numeri stimati (modello a segmenti, bracci di leva, "circa 300 kg" sulle spalle in planche):
  il migliore 6.577 like (30/11, ~7,6x la mediana), poi 2.643 (18/12), 3.008 (13/11). Apre sempre la caption con
  "Premessa doverosa, non sono un fisico... se trovi un errore scrivimelo": onesta' che fa commentare e protegge.
- Caroselli con metafore pop (Grinch, Luffy, Saetta McQueen, Shifu: 1.600-2.300 like): un personaggio famoso come
  gancio per un concetto di allenamento.
- Reel di riferimento "L'esercizio impostore" (DgPoYm0t71O, 27/11, 41 s, 865 like, 49 commenti): smonta un esercizio
  "che replica il muscle up" con un principio (corrispondenza dinamica di Verkhoshansky), grafico a scalini, animazioni
  2D a sagome (catena cinetica aperta/chiusa), barre che si riempiono, poi cosa fare davvero (trazioni esplosive,
  zavorrate, push down, muscle up con la loop). Testo giallo/bianco a parole, sfondo azzurro polvere.
- Caption sempre uguali: "Segui edoardo_sw poi LEGGI QUI 👇" + spiegazione lunga + "Mandalo a chi..." (condivisioni).
Lettura per Manuel: e' gia' lui a presidiare in Italia la "biomeccanica spiegata" nel calisthenics. Manuel si
distingue se resta su FORZA con kg veri: misure prese dai video VERI suoi e dei suoi atleti (non un corpo medio),
alzate pesanti (squat, stacco, panca, dip e trazioni zavorrate), gare e risultati. Da prendere: la premessa onesta sui
numeri, il "Mandalo a chi..." in chiusura, i principi con un nome (corrispondenza dinamica) spiegati semplici, la
metafora pop nei caroselli. Da non fare: copiare grafiche, sagome o temi skill (planche, front lever).
