# Stato al 18/12/2026: passaggio alla nuova chat editor

Branch di lavoro: `claude/cool-brown-fv04ht` (commit e push qui, niente PR). Leggi prima `CLAUDE.md`, poi questo file
(e se serve `stato_17dic.md` / `stato_14dic.md`). Brief della strategia su `claude/festive-darwin-qzi04p`: solo
`git fetch origin claude/festive-darwin-qzi04p && git checkout origin/claude/festive-darwin-qzi04p -- <file>`, MAI pull/merge.

## Fatto dal 17/12 al 18/12
| Reel | Script | Durata | Stato |
|---|---|---|---|
| Elia "180 kg di stacco: ecco perche' non sono saliti" | `elia_stacco.py`, copertina `cover_elia_stacco.py` | 18,9 s | consegnato con titolo SALVALO + segnalibro, CTA "COMMENTA STACCO: TI MANDO LE 2 VARIANTI" |
| Squat "230 kg / Michael Jackson" | `squat_jackson.py`, copertina `cover_squat_jackson.py` | 15,2 s | V2 corretta consegnata 18/12 (in attesa di ok); copertina con IMG_7178 consegnata |
| Addome V4 | `addome_v4.py` | 8,5 s | approvato 17/12 (copertina/caption da fare se le chiede) |

## Elia (versione finale)
Sorgenti in `src_elia/` (Drive): parlato IMG_9944 (id 1lHkq9fpL9cKYgEOQ7VvcJcDZnrM1aIlm), gara "Gara PL Elia"
(1dMMjRHugELbUdkhTkDe4_2pDbU_hC7ek): IMG_6528 = 180 nullo (id 1Ov1SkfYSEk8Bss4GU9WyQFVOyZufu8IW), allenamento SR_1/2/3
(id 1PnxUUNyZNmmR4hjiaLeLHDKzTWmFoNGm / 14g2rrppBkHL6V7_3j_EkG1kXXjHQQ4vB / 1bdDVdVyoPdeqInsF9pHFa24nbjT8GQyR).
Gancio gara a tempo reale con 180 KG -> split SR_3 "non e' la forza" -> fermo 6528 14,6 con linee tibia/bilanciere ->
SR_1 con linea della spalla tracciata + freccia -> animazione baricentro -> fermo in incastro (split) -> rialzo +
elastico (elastico sotto i piedi e sopra il bilanciere) -> ponte sulla gara (loop). Tolta "Adesso sappiamo come
risolverlo", tolto "E con l'elastico" ripetuto; velocita' per frase (1,1 fino a "slitta in avanti", poi 1,2-1,25).
Dal fermo alla fine titolo arancio in alto "SALVALO: TI SERVIRA' AL PROSSIMO STACCO" con segnalibro (tap che lo riempie,
ripetuto 1,5 s prima della fine), sparisce sul ponte. Collab: @elia__teot.

## Squat Michael Jackson (V2 corretta 18/12)
Sorgenti in `src_squat/`: parlato IMG_9945 (id 1awOayctcvtpIVl8DJIzRSzeoZ7Vx7UjD), Drive "nuova": IMG_4930 gara 230
(id 1nkIZ6J7oCzatQd4VM_y5XjHlxHNJIaPK), IMG_7646 squat di lato (id 1HbkHCobf6Ct7WW7-0OLfPXQdKzN3CqG3, frase 2),
IMG_7178 squat di lato con il piede ben visibile (id 1eTUvxQ8f5vcClfToD3nTrgak-Uhn-6ta: setup 0-5,3, buca ~6,7).
Voce a velocita' per frase (1,12-1,28x, la piu' lenta "troppo verticale"). Gancio gara zoom 2,2 con 230 KG + sottotitoli
dal primo fotogramma; split 1 s: sagoma disegnata (cappello, piedi uniti) che ruota sui piedi fino a 37 gradi (pannello
sinistro 620 px) | setup IMG_7178 5,2 s con testa intera (460 px), linea arancio su entrambi (su Manuel la sua vera,
piede -> bilanciere ~8 gradi: detto a Manuel, aspetta la sua scelta se vuole angoli identici); frasi 3-5 su IMG_7178
(setup 0,8x poi discesa reale), piede portato a y 1330 con il pavimento ricostruito sotto (texture della gomma,
`floor_ext`), pallino grigio sul tallone che pulsa -> va avanti -> mappa arancio; etichette 70-76 px; frase 6 split con
risalita e frecce PESO A TERRA; dall'ultima frase tecnica titolo SALVALO in alto con segnalibro; niente COMMENTA a schermo.

## Regole emerse (oltre a CLAUDE.md)
- Sottotitoli SEMPRE dal primo fotogramma, anche se il brief dice il contrario (Manuel 18/12).
- Velocita' della voce per frase: misurare le sillabe/s e accelerare le frasi lente (1,1-1,3x) per un ritmo uniforme.
- CTA "salvalo" dinamica: riquadro arancio con segnalibro disegnato che entra vuoto, tap (cerchio bianco + rimbalzo) e
  si riempie, pop/click leggeri.
- Niente fasce vuote/scure: se il soggetto e' sul bordo basso e va alzato, ricostruire il pavimento con la sua texture.
- Etichette grandi (~55-60 px di altezza lettera), lontane da piedi e linee.
- Copertine: Manuel le vuole (rifarle quando cambia il video).

## Prossimi video
- Panca "150 kg: la spinta parte dai piedi"; "Il ritorno #1" dopo l'infortunio; GoodLift appena l'app e' pronta.
- Report settimanale automatico il lunedi' alle 9:13.
