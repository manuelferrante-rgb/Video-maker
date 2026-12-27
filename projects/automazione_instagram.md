# Analisi automatica di Instagram: cosa si puo' fare e come (04/12/2026)

Obiettivo di Manuel: non mandare piu' a mano video di insight e DM; sapere da quale reel arriva ogni DM; analisi
continua di reel, storie, competitor, trend e domande del pubblico. Registrazione e pubblicazione restano a lui.

## Cosa permette Meta (API ufficiale, gratis)
Con l'account professionale + un'app Meta for Developers (prodotto "Instagram API") e un token:
- Reel propri: views, persone raggiunte, tempo medio di visione, like, commenti, salvataggi, condivisioni, follow
  e visite al profilo dal reel (alcuni dati dello schermo insight, come la curva di visione o i salti, potrebbero non
  esserci: si verifica al primo collegamento).
- Account: follower giorno per giorno, visite al profilo, click al link, pubblico (eta', paese, genere).
- Storie: risposte, uscite, avanti/indietro, ma SOLO mentre la storia e' attiva (24 ore): serve un controllo automatico
  ogni giorno.
- Commenti: lettura (e risposta, se si vuole).
- DM: lettura delle conversazioni (Messaging API). Si contano i messaggi con le parole chiave (ANALISI, STREET, PANCA)
  e si collegano al reel di quel giorno.
- Competitor: per gli account professionali pubblici (Business Discovery) si leggono post, caption, data, like e
  commenti. NON le views e i salti: per quelli servono gli screenshot o uno strumento a pagamento.
- Pubblicazione dei reel: possibile, ma Manuel preferisce farla lui.
Cosa NON si puo': entrare nell'app al posto suo, leggere i commenti sui profili dei competitor, le risposte agli sticker
domanda delle storie in modo affidabile.

## Strumenti a pagamento utili (facoltativi)
- ManyChat (partner ufficiale Meta): risposta automatica immediata a chi scrive o commenta una parola chiave
  ("ANALISI" -> "Mandami il video di lato della tua alzata") e un'etichetta con la fonte. Piano gratuito per iniziare,
  Pro intorno ai 15 $/mese. Risolve "da quale reel arriva il DM" e risponde anche quando Manuel si allena.
- Metricool / Iconosquare: statistiche e confronto con competitor gia' pronti (10-30 EUR/mese). Utili solo se non
  bastano i dati dell'API.

## Piano
1. Fase 1 (gratis, 20-30 minuti di Manuel): creare l'app Meta, collegare l'account, generare il token. Il token si
   salva nel modulo sicuro dell'ambiente (MAI in chat). Si abilitano gli host graph.instagram.com / graph.facebook.com.
2. Fase 2: script in `projects/` che scarica i dati e un controllo automatico ogni giorno (storie e DM delle 24 ore),
   con un report settimanale: reel migliori e peggiori, punti di rottura, DM per parola chiave e per reel, follow,
   domande ricorrenti nei DM e nei commenti, cosa pubblicano i competitor che funziona.
3. Fase 3 (facoltativa): ManyChat per le risposte automatiche alle parole chiave.
Privacy: dai DM si salvano solo conteggi e sintesi (parola chiave, data, reel collegato, livello e obiettivo), non le
conversazioni intere, e niente dati personali nel repository.

## Da chiedere a Manuel
- Ok alla fase 1 (serve il suo computer per creare l'app Meta e un account Facebook collegato).
- Lista dei competitor da seguire (3-6 profili).

## Decisioni di Manuel (04/12)
- Account professionale: si' (ha dashboard e insight). ManyChat / automazione DM: NON serve per ora (pochi messaggi).
- Competitor: li manda lui, uso leggero (spunti), non un focus.
- Via libera alla fase 1: app Meta con "Instagram API con login Instagram" (niente pagina Facebook), permessi
  instagram_business_basic + instagram_business_manage_insights (+ manage_comments, manage_messages facoltativi),
  modalita' sviluppo (account suo, niente revisione), token di lunga durata salvato col modulo sicuro dell'ambiente
  per graph.instagram.com; rinnovo automatico prima dei 60 giorni.

## Cambio di strada (04/12, dopo la richiesta sui competitor)
Per competitor (Business Discovery) e reel virali per hashtag (Hashtag Search: post piu' popolari, max 30 hashtag a
settimana) serve l'API con LOGIN FACEBOOK (pagina Facebook collegata all'account Instagram, probabilmente gia' esiste
per le inserzioni), non quella con login Instagram. Vantaggio: il token della pagina ottenuto da un token utente di
lunga durata non scade (niente rinnovi). Permessi: instagram_basic, instagram_manage_insights,
instagram_manage_comments, instagram_manage_messages, pages_show_list, pages_read_engagement, business_management.
Commenti e messaggi ACCESI (Manuel vuole analizzarli), solo lettura.
Competitor e hashtag: si leggono like e commenti, quasi certamente NON le views (da verificare); i "virali" si trovano
come post che fanno molte volte la media del loro account, e come post top degli hashtag di nicchia
(#streetlifting #powerlifting #forza #calisthenics ...). Le views dei singoli reel: screenshot di Manuel quando servono.

## COLLEGATO (05/12/2026)
App Meta "MF analisi" (ID 1516082753815974, modalita' sviluppo, tipo Azienda, prodotto Instagram con login Facebook).
Token della PAGINA "Manuel Ferrante" (ID 1266592886533986), tipo Page, scadenza Mai, salvato come network secret
dell'ambiente Default per graph.facebook.com (il proxy lo inietta: niente token nei file). IG business id 17841407217344768.
Funziona: profilo (follower 1.870), elenco reel, insight per reel (views, reach, saved, shares, likes, comments,
total_interactions, ig_reels_avg_watch_time), follower_count giornaliero, conversazioni DM, business_discovery (competitor).
NON per reel: profile_visits e follows (solo a livello account), salti e curva di visione (servono gli screenshot).
Account pubblicitari: non leggibili col token della pagina (servirebbe il token utente con ads_read, scade in 60 gg).
Script: `projects/ig_api.py` (ultimi reel in tabella; funzione competitor(username)).

## Pubblicazione via API (27/12, DA FARE da Manuel dal computer)
Verificato: il token attuale NON ha instagram_content_publish (errore #10). Like ai commenti e follow NON esistono
nell'API ufficiale. Passi: Graph API Explorer, app "MF analisi", permessi attuali + instagram_content_publish ->
genera token -> Access Token Debugger "Estendi" -> GET me/accounts -> access_token della pagina Manuel Ferrante ->
salvarlo con il modulo sicuro (request_credential, host graph.facebook.com), MAI in chat.
Dopo: verificare se l'API pubblica i trial reel; la musica della libreria IG non si aggiunge via API; collaborators ok.
Aggiunta 27/12 (Manuel): anche le ADS nei report. Serve ads_read, che il token della pagina non copre. Soluzione
consigliata: UN token di UTENTE DI SISTEMA (business.facebook.com -> Impostazioni -> Utenti di sistema, ruolo admin,
risorse assegnate: app MF analisi, pagina, account Instagram, account pubblicitario), scadenza "Mai", permessi:
instagram_basic, instagram_manage_insights, instagram_manage_comments, instagram_manage_messages,
instagram_content_publish, pages_show_list, pages_read_engagement, business_management, ads_read.
Un solo token per graph.facebook.com (il proxy ne inietta uno per host) che copre IG, pubblicazione e ads, senza scadenza.
Decisione 27/12 (Manuel): nel token anche ads_management. Regola per le ads via API: le campagne si creano SEMPRE in
stato PAUSA (status PAUSED), Manuel le controlla in Gestione inserzioni e le attiva lui; budget e attivazione solo con
il suo ok. Carta collegata all'account pubblicitario (27/12). Manuel puo' anche gestirle da solo.
