# Interfaccia del preparatore — istanze pubbliche, simulatore, sigillo, file dei veri (versione 1-quater)

Documento per gli agenti dei metodi B0–B6 (§1–§3, §5–§6) e per il valutatore (anche §4). Basta da solo. Regole vincolanti: `esperimenti/prereg/00_preregistrazione_congiunta.md` (la "congiunta"), §5.1–§5.7 e "Deviazioni"; interpretazioni del preparatore: `esecuzioni/00_preregistrazione.txt` (H-P1…) `esecuzioni/01_fase1bis.txt`, `esecuzioni/02_fase1ter.txt` e `esecuzioni/03_fase1quater.txt`. **Cosa cambia per i metodi dalla 1-bis**: §7. Termini: `CONTEXT.md`.

**Gli agenti dei metodi** leggono solo: le basi congelate, `esperimenti/prereg/`, questo file, le istanze pubbliche e `nuclei_sim.py`. **Non** importano `veri.py`, `prepara.py` né `P_popolazione_v4/run.py`; non accedono a nomi che iniziano con `_` di `nuclei_sim` (né a `__closure__`, `gc`, `inspect` sul simulatore); non leggono `$PREP_VERI` né `esperimenti/prereg_pilota/` (§5.2 p.9). Non scrivono sotto `$PREP_REGISTRO`. **Le corse vere le lancia il coordinatore**, con `PREP_VERI` e `PREP_AGENTE` impostati nel suo comando: gli agenti consegnano codice. **Attenzione: il codice del metodo gira nello stesso processo del simulatore e quindi vede `PREP_VERI`.** La separazione dal vero resta procedurale (congiunta §5.2 p.7) e ha tre difese:
1. il **rigioco** (§2.5): la riesecuzione pulita del §5.2 p.6 (a) gira senza `PREP_VERI` e rileva gli usi *ingenui* della verità (un metodo che la legge e non la conserva non si riproduce);
2. il **controllo del registro** (`controlla_registro.py`, §2.5): catena di hash, contratto d'uso, membri dei veti ricostruibili dalle `ammetti`, blob citati e integri, nessun file estraneo;
3. il **controllo del codice** del §5.2 p.6 (b), per gli usi *deliberati*. Elenco da cercare nel codice del metodo (e nei moduli che importa):
   - nomi che iniziano con `_` di `nuclei_sim` o di una `Corsa` (per esempio `_vero`, `_membri`, `_AMB`, `_righe`, `_reg`, `_fatte`, `_ok`); `__closure__`, `__dict__`, `vars(`, `getattr(` su oggetti del simulatore;
   - `gc`, `inspect`, `weakref` / `finalize`, `sys.modules`, `importlib`, `ctypes`;
   - `import veri`, `prepara`, `P_popolazione_v4/run.py`;
   - `os.environ` (lettura o scrittura), in particolare `PREP_VERI`, `PREP_REGISTRO`, `PREP_REGISTRA`, `PREP_AGENTE`, `PREP_ISTANZE`; `os.putenv`;
   - `os._exit`, `sys.exit` dentro una Corsa, `signal` (chiusure anomale che impediscono di scrivere il blocco);
   - ogni scrittura su file (`open(..., "w"/"a")`, `np.save`, `to_csv`, `pickle`, `shutil`, `os.replace`/`rename`) fuori dalla cartella d'uscita del metodo (`sigillo/`), in particolare sotto `$PREP_REGISTRO`, `$PREP_ISTANZE`, `/tmp`, `$HOME`;
   - letture di file fuori da istanze, basi congelate, `esperimenti/prereg/` e cartella del metodo.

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
| | `accesso_fermata_s` | float64 (L) | secondi a piedi alla fermata servita (A2 `accesso_fermate.csv`, `accesso_s`); il valutatore riporta la quota nei lotti oltre 1.200 s e fra 850 e 1.200 s |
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
- Della cella: `pop`, `gen` (`G1`, `G2`, `G3_S01`, `G3_S03`), `R`, `tstar`, `kappa`, `far`, `regione`, `q`, `pool`, `cura`, `tbar_var` (`""` | `"na_escluso"`), `sup`, `riserve` (`proporzionali` | `richiedenti` | `fisse10` | `senza_C`), `ordine` (`riservati_prima` | `aperti_prima`), `pesi` (solo B2), `sigma`, `m1`, `m`, `kmax`, `K`, `beta`, `passo`, `veto`, `alpha_hat`, `gamma`, `delta`, `L`, `N`, `Q_fisso` (solo istanze piccole di prova).
- Della replica: `r`, `manifest_veri` e `seme_vero` (il simulatore controlla di leggere gli stessi veri), `Q`, `T_ist`, `vettore_riserve`, `soglia_veto` (`{"75","90","95"}`), `parita_B6`, `parita_B6U` (gap = 0 alla K-esima posizione nel giro 1), `spareggio_B6`, `spareggio_B6U` (`indice` | `lotteria`).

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
  - con proposte (N,K) (B6 con $K^{(3)}$, placebo, B6-U): $|C_i| = \max(K, m'+m)$ (al massimo L): i K proposti, poi i migliori per $\hat u$ non proposti (fino a m′), poi casuali non già inclusi fino al totale. Così $|C_i|$ è uguale a B5 in **tutte** le celle (15 nella base; 15 con K = 3 e K = 10; 10 con m′ = 0; 40 con m = L; 5 in `G2_m0`, dove B6 considera solo i K proposti). **Etichetta della cella `G2_m0`: "raccomandati contro i migliori propri"**: lì il contrasto B6–B5 confronta i 5 lotti raccomandati con i 5 migliori della ricerca propria, non "raccomandati contro casuali"; il contrasto B6–placebo resta 5 contro 5.
  - Lista = primi `kmax` per $\hat u$ (in `*spintaB*`: +δ ai proposti). In `*spintaA*`: con l'uniforme del nucleo < γ, $k^\star_i$ (migliore dei proposti per $\hat u$) va in testa; se non era in lista si toglie l'ultimo.
- **`c.risposte(giro, proposte)`** → bool (N,K). P(accetto) = $\sigma(\beta(z_{i\ell}-\mathrm{med}_{\ell'}z_{i\ell'}))$; uniformi del flusso [3](c), uguali per B6, placebo, B6-U e per ogni γ, δ.
- **`c.veto(lotto, i)`** → bool, uno per membro presente nel lotto (ordine d'ingresso). Il simulatore conosce i membri dalle `ammetti` della corsa. Omofilo: vieta se i è di un'altra categoria e la quota della propria categoria con l'ingresso è < 0,5; altri: distanza ℓ1 tra segnali proiettati > `par['soglia_veto'][str(par['veto'])]`. Lotto vuoto: array vuoto.
- **`c.ammetti(lotto, i)`** registra l'ingresso (anche nel registro); ammesso solo subito dopo `veto(lotto, i)` senza veti. La capacità e le riserve le gestisce il metodo.
- Ordine in B6, B6-placebo, B6-U: `risposte(1, ·)` → `risposte(2, ·)` → `lista(·)`; ogni riga delle proposte ha K lotti distinti (altrimenti `ValueError`).
- **`c.segnale_deviato()`** → float (5): solo nella corsa `raddoppia`.

### 2.4 Deviazioni (§3.6)
`devia = (i, d)` ammessa solo se: cella `G2_base`, `r < 100`, `i in ist['dev']`, e la variante ammette d:
- `raddoppia` → B2, B3-R, B3-0, B4-R, B4-0, B6: `segnale_deviato()` dà il segnale proiettato di i con il peso del criterio preferito (massimo dei pesi veri) raddoppiato; in B4 i veti usano già quel segnale per i;
- `tronca3`, `scambia12` → B1, B4-R, B4-0, B5, B6, B6-placebo: cambia la sola riga i della lista;
- `rifiuta` → B6: i accetta solo il proprio lotto preferito (massimo di $\hat u$) se proposto.
Nelle corse deviate di B6 e placebo le proposte possono differire dalla corsa base **solo nella riga i** (controllato contro il registro della corsa base, che va eseguita e chiusa prima). Le corse deviate **non si registrano e non si rigiocano**: non servono alla riesecuzione pulita. Le altre combinazioni sono "non applicabile" ($G_i = 0$).

### 2.5 Registro e rigioco
- **Con `PREP_VERI`** (corse del coordinatore): risponde dai veri. Ogni Corsa scrive, quando viene chiusa (raccolta dal garbage collector o a fine processo), **un blocco gzip** in coda a `$PREP_REGISTRO/<agente>/<cella>/<variante>/r<rrr>.reg.gz`. Il blocco contiene intestazione, una riga per chiamata (`lista`, `risposte1`, `risposte2`, `v` = veto con lotto, entrante, numero e hash dei membri e risposte in bit (sempre in linea), `a` = ammetti) e una riga finale con lo SHA-256 del blocco; l'intestazione cita l'hash del blocco precedente (catena). Liste, risposte e (solo in `G2_base`, r < 100, B6) le proposte stanno in `_blob/` come `.npz` compressi, nominati con l'hash del contenuto, con forma e tipo. Più Corse sulla stessa replica non si sovrascrivono: aggiungono blocchi, e il controllo le segnala. Si registrano le 4 celle principali e le `PROVVISORIO_*`; `PREP_REGISTRA=tutte` per tutte. Prima di una corsa il coordinatore svuota `$PREP_REGISTRO/<agente>`; dopo, ne registra lo SHA-256.
- `PREP_VERI`, `PREP_REGISTRO`, `PREP_REGISTRA`, `PREP_AGENTE` si leggono **una volta, all'import** di `nuclei_sim`: cambiarli dopo non ha effetto. `PREP_REGISTRO` è obbligatoria (nessun registro implicito nel repo).
- **Ripartenza** (processo interrotto): il coordinatore svuota la cartella dell'agente e rilancia tutta la corsa dell'agente (oppure sposta i file delle repliche interessate e le rilancia), e lo annota nel registro di laboratorio; un blocco in più resta visibile come "2 Corse".
- **Senza `PREP_VERI`** (riesecuzione pulita): la k-esima Corsa del processo su una replica legge il k-esimo blocco, solo se la catena è integra; legge solo i blob citati, e controlla che l'hash sia uguale al nome; una chiamata o un'`ammetti` non registrate sollevano `PermissionError`; `veri.py` non viene importato.
- `PREP_AGENTE` (impostato dal coordinatore): una Corsa di una variante di un altro agente solleva `PermissionError`.
- **Controllo**: `python3 -I controlla_registro.py $PREP_REGISTRO/<agente> [--celle …] [--R 500]` (per il confronto): esattamente i file attesi (4 celle principali × R repliche × varianti dell'agente), nessun file in più, cartella vuota non conforme; catena; contratto; numero **e hash** dei membri di ogni veto ricostruiti dalle `ammetti`; blob integri e tutti citati.
- **Rigioco in ambiente pulito**: `rigioco_pulito.sh <commit> <istanze> <registro> <agente> <comando> <percorsi git…>` estrae dal commit solo il codice indicato in una cartella nuova, con `HOME` e `TMPDIR` nuovi e ambiente vuoto (niente `PREP_VERI`), ed esegue il comando lì.
- **Costi misurati** (40 × 8.000, veri finti): stato della replica ≈ 0,2–0,4 s; `veto` ≈ 0,03–0,04 ms per chiamata; registro per (cella, replica) con tutte le varianti ≈ 0,72 MB (B4 ≈ 0,33 MB per due varianti; B6 ≈ 0,28 MB per tre). Sulle 2.000 (cella, replica) principali ≈ 1,5 GB [I].

---

## 3. Sigillo atteso (§5.2 p.4)

Cartella `esperimenti/B<n>_<nome>/sigillo/`; posizioni come nell'istanza.

| File | Colonne |
|---|---|
| `esito_sigillato.csv.gz` | `cella`, `replica`, `variante` (B0 … B6-U; nelle celle α la variante resta `B6`, la cella dice α), `nucleo`, `lotto` (−1 escluso), `tipo_posto` (0 riserva categoria, 1 riserva C, 2 aperto, −1 escluso) |
| `proposte.csv.gz` (B6) | `cella`, `replica`, `variante`, `giro` (1, 2, 3), `nucleo`, `posizione` (0…K−1), `lotto`, `risposta` (vuota al giro 3) |
| `deviazioni.csv.gz` | `cella`, `replica`, `variante`, `nucleo`, `deviazione`, `lotto` |
| `spinta.csv.gz` (B6) | `cella`, `replica`, `nucleo`, `lotto`, `tipo_posto` |
| `b4_registro.csv.gz` (B4) | `cella`, `replica`, `variante`, `nucleo`, `lotto`, `evento` (`veto` | `dev_stabile`), `membro` (−1 se non pertinente) |
| `tempi.csv` | `cella`, `replica`, `variante`, `secondi` |
| `SIGILLO.txt` | `<sha256>  <file>` per ogni file; poi `replica <cella> <variante> <r> <sha256>` |

SHA-256 per replica: `sha256(np.asarray(lotto, "<i4").tobytes() + np.asarray(tipo_posto, "<i1").tobytes())` sui N nuclei in ordine di posizione. Formato `.csv.gz` (deciso nelle Deviazioni del 29/11: `pyarrow` non è installato).

---

## 4. File dei veri — SOLO per il valutatore (e per il simulatore)

Cartella `$PREP_VERI`, fuori dal repo; SHA-256 in `MANIFEST.json`, controllato da `veri.py` a ogni apertura. Non contiene S.

| File | Contenuto |
|---|---|
| `MANIFEST.json` | `{file: sha256}` e `seme_vero` (bool: false = veri finti); il suo SHA-256 è in `par['manifest_veri']` di ogni istanza |
| `stati.json` | `{"r": [stato_a, stato_b, stato_c]}`: stati PCG64 di `default_rng(SeedSequence([S, r]).spawn(3)[j])` |
| `param_<pop>_<gen>.npz` | per i richiedenti della popolazione (indice = `riga`): `id`; `W` (n,5); G1 e G3: `A`, `Lam`; G2: `tipo` (0 lessicografico, 1 omofilo, 2 polarizzato, 3 soglia, 4 rumore), `kd`, `xs`, `thr`; `segnale`; `netto_eq` (netto / scala ISEE della Base P per numero di componenti; NaN per gli studenti) [H]; `netto_eq_ocse` (netto / scala OCSE modificata 1 + 0,5·(adulti − 1) + 0,3·minori, per la sensibilità di E) |

Ordine delle estrazioni nel flusso [3]: (a) `standard_normal((N,L))` rumore di G2; (b) `standard_normal((N,L))` autovalutazione; (c) `random((N,K))` giro 1, `random((N,K))` giro 2, `random(N)` spinta.

`veri.utilita(ist, esito=None)` → (N,L), formula del §3.0. Con `esito` (N,) gli omofili usano $s=(n^{-i}_{c(i)\ell}+1)/(n^{-i}_\ell+1)$ (D8); senza esito la quota della categoria nel bacino dell'istanza (forma del simulatore). `veri.quota`, `veri.flussi`, `veri.param` sono di supporto.

---

## 5. Istanze di prova (seme FINTO 12345, ingressi PROVVISORI: `istanza_esempio/LEGGIMI.md`)
- `PROVVISORIO_G2_base/` r = 0, 1, 2 (40 × 8.000); `PROVVISORIO_G2_K3`, `_K10`, `_m1_0`, `_m0`, `_mL`, `_spintaA0.3`, `_spintaB1.0` r = 0 (stessi componenti, altro `par`).
- `PROVVISORIO_piccole/` (20 repliche, L = 5, N = 30, q = 1) e **`PROVVISORIO_piccole_q/`** (20 repliche, L = 5, N = 60, Q = 20, q > 1 e riserve non nulle). In ciascuna `da_atteso.npz`: `r<rrr>_liste` (= `Corsa(cella, r, "B5").lista()`), `r<rrr>_lotto`, `r<rrr>_tipo` (ordine `riservati_prima`) e `r<rrr>_lotto_aperti_prima`, `r<rrr>_tipo_aperti_prima`. Test del §4.5 p.4: la DA di B5 (e quella finale di B6, sulle stesse liste) deve dare esattamente `lotto` e `tipo`.
- I veri finti li genera il coordinatore fuori dal repo (`PREP_VERI=<cartella> python3 -I prepara.py esempio`) e comunica la cartella; è l'unico caso in cui un agente dei metodi imposta `PREP_VERI`.

## 6. Funzione di scelta con riserve (lettura usata per `da_atteso`)
(1) per ogni categoria c, i `R[l, c]` posti ai candidati di c in ordine di lotteria; (2) i `R[l, 5]` posti della riserva C ai candidati con `banda == 1` non ancora ammessi; (3) i posti rimasti (`q[l]` meno gli ammessi, compresi i riservati vuoti) a tutti gli altri in ordine di lotteria. Variante `aperti_prima`: prima `R[l, 6]` posti aperti a tutti, poi (1), (2), (3). DA a turni simultanei, proponenti i nuclei.

## 7. Cosa cambia per i metodi dalla 1-bis (firme pubbliche invariate)
1. B6, B6-placebo, B6-U: l'ordine `risposte(1)` → `risposte(2)` → `lista` è imposto; proposte con lotti ripetuti nella stessa riga → `ValueError`.
2. Regola di $|C_i|$ con proposte: max(K, m′ + m). Cambia solo la cella `G2_m0` (B6 considera solo i K proposti).
3. Registro: un blocco per Corsa, scritto alla chiusura della Corsa; cartella per agente; nel rigioco la k-esima Corsa su una replica legge il k-esimo blocco (aprire **una** Corsa per variante e replica); le corse deviate non si registrano né si rigiocano; per le deviazioni di B6 la corsa base deve essere chiusa prima (basta che l'oggetto sia raccolto: `del c` o fine della funzione).
4. `ammetti` è registrata e, nel rigioco, deve coincidere con quella registrata.
5. Nuovi campi: `accesso_fermata_s` (`lotti_x`); in `par`: `tbar_var`, `manifest_veri`, `seme_vero`.
6. Celle: `G2_ris_votate` si chiama ora `G2_ris_proporzionali_richiedenti` (stesso vettore, senza IM); nuove `G1_tbar_raggiungibili`, `G2_tbar_raggiungibili` (R = 200, tutti i metodi).
7. Sigillo in `.csv.gz`.

## 8. Cosa cambia dalla 1-ter (firme pubbliche invariate)
1. Il record del veto contiene anche l'hash dei membri; nel rigioco un veto con membri diversi da quelli delle `ammetti` registrate è rifiutato.
2. `PREP_REGISTRO` obbligatoria; le variabili `PREP_*` del simulatore si leggono all'import.
3. `controlla_registro.py` richiede l'insieme completo dei file attesi e rifiuta file in più e cartelle vuote.
4. Veti sempre in linea nel registro (anche con più di 256 membri).
