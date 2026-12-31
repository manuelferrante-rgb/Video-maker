# Video-maker: reel e storie Instagram per Manuel Ferrante (@_manuelferrante)

Manuel è coach di streetlifting/calisthenics. Usa Claude come **editor autonomo**: manda parlati, B-roll e istruzioni,
Claude monta e consegna. Si risponde **sempre in italiano**, tono diretto. Non chiedergli di scegliere tra opzioni
tecniche: decidi tu, consegna, lui corregge sul risultato. Chiedi solo se manca qualcosa di essenziale.

Strumenti (ffmpeg, modelli ASR in `models/`, font Inter/Anton/Noto Emoji) li installa `.claude/hooks/session-start.sh`.
HuggingFace è bloccato: i modelli arrivano da GitHub (già fatto dall'hook).

## Da dove arrivano i file

- Caricati in chat: `/root/.claude/uploads/<id-sessione>/...` (copiali in `src_<nome>/`, gitignored).
- Google Drive (cartella condivisa "chiunque abbia il link"): cerca con il connettore Drive
  (`parentId = '<id cartella>'`) e scarica con
  `curl -sSL "https://drive.usercontent.google.com/download?id=<ID>&export=download&confirm=t"`.
  Cartelle usate: `1QHzJwYsUyXiTqqHcIZhj9Rsb44N-_rtc` (parlati), `1Ko5w_pQKPRjSpGm9DkB8uOMUMCLhHmxh` (nuova).
- B-roll lunghi: Manuel carica girati lunghi; prendi solo i momenti salienti (non per forza tutti) e nei reel
  successivi usa altri momenti degli stessi file, così non deve ricaricare tutto. Tieni traccia dei pezzi usati
  in `projects/broll_usati.md` (file, intervallo, reel).
- Stock: Pixabay (`PIXABAY_API_KEY` in env, host pixabay.com / cdn.pixabay.com). Pexels non disponibile.
- Output sempre in `out/<nome>/` (gitignored). Si consegnano con SendUserFile; lo script va committato in `projects/`.

## Flusso di lavoro (reel)

1. **Trascrivi** il parlato: `python3 analyze_clips.py out/x.json <clip>` dà testo e tempi; per i tagli usa
   l'energia della voce (soglia ~ picco-30/32 dB a blocchi di 10 ms) e la trascrizione per segmenti (vedi
   `projects/piede_esterno.py`, lista `SEGS`). Il modello sbaglia termini tecnici: correggi a mano.
   Se ci sono doppie take o frasi che Manuel poi rinnega ("no, questa non mi piace"), tienine una / tagliale.
   **Il parlato NON va usato per forza tutto**: si tiene solo quello che serve.
2. **Guarda i B-roll** (fotogrammi con `tile` e timestamp) e abbina a ogni frase la clip IN TEMA con le parole.
3. **Scrivi uno script Python per reel** in `projects/<nome>.py` (modelli: `piede_esterno.py` = completo con hook
   animato, punti numerati, B-roll, sfx; `respiro_panca.py` = parlato + citazione + scheda barrata;
   `india_reel.py` = voiceover + cartina animata `map_italia_india.py`; `panni_giungla.py` = muto, solo scritta POV).
   Pipeline: un ffmpeg per segmento (`-ss/-t` PRIMA di `-i`), concat, overlay dei B-roll con `enable`,
   grafiche PIL in RGBA (qtrle) sovrapposte, sottotitoli ASS, mix audio numpy.
   Stacchi: renderizza ogni B-roll +0.1 s e anticipalo di 0.02 s (`setpts=...+{t0 - 0.02}`), altrimenti compaiono
   1-2 fotogrammi del parlato tra un B-roll e l'altro.
   **Per i nuovi reel parlati usa `projects/reel_kit.py`** (motore comune: segmenti, B-roll, titoli in alto con
   barra/numero, evidenziatore arancio, sottotitoli, sfx, loudness esatta): esempi `infortunio_regole.py`,
   `panca_fermi.py`; serie con intro comune: `input_giusti.py`.
   Note pratiche: parakeet salta pezzi nelle clip lunghe con pause → trascrivi a blocchi di voce; i suoi tempi
   parola sono in anticipo ~0.3 s. Il loudnorm a passata singola su reel corti resta a -12.5: reel_kit corregge
   col guadagno misurato. I vecchi script usano `/home/user/Video-maker`: crea il symlink
   `ln -s /home/user/video-maker /home/user/Video-maker`. Clip HLG in luce calda (pelle rossa, bianchi slavati):
   tonemap `hable` npl=100 + `colorbalance` (vedi `COLORFIX` in `input_giusti.py`).
4. **Controlla sempre** i fotogrammi del risultato (contact sheet) e il loudness prima di consegnare. Manuel lo
   chiede esplicitamente: prima di ogni invio ricontrolla TUTTO, sia che si veda bene (testi leggibili e non tagliati,
   soggetto non coperto da dischi/oggetti, niente fotogrammi sfocati o vuoti, niente flash tra gli stacchi) sia che
   rispetti ogni sua indicazione data in chat. Correggi prima di mandare.
5. Consegna: reel + copertina (+ caption in chat, + storie se richieste). Poi commit + push sul branch di lavoro.

## Regole del reel (approvate da Manuel)

- **Nessun punto morto.** Voce senza pause, **velocità 1,1x** (atempo), loudnorm -14 LUFS. B-roll muti.
  (Il reel ADDOME del 16/12 era a 1,0-1,05x: dal 17/12 Manuel lo vuole piu' veloce, 1,15x, con pause e respiri tagliati.)
- Durata: quella che serve senza buchi (reel parlati 15-19 s; reel virali/POV 7-9 s).
- **Hook forte** nei primi 1-2 s, Manuel grande o un'animazione (es. riquadro che parte dal dito e si apre a tutto
  schermo seguendo la mano, `card.mov` in `piede_esterno.py`).
- **B-roll su quasi ogni frase**, coerenti con le parole: suoi video, atleti, animazioni mie (PIL), stock Pixabay.
  Atleti: **non ripetere la stessa persona** (al massimo una); Manuel che si sistema / il suo squat si possono
  ripetere. Sui momenti "subito migliora": stacchi veloci tra atleti diversi (bam bam).
- Reel sempre "animato" ma **senza forzarlo**: niente animazioni a raffica, testi leggibili e fermi.
- **Effetti sonori LEGGERI** (`sfx/`, generati da `sfx/make_sfx*.py`, niente licenze): `comparsa`, `trascina`,
  `punto_1-3`, `disegno`, `whoosh`, `swoosh`, `pop`, `hit`, `aereo_decollo/atterraggio`. Fruscio sugli stacchi
  quasi impercettibile (vol ~0.06). Mai suoni forti. Musica: la mette Manuel su Instagram.
- **Colore naturale**: nessun grading sul parlato iPhone; i clip HLG (`arib-std-b67`) solo tonemap
  (`zscale ... tonemap=mobius`, vedi `TONEMAP` negli script). Gli effetti "opachi" sono stati bocciati.
- **Niente loghi/outro di altri** nelle clip (taglia prima dell'outro). Le citazioni di altri creator vanno tradotte
  nei sottotitoli; il nome si tagga, non si scrive.
- **CTA nel parlato**: per ora NIENTE "link in bio" (Manuel sta costruendo il funnel sul sito). Chiudere su un
  invito tipo "provaci e fammi sapere" / "e tu cosa ne pensi?".

## Sottotitoli standard

- Bianchi, **Inter ExtraBold ~78-84**, bordo nero 7 + leggera ombra, **nessun riquadro dietro**; pagine brevi per
  frase di senso (max 2 righe), piccolo "pop" d'ingresso. Una parola chiave può essere arancio `#E8662C`.
- Centrati, di default **y ~1450**, appena sotto il mento quando c'è la faccia (mai sopra bocca/faccia).
  Sempre nella safe zone (y 250-1580, x 60-1020).
- Etichette/grafiche: Inter Black Italic in riquadri neri o arancio, sempre nella safe zone, mai sulla testa.
- Reel POV/virali: una sola scritta per tutto il video, bianca con bordo nero, centrata un po' sopra il centro
  (y ~760); il video è abbastanza corto da ripartire mentre la leggi.

## Copertina

- Stile: fotogramma forte (Manuel con espressione decisa o la scena), titolo su 2 righe: riquadro nero +
  riquadro arancio (Inter Black Italic), nella fascia y ~1060-1250.
- Curiosità: si può sfocare la parte che "spoilera" (es. il piede disegnato) e rendere **illeggibile** il riquadro
  arancio (si vede che c'è scritto qualcosa ma non si legge). Faccia sempre nitida.
- Per i POV: stessa scritta del reel. **Sempre anteprima del ritaglio 3:4 della griglia** (y 240-1680).
- **Metodo standard (Manuel: "voglio che fai più o meno sempre questa")**: `projects/cover_panca_v2.py`. Sfondo = Manuel
  che fa l'esercizio, ingrandito e spostato in modo che si veda bene in alto a destra; davanti Manuel scontornato a
  mezzo busto, grande, un po' a sinistra del centro, con un'espressione FORTE presa dal parlato (perplesso/deciso:
  scegli la più marcata, non la prima che va bene); titolo centrato sotto il mento. Sottotitolo bruciato sul petto
  tolto con inpaint, bordi dei ricci ricolorati (niente alone del muro), mano senza buchi, fondo sfumato al buio.
- Script modello: `projects/cover_panca_v2.py` (standard), `cover_piede.py`, `cover_respiro.py`, `cover_panni.py`.

## Storie (set da 4 + il reel come 4ª)

- Struttura tipica: 1-2 storie con box domanda (risposta multipla o aperta) o slider, 1 spiegazione minima +
  "IL REEL NELLA PROSSIMA STORIA", (reel), storia finale con domanda corta oppure link ("Vuoi farti correggere lo
  squat da me? CLICCA QUI" con zona per lo sticker link). Prima proponi le idee, Manuel dice sì/no.
- Stile: foto reale scurita in navy, etichette nei riquadri, arancio come accento, zona sticker libera,
  footer con puntini e @_manuelferrante. Helper in `projects/stories_set2.py`, esempio completo `stories_set3.py`.
- **Logo** piccolo in alto a sinistra (x 56, y 262, largo 170): `assets/brand/logo_mf_trasparente.png`
  (originale: `logo_mf_originale.png`). Titoli da y 400 in giù. Nei reel per ora niente logo.
- Brand: navy `#14304F`, arancio `#E8662C`, avorio `#F2EEE3`.

## Serie "Input giusti" (ottobre 2026, una puntata ogni mercoledì)

- 4 reel: muscle up -> trazioni -> dip -> squat (in quest'ordine). Intro uguale per tutti ("input giusti per far
  recepire le informazioni nel modo corretto"), poi subito la parte dell'esercizio.
- Storie per puntata (5): 1) richiamo alla serie, puzzle a 4 pezzi che si scopre un pezzo a puntata, titolo
  "Input giusti per trasformare informazioni in qualcosa di utile"; 2) "Quale input utilizzeresti?" con zona libera
  per lo sticker (le opzioni le mette Manuel); 3) soluzione argomentata, coerente con il reel; 4) il reel;
  5) "Vuoi farti analizzare <esercizio>? Compila il form qua sotto" con zona per lo sticker link.
- Editing richiesto: oltre ai sottotitoli (centrati, in basso), **titoli in alto** più grandi in riquadri curati
  (nero/arancio, Inter Black Italic, y ~280-500) sui concetti chiave; immagini/clip a tema Pixabay mentre parla per
  tenere alta l'attenzione; sfx leggeri sull'hook e all'entrata di ogni esercizio.
- Caption per ogni reel: apertura comune sul concetto di input giusti, poi la parte specifica dell'esercizio, e in
  chiusura l'invito ai commenti: non sono gli unici input, se te ne vengono in mente altri scrivili nei commenti.

- Stato: 4 reel + copertine + storie + caption consegnati e approvati (ottobre 2026), script `input_giusti.py`,
  `cover_input_giusti.py`, `stories_input_giusti.py`.

## Altri reel approvati (ottobre 2026)

- "3 regole d'oro dopo un infortunio" (`infortunio_regole.py`) e "fermi lunghi in panca" (`panca_fermi.py`), con
  copertine `cover_inf_panca.py` e storie `stories_inf_panca.py` (box domanda aperto, sondaggio, spiegazione,
  form). Nelle storie sui temi di salute: riga "sempre con il via libera del tuo medico o fisioterapista".

## Format "IG1" (riferimento in Drive, cartella parlati, novembre 2026)

Reel tecnico/storytelling di 20-25 s max sul modello del video di riferimento (registrazione schermo di un altro
creator: si prende lo STILE, mai le sue clip). Struttura: hook domanda + risposta secca, contesto, problema,
step 1-2, risultato, chiusura che riprende l'hook. Tagli stretti su silenzi ed "ehm".
Elementi da riprodurre: schede scure a tutto schermo tra un pezzo di parlato e l'altro con occhiello piccolo
spaziato ("— IL PROBLEMA", "— STEP 01") + titolo grande in serif (una parola in corsivo), animazioni a linee
sottili bianche con accenti arancio (schemi, archi/gauge che si riempiono, curve che salgono, numeri grandi
in riquadro arancio); B-roll in riquadro arrotondato al centro della scheda o picture-in-picture in alto a
sinistra sul parlato con didascalia in corsivo; transizioni morbide e più sfx (sempre leggeri).
I sottotitoli restano quelli approvati (bianchi, parola chiave arancio).

## Reel di novembre 2026 (consegnati) e feedback di Manuel da ricordare sempre

- "In che giorni allenarsi" (format IG1): `giorni_allenamento.py` (versioni A 18 s / B 23 s), schede animate
  `giorni_cards.py` su `ig1_cards.py` (fondo scuro, serif Instrument Serif in `assets/fonts/`, gauge, split, settimana,
  batteria), copertina `cover_giorni.py`, storie `stories_giorni.py` (sondaggio, slider, spiegazione 3 punti, form
  "programmazione su misura per te"). `reel_kit.py` ora ha `overlays` (B-roll in riquadro con didascalia) e la
  dissolvenza opzionale come 8° campo dei B-roll.
- "L'intenzione" (reel muto con musica): `intenzione.py` (V1 split screen, V2 bianco e nero -> colore sul drop),
  copertina split `cover_intenzione.py`, musica originale `sfx/make_music.py` (drop al secondo esatto).
- Pubblicati come reel di prova: Manuel li ha tagliati entrambi a ~18 s.

Feedback (valgono per tutti i prossimi video):
- **Versioni di prova = stessa durata (~18 s), cambia solo il formato/approccio**, non la lunghezza. Copertina e
  caption uguali tra le versioni, così il test misura solo il montaggio.
- Durata giusta per i reel: ~18 s. Meglio corto e denso che lungo.
- Copy/script: parla a un **atleta intermedio che vuole diventare avanzato e si allena da solo** (4 sedute intense);
  tono da coach di forza serio. Concetti con il perché (es. sistema nervoso, recupero), niente elenchi di giorni o
  numeri che non hanno senso (es. "72 ore"), niente frasi vaghe tipo "i giorni contano quanto la scheda" senza
  spiegare. Chiusure che chiede: "Ti è stato utile? Com'è la tua split settimanale? Fammelo sapere nei commenti".
- Manuel registra uno script unico: le versioni le ricavi tu con i tagli. Taglia TUTTE le pause (anche 0,2-0,5 s),
  1,1x, prendi la take migliore quando ripete ("ripeto").
- Format IG1: Manuel in camera solo a inizio e fine (e poco nel mezzo, sempre coperto da B-roll in riquadro, titoli
  o sottotitoli). Nel mezzo schede animate e B-roll; animazioni dove cala l'attenzione; sfx leggeri ma curati.
- Reel "a contrasto" (stile 2IG): **stesso video/esercizio** per bianco e nero (rallentato, momenti in cui perde
  tempo, è distratto, poca intenzione) e colore (le ripetizioni in cui dà tutto). Etichette solo se il girato le
  mostra davvero (niente "CELLULARE" senza un telefono in scena), centrate e sempre alla stessa altezza. Esercizi
  che vuole: muscle up, panca, curl bicipiti (+ squat). Ricontrolla il cambio di musica sul testo chiave.
- Bianco e nero: abbastanza luminoso da leggere bene il soggetto (gamma ~1.25), mai scuro.
- Copertine: gli piace il fondo con lui che fa l'esercizio (es. squat) e lui scontornato più piccolo e di lato,
  con un frame in cui sorride/è aperto (scelto il 152,6 del parlato); fai scegliere il frame se è incerto, mandando
  una striscia di candidati con i secondi.
- Storie: domande banali (quiz generici) bocciate; meglio slider o domande che fanno riflettere. Form finale:
  "Vuoi una programmazione su misura per te?".
- Prima di ogni invio: controllo completo (immagini, testi non tagliati, soggetto visibile, musica/drop, loudness,
  ogni indicazione della chat). Manuel scrive spesso "Fatto?": rispondi con lo stato preciso.
- Caption: Manuel le fa anche con un'altra AI; il prompt-modello è in `projects/caption_style.md`.
- Nota tecnica: non usare `pkill -f`/`pgrep -f` con stringhe che compaiono nel tuo stesso comando (uccide la shell);
  usa il PID o `pgrep -a python3 | grep`.

## Linee guida contenuti (da un reel di riferimento sull'algoritmo, mandato da Manuel a novembre 2026)

Valgono per ogni nuovo contenuto (idea, script, hook, caption):
- **Parti dall'esperienza.** Modalità 1: un episodio vero, un risultato o una situazione vissuta con un atleta (o da
  Manuel stesso); le call/analisi con i clienti sono la fonte principale. Modalità 2: se il tema è generico,
  chiediti quali elementi, dati e situazioni reali inserire per "portarlo a terra" e renderlo unico.
- **Specifica il tema.** Non "come migliorare lo squat" ma "come un mio atleta ha sbloccato lo squat a 180 kg
  cambiando un solo input" (tema generico -> contesto preciso + risultato concreto).
- **Stile e comunicazione = personal brand.** Non vince il contenuto "più giusto", vince chi arriva al potenziale
  cliente e trasmette un messaggio chiaro. Obiettivo: essere un riferimento per il pubblico prima di pensare alle
  vendite (niente toni da venditore).
- Quando proponi idee o script, chiedi a Manuel l'episodio/il dato reale se manca, invece di inventarlo.

## Caption

Vedi `projects/caption_style.md` (esempi approvati, l'ultimo scritto da Manuel). In breve:
apertura sulla domanda/confusione del lettore (mai la stessa frase del reel), risposta semplice col perché,
beneficio positivo (non l'errore), max 1-2 emoji, niente hashtag, niente em dash (—).
CTA: "Se ti interessano questi contenuti, seguimi." oppure "Se vuoi farti analizzare lo squat da me: LINK 🔗 in BIO".

## Reel "THIS IS STREETLIFTING" (novembre 2026, trial reel A/B)

- Edit hype muto con musica sui riferimenti in Drive (sottocartella "Riferimenti"): `this_is_streetlifting.py`, musica
  originale phonk 130 BPM `sfx/make_phonk.py`, copertina `cover_streetlifting.py`. Ordine fisso: muscle up -> trazioni
  (chin up) -> dip -> squat, ogni scritta solo sul suo esercizio; chiusura "THIS IS STREETLIFTING". A = con i nomi,
  B = solo la chiusura. Stile: intro B/N con flash negativi/arancio, drop a colori sul beat, punch-in, raffica, Anton.
  V2 (feedback): niente intro lenta (solo 2 beat), **niente ripetizioni** degli esercizi, tutto "tremato" a jump-cut
  come la raffica (gli e' piaciuta di piu'), alzate complete; V3: muscle up tagliato appena sopra la sbarra e
  subito le trazioni, 13.9 s, cosi' il finale (la parte piu' bella) si vede.
- **Clip iPhone HLG nei reel "cinematici"**: il tonemap zscale gonfia i colori (Manuel: "si vede che c'era HDR"). Base
  naturale = HLG letto come SDR (`scale=in_color_matrix=bt2020:out_color_matrix=bt709`) + `grade()` dello script.
- I file grandi su Drive non si caricano dal connettore: si mandano in chat, Manuel li sposta in "montati"
  (`1CQ_3Nnt_mpPjLTmcc--1Dagis5yhmkOC`).

## Instagram Graph API (collegata il 05/12/2026)

- Solo lettura, token della pagina (non scade) salvato come network secret per graph.facebook.com: il proxy lo inietta.
  `python3 projects/ig_api.py 12` = tabella degli ultimi reel (views, reach, media visione, like, commenti, salvataggi,
  condivisioni). Dettagli e limiti in `projects/automazione_instagram.md` (salti, curva e follow per reel: screenshot).
  I numeri dell'API includono le interazioni di Manuel (1 like, 1 commento, 1 salvataggio): toglierle sempre.

## Vecchia pipeline (legacy)

`make_reel.py` / `make_cover.py` con JSON (`projects/streetlifting_635.json`): stile vecchio (Anton, azzurro
`5CE1F6`, busto scontornato). Manuel ha chiesto di ripartire da zero con lo stile sopra: usarla solo se la chiede.

## Analisi performance reel (12 novembre 2026, insights mandati da Manuel)

Dati (views / salti / media / visite profilo / follow): Abbandonare un esercizio 3.540 / 31,9% / 8 s su 14 / 28 / 0;
Respiro panca 3.120 / 43,3% / 8 su 16 / 15 / 0; Non è forte 2.734 / 43,1% / 6 su 8 / 9 / 1; Attiva il dorsale
1.488 / 45,3% / 8 su 15 / 11 / 0; Giorni B 645 / 68,2% / 6 su 23 / 3 / 0. "Muscle up +60kg" (65,6K) e il lead
magnet "50/60/70 kg alle trazioni" (11,2K) erano SPONSORIZZATI: non usarli come riferimento organico. Riferimenti organici
(tutti pubblicati come trial e poi nel feed): massimo 3,5K (Abbandonare), buoni ~2K, andati male ~500. Quello che
decide la diffusione e' la percentuale di salti: 31,9% -> 3,5K; ~43% -> 2,7-3,1K; 45% -> 1,5K; 68% -> 645.
Lezioni: in 4 reel su 5 la prima frattura è a 1,5-3 s, quando si stacca dalla faccia a B-roll/scheda prima di aver
chiuso il gancio; le schede animate scure come prima immagine o entro 3 s fanno crollare (Giorni B); funziona il caso
reale con persona e prima/dopo (Abbandonare). Animazioni sì, ma sopra un caso concreto e dopo il gancio.
Visite al profilo alte ma follow quasi zero: manca una promessa chiara di cosa si ottiene seguendo.
DM: arrivano SOLO dalle sponsorizzate; nei reel organici nessuna chiusura da' un motivo per scrivere.
Regole di montaggio da qui in avanti (obiettivo salti < 35%): prima immagine = Manuel in camera che guarda
l'obiettivo o un movimento forte; nessuno stacco su B-roll o scheda prima che la frase del gancio sia finita; nessuna
scheda scura entro i primi 3 s; il gancio parte da un caso o un numero reale, mai da una domanda che seleziona.
Funnel (Manuel, 12/11/2026): obiettivo principale = coaching online. Scala: programma gratuito via DM -> programmi
sul sito (9 EUR singola alzata, 19 EUR completi) -> modulo coaching su manuelferrante.it. 6 clienti arrivati da
Instagram finora; programma gratis dato a ~4 persone. Ultimi 30 gg: 6.100 visite profilo, +44 follower, 9 tap sul link.
Reel sugli atleti funzionano anche organici (da 3 trazioni a 75 kg: ~3K senza ads): parlare dei suoi atleti e taggarli.
Sponsorizzate finite a inizio novembre (ultime: obiettivo "visite al profilo", 3 EUR/giorno, nessun DM): il calo
delle views di novembre e' la fine delle ads. Prossimo test: stesse ads DOPO aver cambiato bio e fissati, confrontando
follow e DM ogni 100 visite.
Posizionamento (Manuel): coach di FORZA, non solo streetlifting (allena anche powerlifting e palestra); target da
intermedio ad avanzato con un obiettivo in kg, "prima i kg, l'estetica viene di conseguenza". Niente nomi di atleti
in bio. Clienti coaching: arrivano dal MODULO sul sito (~1 al mese), non dai DM; i DM portavano acquisti dei programmi
(con le sponsorizzate). Link in bio: 1) sito (coaching e programmi), 2) WhatsApp precompilato per il programma gratis.

## Documento idee e strategia (Google Doc `1GdYfZRjIfezq_w6JzbGntxbta1NikE8CYbRuJm1LEk0`)
Idee da fare / fatte (barrate), analisi di uno stratega, protocolli. Riassunto operativo e idee per priorita' in
`projects/doc_strategia.md` (30/12): nel report del lunedi' va sempre la sezione "Dal tuo documento". Da tenere sempre presenti:
- Struttura: PROBLEMA SPECIFICO -> conseguenza -> ragionamento/soluzione di Manuel; 1 reel = 1 concetto; reel a cerchio
  (il finale riprende l'hook); "questo reel potrebbe pubblicarlo identico un altro coach?" Se si', manca Manuel.
- Linguaggio da evitare: "ti svelo il segreto", "3 errori che stai facendo", "devi assolutamente", "se vuoi migliorare".
- CTA coerente con l'obiettivo (commento / salvataggio / discussione), non sempre "scrivimi".
- Case study: "era bloccato qui -> abbiamo cambiato X perche' -> dopo N settimane Y".
- Protocolli: trazioni (dato gratis a 3 persone -> 1 cliente, 4 mesi, 290 EUR); dip (Vincenzo, peso corporeo zavorrato a
  15 anni); squat (Jasmin 200 kg); muscle up (Nicolo' +30 kg, Lorenzo record italiano).
Test di novembre 2026: 3 trial, uno per formato (esercizio, programmazione, case study), stesse regole dei primi 3 s,
~18 s; confronto su salti, media visione, visite profilo ogni 1000 views, follow, fascia 13-17.
Sito manuelferrante.it (visto 12/11): hero "Iniziamo a lavorare insieme / Non solo allenarti, ma godendoti ogni passo",
form breve subito sotto (sport, obiettivi, nome, numero), poi risultati (Nicolo' trazioni 70 kg, Jasmin squat 200 kg,
Arianna squat 100 kg, muscle up 28,75 kg), metodo in 5 passi, programmi PDF 8 settimane (Single lift, Street 4 e
Street 3 a 19 EUR, Forza & Fisico in arrivo), video testimonianze, FAQ.
Identita': Manuel vuole restare ATLETA + coach (nome profilo approvato "Manuel Ferrante | Atleta Streetlifting & Strength
Coach"). I contenuti da atleta restano, ma come prova del metodo (decisioni sul proprio allenamento, gare), non come diario.
Script dei 3 reel di test (tacco nello squat completo; Vincenzo ganci + struttura; percentuali in attesa della tesi):
`projects/script_test_novembre.md`, MESSI DA PARTE da Manuel il 12/11, da riprendere piu' avanti. Domande aperte: tesi
sulle percentuali, dati di Vincenzo + ok genitori, se vuole guardare gratis gli squat di chi scrive, ok a "link nel
profilo" nelle chiusure, conferma che la prima cosa forte va nei primi 2-3 s. Lista operativa: `projects/todo_manuel.md`.
Script "a loop" (richiesta di Manuel, 12/11): il gancio iniziale e' forte e il finale si collega all'inizio, cosi' il
video ricomincia senza stacco (l'ultima frase resta aperta e la prima la completa). La CTA va prima della frase-ponte
o nella caption, mai dopo, altrimenti rompe il loop. Valido per i prossimi script, compresi quelli in
`projects/script_test_novembre.md`.
Trial "THIS IS STREETLIFTING" (13 s, muto con musica, 13/11): 170 views, salti 64,3%, media 3 s, 0 follow, 99,4% non
follower, ~40% fuori Italia (India 14,8%, Iran 11,8%, Turchia, Polonia). Meta' del pubblico perso entro ~2 s. Lezione:
l'edit hype senza parlato e con testo in inglese non ha una promessa nei primi secondi e attira pubblico estero che
non puo' diventare cliente. Non pubblicato nel feed.
Regola (approvata da Manuel 13/11): gli edit hype muti solo per i follower (storie o post occasionali), mai come trial
per crescere; per persone nuove che possono diventare clienti serve il parlato in italiano con il gancio sul problema.

## GoodLift (novembre 2026)
Web app gratuita di Manuel che giudica le alzate (GOOD LIFT / NO REP, replay con linee):
https://manuelferrante-rgb.github.io/Manuel-Ferrante-Coaching/goodlift/ (poi manuelferrante.it/goodlift).
Script di Manuel: `projects/goodlift_script_promozione.md`; versione adattata agli insight in
`projects/brief_editor_novembre.md` (sez. 4): Telegram e storie subito, trial reel ~18 s dopo il 19/11 con GoodLift
aggiunto ai link in bio. Telegram solo per il gruppo atleti. Mai "giudice ufficiale" o "precisione al 100%".
Ok dell'atleta per ogni video mostrato. Per i reel GoodLift la CTA "link in bio" e' approvata (scelta di Manuel).
Dentro GoodLift niente titoli o frasi di vendita (Manuel: "brutti, non e' questo lo scopo"): solo i bottoni
WhatsApp precompilato "vengo da GoodLift" e candidatura con utm_source=goodlift.
Brief generale per la chat editor: `projects/brief_editor_novembre.md` (aggiornalo quando cambiano le regole).
Prompt riutilizzabili per altre AI (16/11): `projects/prompt_ai_copy.md` (ganci, script a loop, caption, copertina) e
`projects/prompt_ai_montaggio.md` (montaggio e controlli dei primi 3 s). Aggiornali quando arrivano nuovi insight.

## Trial "Tacco si' o no" (16/11/2026, insight dopo ~15 ore)
3 versioni da 22-23 s, girate in camera a casa, titolo in alto + sottotitoli, copertina "TACCO SI' O NO? DIPENDE DA QUESTO".
- V1 gancio domanda "Il tacco ti aiuta?" (titoli IL TACCO AIUTA? / PUNTO DEBOLE): 199 views, salti 68,8%, media 5 s, 0 follow.
- V2 "Tacco si', tacco no" + "Jasmin squatta con il tacco... li alleno tutti e due io": 235 views, salti 55,1%, media 6 s, 0 follow.
- V3 "Jasmin: 200 kg di squat con il tacco, e Nicolo' non lo usa": 165 views, salti 51,4%, media 6 s, 0 follow.
Tutte: 97-100% non follower, Italia 92-96%, 25-34 la fascia piu' grande (13-17 dal 6% al 20%), 81-89% delle views dalla
tab Reels (la copertina li' non si vede: conta il primo fotogramma), 1 like/commento/salvataggio circa.
Lezioni: conferma che numero + caso reale batte la domanda (69% -> 51%), ma 51% e' ancora lontano dal 35%. Media 5-6 s:
la risposta va data entro 5 s, non alla fine. 22-23 s e' troppo. "Dipende" non e' una risposta: serve una presa di
posizione netta. Primo fotogramma = Manuel fermo in una stanza: il caso (200 kg) era detto, non mostrato -> si apre
sull'alzata vera. Due testi insieme nel primo secondo (titolo in alto + sottotitolo) = troppo da leggere.
Campione piccolo (~200 views per versione): differenze di pochi punti non sono affidabili, 69 vs 51 si'.
Rifacimento: `projects/brief_editor_novembre.md`, sezione 5.

## Rifacimento "Tacco o senza" (17/11/2026, insight dopo ~1 giorno) - PRIMO TRIAL SOTTO IL 35%
Stesso corpo, 14 s, split screen Jasmin col tacco | Nicolo' senza, musica GTA bassa. Cambia solo il gancio:
- A "Jasmin squatta 200 kg col tacco. Nicolo', senza." (etichette 200 KG | SENZA): 1.592 views, salti 30,1%, media 9 s
  su 14, 18 like, 7 commenti, 2 salvataggi, 0 follow; 90% dalla tab Reels; 13-17 18%, 18-24 31%, 25-34 36%; Italia 97%.
- B "Due miei atleti. Uno squatta col tacco..." (etichetta COL TACCO): 341 views, salti 38,0%, media 6 s, 0 follow.
Rispetto alle 3 versioni del 16/11 (51-69% di salti, 22-23 s): alzate vere nel primo fotogramma, 14 s, risposta entro
5 s ("decide la caviglia"), CTA binaria nei commenti (7 commenti).
A batte B solo per il gancio: numero + nome dell'atleta + contrasto in una frase, scritti con 1 parola per lato.
"Due miei atleti" senza numero = generico.
FORMULA VINCENTE (format "Due atleti, una scelta"): [Atleta 1] fa [kg] [scelta A]. [Atleta 2], [scelta B]. -> "Li
alleno tutti e due. Decide [fattore]." -> perche' per l'uno -> perche' per l'altro -> "Tu? Scrivimi A o B." -> ponte.
Problema rimasto: 0 follow anche a 1.600 views -> serve una promessa di serie (caption e copertina riconoscibile).
Nuovo contenuto con questa formula: `projects/brief_editor_novembre.md`, sezione 6.
Aggiornamento 18/11: A ~2.000 views, B ~580. Due persone che hanno commentato "tacco/senza" hanno poi scritto in DM,
una forse interessata al coaching: PRIMI DM DA UN REEL ORGANICO. La CTA binaria nei commenti apre la conversazione;
rispondere a ogni commento con una domanda personale che porta in DM (es. chiedere il loro video di squat).
Decisione: A condiviso nel feed ("Share to everyone"), B resta trial. Regola: un trial che scende sotto il 35% di salti
e porta commenti/DM va nel feed; gli altri restano trial.

## Puntata 2 "Giù o in alto" (dip, pubblicata 18/11 alle 21, insight il 19/11 pomeriggio)
14 s, split Lorenzo | Giacomo, "Decide il tuo punto debole", musica GTA bassa.
- A numero+nome "Lorenzo fa dip con 70 kg guardando giù. Giacomo, in alto.": 1.974 views, salti 27,3% (record), media
  10 s su 14, 10 like, 1 commento, 2 repost, 4 salvataggi, 5 visite profilo, 0 follow; 13-17 solo 1,2%, 18-24 39%,
  25-34 47%, 35-44 7,5%.
- B problema "Nel dip ti pianti in chiusura?": 1.920 views, salti 29,9%, media 9 s, 21 like, 1 commento, 2 salvataggi,
  4 visite profilo, 0 follow; 13-17 18,4%.
Lezioni: il format regge (2 puntate su 2 sotto il 30%). Numero + nome batte il problema sui salti e soprattutto sul
pubblico (adulti, quasi zero 13-17). Commenti calati (1 contro 7 del tacco): "giù o in alto" divide meno di "tacco o
senza". Visite profilo ~0,25% e follow 0: il format porta views, non ancora clienti -> prossimo reel con focus coaching.
A nel feed. Prossimo: `projects/brief_editor_novembre.md`, sezione 7.

## Idea in coda (19/11): trial "solo testo" sul tempo in palestra
Riferimento mandato da Manuel (reel inglese di un powerlifter, 12 s, solo testo sopra uno squat): "Il powerlifting non
ti ruba tempo, lo gestisci male" -> "30 minuti di riscaldamento, chiacchiere tra le serie, telefono: per questo ci metti
3 ore" -> "timer, riscaldamento mirato, recuperi solo quanto serve: 60-90 minuti". Manuel: farlo per gli atleti in
generale (non solo PL), come trial semplice. Testo in italiano, gancio provocatorio sul problema, 10-12 s, alzata vera
sotto. I numeri (60-90 minuti) vanno confermati da Manuel. Da fare dopo il reel "Ti fidi della tua scheda?".

## Puntata coaching "Ti fidi della tua scheda?" (Elisabetta, pubblicata 19/11 ~19:00, insight 20/11 9:30) - BOCCIATA
4 trial da 17 s:
- A "Ti fidi della tua scheda? Elisabetta all'inizio no." (sopra la sua trazione): 148 views, salti 72,1%, media 3 s.
- A + scheda animata ("la programmazione la decido io"): 150 views, salti 67,6%, media 3 s.
- B split PRIMA/OGGI "0 KG - Elisabetta non riusciva a fare una trazione...": 169 views, salti 54,2%, media 4 s, 2 visite.
- B + scheda animata: 163 views, salti 53,3%, media 4 s; pubblico 56% donne (gli altri ~70% uomini).
0 follow ovunque. Tacco e dip a pari ore avevano ~2.000 views.
Cause: gancio a domanda di nuovo pessimo (68-72%); il tema "fidarsi/metodo" è astratto, non c'è una scelta tecnica
con un numero forte; "da 0 a 10 kg" non colpisce un pubblico al 70% maschile intermedio; 17 s invece di 14; 4 versioni
quasi uguali lo stesso giorno (meglio massimo 2).
Lezione: il coaching NON va messo come tema del reel. Si mette DENTRO il format che funziona (atleta + numero forte +
scelta tecnica + "li alleno tutti e due"), nella caption e nelle risposte ai commenti (il tacco ha portato i DM cosi').
Rifacimento: `projects/brief_editor_novembre.md`, sezione 9.
Stato 20/11: le 4 versioni di Elisabetta sono ARCHIVIATE da Manuel (non cancellate). Nel pomeriggio: nuovo script per
Elisabetta (es. "Settimana 3: zero zavorra", brief 9b) + panca linea sul palmo (8a) + reel solo testo sul tempo (8b).
Rimontaggio Elisabetta (9 s, brief 9c, insight dopo ~5 ore, 20/11 15:50): A prima/dopo con contatore +10 KG: 143 views, salti 53% (dato da Manuel),
media 4 s su 9, 0 follow. B metodo prima ("Tu l'obiettivo, io il percorso"): 180 views, salti 63,4%, media 3 s,
3 commenti (uno di Elisabetta), 0 follow. Montaggio migliore non basta: il limite e' l'argomento (fiducia/metodo,
0->10 kg). Chiuso il tema: si passa a "Settimana 3: zero zavorra", panca linea sul palmo, reel solo testo sul tempo.

## Riferimento "in meno di 60 secondi" (mandato da Manuel 20/11, creator di marketing, 60 s)
Una sola ripresa in camera, sfondo neutro; in alto per 2 s il titolo-promessa ("COME ACQUISIRE CLIENTI SU INSTAGRAM IN
MENO DI 60 SECONDI"); in basso un grande cronometro rosso a cifre digitali che conta i secondi per tutto il video;
sottotitoli piccoli di 2-3 parole; nessun B-roll; finisce a 59 s. La tensione la crea il timer ("ce la fa?") e la
promessa precisa. Uso per Manuel: format "Il metodo in 30 secondi" (brief sez. 10): il coaching mostrato come
procedimento concreto, non come tema astratto. Da testare in trial contro il format "Due atleti, una scelta".
CONTENUTO del riferimento (quello che Manuel voleva far studiare, 20/11): non inseguire views e follower ma diventare
un riferimento per il potenziale cliente prima della vendita; i contenuti da soli non bastano: servono FLUSSI DI
ACQUISIZIONE che aprono chat ogni settimana con persone in target; farsi ricordare e riconoscere (dettagli); relazione
di fiducia, il motore e' l'allineamento sui valori; non fare il supereroe; cucire la comunicazione sul potenziale
cliente; ignorare i consigli decontestualizzati. Applicazione per Manuel: commenti a due risposte -> risposta con
domanda personale -> DM (gia' visto col tacco); parola chiave nei commenti per ricevere un protocollo (il protocollo
trazioni dato a 3 persone ha portato 1 cliente da 290 EUR); obiettivo di N conversazioni in target a settimana;
format, copertina, musica e frase ricorrenti ("Li alleno tutti e due") per essere riconoscibile.
Tre reel del 20/11 (metodo in 30 secondi con cronometro, panca linea sul palmo 150 kg, tempo in palestra):
`projects/brief_20nov_tre_reel.md`. Scarico = settimana di volume qualitativo a bassa intensità (Manuel).
CTA per reel (Manuel 20/11): ogni reel ha o la domanda a due risposte o la parola chiave nei commenti; Manuel risponde e
manda i protocolli a mano. Reel 1 = "Commenta TRAZIONI" (protocollo trazioni), reel 2 = dita/palmo, reel 3 = sopra/sotto 90 min.

## Insight 21/11/2026 (report completo: `projects/report_21nov.md`)
Panca A "Spingo 150 kg di panca" (alzata + 150 KG): 2.791 views, salti 31,3%, 8 s su 13, 33 like, 18 SALVATAGGI,
4 visite, 1 follow. Panca B (apre sulla mano): 137 views ma salti 26,3% (Instagram non l'ha distribuito: due video
quasi uguali pubblicati insieme, non e' un giudizio sul gancio). Tempo in palestra (solo testo "Allenarti non ti ruba
tempo. Lo perdi tu." sul suo squat): 1.676 views, 32,1%, 8 s su 13, 24 like, 3 commenti, 2 FOLLOW. Elisabetta
rimontata: 149-190 views, 53-65% (tema chiuso).
Lezioni: tre format che funzionano: tecnico con numero forte (views + salvataggi), scelta tra due atleti (commenti +
DM), testo che pizzica sul problema sopra un'alzata vera (follow). Media visione 8 s: risposta, consiglio e domanda
entro l'8° secondo; domanda anche come scritta a schermo, in caption e nel commento fissato. 13 s la durata buona.
Due versioni non insieme alla stessa ora. Messaggio di benvenuto personalizzato a ogni nuovo follower: ha portato una
candidatura (21/11). Pubblico 96-97% uomini, 25-34 al 40%.
Aggiornamento 22/11 (panca A dopo ~1,5 giorni): 4.398 views (record organico, sopra Abbandonare 3.540), 3.461 persone,
salti 35,3% (salito allargandosi a pubblico piu' vasto), 8 s su 13, 47 like, 1 commento, 38 SALVATAGGI (1,1%),
7 visite profilo, 3 follow; 35-54 anni ~22%. Il tecnico pratico con numero forte e animazioni = il format che
diffonde di piu'. Commenti fermi a 1: la domanda finale non arriva (media 8 s) -> domanda prima dell'8° s + commento
fissato. Prossimo: serie "panca" con lo stesso schema (altro dettaglio tecnico, stesso 150 kg in apertura).

## Piano settimana 24-29/11 (`projects/piano_settimana_24nov.md`)
Manuel (22/11): tre format fissi, 2 reel ciascuno a settimana: 1) tecnico con i suoi kg + input che resta impresso
(come la linea sul palmo), su piu' esercizi; 2) confronto tra suoi atleti; 3) testo fisso a schermo con lui che si allena.
Pubblicazione: A come trial; sotto 35% -> feed, altrimenti B il giorno dopo.

## Insight 23/11 e report completo (`projects/report_completo_23nov.md`)
IMPORTANTE: in ogni reel Manuel mette 1 like, 1 commento, 1 condivisione e 1 salvataggio: vanno SEMPRE tolti dai numeri
(commenti netti: tacco 6, tutti gli altri 0-2; salvataggi netti panca 37).
Trazioni "in 30 secondi" col cronometro (25 s): 636 views, salti 46,4%, 8 s su 25, 5 salvataggi netti, 0 follow;
l'altra versione 148 views, 47,8%, 5 s. Il cronometro non trattiene: gancio a titolo-promessa + Manuel fermo + 25 s.
Format col cronometro bocciato come trial (si puo' usare solo per feed/storie).
Punti di rottura: 0-2 s (primo fotogramma), 2,5-5 s (stacco su Manuel fermo prima che il concetto sia chiaro),
8 s (media visione), fine (la domanda finale non la sente nessuno).
Gancio sempre = chi + kg + azione sopra l'alzata; risposta entro 5 s; domanda che divide davvero, a schermo entro l'8° s.
Sottotitoli SEMPRE dal primo secondo, anche sotto il titolo con il numero (Manuel 18/12: chi guarda senza audio).

## Insight 27/11: reel "Strava mentre squat" (ironico, trial poi feed)
Netti: 1.921 views, salti 47,5%, media 5 s, 41 like (like rate sopra la media), 0 commenti, 4 repost, 1 salvataggio,
7 visite, 1 follow; 13-17 15,8%, Italia 81%. Piace ma non trattiene e non porta clienti: ok per feed, non come trial
per crescere. Prossimo educativo sul modello panca: trazioni "spingi giù la sbarra" (`projects/idee_educativo_27nov.md`).

## Insight 28/11: "Tira giù la sbarra" (trazioni 75 kg, 14 s) - RECORD ORGANICO
Pubblicate le due versioni insieme: Instagram ha spinto solo la B (apre sulla trazione a dorso nudo, "Non faccio le
trazioni tirandomi su, ma tiro giù la sbarra", poi gara +75 KG); la A ha 2 views. B (numeri netti): 5.350 views, 4.082
persone, salti 30,5%, media 8 s su 14, 34 like, 0 commenti, 2 repost, 14 salvataggi, 6 visite, 3 follow; 99,9% non
follower; 13-17 11,7%, 25-34 38,6%, 35-54 18,5%; uomini 96,6%; 84% dalla tab Reels. Curva di visione che scende
regolare, senza crolli. Lezioni: il format tecnico (alzata vera + frase che incuriosisce + kg + segno visivo da
ricordare) si conferma il migliore; la domanda riflessiva "Tu come le fai? Ci avevi mai pensato?" non porta commenti
(solo le scelte binarie tipo "tacco o senza" li portano).
REGOLA NUOVA (Manuel 28/11): niente piu' due versioni per reel. Una sola versione con il gancio che riteniamo migliore in
base ai dati; se un reel non va, si analizza (punti di rottura) e si migliora il successivo.

## Stato profilo 29/11
Bio gia' aggiornata ("Coach / Da intermedio ad avanzato: prima i kg, poi l'estetica / Streetlifting, powerlifting,
palestra / 100+ atleti, fino alla gara / Coaching + programma gratis"), fissati: 50/60/70 kg trazioni (programma
gratis), Risultati dei miei atleti, Da 0 a 75 kg. 1.866 follower, 63,7K views in 30 giorni. Griglia: tira giu' 6.208,
panca 5.215, respiro 3.173, tacco 2.939, dip 2.735, tempo 2.410. Dai nuovi reel: commenti, salvataggi, DM (dopo il
messaggio di benvenuto), follow, 1 click al link; 0 richieste WhatsApp del programma gratis. Inserzione: nuova in
Gestione inserzioni col reel "tira giu' la sbarra" senza musica (o brano per uso commerciale), stessi parametri.
Link in bio (29/11): sito ridotto a "manuelferrante.it" (niente UTM: Manuel non vuole tracciare la provenienza, conta solo
i clienti che entrano); WhatsApp sistemato (link con "+" al posto degli spazi, messaggio "programma gratuito per le
trazioni"); per nascondere il link si puo' usare il link breve di WhatsApp Business. Testo inserzione: prima riga
"Programma trazioni GRATIS: link in bio 👆".

## Regola consenso atleti (Manuel 30/11)
L'ok degli atleti che Manuel propone di mostrare c'e' SEMPRE: non chiederlo piu'.
Reel in lavorazione 30/11: confronto Elisabetta (alla sbarra, longilinea e leggera, allenata da >1 anno, ~10 kg di
zavorra) | Martina (squat/stacco, busto corto, molto verticale, ottima mobilita', allenata da pochi mesi; niente
trazioni in video, non citarle). Numeri non forti: gancio senza kg, sul contrasto. Dire il fisico "con cura".

## Insight 01/12: "Ogni corpo ha la sua alzata" (Elisabetta | Martina, 19 s, pubblicato tardi ~22)
Netti: 1.265 views, 1.100 persone, salti 32,3%, media 10 s su 19, 3 like, 0 commenti, 0 repost, 0 salvataggi, 3 visite,
0 follow; 25-34 47%, 13-17 1,1%; donne 34,6% (gli altri reel ~4%). Tiene (salti e media buoni) ma non fa interagire:
la domanda "punto forte: sbarra o bilanciere?" non ha portato commenti; 19 s invece di 15. Manuel lo mette nel feed:
vuole alternare contenuti per le donne e per gli uomini. Pubblicare i trial verso le 16 (non dopo le 22).
Prossimo: tecnico su Manuel, squat (respiro/Valsalva, segno visivo da ricordare).

## Visione: espandere la nicchia (Manuel 02/12, da un video di riferimento)
Non parlare solo a chi e' gia' nella nicchia (streetlifter/powerlifter intermedi), ma far entrare piu' persone nel mondo
della forza: renderla accessibile e trasversale ad altri sport (forza come preparazione, logiche di programmazione).
Messaggio: le trazioni sembrano difficili, poi le fai e ti danno salute, prestazione, passione; l'allenamento non e'
solo spostare pesi. Scopo: benessere delle persone a 360 gradi + coaching. Niente toni da influencer.
Canali: Instagram ora; YouTube (pagina dedicata) piu' avanti, quando Instagram e' standardizzato e porta numeri.
Applicazione proposta: un format "porta d'ingresso" (es. prima trazione, forza per chi fa altri sport) testato come
trial a fianco dei format che funzionano, misurato con le stesse metriche (salti, media, follow, eta', DM).

## Obiettivo 02/12: migliorare la comunicazione e far crescere la community (Manuel)
Piano proposto (`projects/piano_community.md`): frase-firma e serie riconoscibili; ogni reel con una scelta binaria
che apre i commenti; risposte a tutti entro poche ore con una domanda; box domande nelle storie ogni settimana -> le
domande diventano reel ("Mi hai chiesto..."); atleti taggati e post collab; numeri settimanali (follower, commenti
netti, conversazioni in DM, risposte alle storie).

## Insight 02/12: "L'aria in pancia" (squat 200 kg, busta, 14 s, trial dal 01/12)
Netti: 3.639 views, 3.126 persone, salti 29,5%, media 8 s su 14, 28 like, 0 commenti, 2 repost, 15 salvataggi (0,5%,
"higher"), 5 visite, 3 follow; 72% tab Reels; 25-34 38,6%, 18-24 24,8%, 35-44 16,4%, 13-17 7,4%; uomini 94,8%, Italia 97%.
Curva di visione regolare, like concentrati nei primi 2 s. Conferma il format tecnico (alzata pesante + numero + oggetto
da ricordare + "Salvalo"): salvataggi e follow. Problema fisso: 0 commenti con "Tu lo sapevi? SI'/NO" (domanda di
verifica, non di scelta). Prossimo: CTA a parola chiave ("commenta X e te lo mando") per aprire commenti e DM.
Storie per il feed: `projects/stories_aria_pancia.py` (sondaggio PETTO/PANCIA + spiegazione + reel).

## Prossimi reel (Manuel 02/12)
- In lavorazione: panca "Il bilanciere non scende dritto" (traiettoria e leve, modello a linee), `projects/panca_traiettoria.md`.
  Video panca da rimandare (cancellati da Drive), serve una ripresa di lato.
- DA RICORDARE, molto importante per Manuel: reel GoodLift (squat 200 kg, profondita' anca sotto il ginocchio, "commenta
  GOODLIFT e ti mando l'app"). Prima Manuel perfeziona l'app, poi si fa.
- Restano buone anche: panca piedi sulla bilancia, recupero tra le serie (serve il dato reale dei minuti).
  Scartata "strizza la sbarra" (troppo simile a "tira giu' la sbarra").
- Reel 03/12 "Dalla palestra allo streetlifting" (`projects/palestra_streetlifting.md`): RICORDARE a Manuel di girare
  trazioni e dip A PETTO NUDO (l'estetica si vede dalle esecuzioni, niente foto del fisico) + muscle up scenico.

## Insight 03/12: "Il bilanciere non scende dritto" (panca, leve, split + modelli, 15 s) - dopo ~13 ore
Pubblicato come trial il 02/12 ~20:30, copertina dell'editor "PER MIGLIORARE LA PANCA / ANALIZZA QUESTO".
Netti: 6.203 views (in 13 ore, ritmo record), 4.574 persone, salti 30,3%, media 10 s su 15 (la piu' alta dei tecnici),
11 like, 0 commenti, 0 repost, 12 salvataggi, 14 visite profilo (record in rapporto alle views), 2 follow; 77% tab Reels;
13-17 0,9%, 18-24 17%, 25-34 39%, 35-44 22%, 45-54 13% (pubblico piu' adulto di sempre); uomini 98,6%; Italia 96%.
Like rate e save rate 0,3% ("lower"): piace a chi ragiona, meno "da like". Curva regolare.
Lezioni: lo split con Manuel in camera + modelli a linee tiene meglio di tutti (10 s); spiegare il PERCHE' (leve) porta
visite al profilo. "Quanto spingi di panca?" = 0 commenti: anche la domanda-numero non funziona. L'unica CTA che ha
portato commenti resta la scelta tra due opzioni "di identita'" (tacco o senza). Da provare: parola chiave con regalo.
Commento fissato panca (03/12): due domande in una ("quanto spingi" + "cosa vuoi migliorare") = 0 risposte. Proposta: una
sola scelta di identita' legata al reel + promessa di risposta personale ("Braccia LUNGHE o CORTE? Ti dico come dovrebbe
scendere il tuo bilanciere"). Nello split la faccia di Manuel era tagliata al naso (bocca fuori): nei prossimi split
viso intero con la bocca visibile nella meta' bassa.
DM (Manuel 03/12): arrivano soprattutto dalle STORIE (risposte ai sondaggi, poi Manuel scrive) e non si sa da quale reel;
i commenti contano meno. Per i reel che puntano ai clienti: CTA "Scrivimi PAROLA in DM" (es. STREET) + storia di supporto.

## Insight 04/12: "Dalla palestra allo streetlifting" (17 s, trial) - BOCCIATO
Netti: 220 views, 189 persone, salti 47,2%, media 6 s su 17, 0 like, 0 commenti, 0 salvataggi, 1 visita, 0 follow;
25-34 51%, 18-24 33%, uomini 100%, Italia 94% (pubblico giusto, video sbagliato). Cause: gancio a domanda generica
("Perche' dovresti passare...?") senza fatto ne' numero nei primi 2 s; push down noioso a tutto schermo; 6 concetti in
17 s, niente da salvare; troppo testo dal 9° s. Rimontaggio (12-13 s, apre su dip "85 KG" + "Qui ogni settimana hai un
numero da battere", push down solo in split di contrasto): `projects/report_palestra_street_4dic.md`.
Lezione: anche i reel "porta d'ingresso" vanno costruiti come i tecnici (fatto + numero + un concetto). Il reel
"Questo e' streetlifting" (`projects/questo_e_streetlifting.md`) va rivisto con questa regola prima di registrarlo.

## Conversione (04/12): panca leve a 9.480 views, ~20 like, 0 DM e 0 click al modulo
Analisi e piano: `projects/analisi_conversione_4dic.md`. Cause: il reel da' la risposta completa e chiude; la CTA chiede
invece di offrire; chi arriva da panca trova un profilo tutto trazioni/streetlifting; il passo per contattare e' troppo
lungo; 99% non follower (i DM nascono dalle storie). Regola nuova: ogni reel chiude con un'OFFERTA concreta legata al
tema + parola chiave in DM diversa per reel (es. "Scrivimi PANCA e mandami un video di lato: te la guardo io"), uguale a
schermo, commento fissato e caption; storia di raccolta il giorno dopo; bio con azione ("Scrivimi ANALISI").
Profilo (Manuel 04/12, proposta): bio ultima riga "Scrivimi ANALISI: guardo la tua alzata gratis" al posto di "Coaching +
programma gratis"; un solo link (manuelferrante.it, il modulo e' subito sotto l'hero), via WhatsApp (0 richieste; il
programma trazioni si manda in DM a chi lo chiede); fissati: reel "Inizia qui" (da fare: chi sono, come lavoro, prove,
"Scrivimi ANALISI") | Risultati dei miei atleti | panca leve (9,5K); escono 50/60/70 kg (sponsorizzato) e Da 0 a 75 kg.
Il profilo e' unico per tutti i reel: l'offerta ANALISI vale per ogni alzata.
GoodLift (Manuel 04/12): la sta finendo in un'altra chat; appena pronta -> reel di lancio (squat 200 kg, profondita') +
sponsorizzata dedicata. Analisi automatica Instagram (API Meta + eventuale ManyChat): piano in
`projects/automazione_instagram.md`, in attesa dell'ok di Manuel per la fase 1.
Rimontaggio "Dalla palestra allo streetlifting" (12 s, apre su dip +85 KG, insight 04/12 ~17): ~143 views, salti 57,1%,
media 4 s su 12, 0 interazioni nette, 0 follow; 18-24 43%, 25-34 43%. Peggio della prima versione (47%). Il montaggio
non era il limite: il TEMA "palestra -> street" (persuadere chi non fa lo sport) non ferma il pubblico freddo. Tema chiuso
come trial (come Elisabetta). Priorita': tecnici con numero + offerta ANALISI, "Inizia qui", reel virale (infortunio o
Vincenzo), GoodLift. "Questo e' streetlifting" in fondo alla lista.

## Insight 05/12: "16 anni, 160 kg di stacco" (Vincenzo, 19 s, trial pubblicato il 04/12 alle 20:30)
Netti: 1.326 views (fatte in ~1,5 ore, poi ferme per 13 ore), 1.175 persone, salti 25,8% (RECORD, "lower"), media 9 s
su 19, 8 like, 0 commenti, 0 repost, 0 salvataggi, 0 condivisioni, 1 visita, 0 follow; 99,4% non follower; 18-24 34,7%,
25-34 45,9%, 35-44 12%, 13-17 0,3%; uomini 97,3%; 81,5% tab Reels, 13,6% Esplora. Curva: cala fino a ~5 s, poi piatta.
Lettura: il gancio e il caso reale trattengono (salti migliori di sempre), ma senza salvataggi/condivisioni Instagram non
passa al secondo giro di distribuzione. Il caso studio racconta Vincenzo ma non lascia a chi guarda niente da salvare o
mandare a un amico. I tecnici che sono andati lontano avevano 14-38 salvataggi. Regola: anche nei casi studio serve una
regola pratica che chi guarda puo' applicare a se' (motivo per salvare) e una CTA che chiede poco.

## Come lavora Manuel da qui in avanti (05/12/2026)
- Manuel vuole fare il meno possibile: registrare e pubblicare. Tutto il resto (idee, script, montaggio, caption, storie,
  caroselli, analisi) lo prepara Claude con i dati dell'API.
- Dati: API ogni giorno (storie) e report del lunedi'. Da Manuel SOLO, per ogni trial reel dopo ~24 ore, la percentuale di
  salti (un numero o uno screenshot della prima schermata degli insight); la curva solo quando un reel va male.
  Visite profilo e follow per reel: non servono, si guarda la crescita settimanale.
- Sponsorizzate: FERME per ora (decisione di Manuel 05/12). Crescita solo organica con i trial reel; si investira' quando
  ci sara' un prodotto/offerta specifica da spingere.
- Ritmo (Manuel 05/12): 6 reel a settimana (uno al giorno), registrati 2-3 alla volta in poche sessioni; storie ogni
  giorno: collegate ai reel, allenamenti di Manuel, e anche storie sui reel andati male. Il report del lunedi'
  (scheduled task, 9:13) contiene il piano: 6 reel con copy, girato, CTA, giorno; sessioni di registrazione; storie.
- Storie via API: quelle che ricondividono un reel/post NON compaiono nell'endpoint stories (solo foto/video caricati).
  Il controllo giornaliero automatico delle storie e' disattivato (consumava token): si lancia `projects/ig_stories.py`
  solo quando Manuel scrive "storie fatte".
- Link in bio (dati API 05/12, ultimi 30 giorni): 31.510 persone raggiunte, 1.123 visite al profilo, 10 click sul link
  (0,9% delle visite). Manuel: il click al link e' la conversione piu' importante, il funnel deve portare li'. Metrica
  fissa del report: click al link ogni 100 visite al profilo (obiettivo 3-5).
- Bio nuova (05/12, proposta finale): "Ti porto da intermedio ad avanzato / Streetlifting, calisthenics, powerlifting /
  100+ atleti fino in gara / Coaching e analisi delle tue alzate 👇" (via "Scrivi ANALISI": le parole chiave restano nei
  singoli reel). Titolo del link: "Inizia qui" -> manuelferrante.it. Foto profilo: consigliata senza occhiali (viso visibile).
- Bio aggiornata da Manuel il 05/12 (versione sopra). Il titolo del link "Inizia qui" non compare: si vede solo
  manuelferrante.it, va bene cosi'. Programmi PDF (9/19 EUR): NON in bio; restano l'alternativa da proporre in DM a chi e'
  indeciso sul coaching ("intanto usa questo programma"). Prossimi passi rimandati (ponte di dicembre): foto profilo,
  copertine, reel infortunio, "Inizia qui", registrazioni.

## Insight 06/12: Vincenzo V2 (stesso reel, finale "salvalo" + programmazione in caption, ~20 s, trial 05/12)
Netti dopo ~1 giorno: 1.425 views, 1.271 persone, salti 26,9% (lower), media 8 s su 20, 8 like (like rate 0,7% higher),
0 commenti, 1 salvataggio, 0 condivisioni; 81,5% tab Reels, 15,8% Esplora. Curva: scende fino al 50% a ~5 s, ~38% a 7 s,
poi piatta (~30%) fino a ~17 s, crollo finale sulla CTA. Stesso tetto della V1 (1.326): il finale "salvalo" non ha
sbloccato i salvataggi. Cause: la regola da salvare arriva a ~14-17 s, quando guarda ~1 persona su 4; il valore (la
programmazione) sta in caption, non a schermo; la regola "due gare vicine" riguarda pochi. Lezione: il motivo per
salvare va MOSTRATO a schermo entro l'8° s e deve valere per molti. Decisione: Vincenzo nel feed (prova dei risultati
per chi visita il profilo), tema chiuso come trial.

## Insight 10/12: dip "Spingi contro le parallele" (+100 KG gara, ~11 s, trial pubblicato il 09/12 alle 21:30) - dopo 12 ore
Netti: 2.196 views, 1.721 persone, salti 37,0% (lower), media 6 s su ~11, 6 like, 0 commenti, 0 repost, 8 SALVATAGGI
(0,4%), 0 follow; 99,9% non follower; 83,5% tab Reels, 14% Esplora; 18-24 25,4%, 25-34 44,2%, 35-44 16,3%, 13-17 3,3%;
uomini 96%. Curva: -35% nei primi 3 s, poi discesa regolare senza crolli; like a inizio e fine.
Lettura: i salvataggi ci sono (il segno da ricordare funziona), ma il gancio perde piu' dei tecnici migliori (29-31%) e
la CTA "BASSO o CHIUSURA" ha portato 0 commenti netti. Pubblicare alle 20:30-21:30 non penalizza (panca leve alle 20:30
= record): la fascia serale va bene. Decisione sul feed alle 24 ore (sotto ~35% o salvataggi in crescita -> feed).

## Copertine: regola dal 10/12 (Manuel)
Nella griglia del profilo il numero delle views copre il fondo della copertina: titoli e riquadri devono finire entro
y ~1550 (non solo entro il ritaglio 3:4 a 1680). Stile nuovo per non ripetere le copertine del feed: meta' foto sopra +
pannello scuro sotto con grafico o 3 riquadri numerati (`cover_trazioni75.py`, `cover_inf_iniziaqui.py`). Il tema va
scritto chiaro in alto se non si capisce dalla foto (es. "INFORTUNIO" in rosso al posto dei kg).

## Insight 10/12: trazioni "Da 3 a +75 kg" (trial ore 10 del 10/12, 15,8 s) - dopo ~5 ore, ARCHIVIATO
216 views, 183 persone, salti 49,5% (higher), media 5 s, al netto di Manuel 0 like, 0 commenti, 1 salvataggio,
0 follow, 5 visite al profilo; 99,1% non follower, 79,8% tab Reels; uomini 97,5%, 25-34 46%, 18-24 33%.
Curva: -40% nel primo secondo, meta' persi entro ~4 s. Cause: gara inquadrata larga con il giudice in fucsia davanti,
numero grande che cambia 4 volte in 3 s, "avere un metodo" astratto con la regola concreta (cedimento) solo al 5° s,
niente da salvare. Rimontaggio V2: `projects/brief_editor_trazioni_v2.md` (gancio scritto "HO SMESSO DI ANDARE A
CEDIMENTO", +75 fisso e stretto, regola subito, ~13 s). Regola: un solo numero grande nei primi 3 s.

## Insight 11/12: TRAZIONI V2 (rimontata dall'editor, trial 10/12 ~17:00) - mattina dopo
Il V1 (trial ore 10, 49,5% salti, 216 views) e' stato archiviato. La V2 (gancio "HO SMESSO DI ANDARE A CEDIMENTO",
+75 fisso e stretto, regola subito) in ~17 ore: 1.232 views, 996 persone, media 5,5 s, 10 like netti, 2 salvataggi
netti, 2 commenti TRAZIONI (Ruben: protocollo mandato, chat passata su WhatsApp). 5,7x il V1 a parita' di contenuto:
il primo fotogramma stretto e un solo numero contano. Due trial nello stesso giorno (V1 mattina + V2 pomeriggio) ok.
Insight ore 11:25 (~18 ore): durata 11 s, salti 45,4% (V1 49,5%), media 5 s, 1 follow, 6 visite al profilo, 1 repost
netto, 0 condivisioni; 99,7% non follower; 18-34 78%, uomini 98,6%. Curva senza il crollo del primo secondo del V1
(discesa regolare). Like concentrati all'inizio e sul loop finale. Gancio migliorato ma ancora sopra il 40%: il tema
"da 3 a +75" porta contatti (2 TRAZIONI) piu' che portata. Decisione: resta trial, non va nel feed.

## Safe zone dei reel (controllo 14/12 sul reel "scheda nuova")
Reels a schermo intero: in alto ~0-250 c'e' l'interfaccia, in basso ~1500-1920 caption e nome, a destra (x>930,
y 1000-1700) i pulsanti. Nel FEED il reel e' tagliato 4:5 (1080x1350): si vede solo y ~285-1635. Quindi niente testo
sopra y ~300: un'etichetta fissa a y 260-320 nel feed si taglia. CTA fissa: in basso, y ~1350-1450, centrata.

## Insight 14/12: solo testo "Non ti serve una scheda nuova" (trial, ~2 ore) - BOCCIATO
110 views, 102 persone, salti 72,8%, media 2 s su 11, 0 interazioni nette, 0 follow; 98% non follower, 18-34 85%.
Curva: meta' persi entro ~2 s. Il format "testo che pizzica" aveva funzionato col tempo in palestra (32%), qui no:
frase-consiglio generica da "guru" (il doc di Manuel: evitare "non ti serve / devi"), tema astratto (scheda/metodo,
come Elisabetta), squat leggero senza numero nel primo fotogramma. Regola: niente consigli astratti senza un caso
vero o un numero. Il tema "finisci la scheda" si recupera solo come caso studio di un atleta con numeri.
Squat di Manuel (14/12): 240 kg; prima della discesa leggero sbilanciamento IN AVANTI sulle punte, sente il peso
schiacciarsi su tutto il piede, scarica a terra e poi parte (non "talloni": correzione di Manuel).
Atleti (fatti fissi, 14/12): Vincenzo = stacco 160 kg a 57 kg (3x peso corporeo), reel gia' fatto. Jasmin = squat 200
col tacco. Nicolo' = muscle up +30. Lorenzo = record italiano muscle up, dip 75. Prima di usare un atleta verificare qui.

## Insight 15/12: trazioni "Ti allontani dalla sbarra" (Arianna/Matteo/Nicolo'/Giacomo, 17 s, trial 14/12 sera) - dopo ~18 ore
1.242 views, 1.039 persone, salti 35,9% (lower), media 9 s su 17, al netto di Manuel 5 like, 0 commenti, 3 salvataggi,
0 condivisioni, 2 visite profilo, 1 follow; 99,6% non follower; 87,8% tab Reels, 11,7% Esplora; 18-24 31,7%, 25-34 41,1%,
35-44 12%, 13-17 7,3%; uomini 91,2%; Italia 94,4%. Curva: -30% nei primi ~1,5 s, poi discesa regolare (~50% a 6 s),
calo finale sulla CTA a schermo intero. Like a inizio, ~2 s, ~9 s e sul loop.
Lettura: il migliore dei trial sulle trazioni dopo "tira giu'" (trazioni V1/V2 45-49% salti e 5 s di media): apertura
sugli atleti a schermo intero + layout frase per frase + un errore preciso funzionano. CTA "link in bio": 2 visite al
profilo, nessun segnale forte (click al link da guardare nel report). Decisione proposta: feed alle 24 ore se i salti
restano intorno al 35-36% (copre il buco delle trazioni nel feed).

## Insight 17/12: ADDOME (2 trial, voce fuori campo, selfie addome come primo fotogramma) - BOCCIATI
V1 5,6 s: 138 views, salti 63,1%, media 2 s; V2 9,5 s: 115 views, salti 73,1%, media 2 s. Al netto di Manuel ~0 like,
0 commenti, 0-1 salvataggi, 0 follow, nessun ADDOME in commenti/DM. Pubblico giusto (25-34 ~50%, uomini 96%, Italia 97%).
Curva V2: -60% entro 2 s. Cause: primo fotogramma = selfie fermo allo specchio con il telefono sulla faccia (niente
movimento, niente numero, faccia coperta); gancio vago ("questo risultato") e tema estetica per un pubblico che segue
la forza; nessun problema concreto; piu' lungo = peggio. Regola: l'estetica non apre mai un reel; l'addome si vende come
strumento per i kg (squat/stacco pesanti). Rimontaggio V3 in `projects/brief_editor_addome.md`.
Aggiornamento 17/12 ~14:50: ADDOME V3 CORTA (apre su squat 200 KG, copertina C, ~6 s) dopo ~2 ore: 255 views, 175 persone,
salti 44,2% (V1 vecchia 63,1%), media 4 s, al netto di Manuel 2 like, 0 commenti, 0 salvataggi, 0 follow; 97,6% non
follower; 82,4% tab Reels, 16% Esplora; 18-24 29%, 25-34 47,5%, 35-44 13%, 45-54 9,2%. Curva: ~45% arriva alla fine,
nessun crollo iniziale. Aprire sull'alzata con il numero ha tolto ~19 punti di salti; ancora sopra il 35%. Lunga alle ~21.
Decisione 17/12: CORTA V3 archiviata da Manuel. Si tiene l'apertura sullo squat 200; la LUNGA viene rimontata (V4) con voce 1,15x e tagli stretti su pause/respiri, poi pubblicata come trial.
Musica 17/12 (ADDOME V4): scelta finale "Sport Power" (infractionnocopyrightmusic, 139K reel), volume 6, strumentale, parte bassa: l'hook si sente (~0,5 s), poi base strumentale. Brano senza copyright: usabile anche nelle sponsorizzate (con GTA/Nickelback no). Da confrontare nei salti.
Avviso Instagram 17/12 sera sulla V4: "Your trial reel won't get much reach because it looks like something you've
shared before" (stessa apertura squat 200 e stessa copertina C della corta V3 archiviata lo stesso giorno). Un contenuto
ARCHIVIATO conta ancora come gia' pubblicato. Regola: un rimontaggio deve cambiare primo fotogramma (altra clip/altra
ripetizione), copertina e audio rispetto alle versioni gia' uscite, e non uscire lo stesso giorno. Trial V4: dati non
validi per giudicare il reel. Manuel tiene la V4 (gli piace): si riprova come trial tra qualche giorno.

## Insight 18/12: Elia "180 kg di stacco, perche' non sono saliti" (18 s, trial 17/12 sera) - dopo ~15 ore
3.293 views, 2.618 persone, salti 31,5% (lower), media 10 s su 18, al netto di Manuel 12 like, 2 commenti, 0-1 repost,
6 salvataggi, 0 condivisioni, 12 visite profilo, 3 follow; 99,8% non follower; 79,3% tab Reels, 14,4% Esplora, 6,1% feed;
25-34 43,5%, 18-24 20,8%, 35-44 18,7%, 45-54 10,8%, 13-17 0,5%; uomini 95%. Curva: ~50% a ~6 s, poi discesa lenta
fino a ~25% alla fine, nessun crollo; like concentrati nei primi 2 s e un po' a ~15 s.
Lettura: miglior caso studio su un atleta per portata e follow (Vincenzo 1.300-1.400 views, 0 follow). Funziona la
struttura gancio -> attesa -> rehook -> risposta con linee sul video vero, e l'alzata FALLITA come gancio (curiosita').
Pubblico adulto (35+ ~35%). Decisione: FEED (sotto il 35% con salvataggi, visite e follow).

## Direzione contenuti: la persona media italiana (Manuel 18/12) - DA TENERE SEMPRE A MENTE
Portare sempre piu' persone a fare sport: ogni reel deve dare qualcosa anche a chi non fa streetlifting/powerlifting
e non arrivera' mai ai kg di Manuel ("non faro' mai 200 kg di squat, pero' questa cosa la posso fare"). Il numero
forte di Manuel resta nel gancio (ferma lo scroll, dati), ma entro ~4 s il reel si gira su chi guarda: la stessa
regola applicata a carichi normali (es. "funziona uguale se il tuo massimo e' 60"), esempi con numeri da palestra
comune, consigli che si usano da domani. Collegato alla visione "espandere la nicchia" del 02/12.

## Priorita' strategica (Manuel 18/12/2026) - DA TENERE SEMPRE A MENTE
Le ads di gennaio si AGGIUNGONO all'organico, non lo sostituiscono: si continua a consolidare l'organico con lo stesso
ritmo e gli stessi format che funzionano. Obiettivo di fondo: parlare alle persone (anche la persona media italiana),
portarle nel mondo di Manuel (forza, allenamento fatto bene, i suoi atleti) e costruire un personal brand forte e
riconoscibile. Ogni contenuto, caption e risposta va letto anche con questa domanda: "rafforza Manuel come riferimento?"

## Insight 21/12: squat "230 kg, mi sbilancio in avanti come Michael Jackson" (15 s, trial 18/12) - dopo ~3 giorni
5.539 views, 4.016 persone, salti 30,5% (lower), media 10 s su 15, al netto di Manuel 46 like (like rate 1,1%
"higher", il piu' alto dei tecnici), 0 commenti, 0-1 repost, 10 salvataggi, 6 condivisioni (share rate "higher":
l'app non le mostra nella pagina, l'API si'), 9 visite, 4 follow; 99,9% non follower; 80,2% tab Reels, 12,1% Esplora,
7,3% feed; 25-34 40,6%, 18-24 23,5%, 35-44 16%, 13-17 5%; uomini 96,1%. Curva: ~50% a ~5 s poi quasi piatta (~35-40%)
fino a ~14 s, calo solo alla fine; like sul primo secondo e sul loop.
Lettura: il paragone visivo che si ricorda (la sagoma di MJ) + numero + linee sul video vero = like e condivisioni
alti (si manda a un amico). CTA "mandami un video di lato" in caption = 0 commenti, conferma il report del 21/12.
Decisione: FEED. Prossimi tecnici: dare un NOME/immagine da ricordare alla regola (come "Michael Jackson", "la scala").

## Insight 22/12: "Il percorso di Francesco" (caso studio naturale, principiante, 2 trial del 21/12) - TEMA CHIUSO come trial
V1 15,6 s (apre sul racconto "Quando Francesco e' arrivato da me ha detto che vuole diventare un atleta di
calisthenics", titolo FRANCESCO / 4 MESI): dopo ~1 giorno 348 views, 259 persone, salti 41,6% (typical), media 7 s,
2 like netti, 0 follow. V2 ~11 s (rimontata: apre su "Ci siamo presi 4 mesi per costruire delle basi solide", titolo
4 MESI DI BASI, trazione stretta): dopo ~14 ore 334 views, 280 persone, salti 64,3% (higher), media 4 s, 3 like netti,
0 follow; pubblico piu' adulto (25-34 42,5%, 35-44 17%, 13-17 0,3%).
Lezioni: 1) un concetto astratto in apertura ("4 mesi di basi", metodo) va PEGGIO del racconto con una persona e un
desiderio: il racconto incuriosisce, la promessa di metodo no (come Elisabetta e "scheda nuova"). 2) Il principiante
senza un traguardo visibile non ferma il pubblico freddo, anche con un buon montaggio. 3) Il tono naturale va bene,
ma serve comunque una posta in gioco nei primi 2 s. Decisione: nessuna delle due nel feed; Francesco si riprende quando
c'e' un traguardo da mostrare (prima trazione zavorrata, primo muscle up) con il prima/dopo.

## Autenticita' (Manuel 22/12) - DA RICORDARE SEMPRE
Scartati gli script "La scala" e "Ripartenza": descrivevano cose che Manuel non fa ("non e' cosi' quello che faccio").
Prima si PROPONGONO idee (brainstorming), poi lo script si scrive su quello che Manuel fa davvero. Mai inventare
il suo metodo, le sue percentuali o le sue abitudini: chiedere. 230 kg e' il suo massimale di gara, non il carico di
ogni allenamento: non scrivere "prima dei miei 230 faccio sempre...". Il ramping (riscaldamento) puo' andare, ma
con i suoi numeri veri.

## Insight 23/12: "Dividi l'anno" (panca 130, programmazione volume -> intensita', 27 s, trial 22/12 sera) - dopo ~16 ore
233 views, 201 persone, salti 47,8% (higher), media 7 s su 27, al netto di Manuel 0 like, 0 commenti, 0 repost,
1 salvataggio, 0 follow; 98,7% non follower; 86,2% tab Reels, 10,7% Esplora; 13-17 15,6%, 18-24 36,6%, 25-34 33,5%;
uomini 98%, Italia 97%. Curva: meta' persi entro ~3 s, poi discesa lenta.
Cause: 27 s (il brief diceva 19-20); gancio condizionale "Se mentre ti alleni ti senti stanco" = domanda che seleziona,
non un fatto; tema astratto (programmazione/metodo, come Elisabetta, scheda nuova, 4 mesi di basi) senza un caso vero.
Lezione (quarta conferma): la programmazione non regge da sola come tema; funziona solo dentro un caso con numeri
(es. Nico: "come abbiamo portato il dip a 97,5"). Decisione: resta trial, non va nel feed.

## Regole dal carosello "Old Instagram vs New Instagram" (instacoachmike, mandato da Manuel 23/12)
Opinione di un creator (413 commenti grazie a "commenta GROWY"), adattata ai dati di Manuel:
1. Non solo reel: mix ~40% reel (scoperta, persone nuove), ~30% caroselli (spiegare e creare fiducia), ~20% storie
   (relazione e conversione). Per Manuel: 4 reel + 2 caroselli a settimana + storie ogni giorno (prima: 6 reel, 0 caroselli).
   Caroselli da fare: protocolli/percorsi dei suoi atleti (Nico dip 87->95->97,5, Giacomo muscle up/HSPU, Elia squat),
   "Risultati dei miei atleti", schede pratiche da salvare. Stile del feed (foto vera + riquadri nero/arancio), 6-8 slide,
   ultima slide con parola chiave.
2. Contenuti che durano: temi evergreen + parole chiave cercabili in caption e nel testo a schermo (es. "dip zavorrato",
   "muscle up", "squat", "trazioni zavorrate"): Instagram ora e' anche motore di ricerca.
3. Le condivisioni contano piu' dei like (confermato: Michael Jackson 6 condivisioni = record). Ogni contenuto deve avere
   un motivo per essere mandato a un amico (paragone, immagine, frase che si ricorda).
4. Valore prima dell'estetica: quello che chi guarda impara e salva.
5. Non crescere da soli: 1-4 collaborazioni al mese. Per Manuel: post COLLAB con gli atleti (Nico, Elia, Giacomo) cosi'
   il contenuto arriva anche ai loro follower; a quanto risulta i trial reel non supportano i collaboratori, quindi collab
   solo sui reel pubblicati direttamente nel feed o sui caroselli.
6. Conferma la CTA a parola chiave come motore di commenti (GROWY -> 413).

## Link Instagram di altri profili (23/12)
Manuel puo' mandare link di post/reel di altri: `python3 projects/ig_link.py <username> <link>` (Graph API
business_discovery) stampa testo, like, commenti e scarica le slide/copertina in `src_ref/<codice>/`. Serve lo
username del profilo (Manuel lo scrive col link) e funziona solo con profili business/creator; per i privati o personali
serve la registrazione schermo. Banca ganci adattati: `projects/ganci_2027.md`.
Decisione Manuel 23/12: ADDOME V4 ripubblicata cosi' com'e' il 24/12 (stessa apertura, copertina e audio): il test
dira' se Instagram la riconosce ancora. Se non va, nuovo script completamente diverso (non un rimontaggio).

## Insight 24/12: Nico dip "97,5 kg a 70 kg" (trial 23/12 sera, ~25 s) - dopo ~14 ore
1.295 views, 1.117 persone, salti 38,2% (lower), media 10 s su 25, al netto di Manuel 16 like (like rate 1,5% higher),
0 commenti DIP, 0 repost, 1 salvataggio, 4 visite, 0 follow; 99,8% non follower; 80,4% tab Reels, 16% Esplora;
18-24 37%, 25-34 45%, 35-44 11%, 13-17 0,3%; uomini 98,8%. Curva regolare, like all'inizio e sul finale.
Lettura: gancio buono (numero + peso corporeo) e piace (like alti), ma 25 s invece di 15-17: la CTA "Commenta DIP"
arriva quando guarda meno di 1 su 4 -> 0 commenti. REGOLA per l'editor: tetto 17 s, CTA a schermo entro l'8° s.
Decisione: resta trial.

## Riferimento 24/12: @nogravity.workout "Dimmi il tuo massimale di trazioni" (115K follower)
Reel 7,5 s, solo testo fisso in alto ("Dimmi il tuo massimale di trazioni. Se sei un vero uomo non mentirai.") sopra
trazioni zavorrate in loop: 254 like e 242 COMMENTI (commenti ~ like). Funziona perche' tutto il reel e' la domanda,
personale e facile (un numero), con un pizzico di sfida. Da noi "Quanto spingi di panca?" alla fine di un reel da 15 s
= 0 commenti: la differenza e' che qui la domanda e' l'unico contenuto, dal primo fotogramma. Manuel: porta contatti.
Uso: trial "Dimmi il tuo massimale di [trazioni/dip/squat]. Sii onesto." sopra una sua alzata pesante; rispondere a
ogni commento con una domanda personale -> DM.
Piano 24/12 (settimana + prossima): `projects/piano_24dic.md`.

## Orario e durata della spinta dei trial (osservazione di Manuel 24/12, dip Nico)
Dip pubblicato alle ~14: partenza lenta, cresce verso le 17, ancora bene alle 19, si ferma verso le 20-21.
1) Un trial medio vive ~24 ore; quelli fatti bene continuano a crescere per giorni (panca leve ~10K, Michael Jackson
   ~6K). 2) La spinta iniziale conta: le prime ore devono cadere nella fascia serale in cui il pubblico e' attivo.
REGOLA: pubblicare i trial tra le 17:00 e le 19:00 (18:00 di default); le 20-21 vanno bene solo per i reel molto forti;
mai al primo pomeriggio. Il giudizio sui salti resta dopo ~24 ore.

## Altri canali per i clienti (proposti 24/12, DA RIPRENDERE piu' avanti su richiesta di Manuel)
Manuel: Instagram ora, YouTube piu' avanti, TikTok NO. Canali proposti: 1) passaparola dai clienti (regalo/sconto a chi
porta un amico, chiederlo dopo un PR o una gara); 2) dal vivo: gare, clinic nelle palestre/box calisthenics, accordi
con le palestre; 3) fisioterapisti/osteopati/nutrizionisti che inviano persone; 4) lista email o broadcast dal sito
(Manuel in dubbio: forse toglie senso a GoodLift, ci sono gia' programma gratis e modulo); 5) collab con creator piu'
grandi e pagine federazione; 6) Google (scheda + articoli). Priorita' consigliata: passaparola + clinic, poi email.
Piano settimana 29/12-4/1 (Manuel 24/12): nuovi contenuti (piano_24dic.md), schede (quelle del coaching le fa lui),
ads di gennaio, sito + GoodLift (anche campagna sponsorizzata per GoodLift), email da valutare.

## Risposte automatiche ADDOME (24-25/12, richiesta di Manuel; ManyChat NO, non gli piace)
`python3 projects/auto_parola_chiave.py ADDOME 2026-12-24`: a ogni nuovo commento con ADDOME sotto il reel del 24/12
(pubblicato 17:35) risposta pubblica "controlla i direct, ti ho mandato la guida" (3 varianti) + risposta privata con
la guida base. Controlli programmati: 24/12 18:30, 20:30, 23:00; 25/12 11:00, 13:00, 17:00 (+ riepilogo). Manuel NON
deve rispondere dall'app a quei commenti (una sola risposta privata per commento). Recap insight la sera del 25/12.
Trial: si lasciano nei trial (archiviare non evita il conflitto "contenuto simile").

## Insight 29/12: Dip Nico V2 (rimontato, trial 28/12 ore 18, ~25 s) - dopo ~18 ore
1.270 views, 1.119 persone, media 8 s, al netto di Manuel 12 like, 0 commenti DIP, 0 repost, 1 salvataggio, 4 visite,
0 follow; 99,8% non follower; 25-34 48,7%, 18-24 32,8%, 35-44 11,8%; uomini 98,8%. Curva: meta' persi entro ~3 s.
Stesso tetto della V1 (1.295 views, 0 commenti): il rimontaggio non ha cambiato niente perche' resta lungo (~25 s) e
la CTA "Commenta DIP" arriva quando guarda pochissimo. Tema Nico dip chiuso come trial. Nella stessa settimana il trial
"Dimmi il tuo massimale" (7 s, la domanda E' il reel) ha fatto 8.500 views e ~85 commenti: per i commenti la domanda
deve stare a schermo dal primo secondo, non in fondo a un racconto.
Reel trial "massimale di trazioni" (26/12): messo nel FEED e fissato in alto da Manuel (28/12).

## Ads gennaio 2027 (chat ads, 29/12) - piano definitivo in `projects/piano_ads_gennaio.md`
FREDDO 7/1-3/2 8 EUR/giorno (5 reel tecnici adattati + "Dimmi il tuo massimale di squat... Scrivimelo in DM") + CALDO
14/1-3/2 3 EUR/giorno (gara, Inizia qui, Elia, immagine ANALISI, carosello risultati): ~287 EUR, obiettivo Messaggi.
I reel con musica della libreria IG NON si scaricano dall'API con la voce: le creativita' si fanno dai montati senza
musica (Manuel li carica in Drive "montati"). Adattamento: reel fino al concetto chiave (~8-11 s), via domanda finale e
loop, + scheda "SCRIVIMI <PAROLA>" (`projects/ads_scheda_finale.py`). Offerte solo con regali veri (TRAZIONI protocollo,
STACCO varianti, RINFORZO guida; PANCA/SQUAT/ANALISI = analisi del video). Output in `out/ads/`.

## Regole contenuti (29/12/2026, Manuel)
- Focus del profilo: le 4 alzate dello streetlifting (trazioni, dip, muscle up, squat) + PANCA. Lo STACCO resta
  un'alzata marginale: mai al centro del piano, anche se un reel sullo stacco e' andato bene.
- Dead hang: MAI (ne' reel ne' feed).
- Format nuovo "percentuale della popolazione": ripetizioni di Manuel + animazione basic con la % che scende a ogni
  rep, CTA "A che percentuale appartieni?" nei commenti. Le percentuali sono stime con una fonte, mai inventate.

## Insight 30/12: Nico muscle up "la scelta" ("HA FATTO 28 KG E NE SBAGLIA 25", 23 s, trial 29/12) - dopo ~20 ore
1.724 views, 1.501 persone, salti 31,6% (lower), media 10 s su 23, al netto di Manuel 11 like (like rate 0,8%),
0 commenti, 0 repost, 0 salvataggi, 0 condivisioni, 7 visite, 0 follow; 99,8% non follower; 78,3% tab Reels, 11,7%
Esplora, 10% feed; 18-24 37%, 25-34 45,4%, 35-44 11%; uomini 96,1%, Italia 96,7%. Curva: ~50% a ~5 s, poi discesa
lenta, crollo sulla fine.
Lettura: il gancio regge (errore in gara + numero = curiosita', come Elia stacco 31,5%), ma 23 s e la domanda "spinto
tutto o scelto?" in fondo = 0 commenti, 0 salvataggi. Terza conferma dopo i due dip di Nico: oltre 17 s e CTA in coda
non portano interazioni. Decisione di Manuel (30/12): "la scelta" va nel FEED (anche "l'errore" ci andra'), cosi'
i follower vedono tutte e due le parti; piu' avanti si lascia nel feed solo il migliore dei due.

## GoodLift: aggiornamento dalla chat GOODLIFT (30/12) - dettagli in `projects/handoff_goodlift.md`
- NON ANCORA PUBBLICATO (Manuel 30/12 sera: "le pubblico questi giorni"; le date qui sotto sono superate).
- Trial "VALIDA O NO REP?" (12 s, solo testo + effetti, squat di Manuel di lato col verdetto vero dell'app:
  GOOD LIFT 98, femore 10° sotto; entro l'8° s "Commenta GOODLIFT e ti mando l'app"), `projects/goodlift_reel_valida.py`.
  Senza storie. Salti da chiedere dopo ~24 ore (31/12). Esce lo stesso giorno del muscle up "l'errore".
- Dopo il test: piu' reel PARLATI su GoodLift + storie per il feed, poi la spinta. Sponsorizzata GoodLift piccola e
  SEPARATA dalle ads coaching di gennaio, obiettivo traffico all'app (?utm_source=instagram&utm_medium=ads), 3-4 ganci
  (validita', traiettoria, RPE, gratis e senza app). Coaching, programmi e WhatsApp NON si sponsorizzano (sono gia' nell'app).
- Telegram atleti: video con la voce di Manuel (`projects/goodlift_promo.py`) + testo: GoodLift aiuta quando ti alleni
  da solo, non sostituisce il coaching.
- Link tracciati: bio ?utm_source=instagram&utm_medium=bio, storie ?utm_source=instagram&utm_medium=storie, Telegram
  ?utm_source=telegram&utm_medium=gruppo. Dominio manuelferrante.it/goodlift attivo. Mai "Safari/Chrome" nei testi.

## Archivio contenuti (30/12/2026) - AGGIORNAMENTO MENSILE
Tutti i reel, caroselli e set di storie in `projects/archivio/` (API + script delle storie del repo), con esito, come
riusarli e la spunta "Nell'album" (Manuel li raccoglie in un album della galleria: i reel andati male si ripubblicano
nelle storie). File su Drive: "Archivio contenuti @_manuelferrante.xlsx" (id 1TLI8HYYondkyDnyrA9n4OB1jgNGWU-Hi) nella
cartella "Archivio contenuti Instagram" (id 1B8szNi_7-ztxpopMJz5SsujLAQdGF-Ey); copia come Sheet:
https://claude.ai/artifact/UQDWSdoPfN7nYYn3km83U4 (tutti e due fermi al 30/12).
FOGLIO VIVO (dal 30/12): Google Sheet "Archivio contenuti @_manuelferrante (aggiornato)", stessa cartella, id
1fWK1REo1shMwiH-eXhlL8EBA0Qh6m8gTkzJIRLiIPVo. Il connettore Drive NON puo' sostituire il contenuto di un xlsx: si lavora qui
con il connettore Google Sheets. Prima scheda "In lavorazione" (pronto / da montare / da registrare / pubblicato).
AGGIORNAMENTO: attivita' programmata "Archivio contenuti Instagram (mensile)" (trig_01RcALzhkPb2tynv6v3erzBf, il 1° alle 10:47)
oppure quando Manuel scrive "aggiorna archivio". fetch_media.py + build_rows.py, colonna O (Codice) dei 3 fogli in un json,
`python3 projects/archivio/sync_sheet.py <json>`: riscrivere D2:J ("numeri"), accodare "nuove", ordinare per data. Mai scrivere
in M (Nell'album) e N (Note): sono di Manuel. Riassunto: contenuti nuovi, 3 migliori, 3 peggiori, quali ripubblicare in storia.
L'attivita' vive DENTRO una chat (le chat nuove create da un'attivita' non hanno Drive) e si ferma se quella chat viene
archiviata. OGNI NUOVA CHAT STRATEGIA, alla prima risposta: list_triggers; se l'attivita' e' legata a un'altra sessione o
manca, ricrearla uguale legata alla propria, poi cancellare la vecchia.

## Organizzazione contenuti (Manuel 30/12)
Niente calendario troppo schedulato e massimo UN contenuto al giorno. Tre gruppi: pronti, registrati da montare, da
registrare, in ordine di priorita' secondo i dati (foglio archivio + report). Fonte: scheda "In lavorazione"; copia in
`projects/in_lavorazione.md` (tenerla allineata, la legge il report del lunedi').

## YouTube (30/12/2026, Manuel apre il canale a breve)
Primo video lungo: "I 3 pilastri della programmazione" (diviso in 3 parti: 1) partire dalla data di gara/test e
costruire volume, intensita', picco e scarico; 2) ogni alzata ha il suo scarico: squat e trazioni un po' prima, dip
piu' vicino alla gara; 3) le leve (frequenza, intensita', volume, densita', recuperi, tecniche di intensita') +
"logica e creativita'", comunicazione con l'atleta). Dal lungo si tagliano gli Shorts/reel che rimandano al canale.
Il reel "ogni alzata ha il suo scarico" su Nico resta valido per Instagram. Numeri veri di Nico da chiedere.
YouTube = SOLO temi approfonditi (Manuel). Passaggio di consegne: `projects/handoff_youtube.md`.

## Insight 31/12: Nico muscle up "l'errore" ("PERCHE' HA SBAGLIATO QUESTO MUSCLE UP", 16 s, trial 30/12) - RECORD SALTI
Meno di un giorno dopo: 2.393 views, 1.937 persone, salti 24,7% (il piu' basso di sempre), media 10 s su 16, 2 follow, 5 visite;
al netto di Manuel 11 like, 0 commenti, 0 repost, 1 salvataggio. 99,6% non follower; tab Reels 63,1%, FEED 26,2% (di solito 6-10%),
Esplora 10,3%; 25-34 45,4%, 18-24 29%, 35-44 15,6%, 13-17 0,9%; uomini 97,6%. Curva regolare: ~50% a ~8 s, ~15% alla fine.
Lettura: alzata FALLITA + "NULLO" + domanda precisa a cui il video risponde con linee sul video vero = format che trattiene di piu'
(come Elia 31,5% e "la scelta" 31,6%, ma piu' corto e tecnico). Resta il limite: 0 commenti MUSCLE UP e salvataggi bassi, la
CTA e i 2 esercizi arrivano quando guardano in pochi. Prossimo della serie: stesso schema, correzione e parola chiave a schermo
entro l'8° s. Decisione: FEED il 31/12 con le storie. E' la versione da usare nelle ads FREDDO (gia' scelta, confermata dai dati).

## Ads gennaio: PRONTE (Manuel 31/12)
Creativita' tutte nella cartella Drive "Ads Gennaio". Non chiedere piu' i montati senza musica.
