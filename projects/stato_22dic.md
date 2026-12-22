# Stato al 22/12/2026 (passaggio alla nuova chat editor)

Branch di lavoro: `claude/cool-brown-fv04ht` (commit e push li', niente PR). Brief della strategia sul branch
`claude/festive-darwin-qzi04p`: solo `git checkout origin/claude/festive-darwin-qzi04p -- <file>`, mai pull/merge.

## Reel fatti dal 18/12

| Reel | Script | Durata | Stato |
|---|---|---|---|
| Dividi l'anno V3 (A/B) | `dividi_anno.py` (VER=A/B), copertine `cover_dividi_anno.py`, `cover_dividi_anno_2.py` | 27,6 s | B approvato ("Bello il B ok") |
| Copertina squat 230 | `cover_squat_jackson.py` ("230 KG" a y 560) | - | consegnata |
| Il percorso di Francesco V1 | `francesco.py`, copertine `cover_francesco.py` (A/B/C, scelta A) | 15,6 s | pubblicato trial 21/12: 272 views, salti 47,8% |
| Il percorso di Francesco V2 | `francesco_v2.py`, copertina `cover_francesco_v2.py` | 10,5 s | consegnato 21/12, in attesa di riscontro |

## Francesco V2 (ultimo reel): dettagli per rimontarlo
- Sorgenti in `src_francesco/` (gitignored). Drive cartella "Il percorso di Francesco" `1qf5DrSWGq-vAC53_BitJcAOELDluPncX`:
  IMG_0110.MOV parlato `1jBb_zHwPKyfEQ4S1kk_sTn5210UPZCrX`; f1 `1fBbpuQXvWuMpJiuCftPVzst3F3xjs0kQ` (appeso);
  f2 `1jrOXvyfZxT2nWS_CaXqbABuw0d7ypmnS` (elastico); f3 `1vJwtcxIYO1Ix8kEqg12K64U0OUgpEhaK` (dip);
  f4 `1z320yPSlLKPxaguidT-bw_tgY4v-NRe_` (elastico); f5 `1oNBd1FMLpJKR_ygv8UaAiD5VUn8BCpKz` (trazioni corpo libero).
  Rinominare i file scaricati f1..f5.mp4. Trascrizione: `out/francesco/tr_0110.json` (rigenerabile con trascrivi_blocchi.py).
- Voce 1,1x, min_gap 0,12: 85,25-88,02 "Ci siamo presi 4 mesi per costruire delle basi solide" | 40,72-42,55 "Non
  partiamo subito a mille" | 60,85-62,62 "Non deve essere un fuoco di paglia" | 101,55-104,10 "Il mio compito adesso e'
  preservare questa passione" | 115,05-116,30 + 116,58-117,84 "I carichi arriveranno, ne vedremo delle belle".
- Immagini: f5 23,55 zoom 1,5 c (580,720) + "4 MESI / DI BASI" fisso (y 1105/1222); f4 27,55 zoom 1,35-1,4; fiamma
  grande (s 2,1) + 5 mattoncini grandi su f1 7,6 sfocato e scurito; Manuel zoom 1,3 c (540,936) dal 5,5 s, tagli netti;
  f5 fino al mento sopra la sbarra (34,45) -> ponte f5 23,2-23,55 -> loop. CTA "COMMENTA BASI / TI MANDO IL PROGRAMMA /
  PER INIZIARE" dalla frase 4 (y 1530), SALVALO grande sulla frase 5 (y 1130). -14 LUFS.
- Copertina V2: f5 34,6 schiarito, "IL PERCORSO DI FRANCESCO" / "4 MESI" / "DI BASI" + mattoncini, anteprima griglia.

## Regole emerse (gia' in CLAUDE.md)
- Clip HLG: hable npl=100 + colorbalance + eq, mai mobius (o non usarle).
- Velocita' 1,1x base, 1,15-1,3x sulle frasi lente (sillabe/s); pause sopra 0,12-0,2 s e code con respiro tolte.
- Le sibilanti e le code delle parole sembrano respiri al rilevatore: verificare con l'ASR prima di tagliare.
- Rimontaggi: copertina NUOVA e apertura diversa (Instagram segnala i rimontaggi troppo simili).
- Niente dissolvenze sul volto; testi mai su teste/sbarra; CTA e SALVALO grandi.

## Da fare / prossimi
- Riscontro di Manuel su Francesco V2 (salti dopo ~24 ore).
- Offerto: PDF del programma BASI per chi commenta (serve il contenuto da Manuel).
- In lista (CLAUDE.md): reel GoodLift (quando l'app e' pronta), panca piedi sulla bilancia, recupero tra le serie
  (serve il dato reale), "Questo e' streetlifting" in fondo.
