A2 accessibilità (#22): `python run.py` rifà tutto da `esperimenti/_cache/A2_accessibilita/raw/` (verifica gli SHA-256 e si ferma se un hash è diverso); `python test_a2.py` ricalcola gli invarianti dalle matrici. Pre-registrazione: `esecuzioni/00_preregistrazione.txt`. Deviazione: `esecuzioni/01_deviazione.txt`. Registro: `esecuzioni/registro.txt`. Requisiti: `requirements.txt` e Java 21.

## Consegne per A1 (criteri 0 e 3), dalla deviazione 01 (esecuzioni 4-5)
- **Ordine delle colonne (lotti)**: `tabelle/lotti_ordine.csv`.
  - `colonna` va da 0 a 432. Le colonne 0…344 sono i 345 lotti del bacino (`in_bacino = True`); seguono E00170, i 37 lotti da riusare a capacità 0 e i 50 lotti GFU.
  - `x`, `y` sono il punto d'accesso P* sul bordo del lotto; `a` è il tratto di aggancio in metri.
- **Criterio 3 (servizi a piedi)**: `tabelle/criterio3_servizi_piedi.csv`, una riga per lotto, minuti porta a porta a 4,5 km/h.
  - `t_nido`, `t_infanzia`, `t_primaria`, `t_sec1`, `t_mmg`: tempo al servizio più vicino in tempo.
  - `t_medio`: il valore grezzo del criterio 3. `t_medio_v36`: lo stesso a 3,6 km/h (S9).
  - `x3_percentile`: rango percentile invertito sui 345 lotti, solo per controllo.
- **Criterio 0 (t̄_i(ℓ) per nucleo)**: `esperimenti/_cache/A2_accessibilita/out/tbar_base.npy`.
  - Array float32 (343.108, 433) in minuti. Non è versionato perché pesa circa 590 MB; lo rigenera `run.py`. Lo SHA-256, calcolato sui byte dell'array, è in `tabelle/esito.json`.
  - Righe nell'ordine di `P_popolazione_v4/tabelle/richiedenti_base.csv.gz`. La mappa riga → id, con `categoria`, `tutte_fuori_milano` e `solo_cura`, è in `out/nuclei_ordine.csv.gz`. Colonne come in `lotti_ordine.csv`.
  - x̃₀ = 1 − min(1, t̄/90). Lettura: `np.load(".../tbar_base.npy", mmap_mode="r")[:, :345]`.
  - **Regola della cura (DECISIONI 29/11, punto 8)**: nella base il medico è quello più vicino al lotto in tempo. La variante obbligatoria a valle, con il medico vicino alla residenza attuale, è `out/tbar_S8_residenza.npy` (stesso formato).
  - Avvertenza per A1: con la regola base, la cura si sovrappone a `t_mmg` del criterio 3. Lo Spearman è in `esito.json`.
- **Regole di t̄** (pre-registrazione §2 e deviazione §2-§6):
  - tempo = min(R5 trasporto pubblico + piedi, solo piedi), porta a porta, cioè più l'aggancio dell'origine e della destinazione a 4,5 km/h;
  - mediana sulle partenze di martedì 17/11/2026 tra le 07:00 e le 09:00;
  - scuola: quella del livello più vicina al lotto in tempo;
  - ancora fuori Milano: tempo fino alla stazione di Milano più vicina in tempo, più 30 min;
  - coppia non raggiungibile entro 150 min: vale 150 (le sensibilità S10 usano 120, 180 ed "escluso").
- **Diagnostica**: `tabelle/accesso_fermate.csv` (accesso in secondi alle fermate servite) e `tabelle/I1_coppie_non_raggiungibili.csv`.
- **A-V2**: Dennis usa SOLO `tabelle/AV2_campione_cieco.csv`. I tempi del modello stanno solo in cache.
- **Popolazioni di scenario** (`python scenari.py`, aggiunta a registro, punti 24-26): `out/tbar_<scenario>.npy` per S9_q05, S9_q09, S2_stud50k, S2_stud90k, con le stesse regole e la stessa forma (N_scenario, 433). Le righe seguono l'ordine dei richiedenti della popolazione rigenerata con `P_popolazione_v4/run.py` (`genera`, seme 20261122). La mappa riga → id è in `out/nuclei_ordine_<scenario>.csv.gz`; gli SHA-256 sono in `tabelle/esito_scenari.json`. Per S5_conviventi, S10_s0, S10_s1 e S3_annunci le ancore e gli id coincidono con la base: si usa `tbar_base.npy`.
- **Aggiunte del 1/12** (`python aggiunte.py`, registro punti 27-28):
  - `out/tbar_na_escluso.npy`: base, stesso formato di `tbar_base.npy`. Le coppie non raggiungibili sono escluse dalla media; se da un lotto nessuna ancora del nucleo è raggiungibile, vale 150. Il conteggio di questi casi e lo SHA-256 sono in `tabelle/esito_aggiunte.json`.
  - `tabelle/lotti_accesso_oltre_850s.csv`: lotto, secondi a piedi alla fermata servita più vicina, `oltre_1200`.
