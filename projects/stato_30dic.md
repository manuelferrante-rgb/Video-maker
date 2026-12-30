# Stato editor reel - 30/12/2026

Branch di lavoro: `claude/cool-brown-fv04ht` (commit e push li', niente PR).

## Reel fatti dal 22/12 (dopo `stato_22dic.md`)

| Reel | Script | Durata | Stato |
|---|---|---|---|
| 97,5 kg di dip a 70 kg (Nico) V1 | `nico_dip.py`, copertina `cover_nico_dip.py` | 25,8 s | approvato e pubblicato |
| Dip Nico V2 (stesso audio, montaggio nuovo) | `nico_dip_v2.py`, copertina `cover_nico_dip_v2.py` | 25,8 s | consegnato con l'ultima correzione (fermo subito + loop prima) |
| Nico muscle up "la scelta" | `nico_mu.py`, copertina `cover_nico_mu.py` | 23,3 s | consegnato dopo i ritocchi del 24/12 |
| Nico muscle up "l'errore" | `nico_err.py`, copertina `cover_nico_err.py` (V2 con analisi a linee) | 16,4 s | consegnato dopo i ritocchi del 24/12 |

Sorgenti (gitignored, da riscaricare da Drive se servono): id in `projects/brief_editor_gara_nico_elia.md`
(sezione "B-roll identificati"). `src_nico/` (dip), `src_nico_mu/` (muscle up, registrazioni diretta ritagliate in
`prepare()` di `nico_mu.py`), `src_nico_err/` (parlato IMG_0142 id 1NsJs80zDkLHuYXXOLlshYjezYdpkCX9_, `v_nullo_a25.mp4`
= mu_nullo_a ritagliato 596:1060:722:0 con mpdecimate,fps=25, elastico 1MbCbqY1OBxW2XC5k7HYplSl1Uvf0BOOd).

## Ultimi reel: dettagli per rimontare
- **nico_err.py**: prova nulla al rallentatore 0,45x da 2,6 con fermo 0,5 s sulla tirata (3,98), gara vecchia 33,0,
  trazione al petto mu_all2 1,6, elastico 15,4, split TROPPO PRESTO (nulla 3,4 a 0,67x fino al fallimento) /
  AL MOMENTO GIUSTO (gara vecchia 32,0 a 0,65x) fino a T7 con Manuel nel riquadro piccolo al centro (`pip.py`),
  finale sulla nulla 1,88-2,6 (fotogrammi prima del primo: loop). CTA "COMMENTA MUSCLE UP 📩 / TI MANDO I 2 ESERCIZI".
- **nico_mu.py**: ordine finale = domanda (squat 180 + TOTALE 360 RECORD spostato a destra + Manuel nel riquadro in alto
  a sinistra) -> "Nel prossimo reel..." su nulla con cerchio + NULLO/PERCHE'? -> ultimi 0,45 s gara vecchia fino a 32,9.
- **nico_dip_v2.py**: importa `nico_dip.py` (stesso audio); split PRIMA | +97,5 KG d'apertura e di chiusura; fermo subito
  (FERMO da 10,5, blocco 0,5 s), loop in overloading da 6,6 con la scheda SALVALO sopra; CTA con Manuel in riquadro.

## Regole nuove (gia' in CLAUDE.md)
- Reel di Nico: Manuel MAI a tutto schermo (solo nel riquadro piccolo `pip.py`, labiale a tempo); un elemento nuovo
  ogni 4-5 s; il finale finisce sui fotogrammi subito prima del primo (loop continuo).
- Rallentatore solo se Manuel lo chiede; sorgenti da registrazioni schermo: decimare a fps veri prima di minterpolate.
- Ogni alzata nominata compare sulla sua parola; nelle copertine tecniche servono dettagli (linee, cerchi, "?").

## Da fare / prossimi video
- Brief `brief_editor_gara_nico_elia.md` sezioni 4 (Elia squat 145, IMG_0143) e 5 (Road to 200, IMG_0144): non ancora
  montati.
- Da confermare con Manuel: TOTALE 360 kg (letto dal banner), video della prova a 87 nel dip (non c'e' in Drive).
