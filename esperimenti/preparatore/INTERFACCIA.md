# Interfaccia del preparatore — istanze pubbliche, simulatore, sigillo, file dei veri (versione 1-bis)

Documento per gli agenti dei metodi B0–B6 (§1–§3, §5–§6) e per il valutatore (anche §4). Basta da solo. Regole vincolanti: `esperimenti/prereg/00_preregistrazione_congiunta.md` (la "congiunta"), §5.1–§5.7 e "Deviazioni"; interpretazioni del preparatore: `esecuzioni/00_preregistrazione.txt` (H-P1…) e `esecuzioni/01_fase1bis.txt`. Termini: `CONTEXT.md`.

**Gli agenti dei metodi** leggono solo: le basi congelate, `esperimenti/prereg/`, questo file, le istanze pubbliche e `nuclei_sim.py`. **Non** importano `veri.py`, `prepara.py` né `P_popolazione_v4/run.py`; non accedono a nomi che iniziano con `_` di `nuclei_sim` (né a `__closure__`, `gc`, `inspect` sul simulatore); non leggono `$PREP_VERI` né `esperimenti/prereg_pilota/` (§5.2 p.9). **Le corse vere le lancia il coordinatore**, con `PREP_VERI` impostato solo nel suo comando: gli agenti consegnano codice. La riesecuzione pulita del confronto (§5.2 p.6 a) gira **senza** `PREP_VERI`, in modalità rigioco (§2.4): un metodo che usasse la verità per vie diverse dall'API qui sotto non si riprodurrebbe.

Convenzioni: indici **0-based**. Un lotto è la sua **posizione** `l ∈ {0…L−1}` nell'istanza; un nucleo la sua posizione `i ∈ {0…N−1}`. `-1` = nessun lotto.

---

## 1. Istanza pubblica

### 1.1 File
```
$PREP_ISTANZE/<cella>/r<rrr>.json      manifest della replica r (000…499)
$PREP_ISTANZE/_comp/<sha256>.npz       componenti, nominati con l'hash di contenuto
```
`nuclei_sim.istanza(cella, r)` restituisce un dict piatto con gli array dei componenti più `par`, `hash` (SHA-256 per componente) e `hash_variante` (§1.5). Hash di contenuto: SHA-256 su, per chiave in ordine alfabetico, `"<chiave>|<dtype.str>|<shape>|"` + byte dell'array.

### 1.2 Componenti e campi

| Componente | Campo | dtype, forma | Significato |
|---|---|---|---|
| `lotti_cap` | `lotto_id` | U8 (L) | id della Base L v7 |
| | `classe` | int8 (L) | 0 lotto edificabile, 1 lotto da riusare, 2 lotto GFU (solo `G2_lotti_F5_con_GFU`; le GFU a capacità 0 sono escluse) |
| | `q` | int32 (L) | capacità (§5.4: 1 a lotto, poi Hamilton); somma = `par['Q']` |
| `lotti_ris` | `R` | int32 (L,7) | posti per voce: 0–4 riserve delle categorie 0–4 (§1.3), 5 riserva C, 6 aperti; `R.sum(1) == q` |
| `lotti_x` | `x2`, `x3`, `x4` | float64 (L) | criteri 2 (verde), 3 (servizi), 4 (densità), percentile di A1 sul bacino della cella |
| | `cstar` | float64 (L) | c\* della cella (€/m²/anno; nuovo per edificabili e GFU, R1 per i lotti da riusare) |
| | `canone_omi` | float64 (L) | canone OMI della zona (€/m²/mese, A3 `canone_omi_P`; NaN per le GFU) |
| `nuclei` | `riga` | int32 (N) | riga nei richiedenti della popolazione della cella |
| | `nucleo_id` | int64 (N) | `id` della Base P |
| | `cat` | int8 (N) | categoria (§1.3) |
| | `origine` | int8 (N) | 0 residente, 1 nuovo arrivo, 2 studente |
| | `eta` | int8 (N) | capofamiglia: 0 <35, 1 35–64, 2 65–79, 3 ≥80 (studenti 0, segnaposto) |
| | `tip`, `dim`, `minori` | int8 (N) | tipologia Base P (0–7; monogenitore = 3, 4), componenti, minori |
| | `isee` | float64 (N) | ISEE proxy (NaN per gli studenti) |
| | `budget` | float64 (N) | $B_i$ €/mese |
| | `mq` | float64 (N) | superficie del costo, già × fattore della cella (0,85 / 1 / 1,18); studenti 45 m² × fattore |
| | `dsu` | int8 (N) | studenti: 1 idoneo DSU, 0 no; −1 non studente |
| | `in_T` | bool (N) | nel target T\* della cella |
| | `banda` | int8 (N) | −1 studente; 0 ISEE ≤ 10.000; 1 banda C (10.000; 16.000]; 2 (16.000; 40.000]; 3 > 40.000 |
| | `fg_omi`, `fg_annunci` | bool (N) | fascia grigia OMI e con gli annunci |
| | `fuori_milano` | bool (N) | tutte le ancore fuori Milano (A2) |
| `segnali` | `w` | float64 (N,5) | segnale: G1 = $W1$; G2 = `dich2`; G3 = `S01`/`S03` **grezzi** (proiettare con `a4.proietta`) |
| `tbar` | `tbar` | float32 (N,L) | $\bar t_i(\ell)$ in minuti (A2; regola della cura della cella) |
| `casuali` | `lotteria` | int32 (N) | numero di lotteria pubblico (flusso [2]), 0 = priorità più alta |
| | `perm4` | int16 (N,L) | flusso [4] (lo usa il simulatore per le parti casuali di $C_i$) |
| | `placebo` | int16 (3,N,L) | flusso [5]: $K^{(g)}$ del placebo = `placebo[g-1][:, :K]` |
| | `spareggio` | int16 (N,L) | chiave di lotteria per le parità di A4 (`SeedSequence([20261128, r, 10])`), vince il rango più basso |
| | `dev` | int32 (20) | flusso [6]: i 20 nuclei delle deviazioni (§3.6) |

### 1.3 Codici delle categorie (`cat`)
0 studenti fuori sede · 1 famiglie con figli minorenni · 2 anziani soli · 3 giovani coppie · 4 giovani soli e nuovi arrivati · 5 nessuna categoria. Riserva C: `banda == 1`.

### 1.4 Parametri `par`
- Della cella: `pop`, `gen` (`G1`, `G2`, `G3_S01`, `G3_S03`), `R`, `tstar`, `kappa`, `far`, `regione`, `q`, `pool`, `cura`, `sup`, `riserve`, `ordine` (`riservati_prima` | `aperti_prima`), `pesi` (solo B2), `sigma`, `m1`, `m`, `kmax`, `K`, `beta`, `passo`, `veto`, `alpha_hat`, `gamma`, `delta`, `L`, `N`, `Q_fisso` (solo istanze piccole di prova).
- Della replica: `r`, `Q`, `T_ist`, `vettore_riserve`, `soglia_veto` (`{"75","90","95"}`), `parita_B6`, `parita_B6U` (gap = 0 alla K-esima posizione nel giro 1), `spareggio_B6`, `spareggio_B6U` (`indice` | `lotteria`).

**Parità (29/11 p.3; lettura 1-bis).** Lo spareggio si decide **per istanza** con il conteggio del giro 1 fatto dal preparatore: se `spareggio_B6 == "lotteria"`, B6 ordina per (−u, `spareggio[i, l]`) **in tutti e tre i giri**, altrimenti per (−u, l). Idem B6-U con `spareggio_B6U`. B6 conta e registra le parità dei giri 2–3 solo come descrittive.

### 1.5 Celle, repliche, hash per variante
- Elenco in `conto_esecuzioni.csv`. Principali (R = 500): `G1_base`, `G2_base`, `G1_S5_conviventi`, `G2_S5_conviventi`. Le celle con R = 200 usano le prime 200 repliche.
- Corse di H-K4a (solo B6, R = 500): `G2_spintaA0.1`, `G2_spintaA0.3`, `G2_spintaB0.5`, `G2_spintaB1.0`, e le stesse nelle popolazioni di reddito `G2_<S9_q05|S9_q09|S10_s0|S10_s1>_spinta…`.
- Riserve senza C (R = 500): `G1_ris_senza_C`, `G2_ris_senza_C`, `G1_S5_ris_senza_C`, `G2_S5_ris_senza_C`.
- `hash_variante[v]` = SHA-256 dei componenti usati dalla variante v e dei campi di `par` che v usa (comprese le risposte del simulatore: `pop`, `gen`, `sigma`, `m1`, `m`, `kmax`, e per B6 `K`, `beta`, `passo`, `alpha_hat`, `gamma`, `delta`). Una variante rifà una cella solo se il suo `hash_variante` è diverso da quello della cella principale con la stessa popolazione e lo stesso generatore (§5.4).

### 1.6 Criteri
`nuclei_sim.criteri(ist)` → `X` (N,L,5) criteri $\tilde x$ (0 vicinanza, 1 sostenibilità, 2 verde, 3 servizi, 4 densità), `P` (N,L,2) penalità (tempo, costo) con α = λ = 1, `c` (N,L) costo €/mese. Coincide con `a4.criteri01`.

---

## 2. Simulatore: `nuclei_sim.Corsa`

### 2.1 Uso
```python
import nuclei_sim as ns
c = ns.Corsa(cella, r, variante, devia=None)   # una esecuzione di una variante su una replica
c.ist                                          # l'istanza pubblica (come ns.istanza)
```
`variante` ∈ {B0, B1, B2, B3-R, B3-0, B4-R, B4-0, B5, B6, B6-placebo, B6-U}. Ogni nuova `Corsa` riparte da zero (registro azzerato). Le funzioni non restituiscono mai utilità.

### 2.2 Contratto d'uso per variante (controllato: una chiamata fuori contratto solleva `PermissionError`)

| Variante | Chiamate ammesse |
|---|---|
| B0, B2, B3-R, B3-0 | nessuna (solo `ist` e `criteri`); `segnale_deviato()` nella corsa `raddoppia` (B2, B3) |
| B1, B5 | `lista()` senza proposte, una volta |
| B4-R, B4-0 | `lista()` una volta; `veto(lotto, i)` e `ammetti(lotto, i)` senza limite |
| B6 | `risposte(1, K1)`, poi `risposte(2, K2)`, poi `lista(K3)`, una volta ciascuna |
| B6-placebo | come B6, con `Kg == ist['placebo'][g-1][:, :K]` (controllato) |
| B6-U | come B6, con `K1 == K2 == K3` (controllato) |

Ripetere una chiamata **identica** è ammesso (stessa risposta). γ e δ non sono argomenti: valgono quelli della cella, e solo per B6.

### 2.3 Funzioni
- **`c.lista(proposte=None)`** → int16 (N, kmax), −1 = vuoto. $C_i$:
  - senza proposte (B1, B4, B5): i `m1` migliori per $\hat u$ più `m` casuali (primi di `perm4[i]` non già inclusi);
  - con proposte (N,K) (B6 con $K^{(3)}$, placebo, B6-U): i K proposti, più i `m1` migliori per $\hat u$ non proposti, più **max(0, m − K)** casuali non già inclusi. Così $|C_i|$ è uguale a B5 (15 nella base; anche con K = 3, K = 10, m′ = 0, m = L). Unica eccezione: cella `G2_m0`, dove B5 considera 5 lotti e B6 K + m′ = 10.
  - Lista = primi `kmax` per $\hat u$ (in `*spintaB*`: +δ ai proposti). In `*spintaA*`: con l'uniforme del nucleo < γ, $k^\star_i$ (migliore dei proposti per $\hat u$) va in testa; se non era in lista si toglie l'ultimo.
- **`c.risposte(giro, proposte)`** → bool (N,K). P(accetto) = $\sigma(\beta(z_{i\ell}-\mathrm{med}_{\ell'}z_{i\ell'}))$; uniformi del flusso [3](c), uguali per B6, placebo, B6-U e per ogni γ, δ.
- **`c.veto(lotto, i)`** → bool, uno per membro presente nel lotto (ordine d'ingresso). Il simulatore conosce i membri dalle `ammetti` della corsa. Omofilo: vieta se i è di un'altra categoria e la quota della propria categoria con l'ingresso è < 0,5; altri: distanza ℓ1 tra segnali proiettati > `par['soglia_veto'][str(par['veto'])]`. Lotto vuoto: array vuoto.
- **`c.ammetti(lotto, i)`** registra l'ingresso; ammesso solo subito dopo `veto(lotto, i)` senza veti. La capacità e le riserve le gestisce il metodo.
- **`c.segnale_deviato()`** → float (5): solo nella corsa `raddoppia`.

### 2.4 Deviazioni (§3.6)
`devia = (i, d)` ammessa solo se: cella `G2_base`, `r < 100`, `i in ist['dev']`, e la variante ammette d:
- `raddoppia` → B2, B3-R, B3-0, B4-R, B4-0, B6: `segnale_deviato()` dà il segnale proiettato di i con il peso del criterio preferito (massimo dei pesi veri) raddoppiato; in B4 i veti usano già quel segnale per i;
- `tronca3`, `scambia12` → B1, B4-R, B4-0, B5, B6, B6-placebo: cambia la sola riga i della lista;
- `rifiuta` → B6: i accetta solo il proprio lotto preferito (massimo di $\hat u$) se proposto.
Nelle corse deviate di B6 e placebo le proposte possono differire dalla corsa base **solo nella riga i** (controllato contro il registro della corsa base, che va eseguita prima). Le altre combinazioni sono "non applicabile" ($G_i = 0$).

### 2.5 Registro e rigioco
- **Con `PREP_VERI`** (corse del coordinatore): risponde dai veri e scrive ogni chiamata in `$PREP_REGISTRO/<cella>/<variante>/r<rrr>[_dev<i>_<d>].jsonl` (una riga: funzione, hash degli argomenti, risposta; liste e proposte come blob compressi in `_blob/`). Per default registra solo le 4 celle principali (dove si fa la riesecuzione pulita) e le celle `PROVVISORIO_*`; `PREP_REGISTRA=tutte` per tutte.
- **Senza `PREP_VERI`** (sviluppo con un registro, riesecuzione pulita): risponde solo dal registro; una chiamata non registrata solleva `PermissionError`. `veri.py` non viene importato.
- Costi misurati (40 × 8.000): stato della replica ≈ 0,2–0,4 s; `veto` ≈ 0,04 ms per chiamata con registro; un passaggio di tipo B4 fa 17.000–27.000 chiamate (≈ 1 s) e scrive ≈ 1,3 MB di registro.

---

## 3. Sigillo atteso (§5.2 p.4)

Cartella `esperimenti/B<n>_<nome>/sigillo/`; posizioni come nell'istanza.

| File | Colonne |
|---|---|
| `esito_sigillato.parquet` | `cella`, `replica`, `variante` (B0 … B6-U; nelle celle α la variante resta `B6`, la cella dice α), `nucleo`, `lotto` (−1 escluso), `tipo_posto` (0 riserva categoria, 1 riserva C, 2 aperto, −1 escluso) |
| `proposte.parquet` (B6) | `cella`, `replica`, `variante`, `giro` (1, 2, 3), `nucleo`, `posizione` (0…K−1), `lotto`, `risposta` (vuota al giro 3) |
| `deviazioni.parquet` | `cella`, `replica`, `variante`, `nucleo`, `deviazione`, `lotto` |
| `spinta.parquet` (B6) | `cella`, `replica`, `nucleo`, `lotto`, `tipo_posto` |
| `b4_registro.parquet` (B4) | `cella`, `replica`, `variante`, `nucleo`, `lotto`, `evento` (`veto` | `dev_stabile`), `membro` (−1 se non pertinente) |
| `tempi.csv` | `cella`, `replica`, `variante`, `secondi` |
| `SIGILLO.txt` | `<sha256>  <file>` per ogni file; poi `replica <cella> <variante> <r> <sha256>` |

SHA-256 per replica: `sha256(np.asarray(lotto, "<i4").tobytes() + np.asarray(tipo_posto, "<i1").tobytes())` sui N nuclei in ordine di posizione. **[L]** `pyarrow` non è installato: serve l'installazione o una deviazione del coordinatore (ripiego: `.csv.gz` con le stesse colonne).

---

## 4. File dei veri — SOLO per il valutatore (e per il simulatore)

Cartella `$PREP_VERI`, fuori dal repo; SHA-256 in `MANIFEST.json`, controllato da `veri.py` a ogni apertura. Non contiene S.

| File | Contenuto |
|---|---|
| `MANIFEST.json` | `{file: sha256}` e `seme_vero` (bool: false = veri finti) |
| `stati.json` | `{"r": [stato_a, stato_b, stato_c]}`: stati PCG64 di `default_rng(SeedSequence([S, r]).spawn(3)[j])` |
| `param_<pop>_<gen>.npz` | per i richiedenti della popolazione (indice = `riga`): `id`; `W` (n,5); G1 e G3: `A`, `Lam`; G2: `tipo` (0 lessicografico, 1 omofilo, 2 polarizzato, 3 soglia, 4 rumore), `kd`, `xs`, `thr`; `segnale`; `netto_eq` (netto / scala ISEE della Base P per numero di componenti; NaN per gli studenti) [H] |

Ordine delle estrazioni nel flusso [3]: (a) `standard_normal((N,L))` rumore di G2; (b) `standard_normal((N,L))` autovalutazione; (c) `random((N,K))` giro 1, `random((N,K))` giro 2, `random(N)` spinta.

`veri.utilita(ist, esito=None)` → (N,L), formula del §3.0. Con `esito` (N,) gli omofili usano $s=(n^{-i}_{c(i)\ell}+1)/(n^{-i}_\ell+1)$ (D8); senza esito la quota della categoria nel bacino dell'istanza (forma del simulatore). `veri.quota`, `veri.flussi`, `veri.param` sono di supporto.

---

## 5. Istanze di prova (seme FINTO 12345, ingressi PROVVISORI: `istanza_esempio/LEGGIMI.md`)
- `PROVVISORIO_G2_base/` r = 0, 1, 2 (40 × 8.000); `PROVVISORIO_G2_K3`, `_K10`, `_m1_0`, `_m0`, `_mL`, `_spintaA0.3`, `_spintaB1.0` r = 0 (stessi componenti, altro `par`).
- `PROVVISORIO_piccole/` (20 repliche, L = 5, N = 30, q = 1) e **`PROVVISORIO_piccole_q/`** (20 repliche, L = 5, N = 60, Q = 20, q > 1 e riserve non nulle). In ciascuna `da_atteso.npz`: `r<rrr>_liste` (= `Corsa(cella, r, "B5").lista()`), `r<rrr>_lotto`, `r<rrr>_tipo` (ordine `riservati_prima`) e `r<rrr>_lotto_aperti_prima`, `r<rrr>_tipo_aperti_prima`. Test del §4.5 p.4: la DA di B5 (e quella finale di B6, sulle stesse liste) deve dare esattamente `lotto` e `tipo`.
- I veri finti li genera il coordinatore fuori dal repo (`PREP_VERI=<cartella> python3 -I prepara.py esempio`) e comunica la cartella; è l'unico caso in cui un agente dei metodi imposta `PREP_VERI`.

## 6. Funzione di scelta con riserve (lettura usata per `da_atteso`)
(1) per ogni categoria c, i `R[l, c]` posti ai candidati di c in ordine di lotteria; (2) i `R[l, 5]` posti della riserva C ai candidati con `banda == 1` non ancora ammessi; (3) i posti rimasti (`q[l]` meno gli ammessi, compresi i riservati vuoti) a tutti gli altri in ordine di lotteria. Variante `aperti_prima`: prima `R[l, 6]` posti aperti a tutti, poi (1), (2), (3). DA a turni simultanei, proponenti i nuclei.
