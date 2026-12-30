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
- I file > 10 MB non si caricano su Drive dal connettore: si mandano in chat, Manuel li sposta in "montati"
  (`1CQ_3Nnt_mpPjLTmcc--1Dagis5yhmkOC`).

## GoodLift (app gratuita di Manuel che giudica le alzate, novembre 2026)

- Script e scheda: file di Manuel `goodlift-script-promozione.md` (copia in `projects/goodlift_script_promozione.md`).
  Piano di montaggio scena per scena (storia 15 s con sticker link, trial reel A gare / B calisthenics, video Telegram
  ~45 s, lista delle registrazioni schermo S1-S9): `projects/goodlift_montaggi.md`. Copertine bozza `cover_goodlift.py`.
- Regole: una CTA per contenuto (storia = sticker "PROVA GOODLIFT", reel = link in bio, Telegram = link nel testo);
  Telegram solo per il gruppo atleti; mai "giudice ufficiale" o "100% preciso"; ricordare a Manuel l'ok degli atleti
  (soprattutto NO REP, es. Jasmin). Link: https://manuelferrante-rgb.github.io/Manuel-Ferrante-Coaching/goodlift/
  (il sito non e' raggiungibile dalla sessione: proxy). Upload su Drive dal connettore: max 10 MB.

## In sospeso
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
Idee da fare / fatte (barrate), analisi di uno stratega, protocolli. Da tenere sempre presenti:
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

## Sottotitoli parola per parola (Manuel, 17/11/2026: vale da qui in avanti)
La parola che Manuel sta dicendo diventa arancio, in concomitanza con la voce (stile karaoke): una riga ASS per parola,
stessa pagina, pop solo sulla prima parola (`§` all'inizio del testo in reel_kit = niente pop). Esempio: `KARA` e
`kara_pages()` in `projects/tacco_v2.py` (tempi parola = parakeet +0,2 s nel blocco). Sottotitoli anche nel gancio,
dal primo fotogramma (molti guardano senza volume).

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

## Tre reel del 20/11/2026 (brief `projects/brief_20nov_tre_reel.md`)
Motore a timeline `projects/tl_kit.py` (tempi = secondi del reel, fotogramma composto in Python: clip con punch-in,
fermo immagine `live`, rallenty `mi`, testi con pop, cronometro rosso a 7 segmenti `timer_img`, puntini/linee/frecce
antialias `aa`, X rossa, sottotitoli `subs`, voce opzionale a 1,1x e -14 LUFS, sfx). Copertine: `cover_20nov.py`.
- Reel 3 "tempo in palestra" (`tempo_palestra.py`, 13 s, solo testo sullo squat IMG_9126): Manuel 20/11: NIENTE
  cronometro in questo reel; tolto "3 ore in palestra non sono dedizione"; "seduta di forza" -> "un allenamento" (piu'
  generico). A = "Allenarti non ti ruba tempo. Lo perdi tu."; B = "Un allenamento si chiude in 60-90 minuti." (nel B il
  blocco centrale e' "Riscaldamento mirato, recuperi solo quanto serve"). Domanda finale "E il tuo? Sopra o sotto i 90
  minuti?". Consegnato. 2a correzione (20/11): UNA sola versione (A), testi PROPRIO al centro (y 960) anche se in buca
  passano sulla faccia, nessuna animazione (il testo entra e basta), ogni testo e' un blocco unico (la lista dei 3
  motivi entra tutta insieme), niente riquadro "60-90 MIN", niente sfx (audio muto).
- Reel 2 panca (`panca_palmo.py`) e reel 1 trazioni in 30 s (`trazioni_30s.py`): montati come ANTEPRIMA, perche' il
  parlato non e' ancora registrato (le frasi sono nel brief): sottotitoli sui tempi del piano e segnaposto "MANUEL IN
  CAMERA: DA REGISTRARE". Quando arriva la voce: riempire VOICE [(t_reel, file, da, a)] e ritarare PAGES/tempi.
  Puntini sul palmo agganciati al fotogramma 8.25 di IMG_9153 (P_WEB 308,926 / P_CROSS 210,952).
- 20/11 sera: arrivati i parlati (Drive parlati, in `src_parlato20/`): IMG_9209 trazioni, IMG_9210 panca, IMG_9213 la
  linea corretta disegnata sul palmo (Manuel: "ho sbagliato linea, questa e' quella corretta", audio e testo uguali).
  Trascrizione a blocchi: `projects/trascrivi_blocchi.py`; voce, tagli e karaoke: `projects/vo.py` (pezzi rifilati
  sull'energia, `fix_a` per scegliere l'inizio a mano). Manuel ha detto le frasi a modo suo: si usano le sue (non il
  brief). Trazioni 29,8 s (tolti "da qui", "tornando a quello che avevamo deciso", "magari manteniamoci su tre"; la
  frase "intanto guardo i video" non c'e'); panca 14,1-14,5 s con chiusura "E tu dove l'appoggi? Scrivimelo nei
  commenti". tl_kit: loudness ora con limiter + correzione misurata (prima i picchi abbassavano tutto a -19).
- Correzioni di Manuel (20/11 sera), valgono sempre: niente eco nei ganci (pezzi tagliati nello stesso punto non
  devono sovrapporsi: `fix_a`/`fix_b`); SOTTOTITOLI SEMPRE, anche nel gancio (chi guarda muto e' chi salta); volume
  uguale per ogni frase (RMS per pezzo + compressore leggero) e niente respiri/pause neanche dentro le frasi
  (`vo.split_gaps`, soglia sul rumore di fondo locale; in camera jump cut a tempo con `vo.cam_shots`); niente effetti
  "da film horror" all'inizio (tolti tick e hit sul primo fotogramma); cronometro centrato (in basso, y ~1505, sopra i
  pulsanti), ben visibile. Trazioni a 1,15x (era "un po' lento"): 25,3 s. Panca B: la penna scrive dall'inizio alla
  fine mentre dice "il bilanciere lo appoggio qui" (IMG_9213 8.7-9.9 adattato alla frase), voce di IMG_9210.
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

## Insight 27/11: reel "Strava mentre squat" (ironico, trial poi feed)
Netti: 1.921 views, salti 47,5%, media 5 s, 41 like (like rate sopra la media), 0 commenti, 4 repost, 1 salvataggio,
7 visite, 1 follow; 13-17 15,8%, Italia 81%. Piace ma non trattiene e non porta clienti: ok per feed, non come trial
per crescere. Prossimo educativo sul modello panca: trazioni "spingi giù la sbarra" (`projects/idee_educativo_27nov.md`).

## Reel "Tira giù la sbarra" (27/11/2026, `projects/tira_giu.py`, copy `projects/trazioni_tira_giu.md`)
Girato in `src_27nov/`: IMG_9358 = parlato (non una trazione), IMG_6935 = dorso nudo, IMG_7089 = trazione normale,
gara.mov = 75 kg, mattarello.mov = la presa sulla sbarra. Correzioni di Manuel (valgono SEMPRE):
- Le alzate NON si rallentano e NON si zoomano (dorso nudo bocciato a 0,3x e 1,9x): tempo reale, inquadratura intera;
  solo la ripresa in camera va a 1,1x insieme alla voce.
- Copertine: scontorno SENZA bordo/alone bianco intorno a capelli e corpo, e si vede anche il BUSTO (non solo la
  testa). Se il frame e' incerto, mandare la striscia dei candidati con i secondi e far scegliere a Manuel.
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

## Reel "Ogni corpo ha la sua alzata" (30/11/2026, `projects/eli_martina.py`) e serie "Due atleti, una scelta"
Una sola versione, 20,7 s a 1,15x (le frasi registrate da Manuel sono piu' lunghe del copy da 15 s). tl_kit ha lo
split a due video (`split=[(file, ss, centro_x), ...]`). Copertina `projects/cover_eli_martina.py`: etichetta FISSA di
serie "DUE ATLETI, UNA SCELTA" (`serie_label()`, pillola bianca con bordo arancio) sopra il titolo, SOLO in copertina
e uguale in tutte le puntate del format, cosi' in griglia si riconoscono come serie. Anteprima griglia:
`out/cover_eli_martina/anteprima_griglia.jpg`.
Correzioni di Manuel (30/11) sul reel: NIENTE linee sui corpi (bocciate tutte); al loro posto piccoli zoom di focus
(punch-in sul punto di cui parla); sfx ok; voce 1,2x e pause tolte anche brevi (`vo.layout(min_gap=0.07)`); Manuel in
camera ~1 s dopo Elisabetta e per TUTTA la frase finale ("con tutte e due ci toglieremo grandi soddisfazioni").
Controllo audio sempre: ritrascrivere l'uscita (`trascrivi_blocchi.py`), silenzi > 0,15 s, livello per finestre, click.
Copertine tacco e dip rifatte dalle immagini mandate da Manuel con l'etichetta di serie (`projects/serie_label_cover.py`).
Copertina "Ogni corpo" (Manuel 30/11): anche nelle copertine del format "Due atleti" c'e' SEMPRE Manuel scontornato
al centro (mezzo busto, mento sopra l'etichetta di serie, niente bordo bianco: `cutout()` in `cover_eli_martina.py`),
con le due atlete visibili ai lati sopra di lui.
Reel "Ogni corpo" (30/11, 3a correzione): l'UNICA linea ammessa e' quella sul busto di Elisabetta nello squat: entra
piano (dissolvenza + si allunga), SEGUE LA SCHIENA mentre scende e risale (si inclina con lei: posizioni misurate
fotogramma per fotogramma, `TORSO` in `eli_martina.py`); su "appoggio" due puntini: piede e fianco (tra anca e
cintura). Squat E4 anticipato (ss 31,37) perche' la buca cada su "verticalita'... appoggio in buca". Nel finale in
camera la scheda 1-2-3 rientra con un pop al centro, un po' a sinistra, sotto la faccia.
## Insight 01/12: "Ogni corpo ha la sua alzata" (Elisabetta | Martina, 19 s, pubblicato tardi ~22)
Netti: 1.265 views, 1.100 persone, salti 32,3%, media 10 s su 19, 3 like, 0 commenti, 0 repost, 0 salvataggi, 3 visite,
0 follow; 25-34 47%, 13-17 1,1%; donne 34,6% (gli altri reel ~4%). Tiene (salti e media buoni) ma non fa interagire:
la domanda "punto forte: sbarra o bilanciere?" non ha portato commenti; 19 s invece di 15. Manuel lo mette nel feed:
vuole alternare contenuti per le donne e per gli uomini. Pubblicare i trial verso le 16 (non dopo le 22).
Prossimo: tecnico su Manuel, squat (respiro/Valsalva, segno visivo da ricordare).

## Reel "L'aria in pancia" (01/12/2026, `projects/aria_pancia.py`, copertina `projects/cover_aria_pancia.py`)
Girato `src_01dic/`: S1 squat 200 kg luci rosa (apre in buca a 23,95 e ci torna nel loop; rep 17,8), S2 palestra beige
(rep 17,0), S3 frontale: zoom sulla cintura (425,968) mentre prende aria con l'anello, torna larga con TAGLIO NETTO (Manuel: niente zoom indietro, avanti-indietro da' fastidio), poi zoom lieve verso di lui mentre riparte (22,0), parlato IMG_9439 con la
busta alla fine: solo busta gia' piena fino alle botte (105,3-107,5, Manuel 01/12). 14,2 s a 1,1x. Animazioni: anello arancio + 4 frecce sulla
cintura; su "forza delle gambe... bilanciere" NIENTE linea sul corpo (Manuel: non gli piace) ma un indicatore FORZA a
lato che si riempie dal basso con frecce che salgono e in cima accende un bilanciere (`force_gauge`). Copertina:
parlato 71,2 s, fondo S1 25,0 con lo squat visibile in alto a destra. Chiusura (Manuel 01/12): "E tu lo sapevi? Salvalo..." con Manuel IN CAMERA (scheda al centro sotto la faccia), poi "Ed e' cosi'" sullo squat che riparte dall'inizio.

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

## Reel "Il bilanciere non scende dritto" (02/12/2026, `projects/panca_traiettoria.py`, copertina `cover_panca_traiettoria.py`)
15,4 s a 1,15x. Correzioni di Manuel (02/12): apre col bilanciere AL PETTO e la spinta (150 KG), SUBITO dopo la sua panca di
lato (IMG_9430) con la linea animata polso-spalla, poi lo split animato (sopra modello a linee, sotto Manuel; niente
altre clip: "la gente resta intrappolata li'"), con animazioni sulle parole (linea polso-spalla, frecce sulla panca su
"schiena appoggiata", freccia del petto, curva); niente fotogrammi a caso nel finale: il ponte e' la discesa dello
stesso video d'apertura, cosi' il loop riparte esatto; traccia vera del disco levigata (linea continua, coda che sfuma).
Copertina (Manuel 02/12): NIENTE etichetta di serie "UN DETTAGLIO" (non gli piace); titolo "PER MIGLIORARE LA PANCA" (nero)
/ "ANALIZZA QUESTO" (arancio: resta il dubbio), grandezza adattata perche' i riquadri stiano nello schermo.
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

## Reel "Dalla palestra allo streetlifting" (03/12/2026, `projects/palestra_street.py`, copertina `cover_palestra_street.py`)
17,1 s a 1,2x (a 1,1x il parlato era 21 s; tolti "ben specifico" e "ti diverti molto di piu'"). Apre sul muscle up di gara
in tirata, raffica chin up/dip con contatore +2,5 KG, push down "SEMPRE UGUALE", split squat e split animazione 4 settimane
(viso intero con bocca nella meta' bassa: camera ritagliata da y 280, sottotitoli sul bordo basso della meta' alta),
maglia + pose a lampi + muscle up e chin up a petto nudo, curl su "Fai palestra", "STREET" grande, scritta fissa dal 7 s
"VUOI PROVARE? SCRIVIMI STREET IN DM 📩", ponte sul muscle up di gara 4,84-5,7 (loop esatto).
Correzioni di Manuel (03/12): contatore sul dip che corre da 50 a 100 KG (piu' divertente di +2,5); "TRAZIONI" al posto di
"CHIN UP" nei titoli; non mangiare le parole nei tagli (controllare la fine della parola con l'ASR a piu' punti di taglio);
nello split con lo squat mostrare la RISALITA col bilanciere (si vede il corpo, non solo la testa); titoli e scritte mai
sulla faccia di chi solleva (titolo a lato sui dischi, scritta fissa partita a fine squat). Niente titolo dell'alzata
sul pezzo finale a petto nudo (IMG_6935_1J3Q: si sistema, non fa trazioni): il video resta, la scritta no.

## Insight 04/12: "Dalla palestra allo streetlifting" (17 s, trial) - BOCCIATO
Netti: 220 views, 189 persone, salti 47,2%, media 6 s su 17, 0 like, 0 commenti, 0 salvataggi, 1 visita, 0 follow;
25-34 51%, 18-24 33%, uomini 100%, Italia 94% (pubblico giusto, video sbagliato). Cause: gancio a domanda generica
("Perche' dovresti passare...?") senza fatto ne' numero nei primi 2 s; push down noioso a tutto schermo; 6 concetti in
17 s, niente da salvare; troppo testo dal 9° s. Rimontaggio (12-13 s, apre su dip "85 KG" + "Qui ogni settimana hai un
numero da battere", push down solo in split di contrasto): `projects/report_palestra_street_4dic.md`.
Lezione: anche i reel "porta d'ingresso" vanno costruiti come i tecnici (fatto + numero + un concetto). Il reel
"Questo e' streetlifting" (`projects/questo_e_streetlifting.md`) va rivisto con questa regola prima di registrarlo.

## Rimontaggio "Dalla palestra allo streetlifting" (04/12/2026, `projects/palestra_street_v2.py`)
Dopo il trial andato male (220 views, 47% salti, report `projects/report_palestra_street_4dic.md`): 12,35 s a 1,1x, un
concetto. Apre sul dip in spinta con "85 KG" fisso dal primo fotogramma (KG_DIP: carico da confermare con Manuel, dal
video non si legge) + "Qui ogni settimana hai un numero da battere" (tagliato "Perche'" a 19,57), raffica muscle up in gara
+ trazioni senza titoli (<1 s); "In palestra ripeti..." in split di contrasto (sopra push down quasi grigio PALESTRA, sotto
squat STREET); "qui hai un obiettivo" split con Manuel + tabellone 2x2 delle 4 alzate che si accendono; estetica = lampo
posa di schiena + muscle up a petto nudo con "FORZA -> FISICO"; dip a petto nudo su "vuoi provare lo streetlifting";
Manuel in camera con STREET; CTA in alto solo negli ultimi 3,5 s; loop con taglio secco sul dip.
Correzioni Manuel (04/12): "+85 KG" col piu' e sotto "ATTACCATI ALLA CINTURA" (chi fa palestra deve capire che sono kg
in piu' del peso corporeo); su "un numero da battere" conteggio veloce (0,6 s) a "+100 KG" con "OBIETTIVO" (numero da
battere, non carico del video); estetica davanti (5235b) e dietro (5235c) 0,45 s l'uno, tempo tolto al muscle up.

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

## Reel "Vincenzo 160 kg di stacco" (04/12/2026, `projects/vincenzo.py`, brief `projects/vincenzo_editor.md`)
20,5 s a 1,12x (a 1,1x usciva 21,2 s). Apre sullo stacco in salita con 160 KG (+ "57 KG DI PESO"), split con Manuel sotto
e schede animate sopra (elastico maggio 2025 in riquadro, grafico alzate con lo stacco che diventa arancio, calendario
27/06 -> 11/07 "14 GIORNI"), Street 4 con +3,75 / +32,5 / 110 / TOTALE 206,25 PR, scheda "2 SETTIMANE -> STACCO" con
volume/intensita'/sistema nervoso e 160 KG, CTA "scrivi PROGRAMMAZIONE in DM", loop sullo stesso stacco.
Nota tecnica: ImageDraw su immagini RGBA scrive l'alfa senza fondere: per far sfumare cornici/testi disegnali su un
livello a parte e usa alpha_composite (altrimenti resta la cornice piena con il video gia' sparito).
Correzioni di Manuel (04/12 sera): stacco zoomato 1,45x e in alto (prato verde fuori, gambe in basso), "160 KG" + "3 VOLTE IL
PESO CORPOREO" centrati sopra la testa; su "un anno e mezzo di streetlifting" gli INIZI a tutto schermo (squat IMG_2994 +
trazione con l'elastico IMG_3113, "GLI INIZI"); il grafico solo da "Cresceva piu' del resto", con Manuel nello split; alzate
di gara solo nella parte finale (trazione che chiude, squat in grindata, niente muscle up) con il solo banner dei kg
centrato (niente volume/intensita'); scheda "2 settimane" alzata sopra i sottotitoli; "settimane" intera (taglio 148,28);
su "160 kg di stacco" via tutto: Vincenzo che chiude e butta giu' il bilanciere, poi CTA in camera e loop.
Il video del DIP (+60) non c'e' in Drive: quando arriva va messo tra trazione e squat.
2a correzione (04/12 sera): tolte "Per la Street 4" e "con lo stacco dosato per non cuocerlo"; le alzate di gara partono
su "di street" (trazione 12,85 + squat 39,6, ~1 s l'una, banner kg centrato; TOTALE 206,25 PR in alto sullo squat);
grafico solo nella versione finale (niente fase "complementare", niente cambio di impaginazione), calendario che entra
subito; frase intera "E dopo solo due settimane, gestendo l'intensita', 160 kg di stacco" (il taglio dopo "settimane"
non era pulito). 19,2 s a 1,1x. AUDIO: `vo.layout(min_gap=0.07)` spezzava le parole sulle consonanti occlusive
("lifting", "stacco", "scrivi"): qui min_gap 0,14 e flag "nosplit" (in vo.py) per i pezzi da non spezzare; controllare
ogni pezzo con l'ASR isolato (script tipo /tmp chk.py: energia a inizio/fine + testo del pezzo).
3a correzione (04/12 notte): CTA intera "Se vuoi una programmazione cosi', per il tuo caso, scrivi PROGRAMMAZIONE in DM"
(un pezzo solo, nosplit); inizi gia' in movimento (squat IMG_2994 30,7, elastico IMG_3113 21,9: Manuel vuole SEMPRE
movimento, mai fotogrammi fermi); trazione fino alla chiusura (0,9 s) e squat fino in piedi (1,25 s), che sforano su
"E dopo solo..."; scheda 2 settimane fino a "160" + 0,45 s, poi stacco (28,2) che chiude, butta giu' il bilanciere e resta
anche su "Se vuoi... per il tuo caso"; Manuel in camera solo su "scrivi PROGRAMMAZIONE in DM". 19,9 s.
4a correzione (04/12 notte): labiale fuori tempo nelle riprese in camera accorciate (spostando t0 non si spostava ss).
`trim()` in vincenzo.py: quando una ripresa in camera parte piu' tardi, ss += (spostamento x velocita'). Verifica
numerica del labiale: confronto fotogramma reel vs file sorgente al tempo atteso (scarto <= 0,1 s).

## Reel "Vincenzo" V2 (05/12/2026, `projects/vincenzo_v2.py`, brief `projects/vincenzo_v2.md` sul branch di Manuel)
V1 nel trial: salti 25,8% (record) ma 0 salvataggi -> V2 con finale da salvare. 20,9 s a 1,12x (a 1,1x 21,25).
Gancio uguale con "57 KG DI PESO" grande sotto "160 KG"; su "un anno e mezzo di streetlifting" muscle up IMG_5702 17,3 +
trazione IMG_5711 12,4 (~1,4 s l'una, +3,75 / +32,5, "STREETLIFTING" in alto); split + calendario fino a fine frase;
squat (finisce in piedi a 40,65) su "record personale di totale"; nuova frase da IMG_9616 (inquadratura piu' larga:
zoom 1,3, c 540,1077 nello split, 540,1000 a tutto schermo) con "VOLUME ↓ | INTENSITA' =" grande e barre; "160 chili" sulla
chiusura dello stacco con 160 KG; CTA "SALVALO 📌" + "PROGRAMMAZIONE COMPLETA IN CAPTION 👇" (tolto "e non sai come
arrivarci"); "Il risultato:" e loop come V1. Il V1 resta `vincenzo.py` / `out/vincenzo/vincenzo.mp4`.

## Reel "Infortunio" (06/12/2026, trial muto, `projects/infortunio_reel.py`, copertina `projects/cover_infortunio.py`)
Girato in `src_infortunio/` (Drive "nuova", 13 file del 06/12; tabella in `projects/infortunio_reel.md`). 15 s, niente
parlato ne' sottotitoli, scritte bianche bordo nero a y 760 una alla volta (k.text_img + emoji Noto in fondo alla riga).
0-3 IMG_7840 5,9 (discesa della singola a 180 -> a terra) con "180 KG" in alto a sinistra; 3-8 sei clip di rehab da
0,83 s scelte sulla finestra con piu' movimento (9410 1,0 / 9414 21,0 / 9461 0,5 / 9464 39,07 / 9469 1,77 / 9473 18,07),
titolo "UN MESE DI RIABILITAZIONE" in alto (y 275) e i 3 punti numerati IN BASSO (y 1300-1530): a y 760 coprivano le
teste; 8-11 good morning 9605, split squat bosu 9609, squat 9126; 11-13 squat 9299 con CTA "Commenta SCHIENA" + riga
fisioterapista; 13-15 ponte = IMG_7840 3,9-5,9 (lo stesso squat prima della discesa: loop esatto). Sfx: solo un "hit"
leggerissimo sulla caduta. Copertina: IMG_7840 8,0 (a 8,5 il viso e' dietro il montante), titolo sotto il viso.
Correzione Manuel (06/12): intro = la risalita dalla buca in cui la schiena cede (IMG_7840 0,0-1,35), taglio secco sul
momento in cui si piega e il bilanciere si appoggia sulle sicure (5,9 ->); ponte finale = discesa in buca di IMG_9126
(7,1-9,1) che si ricollega alla buca del primo fotogramma; ritorno al carico 10-11 s = IMG_9126 14,0.
2a correzione (06/12): via la risalita; si parte ESATTAMENTE da dove si spezza la schiena (IMG_7840 1,35-3,5), poi
taglio sul bilanciere che si appoggia (5,9); ponte = IMG_9126 8,3-10,3 (scende e risale) che rientra sul primo fotogramma.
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

## Reel "+100 kg di dip: non spingo me stesso" (09/12/2026, `projects/dip_100.py`, girato in `src_9dic/`)
11,1 s a 1,1x (le frasi registrate sono corte). Apre sul dip di gara in discesa con "UN DETTAGLIO" + "+100 KG"; split
(6841 in alto con 3 frecce che spingono la parallela giu', Manuel sotto); split 7834 con SPALLE IN AVANTI / ADDOME DURO;
9693 a tutto schermo con il riquadro BLOCCO UNICO che segue il busto (`TORSO` misurato ogni 0,2 s); 7834 su "Salvalo";
ponte "Perche'?" sulla discesa di gara (loop esatto). CTA fissa dal 6,2 s "TU: DIP A CORPO LIBERO / O ZAVORRATI? 👇".
Correzioni di Manuel (09/12, valgono sempre): taglio pulito a fine frase (niente inizio della parola dopo: "chiusura"
finisce a 47,62, poi "riesco"; controllare l'energia, l'ASR "indovina" le parole spezzate); titoli ed etichette in alto
da y ~300 (mai sopra y 250) e niente nella colonna dei pulsanti a destra (x > 960, y 1100-1650): icona salva al centro;
loop: il reel parte in buca con la risalita (gara 37,4) e il ponte mette gli ultimi gradi della discesa (36,3-37,4)
sotto "Perche'?", iniziando prima della voce; domanda "TU DOVE TI PIANTI: / BASSO O CHIUSURA? 👇" dal 6° s alla fine;
pagine dei sottotitoli = frasi di senso compiuto. Ultima correzione: a 47,62 "chiusura" restava "chiusu" -> "Resta un
blocco unico" dalla 1a take (45,4-46,45) + "dalla discesa fino alla chiusura" dalla 2a (54,72-56,4, finisce intera).
Giunzioni tra take: Manuel le sente spezzate anche se l'ASR le da' pulite -> meglio UNA take sola per frase. Qui
45,4-47,83 (47,83 = microstacco tra "chiusura" e "riesco"; a 47,62 restava "chiusu", a 48,02 entrava "ri"). Finale 10,9 s.
tl_kit: il mux usava -shortest e perdeva gli ultimi 4 fotogrammi: ora `-t total`. Negli split con jump cut della camera
la clip in alto va letta UNA volta per frase (stesso `pre` per tutti i sotto-pezzi), se no riparte a ogni taglio.
Materiale degli altri 3 reel (trazioni, infortunio, inizia qui) gia' scaricato e trascritto in `src_9dic/`,
`out/9dic/tr_*.json`. Infortunio: la parola chiave detta per ultima e' RINFORZO (prima MOBILITA', ROUTINE).

## Reel "Da 3 trazioni a +75 kg" (10/12/2026, `projects/trazioni_75.py`)
15,8 s a 1,1x. Gara +75 in salita con "UN DETTAGLIO" + "+75 KG" -> su "tre trazioni" riquadro del parco 2021 ("gli inizi",
Instrument Serif corsivo) e "3 TRAZIONI" -> contatore fino a +75 KG; 7976 frontale su "il metodo"; split con animazioni
sopra (serie che arrivano al CEDIMENTO con X -> scala arancio PROGRAMMAZIONE; "1 ANNO = 4 FASI" BASE/FORZA/PICCO/GARA con
bersaglio su "obiettivi"); anelli 9686 su "lacune"; 9503 su "te lo regalo"; ponte gara 3,6-5,0 (loop). CTA "COMMENTA
TRAZIONI / PROGRAMMA GRATIS 📩" dal 6° s. Stile di Manuel (09/12): animazioni solo a meta' schermo, B-roll alternati.

## Reel "Infortunio V2: 3 esercizi che non tolgo piu'" (10/12/2026, `projects/infortunio_v2.py`)
16,4 s a 1,1x, voce di IMG_9708 (solo voce). Caduta rallentata (0,8x, minterpolate) e ingrandita con "180 KG" e 💔 sul
fermo; "3 ESERCIZI / CHE NON TOLGO PIU'" in alto fino al 6° s; poi CTA fissa "COMMENTA RINFORZO / TI MANDO SERIE E
RIPETIZIONI 📩" + riga fisioterapista; i 3 esercizi in split (sopra nome + animazione: colonna che si flette, busto con
obliqui, bilanciere + barra CARICO; sotto l'esercizio intero, ridimensionato con i lati sfocati `fit_half`); finale 180x4
che scende in buca (loop sulla caduta). Parola chiave RINFORZO = l'ultima detta (prima MOBILITA', ROUTINE): da confermare.
Correzioni Manuel 10/12: apertura = nuovo IMG_7840 mandato in chat (`src_10dic/IMG_7840.mov`, 2 s: la risalita in cui la
schiena si spezza) rallentato 0,8x e ingrandito, poi la caduta sul bilanciere (inf_caduta 6,0); NIENTE cuore spezzato;
"180 KG" in basso (y 1180) perche' nella risalita la testa sale in alto; CTA a voce intera "Se vuoi capire cosa puo' essere
utile alla tua situazione, commenta con rinforzo" (221,6-224,15 + 239,52) e a schermo "TI MANDO LA GUIDA CON GLI ESERCIZI".
18,6 s. 2a correzione: "180 KG" di nuovo in alto ma piu' piccolo (in basso copriva la schiena che si spezza); finale =
180x4 solo la prima ripetizione (ss 2,4), Manuel IN CAMERA a tutto schermo sulla CTA, ponte = inf_caduta 0,0-0,68 (il
nuovo IMG_7840 combacia con la clip lunga da 0,68): loop senza stacco.

## Reel fissato "Inizia qui" (10/12/2026, `projects/inizia_qui.py`)
19,2 s a 1,1x, niente loop. Raffica di alzate degli atleti con "100+ ATLETI" (+ "IN PEDANA" sulla gara); split "IL METODO
E' LO STESSO" con 3 riquadri PALESTRA / PARCO / CASA (mini video 9503, parco 2021, casa disegnata) che si accendono sulle
parole; squat dell'atleta a tutto schermo con linee di analisi (traiettoria, profondita') su "guardo come ti muovi";
passi 1 ANALISI > 2 PROGRAMMAZIONE > 3 CORREZIONE VIDEO + scheda ricostruita dalla registrazione schermo (righe che si
compilano, poi SQUAT LB passa a WEEK 2 5@9 + 1rir1 con "▲ PROGRESSO") sopra Manuel e poi sopra IMG_9172 al pc;
"SCRIVIMI ANALISI 📩" fisso dal 12° s; raffica finale di atleti. Atleti SENZA nomi; kg in `KG` solo se Manuel li conferma.
Correzione 10/12: riquadri PARCO e CASA con i video mandati da Manuel (`src_10dic/up2` trazioni al parco, `up1` panca in
casa: niente casa disegnata); il "buco" tra "obiettivo" e "correzione video" = coda di voce + pagina di sottotitolo
rimasta sullo stacco: tagli stretti (70,3 / 89,29) e la prima pagina di ogni frase parte esattamente con la voce.
2a correzione: su "Il metodo e' lo stesso" Manuel a tutto schermo con titolo grande "STESSO METODO" (sul petto, sotto la
barba), che sparisce su "cambia dove ti alleni" quando entra lo split dei 3 riquadri; CTA finale: nel parlato non c'e'
"Scrivimi ANALISI" -> sull'ultima frase la CTA diventa grande ("VUOI CAPIRE DA DOVE PARTIRE?" + "SCRIVIMI ANALISI 📩").
Passaggio all'altra chat (10/12): `projects/consegna_10dic/README.md` con parlato, scritte, CTA, anteprime e contact
sheet dei 4 reel (dip, trazioni, infortunio V2, inizia qui) per analisi, caption, commento fissato e copertine.
Inizia qui: riquadro PALESTRA = video dell'atleta mandato da Manuel (`src_10dic/up3.mov`, muscle up zavorrato, ritaglio dall'alto per tenere la faccia sempre dentro), non Manuel.
Inizia qui: caption "Scrivimi ANALISI in DM per info sul coaching 📩" (stessa parola del video, decisione di Manuel).
Nuova chat editor dall'10/12 sera: punto di partenza `projects/stato_10dic.md` (stato, regole ribadite, prossimi video);
clip mandate in chat il 10/12 salvate in `assets/clip_10dic/`.
## Trazioni V2 (10/12/2026, `projects/trazioni_75_v2.py`, brief `projects/brief_editor_trazioni_v2.md`)
V1 nel trial: salti 49,5%, archiviato. V2 11,4 s a 1,1x: gara stretta su Manuel (giudice fuori), "HO SMESSO DI ANDARE A
CEDIMENTO" + "+75 KG" fisso fino a 3,05; parco 2021 in riquadro a destra con "3 TRAZIONI"; "La prima cosa che ho cambiato:"
(taglio 20,65, tolto "e' avere un metodo") + "non tirare sempre al cedimento, ma costruire la giusta programmazione" in
split con grafico (rosse alla linea CEDIMENTO che crollano / arancio sotto la linea che salgono, titolo "NON OGNI SERIE A
CEDIMENTO" 3 s); tagliate fasi e lacune; CTA dal 6° s; ponte = gara 12,0-12,55 (prima il giudice e' nell'angolo).
I brief della chat strategia stanno sul branch claude/festive-darwin-qzi04p: NON fare git pull (cancellerebbe gli
script), prendere solo i file nuovi con `git checkout origin/claude/festive-darwin-qzi04p -- <file>`.
## Reel solo testo "Non ti serve una scheda nuova" (14/12/2026, `projects/testo_scheda.py`, copertina `cover_20nov.py scheda`)
11,2 s, muto, stile "tempo in palestra" (testi centrati y 960 senza animazioni, parole chiave arancio), CTA piccola fissa
"SCRIVIMI ANALISI 📩" dal 6° s a y 290. IMG_9126 NON e' piu' su Drive (l'id 1Lohp_... e' un omonimo di un altro account:
un sentiero nella giungla): usato lo squat 180x4 (ripetizioni 1-2, 2,9-14,12, loop controllato a occhio: il confronto
automatico dei fotogrammi sbagliava per lo sfondo fermo).
Correzione Manuel 14/12 (vale per i reel solo testo): durata ~7 s; frasi brevi max 2 s, lunghe ~3 s (se non si fa in
tempo a leggere tutto si riguarda: va bene); MAX 2 RIGHE per scritta, sempre nella safe zone. V2 7,2 s: tolte le pause
in piedi con jump cut tra pose uguali, tolta la frase con ANALISI. 2a correzione (V3, 11,2 s): la prima scritta 3 s (in 2 s
non si leggeva), zoom lento 1,0->1,07 su "Ti serve finire" con stacco netto dopo, la CTA a voce/scritta NON si toglie
mai ("Ti dico se finirla o cambiarla: / scrivimi ANALISI 📩" alla fine), quindi video piu' lungo: si allunga quanto serve.
3a correzione (V4, 14/12): parola chiave SCHEDA nei commenti con la checklist (non ANALISI); "COMMENTA SCHEDA 📩" piccola
fissa in alto dal 6° s; testi come make_text_reel.py: blocchi grandi su riquadri bianchi (Inter Black, testo nero), parola
chiave su riquadro arancio, pop d'ingresso, nella parte alta MAI sulla faccia. Per liberare la fascia alta quando Manuel
e' in piedi l'inquadratura scende di 240 px (`shift_down`: fascia sfocata in alto sotto l'intestazione IG, piedi persi
sotto la caption). Grandezza dei blocchi adattata alla fascia libera (y 262-595 prima della CTA, 335-595 dopo).
La CTA lunga va divisa in due blocchi da 2 righe ("Commenta SCHEDA: / ti mando la checklist 📩" + "per capire se va /
FINITA o CAMBIATA").
4a correzione (V5, 14/12): fascia in alto NERA piena #0E1014 con bordo netto (niente sfocato); etichetta fissa
"COMMENTA SCHEDA 📩" in BASSO centrata (y 1480, x 300-780): nel feed il reel e' tagliato 4:5 (si vede y ~285-1635), in
alto si tagliava; a y 1400 in buca passava sul mento. Regola: etichette fisse dentro y 285-1635 e x < 900.
Ultima modifica (V6, 14/12): finale = UN SOLO blocco dal secondo 8 alla fine: "Commenta SCHEDA 📩" / "e scopri se va
FINITA o CAMBIATA" (stessa grafica dei blocchi grandi; esce a 52 px perche' la 2a riga e' lunga e deve stare in x 60-1020).
V7 (14/12): blocco finale unico dall'8° s con le due righe insieme: "Commenta SCHEDA: ti mando la checklist 📩" / "per
capire se va FINITA o CAMBIATA" (40 px: la 1a riga e' lunga; per un corpo piu' grande va accorciata).
V8 (14/12): blocco finale (CTA) anticipato da 8,0 a 7,2 s; la frase prima finisce prima (5,0-7,2).
## Reel trazioni "Ti allontani dalla sbarra" (14/12/2026, `projects/trazioni_traiettoria.py`)
Brief `projects/brief_editor_trazioni_traiettoria.md` (chat strategia). 19,8 s a 1,1x, split: sopra atleti A|B con C
arancio vs linea dritta, animazione due percorsi "PIU' STRADA", B "FERMO ALLA FRONTE", C/D "DA RIALZO", E; sotto Manuel
(scala 0,92, lati riempiti col bordo del fotogramma levigato in verticale: il replicate semplice fa strisce). Il brief
voleva la faccia a y 1000-1330: con questa inquadratura non si puo' senza tagliare il fondo -> CTA "LINK IN BIO: MANDAMI
LA TUA TRAZIONE" a y 1440-1500 (sul petto, sotto la barba). Hook dalla take 8,13 (in quella a 16,15 si sente "migliore").
"allontanarTI" (25,98) confermata da Manuel anche se l'ASR legge spesso "allontanati". Alzate a tempo reale (niente
rallenty, regola 27/11, anche se il brief diceva "rallentato").
V2 (correzioni Manuel 14/12, valgono anche dopo): niente Manuel nel gancio, subito gli atleti a tutto schermo (A|B a
tutta altezza); split solo dove serve (grafico, rialzo, link in bio); frase intera di un atleta a tutto schermo; chiusura
senza "Perche'?": l'ultima frase resta aperta ("Ti diro' se anche tu stai facendo...") con Manuel a tutto schermo e su
"stai facendo" ripartono le immagini del gancio, cosi' il loop la completa ("...quest'errore"). Nello split la testa
deve stare nella meta' bassa con la fronte intera, scala 1 (Manuel: niente fasce/linee ai lati, ne' accanto a lui ne'
nei video sopra: i B-roll riempiono il riquadro). CTA fissa SEMPRE nello stesso punto (y ~1450, strategia): nello split
cade sulla barba, sotto la bocca. Taglio "facendo" a 157,03: per trovare dove parte la parola dopo, decodificare con
l'ASR DA vari punti di inizio verso la fine (l'ASR che finisce sul taglio "inventa" la parola successiva). Finale
sostituito con IMG_9902 (ripresa nuova mandata in chat: la frase finisce pulita); prima traccia audio dei .mov nuovi
illeggibile (apac): rimuxare con la traccia AAC. 17,1 s.

## Regole 18/12/2026 (reel Elia e squat Michael Jackson, dettagli in `projects/stato_18dic.md`)
- Sottotitoli sempre dal primo fotogramma, anche se un brief dice il contrario.
- Voce a velocita' per frase (1,1-1,3x) in base alle sillabe/s: ritmo uniforme, niente parti lente.
- CTA "salvalo": riquadro arancio con segnalibro disegnato che si riempie con un tap (cerchio + rimbalzo + pop leggero).
- Niente fasce vuote: se il soggetto va alzato, ricostruire il pavimento con la sua texture. Etichette grandi (~55-60 px).

## Reel "Dividi l'anno" (18/12/2026, `projects/dividi_anno.py`, copertina `projects/cover_dividi_anno.py`)
Brief `projects/brief_editor_programmazione_anno.md` (sez. AGGIORNAMENTO). 17,3 s a 1,15x, parlato IMG_0042 (src_anno/).
Gancio panca 130 + "130 KG"; split con contatori SERIE/RIPETIZIONI/KG su trazioni IMG_7976 | dip IMG_6841 | squat IMG_7178
(IMG_9703/9705 del brief sono parlati); barra FATICA su IMG_9326; barra dell'anno sulla panca 130 sfocata; grafico
VOLUME/CARICO su GHD + plank (split) e invertito sulle trazioni +75; blocchi BASE sul dip IMG_7834; RIPAGATO sul dip +100;
SALVALO con segnalibro dalla frase 7; loop sulla discesa della panca 130. Video cestinati in Drive: si scaricano lo stesso.
Clip HLG (Manuel 18/12: "o non li usi o li sistemi come quello precedente con i colori"): hable npl=100 + colorbalance
+ eq (k.TONEMAP sovrascritto in dividi_anno.py), mai mobius. Copertina squat 230: "230 KG" abbassato a y 560 (Manuel).
V3 (18/12 sera, script dettato da Manuel, 27,6 s): gancio intero "guarda fino alla fine questo video" + pausa 0,25 s;
tutte le frasi tranne "aumenta il volume" e "suddividi... facendo"; "Quindi aumenti" (tra quindi e aumenti non c'e' pausa:
il taglio dava "menti"); velocita' 1,1x e 1,15-1,3x sulle frasi lente (sillabe/s, regola Manuel); pause tolte solo
sopra 0,2 s (frasi senza tagli interni = niente scatti sulla faccia). Barra dell'anno ACCUMULO / INTENSITA' / TEST
(Manuel: non BASE). FATICA che cresce in 3 tappe (accumulo 35%, affaticato 75%, continua a crescere 95%); FASE 1 =
GESTO TECNICO + CARICO MODERATO (squat 7178 + GHD); KG sul plank zavorrato; "FASE 2" staccato da VOLUME (Manuel: lo
copriva); RIPAGATO da "sara'" (~0,9 s); finale split con SALVALO + barra dell'anno su dip +100 sfocato.

## Reel "Il percorso di Francesco" (21/12/2026, `projects/francesco.py`, copertine `projects/cover_francesco.py`)
Brief `projects/brief_editor_francesco.md`. 18,9 s, tono NATURALE: dissolvenze 0,25 s tra i video (classe `Base`), due
animazioni lente (fiamma a goccia che si spegne in fumo su "fuoco di paglia", mattoncini sotto i piedi su "fondamenta";
barra MESE 1-4 TRAZIONI/DIP/TECNICA/FORZA + BASI SOLIDE sul dip). Parlato IMG_0110 girato a mano dal basso (faccia nella
meta' alta): split con MT 200; frase 6 a tutto schermo con zoom lento. Voce 1,1x, 1,15-1,25 sulle frasi lente, pause
sopra 0,2 s tolte. CTA in basso "COMMENTA BASI / TI MANDO IL PROGRAMMA PER INIZIARE" (Manuel 21/12; prima "I MIEI PRIMI 4 MESI") (y 1500-1620, sottotitoli a 1405 sopra);
SALVALO a sinistra a y 600 e "I CARICHI ARRIVERANNO" a destra (in alto c'erano sbarra, mani e testa). f5 a 34,3 ha un
disco alla cintura (non e' corpo libero). Copertine: 1 senza Manuel, 2 con Manuel scontornato (116,3), barra dei mesi sotto.
Correzioni 21/12: tolta "Non deve essere un fuoco di paglia" (e la fiamma): la frase parte da "Ma l'importante..." (62,68,
tagliare anche il "Ma" lascia un pezzo di vocale); pause tolte sopra 0,12 s e code con respiro accorciate (18,92 / 65,12 /
88,02 / 104,10 / 118,10): 15,9 s. ATTENZIONE: le sibilanti ("pa-SSione") e le code delle parole sembrano respiri al
rilevatore a soffio: verificare con l'ASR prima di tagliare. Copertine rifatte (Manuel: "brutte"): 3 opzioni A/B/C con
foto schiarite (trazione f5 18,7 al posto del muscle up che non c'e', dip f3 7,6), titolo "IL PERCORSO DI / FRANCESCO /
COME GESTIRE / UN RAGAZZO GIOVANE", disegno BASI (mattoncini + base arancio); C con Manuel che sorride (parlato 56,5).
V2 (21/12, brief "Insight V1 e V2"): `projects/francesco_v2.py` + copertina NUOVA `projects/cover_francesco_v2.py` (f5 34,6 mento
sopra la sbarra, "IL PERCORSO DI FRANCESCO" / "4 MESI" / "DI BASI" + mattoncini). 10,5 s a 1,1x: f5 stretto (zoom 1,5) con
"4 MESI / DI BASI" fisso sui fianchi -> elastico f4 27,55 -> fiamma grande che si spegne + mattoncini grandi su f1 scurito
-> Manuel stretto sul viso (zoom 1,3 c 540,936, tagli netti, dal 5,5 s) -> f5 fino al mento sopra la sbarra -> ponte -> loop.
Tolte le code con respiro dopo "arriveranno" (116,30) e "belle" (117,84). CTA e SALVALO piu' grandi (CTA 3 righe y 1432-1628).

## Reel "97,5 kg di dip a 70 kg" (Nico, 22/12/2026, `projects/nico_dip.py`, copertina `projects/cover_nico_dip.py`)
Brief `projects/brief_editor_gara_nico_elia.md` sez. 1, tagli di Manuel. 25 s a 1,1x (1,15-1,25 sulle frasi lente): con tutti
i tagli indicati non si scende sotto ~24 s (Manuel parla gia' veloce). Video in `src_nico/` (id nel brief). Il video della
prova a 87 non c'e': nel finale solo la colonna 87 -> 95 -> 97,5 sopra la prova a 97,5. CTA chiusa a 78,16 ("per" parte a
~78,12; l'ASR sul taglio inventa "per aggiungere": decodificare DA piu' punti per trovare il confine).
Correzione Manuel 22/12: il dip con la felpa nera (dip_old_bene) e' gia' pesante, non e' quello iniziale: la maglia viola
(dip_old_sgranato) resta da "Un anno e mezzo fa" fino a "carichi leggeri", con linea spalla-gomito-mano + freccia sul
gomito (GOMITI APERTI) e archi sulla spalla (SPALLE INSTABILI); la felpa nera solo su "lavorando sulla tecnica".
Manuel: le animazioni cosi' "tengono molto incollato"; usare sempre tutti i video che manda.
Correzioni Manuel 22/12 (2a): maglia viola in SPLIT (Nico sopra, ritaglio da y 340 cosi' e' basso e si vede il dip; Manuel
sotto a labiale, sottotitoli a y 840 sul bordo della meta' alta); linea sulla COLONNA che da verde diventa rossa e si
inarca quando si apre a livello addome (`SPINE`); su "fermi" fermo immagine 0,5 s in buca (shot live=0 + zoom 1->1,04 =
fluido); su "raramente un terzo" Manuel a tutto schermo con la settimana che sale sopra la testa PRIMA dello stacco
(etichette in riga, mai sopra le caselle o il viso); su "Commenta DIP" Manuel a tutto schermo ~1,3 s, poi 97,5 e loop.
Manuel chiede sempre un check di fluidita' audio e video: differenze fotogramma per fotogramma (flash, scatti) + ASR.
Panca (Manuel 22/12): 0,5 s in piu', mai braccia tese ferme: tocco sulla board (10,4) e ripartenza, poi l'ultima rep faticata con lo spotter (26,3 -> chiusura ~27,8).
Loop (Manuel 22/12): la CTA finisce con "che abbiamo usato per raggiungere" (fino a 79,02) e il reel riparte su "97 kg di dip" (il brief diceva di toglierlo: era il ponte). Nel finale il 97,5 della colonna si trasforma nel "+97,5 KG" dell'apertura, la CTA sfuma, sottotitoli a y 1270 anche nel gancio: loop senza salti.

## Reel "Nico muscle up: la scelta" (22/12/2026, `projects/nico_mu.py`, copertina `projects/cover_nico_mu.py`)
Brief sez. 2, 23,5 s. Apre su 28 KG (gara vecchia, tirata), 25 KG + NULLO rosso, stacchi DIP/SQUAT, PUNTO FORTE sul muscle up
a 20, FREQUENZA (3 barre -> 1) + riquadri GESTO DA GARA COMPLETO + TRAZIONE MODALITA' MU sul muscle up dal box, TOTALE che
sale a 360 KG + RECORD sullo squat 180, Manuel a tutto schermo sulla domanda, "TUTTO o SCEGLIERE?" fisso da ~8 s, finale
sulla prova nulla. False partenze tolte: "ripeto" (frase 1 da 8,48) e "Tu avessi s... ripeto" (domanda da 73,71).
Registrazioni dello schermo della diretta: 60 fps con dentro 25 fps -> scatti; in `prepare()` mpdecimate (tiene i tempi)
+ fps=30 = cadenza regolare. TOTALE 360 letto dal banner dello squat (350 -> 360).
Correzioni Manuel 22/12 (muscle up): su "L'avevamo messo in conto... concentrare" SPLIT (sopra la prova nulla in gara,
sotto Manuel a labiale), poi dip SOLO su "piu' sul dip" e squat SOLO su "e sullo squat" (mai dip-squat-dip a caso); su
"abbassando la frequenza, mantenendo un gesto da gara completo" il muscle up completo da dietro (mu_all1 1,0, intero) e POI la trazione modalita' MU dalla tirata al tocco della sbarra (mu_all2 1,9: tira a 2,0, petto alla sbarra ~2,85; la rep a 4-5 s e' lui che scende): niente alternanza; finale riordinato: "Nel prossimo
reel spieghero'..." a 1,2x con zoom sull'errore + cerchio rosso tratteggiato + NULLO / PERCHE'?, poi la domanda (Manuel
a tutto schermo) e su "Scrivilo nei commenti" la gara vecchia che arriva al primo fotogramma (28 KG rientra con pop,
CTA sfuma): loop. Regola generale: ogni alzata nominata deve comparire esattamente sulla sua parola.

## Reel "Nico muscle up: l'errore" (23/12/2026, `projects/nico_err.py`, copertina `projects/cover_nico_err.py`)
Brief sez. 3, 16,4 s (1,15-1,2x: con tutti i tagli non si scende a 15). Prova nulla `src_nico_err/v_nullo_a25.mp4` (ritaglio di
v_nullo_a a 25 fps VERI: il rallenty minterpolate sul file a 30 fps con doppi faceva scatti) al rallentatore 0,45x dal primo
fotogramma con NULLO, cerchi arancio su spalle e bacino (tracce `SH`/`HP` misurate ogni 0,2 s), traccia rossa del bacino
"OSCILLAZIONE TROPPO AMPIA", fermo 0,5 s sulla tirata (3,98: gomiti che piegano con le gambe avanti) su "anticipato" con
cerchio sul gomito + verticale della sbarra; gara vecchia 33,0 "TIRATA GIUSTA"; elastico 14,9 TRAZIONE MODALITA' MU ->
OVERLOADING -> TIRA DI PIU'; split sinistra|destra TROPPO PRESTO / AL MOMENTO GIUSTO + SALVALO col segnalibro; CTA fissa
"COMMENTA MUSCLE UP 📩 / TI MANDO I 2 ESERCIZI" (y 1418) da "Se il tuo muscle up"; Manuel in camera su "Commenta"; finale
sulla prova nulla che scivola giu' e resta appesa (6,55) con NULLO = primo fotogramma (loop).
Correzioni Manuel 23/12: su "Trazioni modalita' muscle up" la trazione al petto di mu_all2 (1,6: salto, tirata, petto alla
sbarra a fine frase), su "loop in overloading" l'elastico (15,4); nello split la prova nulla arriva fino al fallimento
(3,4 a 0,67x: scivola giu' dalla sbarra prima dello stacco); il finale finisce SEMPRE sui fotogrammi subito prima del
primo (END_SS = NU_SS - durata x 0,45, stesso rallenty): loop continuo, vale per tutti i reel di Nico.
Copertina V2 (Manuel: "falla meglio, con qualche dettaglio tecnico, che viene voglia"): fotogramma dell'errore (3,8) con
l'analisi a linee (traccia rossa del bacino, verticale della sbarra, linea del corpo con angolo, cerchio sul bacino, ?,
NULLO) e titolo in alto sul muro libero (y 345/470).

## Reel "97,5 kg di dip" V2 (Nico, 24/12/2026, `projects/nico_dip_v2.py`, copertina `projects/cover_nico_dip_v2.py`)
Stesso parlato/audio del V1 (importa `nico_dip.py`), montaggio nuovo: primo fotogramma = split PRIMA (maglia viola) |
+97,5 KG (gara) con contatore 87 -> 95 -> 97,5; maglia viola a TUTTO SCHERMO (zoom 1,18) con linee grandi su gomiti,
spalle e colonna; fermi come V1; sul loop scheda SALVALO ferma 2 s (TI PIANTI IN BUCA? -> FERMO IN BUCA / NON CHIUDI? ->
LOOP IN OVERLOADING); settimana = 3 blocchi grandi sopra il dip a 95; panca -> TRANSFER -> SCARICO -> GARA; CTA con Manuel
SOLO nel riquadro in alto a sinistra (labiale, fotogrammi estratti a ogni t) sopra le prove con spunta verde (87 e 95
sulla prova a 95: il video a 87 non c'e'), "COMMENTA DIP" dal 6° s, ultimi 0,35 s = lo split d'apertura (loop).
Regola V2 di Manuel: un elemento nuovo ogni 4-5 s e Manuel MAI a tutto schermo. Il V1 resta `out/nico_dip/nico_dip.mp4`.
Correzione Manuel 24/12: fermo SUBITO (solo la ripetizione col fermo: arriva in buca a T5+0,8 e si blocca 0,5 s), poi il
loop in overloading prima e piu' lungo (6,6: buca 7,0, chiusura 8,0), e la scheda SALVALO sopra il loop che continua.
Ritocchi Manuel 24/12 ai muscle up di Nico (regola: Manuel MAI a tutto schermo nei reel di Nico): `projects/pip.py` =
riquadro piccolo con labiale a tempo (un fotogramma del parlato estratto per ogni t). nico_err: lo split TROPPO PRESTO /
AL MOMENTO GIUSTO continua fino alla prova nulla finale e Manuel e' nel riquadro al centro (370-710, 400-815) su
"Commenta MUSCLE UP". nico_mu: "L'avevamo messo in conto..." sulla prova nulla a tutto schermo (niente split); ordine
finale invertito: domanda sopra lo squat 180 con TOTALE 360 RECORD (spostato a destra) e Manuel nel riquadro in alto a
sinistra, poi "Nel prossimo reel..." sulla prova nulla con cerchio + NULLO / PERCHE'?, ultimi 0,45 s sulla gara vecchia
che arriva al primo fotogramma (28 KG): loop.

## Reel "Elia 145 kg" e "Road to 200" (30/12/2026, `projects/elia_squat.py`, `projects/road_200.py`, copertine `projects/cover_elia_road.py`)
Brief `projects/brief_editor_elia_road200.md`. Sorgenti in `src_30dic/` (id nel brief: v1 good morning, v2 box squat, v3 Elia nuovo,
v4 Nico inizio, v6 Elia vecchio, elia145, sq180, p_elia, p_road). Elia 14,6 s, Road 15,5 s, 1,1x, sottotitoli su UNA riga a y 1265 sopra la
CTA fissa (y 1400, da 5,0 s Elia / 3,7 s Road). Loop: si apre sulla risalita dalla buca e si chiude sulla discesa che ci arriva; il numero
rientra negli ultimi 0,2 s. Elia: X rosse RACK / ARIA / PIEDI A TERRA con linea bianca al punto del corpo -> spunte arancio + traiettoria
del bilanciere. Road: Nico all'inizio (256x480) solo in riquadro 490 px, barra 130-180-200, BUSTO VERTICALE, GRIND QUASI ZERO.
Nota tecnica: nei contact sheet con `fps=N` basso i fotogrammi sono ~mezzo intervallo piu' avanti del tempo scritto: tenerne conto nelle tracce.
V2 (30/12, Manuel; "mi piace molto come l'hai editato quello di Nico"): stacchi tra piu' squat diversi quando si parla del passato (v4 |
v5 di Nico, sempre in riquadro, v5 schiarito gamma 1,35), core = landmine twist (`new_a.mov`, IMG_2953) con LANDMINE TWIST; Elia: squat
completo `new_b.mp4` (stacco frettoloso 23,1-24,5 su RACK, discesa 32,0 su ARIA) alternato a v6 (PIEDI A TERRA); traiettoria SOLO dalla
buca alla risalita (v3 13,4-15,7, misurata fotogramma per fotogramma con cv2), mai anche in discesa: scendendo non e' dritta.
V3 Road (30/12; Elia V2 approvato): NIENTE avanti e indietro tra i due squat vecchi. Split = solo v4 (da dietro), riquadro della spiegazione =
solo v5 (di lato), una ripetizione intera con la buca su "verticale" e la risalita su "pochissimo grindabile". Il margine deve capirsi:
"130 KG" | "180 KG" grandi nello split, numeri grandi e "+50 KG" sulla barra.
V4 Road (30/12): riquadro v5 = SOLO risalite (2a e 3a ripetizione, 25,42 e 33,48; nello split v4 = discesa), good morning = solo concentrica
(v1 15,05), box squat intero (`BOX_CUTS`: scende, tocca, va indietro, spinge fino a gambe tese; ~1,2x, 1,7x da seduto) che copre anche
"e tanto lavoro", landmine twist = una ripetizione su "sul core. Secondo te", gara da "ci arriva". Etichette allineate a destra (non
coprono il bilanciere); inquadratura del box alzata di 180 px con pavimento allungato (`box_pre`). Numeri 130/180 a 98 (118 era troppo).
Regola: un esercizio va fatto vedere nella fase che conta e fino in fondo, mai tagliato a meta'.
V5 Road (30/12): nel riquadro v5 UNA sola ripetizione (31,5-36,65 a 1,2x): scende sulla prima frase, buca a ~6,8 s, risale su "estremamente
verticale e pochissimo grindabile" e finisce a gambe tese sullo stacco. Mai due risalite di fila dello stesso esercizio.
V6 Road (30/12): box squat 0,5 s in meno, parte gia' seduto indietro (v2 13,60-15,45, tempo reale: torna avanti e spinge); il tempo va al
landmine twist, da "lavoro sul core" a "Secondo te" (1,5 s a 1,12x, una ripetizione da un lato all'altro).

## Reel dip "Hai fastidio alla spalla?" (30/12/2026, esce il 4/1, `projects/dip_spalla.py`, copertina `projects/cover_dip_spalla.py`)
Brief `projects/brief_editor_dip_spalla.md`. 15,9 s a 1,15x (il brief stimava 19-20: tolte le pause resta questo). Sorgenti in
`src_dipspalla/` (id nel brief). Gancio IMG_0218 2a ripetizione, inquadratura 1,7x sul tricipite, cerchio sulla spalla in buca; fermo
~1 s in buca con tratteggio all'altezza del gomito + linea gomito-spalla + freccia; SALVALO in alto 7,1-8,9 s; CTA fissa da 8 s. La
routine ha le scritte bruciate a y ~585 (su 960): riquadro quadrato ritagliato sopra; il dip coi piedi in assistenza NON si puo' usare
(scritte sul corpo). Loop: chiude sull'inizio della stessa discesa del gancio.
V2 (30/12, Manuel): su "gestendo le progressioni e variando gli stimoli" dip con elastico in riquadro a sinistra (come lo squat di Nico) e a
destra l'elenco di quello che dice: PROGRESSIONI con barre che salgono, STIMOLI con onda + FERMO IN BUCA / ELASTICO. Mobilita' anticipata a
"ci arrivi senza farti male" (3,9 s, al posto della ripetizione con la spunta): 1 elastico dall'alto, 2 dip con piedi a terra (37 s), 3
allungamento a terra (41,6 s, gia' senza scritte). Scritte bruciate sul dip tolte con `projects/pulisci_routine.py` (sfondo pulito dagli
altri momenti + busto dal fotogramma senza scritte): valido solo fino a 37,8 s, dopo coprono il viso.
V3 (30/12, Manuel): allarme sul gancio (`allarme()`): lampeggiante rosso in alto a sinistra con luce che gira, bordi rossi che pulsano ogni
0,6 s, spalla che si accende, "FASTIDIO / ALLA SPALLA", sirena leggera a due toni (`sfx/allarme.wav`, vol 0,095: a 0,15 copriva un po' la voce, a 0,07 era poca; il rosso intorno gli piace). Loop parlato: Manuel aveva
registrato "E se..." a 79,65-80,22 -> ultima frase "commenta SPALLA. E se..." che il gancio completa; l'allarme rientra su "E se".
Cercare sempre nel parlato, dopo la CTA, la frase-ponte per il loop.
Copertina V2 (30/12): stessa scena con lampeggiante al centro sopra la spalla e rosso ai bordi, piu' leggero che nel video (richiesta di Manuel).
