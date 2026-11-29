# Interfaccia del preparatore — istanze pubbliche, simulatore, sigillo, file dei veri

Documento per gli agenti dei metodi B0–B6 (§1–§3, §5–§6) e per il valutatore (anche §4). Basta da solo. Regole vincolanti: `esperimenti/prereg/00_preregistrazione_congiunta.md` (la "congiunta"), §5.1–§5.7 e "Deviazioni"; interpretazioni del preparatore: `esecuzioni/00_preregistrazione.txt` (scelte [H] H-P1…). Termini: `CONTEXT.md`.

**Gli agenti dei metodi** leggono solo: le basi congelate, `esperimenti/prereg/`, questo file, le istanze pubbliche e `nuclei_sim.py`. **Non** importano `veri.py`, `prepara.py` né `P_popolazione_v4/run.py`; non leggono `$PREP_VERI` né `esperimenti/prereg_pilota/` (§5.2 p.9). Il confronto lo controlla (§5.2 p.6 b).

Convenzioni: indici **0-based**. Un lotto è indicato dalla sua **posizione** `l ∈ {0…L−1}` nell'istanza; un nucleo dalla sua posizione `i ∈ {0…N−1}`. `-1` = nessun lotto (escluso, posto vuoto in lista).

---

## 1. Istanza pubblica

### 1.1 File
```
$PREP_ISTANZE/<cella>/r<rrr>.json      manifest della replica r (000…499)
$PREP_ISTANZE/_comp/<sha256>.npz       componenti (numpy .npz), nominati con l'hash di contenuto
```
Si carica con `nuclei_sim.istanza(cella, r)`, che restituisce un dict piatto con tutti gli array dei componenti più `par` (parametri) e `hash` (SHA-256 per componente). L'hash di contenuto è lo SHA-256 su, per ogni chiave in ordine alfabetico, `"<chiave>|<dtype.str>|<shape>|"` + byte dell'array. **Regola del §5.4**: un metodo rifà una cella solo se almeno uno dei componenti che usa ha hash diverso da quello della cella principale con la stessa popolazione e lo stesso generatore (`conto_esecuzioni.csv`).

### 1.2 Componenti e campi

| Componente | Campo | dtype, forma | Significato |
|---|---|---|---|
| `lotti_cap` | `lotto_id` | U8 (L) | id della Base L v7 |
| | `classe` | int8 (L) | 0 lotto edificabile, 1 lotto da riusare, 2 lotto GFU (solo cella `G2_lotti_F5_con_GFU`) |
| | `q` | int32 (L) | capacità in alloggi (§5.4: 1 a lotto, poi Hamilton); somma = `par['Q']` |
| `lotti_ris` | `R` | int32 (L,7) | posti per voce: colonne 0–4 = riserve delle categorie 0–4 (codici §1.3), 5 = riserva C, 6 = posti aperti; `R.sum(1) == q` |
| `lotti_x` | `x2`, `x3`, `x4` | float64 (L) | criteri 2 (verde), 3 (servizi), 4 (densità) in [0,1], percentile di A1 sul bacino dei lotti della cella |
| | `cstar` | float64 (L) | c\* della cella (€/m²/anno; nuovo per edificabili e GFU, recupero R1 per i lotti da riusare) |
| | `canone_omi` | float64 (L) | canone OMI della zona (€/m²/mese, A3 `canone_omi_P`; NaN per le GFU) — serve al valutatore per $S_{dev}$ |
| `nuclei` | `riga` | int32 (N) | riga del nucleo nei richiedenti della popolazione della cella |
| | `nucleo_id` | int64 (N) | `id` della Base P |
| | `cat` | int8 (N) | categoria (§1.3) |
| | `origine` | int8 (N) | 0 residente, 1 nuovo arrivo, 2 studente |
| | `eta` | int8 (N) | classe del capofamiglia della Base P: 0 <35, 1 35–64, 2 65–79, 3 ≥80 (studenti: 0 segnaposto) |
| | `tip`, `dim`, `minori` | int8 (N) | tipologia (Base P `TIP`, 0–7; monogenitore = 3, 4), componenti, minori |
| | `isee` | float64 (N) | ISEE proxy (NaN per gli studenti) |
| | `budget` | float64 (N) | $B_i$ €/mese |
| | `mq` | float64 (N) | superficie usata nel costo, già moltiplicata per il fattore della cella (0,85 / 1 / 1,18); studenti 45 m² × fattore |
| | `dsu` | int8 (N) | studenti: 1 idoneo DSU, 0 no; −1 non studente |
| | `in_T` | bool (N) | nel target T\* della cella (DD-1 della cella) |
| | `banda` | int8 (N) | −1 studente; 0 ISEE ≤ 10.000; 1 banda C (10.000; 16.000]; 2 (16.000; 40.000]; 3 > 40.000 |
| | `fg_omi`, `fg_annunci` | bool (N) | fascia grigia OMI e con gli annunci (Base P) |
| | `lotteria` | int32 (N) | numero di lotteria pubblico (flusso [2]): 0 = priorità più alta |
| `segnali` | `w` | float64 (N,5) | segnale visto dai metodi: G1 = $W1$; G2 = `dich2`; G3 = `S01` o `S03` **grezzi** (possono essere negativi: A4 e B6 li proiettano con `a4.proietta`) |
| `tbar` | `tbar` | float32 (N,L) | $\bar t_i(\ell)$ in minuti da A2 (regola della cura della cella) |
| `casuali` | `perm4` | int16 (N,L) | flusso [4]: per nucleo, permutazione dei lotti; le parti casuali di $C_i$ sono i primi lotti di questo ordine non già inclusi (usata dal simulatore) |
| | `placebo` | int16 (3,N,L) | flusso [5]: per giro g = 1,2,3 (`placebo[g-1]`), permutazione; $K^{(g)}$ del placebo = primi `par['K']` |
| | `spareggio` | int16 (N,L) | chiave di lotteria per le parità di A4 (seme pubblico `SeedSequence([20261128, r, 10])`): a parità vince il rango più basso |
| | `dev` | int32 (20) | flusso [6]: posizioni dei 20 nuclei delle deviazioni (§3.6) |

### 1.3 Codici delle categorie (`cat`)
0 studenti fuori sede · 1 famiglie con figli minorenni · 2 anziani soli · 3 giovani coppie · 4 giovani soli e nuovi arrivati · 5 nessuna categoria. Riserva C: nuclei con `banda == 1` (solo non studenti).

### 1.4 Parametri `par` (nel manifest)
- Della cella: `pop` (scenario della Base P), `gen` (`G1`, `G2`, `G3_S01`, `G3_S03`), `R`, `tstar` (DD-1: a, b, c), `kappa` (κ_T usato), `far`, `regione`, `q` (quantile di c\*), `pool` (bacino dei lotti di A1), `cura` (`lotto` base, `residenza` variante), `sup` (fattore superficie), `riserve`, `ordine` (`riservati_prima` | `aperti_prima`), `pesi` (`IM` | `media` | `mediana`, solo B2), `sigma` (σ_self), `m1` (m′), `m`, `kmax`, `K`, `beta`, `passo`, `veto` (percentile), `alpha_hat` (α̂ = λ̂ di A4/B6), `gamma`, `delta`, `L`, `N`.
- Della replica: `r`, `Q`, `T_ist`, `vettore_riserve` (7 quote), `soglia_veto` (`{"75","90","95"}`: percentili delle distanze ℓ1 tra segnali proiettati delle coppie dell'istanza), `parita_B6`, `parita_B6U` (nuclei con gap = 0 alla K-esima posizione nel giro 1, con segnali e con la media dei segnali proiettati), `spareggio_B6`, `spareggio_B6U` (`indice` | `lotteria`).

**Parità (deviazione 29/11 p.3).** B6 e B6-U, in ogni giro, contano i nuclei con gap esatto 0 alla K-esima posizione (`a4.proponi(...)["gap"] == 0`). Se sono più dell'1% di N, in **quel giro** lo spareggio è la lotteria: ordinare per (−u, `spareggio[i, l]`) invece che per (−u, l). Il preparatore pubblica il conteggio del giro 1.

### 1.5 Celle e repliche
Elenco completo in `conto_esecuzioni.csv` (colonna `cella`). Le 4 principali: `G1_base`, `G2_base`, `G1_S5_conviventi`, `G2_S5_conviventi` (R = 500). Le repliche di una cella con R = 200 sono le prime 200. Le corse di H-K4a sono le celle `G2_spintaA0.1`, `G2_spintaA0.3`, `G2_spintaB0.5`, `G2_spintaB1.0` (stessa istanza di `G2_base`, R = 500, solo B6).

### 1.6 Funzioni pubbliche per i criteri
`nuclei_sim.criteri(ist)` → `X` (N,L,5) criteri $\tilde x$ in [0,1] (0 vicinanza, 1 sostenibilità, 2 verde, 3 servizi, 4 densità), `P` (N,L,2) penalità (tempo $\max(0,\bar t-45)/45$, costo $\max(0,c-B)/B$, con α = λ = 1), `c` (N,L) costo €/mese $c^*\,m^2/12$. Coincide con `a4.criteri01` per $x_0$, $x_1$ e `P`.

---

## 2. API del simulatore `nuclei_sim.py`

Variabili d'ambiente: `PREP_ISTANZE` (istanze; default `istanza_esempio/`), `PREP_VERI` (verità; impostata dal coordinatore, percorso non comunicato). Ogni funzione prende `cella` (stringa) e `r` (int). Nessuna restituisce utilità.

| Funzione | Ritorna | Uso |
|---|---|---|
| `istanza(cella, r)` | dict | §1 |
| `criteri(ist)` | X, P, c | §1.6 |
| `lista(cella, r, proposte=None, gamma=0.0, delta=0.0, devia=None)` | int (N, kmax), −1 = vuoto | lista inviata (§5.3) |
| `risposte(cella, r, giro, proposte, devia=None)` | bool (N, K) | feedback di B6, B6-placebo, B6-U, giro 1 o 2 |
| `veti(cella, r, membri, entrante, segnali=None)` | bool (len(membri)) | veto di ogni membro presente sull'ingresso (B4) |
| `segnale_deviato(cella, r, i)` | float (5) | segnale del nucleo i per la deviazione 1 |

**`lista`.** Insieme considerato $C_i$:
- `proposte=None` (B1, B4, B5): i `m1` migliori per autovalutazione $\hat u$ più `m` casuali (primi di `perm4[i]` non già inclusi);
- `proposte` (N,K) (B6 con $K^{(3)}$, B6-placebo con `placebo[2][:, :K]`, B6-U): i K proposti, più i `m1` migliori per $\hat u$ non proposti, più `m` casuali non già inclusi.
- Lista = primi `kmax` di $C_i$ per $\hat u$ (con forma B: +`delta` ai proposti). Forma A: con l'uniforme del nucleo < `gamma`, $k^\star_i$ (migliore dei proposti per $\hat u$) va in testa; se non era in lista si toglie l'ultimo.
- `devia=(i, "tronca3")`: lista di i troncata a 3 (resto −1); `devia=(i, "scambia12")`: primi due scambiati. Solo la riga i cambia.
- Autovalutazione $\hat u = z+\sigma\varepsilon$ ($z$ = utilità vera prima dell'esito standardizzata sugli L lotti; ε dal flusso segreto [3](b)). Uguale in tutti i metodi per (cella, r).

**`risposte`.** Accetta con probabilità $\sigma(\beta(z_{i\ell}-\mathrm{med}_{\ell'}z_{i\ell'}))$; uniformi dal flusso [3](c), giro 1 poi giro 2 (N×K ciascuno), uguali per B6, B6-placebo, B6-U e per ogni γ, δ. `proposte` deve avere forma (N, `par['K']`). `devia=(i, "rifiuta")`: i accetta solo il proprio lotto preferito ($\arg\max\hat u$ su tutti i lotti) se è proposto.

**`veti`.** `membri`: posizioni dei nuclei già nel lotto; `entrante`: posizione. Un membro omofilo vieta se l'entrante è di un'altra categoria e la quota della categoria del membro, con l'ingresso, è < 0,5. Gli altri vietano se $\lVert\mathrm{proj}(w_a)-\mathrm{proj}(w_b)\rVert_1$ > `par['soglia_veto'][str(par['veto'])]`. `segnali` (N,5) sostituisce i segnali dell'istanza (deviazione "raddoppia" in B4); la soglia resta quella dell'istanza. In B4 si entra se nessun membro vieta: `not veti(...).any()`.

**`segnale_deviato`.** Segnale proiettato di i con il peso del criterio preferito (massimo dei pesi veri) raddoppiato e rinormalizzato. Il metodo lo sostituisce alla riga i di `w` e riesegue.

**Deviazioni per variante** (§3.6; le altre combinazioni sono "non applicabile", $G_i=0$): raddoppia → B2, B3-R, B3-0, B4-R, B4-0, B6; tronca3 e scambia12 → B1, B4-R, B4-0, B5, B6, B6-placebo; rifiuta → B6. Cella `G2_base`, repliche 0–99, nuclei `dev`.

Costo indicativo: il primo accesso a (cella, r) prepara lo stato (~0,2 s a 40 × 8.000), le chiamate successive ~0,02 s. Lo stato in memoria è uno solo: lavorare una replica per volta.

---

## 3. Sigillo atteso (§5.2 p.4)

Cartella `esperimenti/B<n>_<nome>/sigillo/`. Tabelle con le colonne indicate; posizioni come nell'istanza.

| File | Colonne |
|---|---|
| `esito_sigillato.parquet` | `cella` str, `replica` int, `variante` str (B0, B1, B2, B3-R, B3-0, B4-R, B4-0, B5, B6, B6-placebo, B6-U, oppure B6 con suffisso `_alpha0.0` ecc. nelle celle α), `nucleo` int, `lotto` int (−1 escluso), `tipo_posto` int (0 riserva categoria, 1 riserva C, 2 aperto, −1 escluso) |
| `proposte.parquet` (B6) | `cella`, `replica`, `variante`, `giro` (1, 2, 3), `nucleo`, `posizione` (0…K−1), `lotto`, `risposta` (bool; vuota al giro 3) |
| `deviazioni.parquet` | `cella`, `replica`, `variante`, `nucleo`, `deviazione` (raddoppia, tronca3, scambia12, rifiuta), `lotto` |
| `spinta.parquet` (B6) | `cella` (`G2_spintaA0.1` …), `replica`, `nucleo`, `lotto`, `tipo_posto` |
| `b4_registro.parquet` (B4) | `cella`, `replica`, `variante`, `nucleo`, `lotto`, `evento` (`veto` | `dev_stabile`), `membro` (−1 se non pertinente) |
| `tempi.csv` | `cella`, `replica`, `variante`, `secondi` |
| `SIGILLO.txt` | righe `<sha256>  <file>` per ogni file; poi righe `replica <cella> <variante> <r> <sha256>` |

SHA-256 per replica: `sha256(np.asarray(lotto, "<i4").tobytes() + np.asarray(tipo_posto, "<i1").tobytes())` sui N nuclei in ordine di posizione. **[L]** `pyarrow` non è installato su questa macchina: per il formato parquet serve l'installazione o una deviazione del coordinatore (ripiego proposto: stessi campi in `.csv.gz`).

---

## 4. File dei veri — SOLO per il valutatore (e per il simulatore)

Cartella `$PREP_VERI`, fuori dal repo, scritta dal preparatore con `prepara.py veri` prima di ogni istanza; SHA-256 in `MANIFEST.json` (controllato da `veri.py` a ogni apertura). Non contiene $S$.

| File | Contenuto |
|---|---|
| `MANIFEST.json` | `{file: sha256}` |
| `stati.json` | `{"r": [stato_a, stato_b, stato_c]}`, r = 0…499: stati PCG64 di `default_rng(SeedSequence([S, r]).spawn(3)[j])` |
| `param_<pop>_<gen>.npz` | sui richiedenti della popolazione `pop`, in ordine di file (indice = `riga`): `id`; `W` (n,5) pesi veri; G1 e G3: `A`, `Lam` (α, λ veri); G2: `tipo` (0 lessicografico, 1 omofilo, 2 polarizzato, 3 soglia, 4 rumore), `kd`, `xs`, `thr` (NaN dove non servono); `segnale` (n,5) |

Ordine delle estrazioni nel flusso [3]: (a) `standard_normal((N, L))` rumore di G2 (usato dai soli "rumore"); (b) `standard_normal((N, L))` autovalutazione; (c) `random((N, K))` giro 1, `random((N, K))` giro 2, `random(N)` spinta.

**Utilità vera.** `veri.utilita(ist, esito=None)` → (N,L), formula del §3.0 con i criteri di `criteri(ist)`. Con `esito` (N,) di posizioni di lotto, gli omofili usano $s_{c(i)}(\ell;\mu,i)=(n^{-i}_{c(i)\ell}+1)/(n^{-i}_\ell+1)$ su tutti i lotti (D8); senza esito, la quota della categoria nel bacino dell'istanza (forma del simulatore). `veri.quota`, `veri.flussi`, `veri.param` sono di supporto. I campi T\*, bande, fascia grigia, `canone_omi`, `q`, `R` per le metriche sono nell'istanza pubblica.

---

## 5. Istanze di prova
- `istanza_esempio/PROVVISORIO_G2_base/` (3 repliche, 40 × 8.000) e `istanza_esempio/PROVVISORIO_piccole/` (20 repliche, L = 5, N = 30) con **seme finto 12345** e ingressi **PROVVISORI** (LEGGIMI). I veri **finti** (seme 12345, senza valore di verità) li genera il coordinatore fuori dal repo con `PREP_VERI=<cartella> python3 -I prepara.py esempio` e comunica la cartella agli agenti: è l'unico caso in cui un agente dei metodi imposta `PREP_VERI`. Gli agenti non eseguono `prepara.py`.
- **Test di B5 (§4.5 p.4):** su `PROVVISORIO_piccole`, con `lista(cella, r)`, B5 deve dare esattamente `lotto` e `tipo` di `PROVVISORIO_piccole/da_atteso.npz` (chiavi `r<rrr>_liste`, `r<rrr>_lotto`, `r<rrr>_tipo`).

## 6. Funzione di scelta con riserve
`da_atteso.npz` è calcolato dal preparatore con la funzione di scelta del §5.1 della congiunta letta così: (1) per ogni categoria c, i `R[l, c]` posti vanno ai candidati di c in ordine di lotteria; (2) i `R[l, 5]` posti della riserva C ai candidati con `banda == 1` non ancora ammessi; (3) i posti rimasti (`q[l]` meno gli ammessi, compresi i riservati vuoti) a tutti gli altri in ordine di lotteria. Variante `aperti_prima`: prima `R[l, 6]` posti aperti a tutti, poi (1), (2), (3). Accettazione differita a turni simultanei, proponenti i nuclei. Ogni metodo scrive la propria; non importa `prepara.py`.
