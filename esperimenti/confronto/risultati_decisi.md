# Risultati decisi del confronto B0–B6 (dopo la chiave, 9/12)

Scritto dall'agente del confronto dopo il commit della §5 cieca (06d46f1). Marche [V] [S] [I] [H] [L].

## 0. Come sono stati ottenuti
- **Chiave:** `/root/prep_privato/chiave.json`, SHA ecec996f…. È fuori dal repo e non è stata copiata.
- **Valutatore e ingressi:** `valuta.py` 4ebf8c85…, letto dopo i commit 06d46f1 e 8c82132; `metriche.csv.gz` eafb1443…, collegato con un link simbolico, non copiato.
- **Uscite:** in `risultati/decisi/`, con gli hash in `SHA256.txt`.
- **Riproducibilità:** una seconda esecuzione indipendente dà hash identici di `decisioni.json`, `condizioni.csv` e `multiverso.csv` [V].
- **Controllo del riuso** (`_controllo_riuso`) [V]:
  - riusi non ammessi: 0; violazioni: 0; celle del conto mancanti: 0;
  - varianti fuori dal conto tolte: 66, tutte B6-U. B6-U è il braccio descrittivo, eseguito solo nelle 4 celle principali; corrisponde all'anomalia A1 (M7b6922 = B6-U).
- **Esito:** A1 e A2 sono chiuse. Nessuna cella decisiva è toccata.
- **Corrispondenze utili per leggere la §5 cieca** [V]:

| Codice | Metodo |
|---|---|
| M79c8cf | B6 |
| M94c126 | B2 |
| Meea24d | B5 |
| M0b257b | B1 |
| M13bd28 | B0 |
| M83dae0 | B6-placebo |

## 1. Primaria H-K1a: B6 contro B2 sul rango medio vero
- **Decisione: passa** [V]. p_H = 0,0001: è il minimo possibile con B = 10.000, e α = 0,025.
- **Comparabilità rispettata in tutte e 4 le celle:** B6 copre più T\* di B2, da +0,058 a +0,082 (soglia ≥ −0,02).
- Per H-K1a le celle G1 non sono informative (§3, avvertenza [I]); il contrasto si legge su G2.

**Differenza appaiata Δr̄ = r̄(B6) − r̄(B2)** (soglia −0,05):

| Cella | Δr̄ | IC 95% |
|---|---|---|
| G1_base | −0,273 | [−0,281; −0,265] |
| G2_base | −0,256 | [−0,261; −0,251] |
| G1_S5_conviventi | −0,271 | [−0,279; −0,263] |
| G2_S5_conviventi | −0,256 | [−0,261; −0,251] |

**Robustezza** [V]:
- **Reddito:** regge (4 celle su 4).
- **Cella t̄ con i soli raggiungibili:** stessa decisione.
- **DD-1 (a):** −0,179 (G1) e −0,182 (G2).
- **Rottura in σ_self:** nessuna; a σ = 1 la differenza è −0,064 (G1) e −0,148 (G2).
- **Multiverso:** su 72 celle la soglia non è superata in una sola, G2_m1_0, con −0,035.

**Il B2 contro cui B6 vince** [V, poi I]:
- **Dati [V].** Nelle celle base B2 assegna soltanto 70–72 nuclei di T\* (B6: 304–399).
  - J(B2) = 0,997.
  - La scrematura di B2 è 0,70 (B0: 0,03).
  - r̄ con gli esclusi: B2 0,992, B6 0,932–0,947.
- **Lettura [I].** Il B2 implementato (programma del §5.1 con w̄ di Independent Markets) assegna quasi solo fuori da T\*.
- **Intersezione appaiata [V].** Sugli stessi nuclei di T\* assegnati da entrambi, B6 resta molto migliore: −0,169 (G1_base), −0,188 (G2_base). **Correzione del 9/12 (revisione C1):** l'intersezione conta solo 8,6 (G1) e 10,1 (G2) nuclei per replica, con minimo 1, quindi non esclude un effetto di composizione. Con gli esclusi Δ(B6 − B2) vale −0,045 (G1) e −0,061 (G2), intorno alla soglia. Vedi REPORT §5 (d).
- **Portata [I].** La comparabilità pre-registrata protegge solo dal caso in cui B6 copra meno; non da un avversario che serve poco T\*. Il risultato vale per **questo** B2, non per "l'allocazione dall'alto" in generale.

## 2. B6 contro B6-U (descrittivo, fuori da Holm; decisione di Dennis del 29/11)
B6-U è B6 con pesi uguali per tutti, cioè la media dei segnali proiettati.

**Differenza Δr̄ = r̄(B6) − r̄(B6-U)** [V]:

| Cella | Δr̄ | IC 95% |
|---|---|---|
| G1_base | −0,0095 | [−0,0103; −0,0088] |
| G1_S5_conviventi | −0,0097 | [−0,0105; −0,0089] |
| G2_base | −0,0050 | [−0,0055; −0,0044] |
| G2_S5_conviventi | −0,0051 | [−0,0057; −0,0045] |

- **[V]** La differenza è diversa da zero ma è un decimo della soglia di rilevanza (0,05).
- **[V]** Le altre metriche delle celle base sono quasi uguali:

| Cella | Metrica | B6 | B6-U |
|---|---|---|---|
| G1_base | J | 0,911 | 0,910 |
| G2_base | J | 0,560 | 0,535 |
| G1_base | assegnati di T\* | 304 | 307 |
| G2_base | assegnati di T\* | 399 | 401 |

- **[V]** B6 contro B6-placebo: da −0,061 a −0,152.
- **Lettura [I].** Il vantaggio di B6 non viene dai pesi personali; viene dal meccanismo di proposta e scelta, che il placebo toglie. È una lettura dei dati, non un'ipotesi pre-registrata. **Correzione del 9/12 (revisione 7.5):** la lettura è contraddetta da G2_m1_0, dove senza ricerca propria B6 − B5 = +0,019 e B6 − B2 = −0,035. Il vantaggio dipende anche dalla ricerca propria. Vedi REPORT §5 (f).

## 3. Secondarie (Holm a 0,025 su 7)
| Ipotesi | Decisione | p | Lettura dei numeri [V] |
|---|---|---|---|
| H-K1c (B6 contro B5; decide solo G2) | **passa** (gradino 1, α = 0,0036) | 0,0001 | Δr̄ = −0,071 in G2_base e G2_S5; comparabilità −0,006 (≥ −0,02). Sull'intersezione appaiata (309 nuclei per replica) solo −0,023; con gli esclusi −0,003; σ_self di rottura 0,68 (G2) e 0,95 (G1). Multiverso: 8 celle su 72 sopra −0,05; G2_mL 0,000; G2_m1_0 +0,019 |
| H-K1b (B6 contro B1) | **non interpretabile** (p = 1 in Holm) | 0,0001 grezzo | Δr̄ da −0,08 a −0,20, ma B6 copre da 0,072 a 0,083 di T\* in meno di B1 (soglia −0,02) |
| H-K1d (J, B6 contro B5) | non passa | 1 | J(B6) − J(B5) = +0,13 (G1) e +0,22 (G2): B6 ha più invidia giustificata, non meno |
| H-K2 (diversità contro B3-R) | non passa | 1 | ΔD̃cat da −0,045 a −0,002 (serviva > +0,10). La condizione sul rango invece regge: Δr̄ ≈ −0,25 |
| H-K3 (esposizione e vuoti contro B4-R) | non passa | 1 | Nelle celle G1 e_c(B6) > e_c(B4-R) per 4 categorie su 5, e V(B6) > V(B4-R). Nelle celle G2 vale il contrario: B4-R lascia vuoto il 50% dei posti |
| H-D (decompressione) | non passa | 1 | Banda C sovrarappresentata: +0,09/+0,12 (regge). S_coop della banda C oltre 0,50 sui lotti da riusare (0,63–0,68) e al limite sui nuovi in G1 (0,502). La riserva C abbassa la quota ≤ 10k di 0,04–0,047 |
| H-S (scrematura) | non passa | 1 | S_cr(B6) − S_cr(B0) = +0,16 (G1) e +0,087 (G2), contro una soglia < +0,05. Quota < 16k negli assegnati rispetto a T\*: −0,064 in G1, −0,016 in G2 |

- **Tutte le secondarie:** la decisione resta la stessa nella cella t̄.
- **Etichetta di reddito:** "regge al reddito" per tutte; per H-K2 non è prevista.
- **I "non passa" vanno nella direzione sbagliata, non sono al limite** (p = 1), con due eccezioni: H-D sui lotti nuovi in G1 (p = 0,20) e la quota < 16k di H-S in G2 (p = 0,0002, ma la condizione cade in G1). La bassa potenza congiunta (0,43) **non** spiega questi esiti [I].

## 4. H-K4a (validità della misura di influenza; G2_base e corse con spinta)
**Decisione: passa** (p = 0,0043 ≤ 0,025) [V].

| Grandezza | Valore [V] |
|---|---|
| γ̃(0,1) | 0,0885, scarto −0,0115 |
| γ̃(0,3) | 0,2638, scarto −0,0362 (banda ±0,05) |
| exc(0,5) | +0,011 |
| exc(1) − exc(0,5) | +0,007 |
| γ̂(0) | 0,0095 |
| p̂_ott | 0,0123 |

**Etichetta di reddito: "non regge al reddito"** [V]. Non passa in S9_q05 e in S10_s1; passa in S9_q09 e S10_s0.

**Fragilità [I, già segnalata nella §3.2 cieca]:**
- p̂_ott è 0,012, contro 0,082 nel pilota: la correzione divide per un numero piccolo.
- Lo scarto a γ = 0,3 usa il 72% della banda.
- L'esito non regge al reddito.

H-K4a passa per la regola. Va però letta come **validità debole** della misura, non come una conferma solida.

## 5. Cosa non è decidibile qui
- Per le celle non principali non c'è riesecuzione pulita (§5.2 p.6 a riguarda solo le principali).
- Le metriche sono simulate: la parte sul mondo reale di H-D e H-S resta [L], senza dati di graduatoria SAP per fascia ISEE.
- I messaggi dei commit 47f67cc e 8c82132 avevano rivelato un codice (M13bd28 = B0) prima della chiave; nessuna conseguenza sulla primaria.
- **Ruolo dell'autore [I].** L'autore di queste righe ha anche scritto `valuta.py`. Questa non è quindi una revisione indipendente del valutatore: la §7 del REPORT va scritta da un altro revisore.
