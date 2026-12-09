# Confronto B0–B6: valutatore — report di sviluppo (esiti finti)

Testo preparato dall'agente del confronto (`revisore-metodologico` in quel ruolo) e scritto nel file dal coordinatore. Nessun esito vero, nessun seme S. Marche [V] [S] [I] [H] [L].

## 1. Ipotesi e soglia
Il valutatore restituisce i valori attesi su esiti finti costruiti a mano (congiunta §4.5 p.6). Soglia: tutti i controlli passano. Le soglie del confronto sono quelle del §4.2, non toccate.

## 2. Dati e fonti
Istanze d'esempio del preparatore (seme finto 12345, ingressi PROVVISORI); veri finti fuori dal repo; congiunta, INTERFACCIA.md e registro del preparatore [V]. Nessun esito vero, nessun seme S.

## 3. Metodo
- Due fasi: `metriche` sui soli codici anonimi; `decidi` dopo la chiave della rinomina.
- p bootstrap contro la soglia: $p=(1+\#\{b:\bar\Delta^*_b\in H_0\})/(B+1)$, con $B=10^4$ e seme 20261129; $p_H=\max_{k,z}p_{k,z}$; Holm a 0,025 sulle 7 secondarie.
- Letture [H] H-V1…H-V21 in `esecuzioni/00_preregistrazione.txt`.

## 4. Risultati
- 19/19 controlli passano [V]: funzioni di base contro versioni a forza bruta; metriche a mano; violazioni di capacità e riserve rilevate; sigilli finti da capo a fondo (cecità della fase 1, hash per replica, metodo casuale ≈ atteso, primaria che passa e che non passa con la chiave scambiata, secondarie, H-K4a, etichetta di reddito). Il test ha trovato un errore reale (minimo globale invece che del nucleo per gli esclusi in G), corretto.
- **Taglia e potenza della primaria** [V, simulazione, R = 500, Δ ~ N(μ; 0,2), 4 celle]: taglia per cella 0,025; a −0,05 − 0,125 sd potenza 0,816 per cella ma **0,430 sulle 4 celle insieme**; a −0,05 − 0,2 sd 0,988.
- Tempi stimati: metriche circa 4,4 h, decisione circa 1 min; disco circa 2,8 GB di cache [I].

## 5. Esito
**Sviluppo (29/11).** Il valutatore passa in sviluppo, poi viene congelato: `valuta.py` 4ebf8c85…, dopo la correzione del riuso del 9/12, 28/28 test.

**Confronto (9/12).** Le decisioni vengono da `valuta.py decidi`, eseguito sulla chiave ecec996f… dopo il commit della §5 cieca. Dettagli in `risultati_ciechi.md` (prima della chiave) e `risultati_decisi.md` (dopo); tabelle in `risultati/decisi/`. Controllo del riuso pulito: tolte solo le 66 celle non principali di B6-U, fuori dal conto [V].

| Ipotesi | Decisione [V] | Numeri chiave [V] |
|---|---|---|
| **H-K1a (primaria)** | **passa** (p = 0,0001) | Δr̄(B6 − B2) da −0,256 a −0,273, soglia −0,05; comparabilità +0,06/+0,08; regge al reddito |
| H-K1c (B6 contro B5, G2) | passa (Holm, 1° gradino) | Δr̄ = −0,071; intersezione −0,023 |
| H-K1b (B6 contro B1) | non interpretabile | comparabilità da −0,072 a −0,083 |
| H-K1d, H-K2, H-K3, H-D, H-S | non passano | p = 1, direzione contraria (vedi `risultati_decisi.md` §3) |
| H-K4a | passa (p = 0,0043) | non regge al reddito; misura fragile |
| B6 contro B6-U (descrittivo) | — | Δr̄ da −0,005 a −0,010 |

**Avvertenze che accompagnano ogni lettura:**
- **(a) S5 quasi duplicata [V].** S5 cambia solo le giovani coppie. La differenza massima con la base è di 0,002 su r̄. Le 4 celle principali sono quindi 2 coppie quasi duplicate, e "4 celle su 4" pesa come "2 su 2".
- **(b) Potenza [V, simulazione].** La potenza congiunta della primaria è 0,43 a −0,05 − 0,125 sd. Qui non conta: lo scarto osservato è di circa 5 volte la soglia. Le secondarie che non passano hanno p = 1 per effetti di segno contrario, non per mancanza di potenza [I].
- **(c) J dominata dall'esclusione [V].** Circa il 90% di T\* resta escluso. J va da 0,08 (B0) a 0,997 (B2) e misura soprattutto chi resta fuori. H-K1d si legge con questa avvertenza.
- **(d) Comparabilità [V, poi I].**
  - B2 assegna solo circa 70 nuclei di T\*, con J = 0,997 e scrematura 0,70.
  - La primaria regge sull'intersezione appaiata (−0,17/−0,19), ma vale per questo B2 e non per l'allocazione dall'alto in generale.
  - H-K1b non è interpretabile.
- **(e) Fragilità di H-K4a [V, poi I].**
  - p̂_ott = 0,012, contro 0,082 nel pilota; γ̂(0) = 0,0095.
  - Lo scarto a γ = 0,3 usa il 72% della banda.
  - Non regge al reddito.
  - Vale come validità debole della misura di influenza.
- **(f) [I] I pesi personali di B6 contano poco** (B6-U quasi uguale a B6). Conta il meccanismo di proposta (B6 contro placebo: da −0,06 a −0,15). È una lettura dei dati, non un'ipotesi pre-registrata.
- **(g) Celle senza riesecuzione pulita; cecità parziale [V].** Le celle non principali non hanno riesecuzione pulita. Un codice è stato rivelato dai messaggi di commit prima della chiave, senza effetto sulla primaria.

Lettura per CONFRONTO §4.3 [I]:
- l'argomento bottom up **non** va riformulato contro questo B2;
- la raccomandazione contro B5 resta in piedi (H-K1c);
- le affermazioni su invidia, diversità, esposizione, decompressione e scrematura **non** sono sostenute dai dati simulati.

## 6. Limiti
- G1 e G3 non collaudati (mancano veri finti); celle a R = 200 con riuso reale non provate; `b4_registro` non letto.
- Esposizione E con l'ISEE come proxy finché `netto_eq` non è nei veri.
- La potenza dichiarata nel §4.4 vale per cella, non per la primaria sulle 4 celle (sopra).
- Cecità parziale (§5.2 p.6).

## 7. Revisione indipendente
(vuota)

## 8. Cosa passa alla prova successiva
Fatto: valutatore congelato (4ebf8c85…) e decisioni prese il 9/12. Prossima prova: revisione indipendente (§7) dei risultati decisi da parte di un revisore che non ha scritto valuta.py. I percorsi dei veri si ricevono solo dopo la chiusura di tutti i sigilli.
Uso: `PREP_VERI=<veri> CONFRONTO_LAVORO=<cache fuori repo> python3 -I valuta.py metriche <dati>::<SIGILLO.txt> ...`; poi `python3 -I valuta.py decidi <chiave.json>`. Test: `PREP_VERI=<veri finti> python3 -I test_valuta.py <cartella>`.
