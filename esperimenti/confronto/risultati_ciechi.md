# Risultati ciechi del confronto B0–B6 (§5 del report, scritta PRIMA della chiave)

Scritto il 2026-12-09 dall'agente del confronto (revisore-metodologico in quel ruolo), **senza la chiave**: i metodi compaiono solo come codici `M…`. Non ho cercato di risalire ai metodi da cartelle, tempi, numero di file o hash dei sigilli. Non interpreto chi sia chi. La cecità è parziale per costruzione (congiunta §5.2 p.6): alcune metriche esistono solo per alcuni codici (Ω, a_sys e proposte; registro dei veti), e lo dico senza trarne conseguenze. Marche: [V] verificato in sessione; [I] inferenza; [H] lettura da approvare; [L] lacuna.

## 0. Ingressi e verifiche
- Tabelle del valutatore (fase metriche, eseguita dal coordinatore con `metriche_cieche.py`): `_cache/confronto_risultati/metriche.csv.gz` e `sottogruppi.csv.gz`. Gli SHA-256 coincidono con `risultati/grandi_sha256.txt` (336bd9c0…, 5530d275…) [V]. In più `risultati/deterministiche.csv.gz`, `guadagni.csv.gz`, `b4_registro.csv` e `veri.json`, con `seme_vero: true`, cioè veri del confronto e non finti [V].
- 92 celle e 11 codici; nelle 4 celle principali 500 repliche per codice [V].
- Calcoli miei, fuori dal repo: `scratchpad/cieco/`, con `tab.py`, `principali.csv`, `controlli.csv`, `omega.csv`, `guadagni.csv` e `sottogruppi_medie.csv`. IC = bootstrap percentile al 95% sulle repliche, B = 10.000, seme 20261129, la stessa matrice d'indici del valutatore (`valuta.boot_media`). Gli IC qui sono descrittivi: quelli che accompagnano la decisione si calcolano al gradino di Holm dopo la chiave (§4.1).

### 0.1 Le modifiche del coordinatore al valutatore e il driver cieco
Ho riletto il diff di `valuta.py` da 60c7c0a4… (la mia consegna del 7/12) e `metriche_cieche.py` (86700ef3…). **Mi vanno bene**, con una correzione mia in `decidi` (§0.2).
1. **Riuso nelle celle con R = 200** (r. 249): `x[:, :par["R"]]` prende le prime R repliche della cella base, come prescrive il §5.5. Era un mio difetto: con array di forma diversa la fase si fermava prima di calcolare. La correzione è giusta e minima.
2. **Ripresa dopo un riavvio** (`CONFRONTO_RIPRENDI`): salta le celle con le tre tabelle già scritte. Le principali si rifanno, salvo con `tutte`, usata solo per i passi finali dopo un'esecuzione terminata normalmente. Il calcolo è deterministico, quindi i risultati sono uguali [I]. Va bene.
3. **`metriche_cieche.py`**:
   - sostituisce i nomi con i codici in lettura, sulle tabelle e sulle righe `replica` dei SIGILLO copiati;
   - gli SHA-256 dei file restano quelli originali;
   - dà a `spinta.csv.gz` il codice di B6 tramite `CONFRONTO_SPINTA_VARIANTE`, come avevo previsto (H-V2);
   - legge `b4_registro` con le sole colonne che il valutatore usa (`nunique(nucleo)` per gruppo: risultato identico);
   - legge con colonne intere le `deviazioni` che hanno la sola intestazione.

   Nessuna di queste scelte cambia un numero [V, lettura del codice].

### 0.2 Correzione mia prima della chiave (deviazione da registrare, 9/12)
I controlli ciechi (§1) mostrano che la regola di riuso H-V12 in fase metriche era **troppo larga**. Nelle celle non principali riusa dalla cella `<gen>_base` **ogni** codice assente nella cella, anche quelli che il conto non prevede lì. Il conto ha 10 varianti per cella, i codici sono 11. Quegli esiti, valutati sull'istanza di un'altra cella, violano capacità o riserve.

In fase metriche questo non cambia nulla per le 4 celle principali, che non hanno riuso. In `decidi` però avrebbe contaminato le parti descrittive (multiverso, sensibilità).

Correzione in `fase_decidi`, **prima** della chiave e senza guardare gli esiti per metodo. Dopo la rinomina si tolgono, e si elencano in `decisioni.json → _controllo_riuso`:
- (a) le coppie (cella, variante) che il conto non prevede;
- (b) i riusi dove il conto dice `cambia_input = 1`;
- (c) le coppie con violazioni di capacità o di riserve.

Test nuovo t14; 28 controlli su 28 passano [V]. `valuta.py` va da b7f79c71… a **4ebf8c85…**, `test_valuta.py` a 8c538b32….

## 1. Controlli (§4.5 p.2; sigillo; riuso)
- **Celle principali** (G1_base, G2_base, G1_S5_conviventi, G2_S5_conviventi; 5.500 esiti ciascuna, cioè 11 codici × 500) [V]:
  - `viol_cap` = 0, `viol_ris` = 0, `incoerenti` = 0, `mancanti` = 0;
  - `sha_ok` = 1 in 22.000 su 22.000: l'esito letto coincide con l'hash per replica del sigillo;
  - riuso = 0.
- **Tutte le 92 celle**:
  - 220.800 esiti; `incoerenti` = 0, `mancanti` = 0;
  - `sha_ok` = 1 in 160.000 su 160.000 esiti propri. Gli altri 60.800 sono riusati: non hanno un hash proprio nel sigillo della cella;
  - **violazioni solo negli esiti riusati** (9.309 su 60.800); negli esiti propri nessuna [V].
- **Anomalie (da chiudere dopo la chiave, prima di riportare le celle interessate):**
  - **A1. Riuso di un codice che le celle non prevedono.** Il codice **M7b6922** ha esiti propri solo nelle 4 celle principali. La regola H-V12 lo ha riusato in tutte le altre celle con popolazione base. Nelle celle dove istanza, capacità o riserve cambiano, quegli esiti violano i vincoli (per esempio nel 100% delle repliche in G1_S9_q05, G2_kappa10.4 e G2_ris_senza_C). Il filtro del §0.2 lo toglie dove il conto non lo prevede.
  - **A2. Riuso ammesso dal conto ma non valido.** In G1_DD1a e G2_DD1a il codice **M13bd28** è riusato e viola la capacità nel 55% delle repliche [V]. Il conto, pubblico, per queste due celle dichiara `cambia_input = 0` per una sola variante [V]. Se il riuso di M13bd28 è quello previsto dal conto (lo dirà la chiave), allora con DD-1 (a) cambia T\* e quindi Q, ma il conto non ha visto la variazione dell'input: quegli esiti non valgono per la cella. Il filtro (c) li toglie; DD-1 (a) è anche sensibilità della primaria (§5.6), quindi per quel metodo in quella cella:
    - o lo si riesegue (R = 200, poche ore [I]);
    - o lo si dichiara mancante.

    **Da decidere** (coordinatore/Dennis).
- **Q e capacità** (deterministiche): nelle 4 celle principali Q medio è 825,5. Per replica: q per lotto in mediana 8,9; quartili 3,4 e 22,2; minimo 1,0; massimo 131,3 [V]. È lo stesso in tutte e quattro: lotti, capacità e lotteria coincidono.

## 2. Una proprietà delle istanze che pesa sulla regola delle 4 celle [V]
Sulle istanze pubbliche (manifest delle repliche 0, 17, 250):
- **G1_base e G1_S5_conviventi** differiscono solo per i componenti `nuclei` e `lotti_ris`: con S5 la quota delle giovani coppie passa da 0,004 a 0,015 nel vettore delle riserve. Segnali, t̄, lotti, capacità e lotteria sono identici.
- **G1 e G2** differiscono solo per i `segnali`.

Di conseguenza, per ogni codice, S5 dà quasi gli stessi risultati della base. La massima differenza assoluta S5 − base, su codici e generatori, è:

| Metrica | Max \|S5 − base\| |
|---|---|
| r̄ | 0,0021 |
| J | 0,026 |
| e | 0,0002 |
| D̃cat | 0,0042 |
| S_coop | 0,0043 |
| e₃ (giovani coppie) | 0,021 |

Conseguenze, da dichiarare (congiunta §1.3, §4.1, M5) [I]:
- Le "4 celle principali" valgono di fatto come **2 coppie quasi duplicate** (G1 e G2). La regola "passa in tutte e quattro" (intersezione-unione) resta formalmente la stessa. La sua potenza è più alta del valore 0,43 calcolato per celle indipendenti, e la robustezza alla popolazione che dovrebbe dare è debole: S5 cambia solo le giovani coppie.
- La congiunta (§2.5, M5) dice che base e S5 "non sono appaiate sulle preferenze". Nelle istanze vere i segnali sono identici, quindi in pratica lo sono.

Questo **non** cambia la regola: va nei limiti del report.

## 3. Metriche del §3 nelle celle principali
Per brevità riporto G1_base e G2_base; per S5 vale il §2, con differenze entro 0,005 salvo J ed e₃. Il file completo per tutte e 4 le celle è `scratchpad/cieco/principali.csv`. Formato: media [IC 95%]; R = 500 per tutte le metriche, salvo `S_coop` sui lotti da riusare (al più 21 repliche non definite per un codice).

**Rango medio normalizzato vero r̄ (↓)**

| Codice | G1_base | G2_base |
|---|---|---|
| M0b257b | 0.508 [0.504; 0.512] | 0.407 [0.403; 0.410] |
| M13bd28 | 0.648 [0.644; 0.652] | 0.615 [0.612; 0.618] |
| M4be04c | 0.440 [0.435; 0.445] | 0.340 [0.336; 0.343] |
| M53a8eb | 0.563 [0.558; 0.568] | 0.581 [0.577; 0.584] |
| M719b4d | 0.561 [0.556; 0.566] | 0.588 [0.585; 0.591] |
| M79c8cf | 0.309 [0.302; 0.315] | 0.322 [0.318; 0.326] |
| M7b6922 | 0.318 [0.312; 0.325] | 0.327 [0.323; 0.331] |
| M83dae0 | 0.460 [0.456; 0.465] | 0.383 [0.380; 0.387] |
| M94c126 | 0.581 [0.576; 0.587] | 0.579 [0.574; 0.583] |
| Meea24d | 0.472 [0.467; 0.476] | 0.393 [0.389; 0.396] |
| Mf466c0 | 0.444 [0.439; 0.449] | 0.343 [0.340; 0.346] |

**Quota nei primi 3 veri T3 (↑)**

| Codice | G1_base | G2_base |
|---|---|---|
| M0b257b | 0.038 [0.036; 0.040] | 0.110 [0.108; 0.113] |
| M13bd28 | 0.020 [0.019; 0.021] | 0.026 [0.025; 0.027] |
| M4be04c | 0.073 [0.070; 0.075] | 0.157 [0.154; 0.160] |
| M53a8eb | 0.043 [0.041; 0.045] | 0.035 [0.034; 0.036] |
| M719b4d | 0.044 [0.042; 0.046] | 0.034 [0.033; 0.035] |
| M79c8cf | 0.095 [0.092; 0.098] | 0.155 [0.152; 0.158] |
| M7b6922 | 0.093 [0.090; 0.096] | 0.153 [0.150; 0.156] |
| M83dae0 | 0.065 [0.063; 0.068] | 0.132 [0.130; 0.135] |
| M94c126 | 0.059 [0.057; 0.062] | 0.045 [0.043; 0.047] |
| Meea24d | 0.063 [0.061; 0.066] | 0.130 [0.127; 0.132] |
| Mf466c0 | 0.070 [0.067; 0.073] | 0.148 [0.145; 0.151] |

**r̄ con gli esclusi (rango L+1) (↓)**

| Codice | G1_base | G2_base |
|---|---|---|
| M0b257b | 0.920 [0.919; 0.920] | 0.896 [0.896; 0.897] |
| M13bd28 | 0.962 [0.962; 0.962] | 0.959 [0.958; 0.959] |
| M4be04c | 0.951 [0.950; 0.951] | 0.968 [0.967; 0.968] |
| M53a8eb | 0.953 [0.953; 0.954] | 0.955 [0.955; 0.956] |
| M719b4d | 0.950 [0.950; 0.951] | 0.953 [0.953; 0.954] |
| M79c8cf | 0.947 [0.947; 0.948] | 0.932 [0.931; 0.932] |
| M7b6922 | 0.947 [0.947; 0.948] | 0.932 [0.931; 0.932] |
| M83dae0 | 0.946 [0.945; 0.946] | 0.934 [0.934; 0.935] |
| M94c126 | 0.992 [0.992; 0.992] | 0.992 [0.992; 0.992] |
| Meea24d | 0.946 [0.945; 0.946] | 0.935 [0.934; 0.935] |
| Mf466c0 | 0.948 [0.948; 0.949] | 0.967 [0.967; 0.968] |

**Invidia giustificata J su T* (↓)**

| Codice | G1_base | G2_base |
|---|---|---|
| M0b257b | 0.991 [0.991; 0.991] | 0.980 [0.979; 0.980] |
| M13bd28 | 0.087 [0.086; 0.087] | 0.083 [0.083; 0.084] |
| M4be04c | 0.922 [0.915; 0.929] | 0.697 [0.674; 0.719] |
| M53a8eb | 0.669 [0.657; 0.683] | 0.677 [0.663; 0.690] |
| M719b4d | 0.706 [0.698; 0.714] | 0.695 [0.686; 0.704] |
| M79c8cf | 0.911 [0.904; 0.917] | 0.560 [0.539; 0.580] |
| M7b6922 | 0.910 [0.904; 0.917] | 0.535 [0.515; 0.555] |
| M83dae0 | 0.799 [0.784; 0.814] | 0.367 [0.349; 0.386] |
| M94c126 | 0.997 [0.997; 0.997] | 0.997 [0.997; 0.997] |
| Meea24d | 0.776 [0.760; 0.792] | 0.335 [0.319; 0.353] |
| Mf466c0 | 0.912 [0.905; 0.918] | 0.671 [0.649; 0.693] |

**Tasso di esclusione e su T* (↓)**

| Codice | G1_base | G2_base |
|---|---|---|
| M0b257b | 0.841 [0.840; 0.842] | 0.828 [0.828; 0.829] |
| M13bd28 | 0.897 [0.897; 0.897] | 0.897 [0.897; 0.897] |
| M4be04c | 0.914 [0.913; 0.914] | 0.952 [0.951; 0.952] |
| M53a8eb | 0.897 [0.896; 0.897] | 0.897 [0.896; 0.897] |
| M719b4d | 0.890 [0.890; 0.890] | 0.891 [0.890; 0.891] |
| M79c8cf | 0.924 [0.923; 0.925] | 0.901 [0.900; 0.901] |
| M7b6922 | 0.923 [0.922; 0.924] | 0.900 [0.900; 0.900] |
| M83dae0 | 0.902 [0.901; 0.902] | 0.895 [0.895; 0.895] |
| M94c126 | 0.982 [0.982; 0.982] | 0.983 [0.982; 0.983] |
| Meea24d | 0.900 [0.899; 0.901] | 0.895 [0.894; 0.895] |
| Mf466c0 | 0.909 [0.908; 0.910] | 0.951 [0.950; 0.952] |

**Posti vuoti V (↓)**

| Codice | G1_base | G2_base |
|---|---|---|
| M0b257b | 0.027 [0.024; 0.030] | 0.000 [0.000; 0.001] |
| M13bd28 | 0.000 [0.000; 0.000] | 0.000 [0.000; 0.000] |
| M4be04c | 0.091 [0.086; 0.097] | 0.505 [0.499; 0.511] |
| M53a8eb | 0.000 [0.000; 0.000] | 0.000 [0.000; 0.000] |
| M719b4d | 0.000 [0.000; 0.000] | 0.000 [0.000; 0.000] |
| M79c8cf | 0.135 [0.127; 0.144] | 0.006 [0.005; 0.008] |
| M7b6922 | 0.128 [0.120; 0.136] | 0.005 [0.004; 0.006] |
| M83dae0 | 0.033 [0.030; 0.037] | 0.001 [0.000; 0.001] |
| M94c126 | 0.000 [0.000; 0.000] | 0.000 [0.000; 0.000] |
| Meea24d | 0.028 [0.025; 0.031] | 0.000 [0.000; 0.001] |
| Mf466c0 | 0.091 [0.086; 0.097] | 0.508 [0.502; 0.513] |

**Assegnati di T* |A| (numero)**

| Codice | G1_base | G2_base |
|---|---|---|
| M0b257b | 637.8 [634.1; 641.4] | 688.3 [686.2; 690.3] |
| M13bd28 | 413.6 [412.3; 415.0] | 413.6 [412.3; 415.0] |
| M4be04c | 346.4 [343.3; 349.5] | 193.8 [191.4; 196.2] |
| M53a8eb | 414.3 [412.9; 415.7] | 413.8 [412.4; 415.2] |
| M719b4d | 440.8 [439.4; 442.1] | 438.3 [437.0; 439.7] |
| M79c8cf | 304.1 [300.0; 308.2] | 398.7 [397.0; 400.4] |
| M7b6922 | 307.4 [303.5; 311.4] | 400.8 [399.1; 402.5] |
| M83dae0 | 394.0 [391.5; 396.5] | 420.6 [419.1; 422.1] |
| M94c126 | 72.3 [71.8; 72.8] | 69.9 [69.4; 70.4] |
| Meea24d | 401.1 [398.7; 403.5] | 422.8 [421.3; 424.2] |
| Mf466c0 | 365.4 [362.2; 368.5] | 196.8 [194.4; 199.1] |

**Sostenibilità S_coop, non studenti (↑)**

| Codice | G1_base | G2_base |
|---|---|---|
| M0b257b | 0.183 [0.181; 0.186] | 0.166 [0.164; 0.169] |
| M13bd28 | 0.297 [0.295; 0.299] | 0.297 [0.295; 0.299] |
| M4be04c | 0.345 [0.341; 0.348] | 0.334 [0.331; 0.338] |
| M53a8eb | 0.298 [0.295; 0.300] | 0.298 [0.296; 0.300] |
| M719b4d | 0.305 [0.302; 0.307] | 0.305 [0.303; 0.307] |
| M79c8cf | 0.461 [0.456; 0.466] | 0.367 [0.364; 0.369] |
| M7b6922 | 0.462 [0.457; 0.468] | 0.365 [0.363; 0.368] |
| M83dae0 | 0.349 [0.346; 0.353] | 0.332 [0.330; 0.335] |
| M94c126 | 0.525 [0.518; 0.533] | 0.572 [0.564; 0.580] |
| Meea24d | 0.340 [0.337; 0.343] | 0.328 [0.326; 0.331] |
| Mf466c0 | 0.352 [0.349; 0.355] | 0.337 [0.334; 0.340] |

**S_coop sui lotti nuovi**

| Codice | G1_base | G2_base |
|---|---|---|
| M0b257b | 0.208 [0.205; 0.212] | 0.181 [0.179; 0.184] |
| M13bd28 | 0.282 [0.280; 0.285] | 0.282 [0.280; 0.285] |
| M4be04c | 0.372 [0.368; 0.377] | 0.341 [0.338; 0.345] |
| M53a8eb | 0.283 [0.280; 0.285] | 0.283 [0.281; 0.285] |
| M719b4d | 0.287 [0.285; 0.289] | 0.287 [0.285; 0.290] |
| M79c8cf | 0.536 [0.531; 0.542] | 0.381 [0.378; 0.384] |
| M7b6922 | 0.536 [0.530; 0.541] | 0.379 [0.376; 0.382] |
| M83dae0 | 0.377 [0.373; 0.381] | 0.340 [0.337; 0.343] |
| M94c126 | 0.478 [0.470; 0.486] | 0.530 [0.521; 0.538] |
| Meea24d | 0.364 [0.360; 0.368] | 0.334 [0.331; 0.337] |
| Mf466c0 | 0.375 [0.371; 0.379] | 0.342 [0.338; 0.346] |

**S_coop sui lotti da riusare**

| Codice | G1_base | G2_base |
|---|---|---|
| M0b257b | 0.018 [0.015; 0.020] | 0.043 [0.038; 0.048] |
| M13bd28 | 0.430 [0.422; 0.437] | 0.430 [0.422; 0.437] |
| M4be04c | 0.233 [0.227; 0.240] | 0.305 [0.297; 0.313] |
| M53a8eb | 0.435 [0.427; 0.444] | 0.440 [0.432; 0.448] |
| M719b4d | 0.462 [0.454; 0.470] | 0.465 [0.457; 0.473] |
| M79c8cf | 0.211 [0.205; 0.218] | 0.285 [0.279; 0.292] |
| M7b6922 | 0.212 [0.206; 0.219] | 0.286 [0.279; 0.293] |
| M83dae0 | 0.228 [0.221; 0.234] | 0.290 [0.284; 0.297] |
| M94c126 | 1.000 [1.000; 1.000] | 1.000 [1.000; 1.000] |
| Meea24d | 0.231 [0.224; 0.237] | 0.297 [0.291; 0.304] |
| Mf466c0 | 0.255 [0.249; 0.262] | 0.317 [0.309; 0.325] |

**S_dev (canone OMI) (↑)**

| Codice | G1_base | G2_base |
|---|---|---|
| M0b257b | 0.069 [0.067; 0.071] | 0.059 [0.057; 0.060] |
| M13bd28 | 0.129 [0.127; 0.132] | 0.129 [0.127; 0.132] |
| M4be04c | 0.157 [0.154; 0.161] | 0.156 [0.152; 0.159] |
| M53a8eb | 0.129 [0.127; 0.131] | 0.129 [0.126; 0.132] |
| M719b4d | 0.123 [0.120; 0.125] | 0.122 [0.120; 0.125] |
| M79c8cf | 0.196 [0.192; 0.200] | 0.148 [0.145; 0.151] |
| M7b6922 | 0.197 [0.193; 0.201] | 0.147 [0.144; 0.150] |
| M83dae0 | 0.142 [0.139; 0.145] | 0.133 [0.131; 0.136] |
| M94c126 | 0.207 [0.202; 0.213] | 0.218 [0.213; 0.224] |
| Meea24d | 0.138 [0.135; 0.141] | 0.131 [0.129; 0.134] |
| Mf466c0 | 0.150 [0.147; 0.153] | 0.152 [0.149; 0.155] |

**Diversità per categorie D̃cat (↑)**

| Codice | G1_base | G2_base |
|---|---|---|
| M0b257b | 0.582 [0.579; 0.586] | 0.591 [0.589; 0.594] |
| M13bd28 | 0.958 [0.957; 0.959] | 0.958 [0.957; 0.959] |
| M4be04c | 0.935 [0.933; 0.936] | 0.844 [0.843; 0.846] |
| M53a8eb | 0.936 [0.935; 0.938] | 0.957 [0.956; 0.958] |
| M719b4d | 1.021 [1.020; 1.021] | 1.019 [1.019; 1.020] |
| M79c8cf | 0.976 [0.974; 0.978] | 1.017 [1.016; 1.018] |
| M7b6922 | 0.981 [0.979; 0.983] | 1.018 [1.017; 1.019] |
| M83dae0 | 1.004 [1.003; 1.006] | 1.018 [1.018; 1.019] |
| M94c126 | 1.026 [1.026; 1.026] | 1.026 [1.025; 1.026] |
| Meea24d | 1.006 [1.005; 1.007] | 1.018 [1.018; 1.019] |
| Mf466c0 | 0.999 [0.998; 1.000] | 0.876 [0.875; 0.878] |

**Diversità per età D̃età (↑)**

| Codice | G1_base | G2_base |
|---|---|---|
| M0b257b | 0.638 [0.635; 0.641] | 0.620 [0.618; 0.623] |
| M13bd28 | 0.958 [0.957; 0.959] | 0.958 [0.957; 0.959] |
| M4be04c | 0.932 [0.931; 0.933] | 0.842 [0.840; 0.844] |
| M53a8eb | 0.953 [0.952; 0.953] | 0.957 [0.956; 0.958] |
| M719b4d | 0.972 [0.971; 0.972] | 0.973 [0.972; 0.974] |
| M79c8cf | 0.929 [0.928; 0.931] | 0.961 [0.960; 0.962] |
| M7b6922 | 0.936 [0.934; 0.937] | 0.962 [0.961; 0.964] |
| M83dae0 | 0.955 [0.954; 0.956] | 0.966 [0.965; 0.967] |
| M94c126 | 0.917 [0.916; 0.918] | 0.916 [0.915; 0.918] |
| Meea24d | 0.956 [0.955; 0.957] | 0.966 [0.966; 0.967] |
| Mf466c0 | 0.956 [0.954; 0.957] | 0.862 [0.860; 0.864] |

**Esposizione E (→ 0)**

| Codice | G1_base | G2_base |
|---|---|---|
| M0b257b | 0.377 [0.370; 0.383] | 0.373 [0.368; 0.378] |
| M13bd28 | -0.009 [-0.014; -0.003] | -0.009 [-0.014; -0.003] |
| M4be04c | 0.201 [0.193; 0.210] | 0.081 [0.074; 0.089] |
| M53a8eb | -0.009 [-0.015; -0.004] | -0.009 [-0.014; -0.004] |
| M719b4d | -0.017 [-0.022; -0.012] | -0.016 [-0.021; -0.011] |
| M79c8cf | 0.403 [0.391; 0.415] | 0.133 [0.125; 0.141] |
| M7b6922 | 0.399 [0.388; 0.411] | 0.130 [0.123; 0.138] |
| M83dae0 | 0.208 [0.199; 0.217] | 0.094 [0.087; 0.100] |
| M94c126 | -0.004 [-0.018; 0.010] | 0.015 [0.001; 0.029] |
| Meea24d | 0.196 [0.188; 0.205] | 0.089 [0.082; 0.096] |
| Mf466c0 | 0.181 [0.172; 0.190] | 0.069 [0.061; 0.077] |

**Scrematura S_cr (↓)**

| Codice | G1_base | G2_base |
|---|---|---|
| M0b257b | 0.143 [0.139; 0.146] | 0.158 [0.155; 0.162] |
| M13bd28 | 0.028 [0.027; 0.029] | 0.028 [0.027; 0.029] |
| M4be04c | 0.052 [0.049; 0.054] | 0.050 [0.048; 0.052] |
| M53a8eb | 0.028 [0.027; 0.029] | 0.028 [0.027; 0.029] |
| M719b4d | 0.074 [0.073; 0.076] | 0.077 [0.076; 0.079] |
| M79c8cf | 0.187 [0.181; 0.192] | 0.115 [0.113; 0.117] |
| M7b6922 | 0.189 [0.184; 0.195] | 0.114 [0.112; 0.116] |
| M83dae0 | 0.087 [0.084; 0.089] | 0.084 [0.082; 0.086] |
| M94c126 | 0.696 [0.693; 0.699] | 0.699 [0.696; 0.702] |
| Meea24d | 0.081 [0.079; 0.084] | 0.081 [0.079; 0.083] |
| Mf466c0 | 0.088 [0.085; 0.090] | 0.060 [0.058; 0.063] |

**Quota sotto 16k fra gli assegnati non studenti**

| Codice | G1_base | G2_base |
|---|---|---|
| M0b257b | 0.873 [0.871; 0.875] | 0.874 [0.872; 0.877] |
| M13bd28 | 0.775 [0.773; 0.776] | 0.775 [0.773; 0.776] |
| M4be04c | 0.749 [0.746; 0.751] | 0.755 [0.753; 0.758] |
| M53a8eb | 0.774 [0.772; 0.776] | 0.775 [0.773; 0.777] |
| M719b4d | 0.798 [0.796; 0.799] | 0.800 [0.798; 0.802] |
| M79c8cf | 0.711 [0.707; 0.714] | 0.759 [0.757; 0.761] |
| M7b6922 | 0.708 [0.704; 0.712] | 0.760 [0.758; 0.762] |
| M83dae0 | 0.775 [0.773; 0.778] | 0.780 [0.778; 0.781] |
| M94c126 | 0.883 [0.880; 0.886] | 0.887 [0.883; 0.890] |
| Meea24d | 0.780 [0.778; 0.782] | 0.783 [0.781; 0.785] |
| Mf466c0 | 0.771 [0.768; 0.773] | 0.764 [0.762; 0.767] |

**Quota della banda C fra gli assegnati non studenti**

| Codice | G1_base | G2_base |
|---|---|---|
| M0b257b | 0.181 [0.179; 0.184] | 0.166 [0.164; 0.169] |
| M13bd28 | 0.223 [0.221; 0.225] | 0.223 [0.221; 0.225] |
| M4be04c | 0.233 [0.231; 0.236] | 0.232 [0.229; 0.235] |
| M53a8eb | 0.226 [0.224; 0.228] | 0.225 [0.223; 0.226] |
| M719b4d | 0.297 [0.295; 0.298] | 0.300 [0.298; 0.301] |
| M79c8cf | 0.343 [0.340; 0.346] | 0.319 [0.317; 0.320] |
| M7b6922 | 0.344 [0.341; 0.347] | 0.318 [0.316; 0.320] |
| M83dae0 | 0.299 [0.297; 0.301] | 0.301 [0.299; 0.303] |
| M94c126 | 0.881 [0.877; 0.884] | 0.886 [0.882; 0.889] |
| Meea24d | 0.296 [0.294; 0.298] | 0.299 [0.298; 0.301] |
| Mf466c0 | 0.296 [0.294; 0.299] | 0.260 [0.257; 0.263] |

**Studenti: quota fra gli assegnati / quota in T***

| Codice | G1_base | G2_base |
|---|---|---|
| M0b257b | 0.146 [0.133; 0.159] | 0.007 [0.005; 0.009] |
| M13bd28 | 0.994 [0.982; 1.006] | 0.994 [0.982; 1.006] |
| M4be04c | 1.209 [1.192; 1.226] | 1.176 [1.150; 1.201] |
| M53a8eb | 1.001 [0.988; 1.014] | 1.000 [0.989; 1.011] |
| M719b4d | 0.762 [0.753; 0.771] | 0.787 [0.777; 0.796] |
| M79c8cf | 1.312 [1.290; 1.335] | 0.915 [0.902; 0.928] |
| M7b6922 | 1.297 [1.275; 1.319] | 0.909 [0.897; 0.921] |
| M83dae0 | 0.945 [0.931; 0.958] | 0.845 [0.834; 0.856] |
| M94c126 | 0.060 [0.051; 0.068] | 0.047 [0.039; 0.055] |
| Meea24d | 0.917 [0.904; 0.930] | 0.839 [0.828; 0.850] |
| Mf466c0 | 0.988 [0.974; 1.003] | 1.133 [1.109; 1.157] |

**Quota della capacità andata a studenti**

| Codice | G1_base | G2_base |
|---|---|---|
| M0b257b | 0.038 [0.034; 0.041] | 0.002 [0.001; 0.002] |
| M13bd28 | 0.171 [0.170; 0.173] | 0.171 [0.170; 0.173] |
| M4be04c | 0.173 [0.171; 0.175] | 0.095 [0.093; 0.097] |
| M53a8eb | 0.172 [0.171; 0.173] | 0.171 [0.170; 0.172] |
| M719b4d | 0.139 [0.138; 0.140] | 0.143 [0.143; 0.144] |
| M79c8cf | 0.162 [0.159; 0.164] | 0.152 [0.151; 0.153] |
| M7b6922 | 0.162 [0.159; 0.164] | 0.152 [0.151; 0.153] |
| M83dae0 | 0.154 [0.153; 0.156] | 0.148 [0.147; 0.148] |
| M94c126 | 0.105 [0.105; 0.106] | 0.104 [0.104; 0.104] |
| Meea24d | 0.152 [0.151; 0.154] | 0.147 [0.146; 0.148] |
| Mf466c0 | 0.149 [0.147; 0.150] | 0.092 [0.091; 0.094] |

**Tenuta Ten (↑)**

| Codice | G1_base | G2_base |
|---|---|---|
| M0b257b | 0.241 [0.237; 0.245] | 0.211 [0.208; 0.214] |
| M13bd28 | 0.280 [0.277; 0.283] | 0.285 [0.283; 0.288] |
| M4be04c | 0.473 [0.469; 0.477] | 0.467 [0.463; 0.470] |
| M53a8eb | 0.323 [0.319; 0.327] | 0.302 [0.300; 0.305] |
| M719b4d | 0.332 [0.329; 0.336] | 0.304 [0.301; 0.306] |
| M79c8cf | 0.630 [0.624; 0.637] | 0.472 [0.468; 0.475] |
| M7b6922 | 0.629 [0.623; 0.636] | 0.471 [0.468; 0.475] |
| M83dae0 | 0.470 [0.466; 0.475] | 0.426 [0.423; 0.429] |
| M94c126 | 0.461 [0.454; 0.469] | 0.475 [0.467; 0.482] |
| Meea24d | 0.457 [0.453; 0.461] | 0.420 [0.417; 0.423] |
| Mf466c0 | 0.482 [0.478; 0.487] | 0.471 [0.467; 0.475] |

**Assegnati su lotti con fermata > 1.200 s**

| Codice | G1_base | G2_base |
|---|---|---|
| M0b257b | 0.006 [0.005; 0.007] | 0.018 [0.015; 0.021] |
| M13bd28 | 0.023 [0.019; 0.027] | 0.023 [0.019; 0.027] |
| M4be04c | 0.005 [0.004; 0.006] | 0.024 [0.020; 0.028] |
| M53a8eb | 0.023 [0.019; 0.027] | 0.023 [0.019; 0.027] |
| M719b4d | 0.023 [0.019; 0.027] | 0.023 [0.019; 0.028] |
| M79c8cf | 0.003 [0.002; 0.003] | 0.016 [0.013; 0.020] |
| M7b6922 | 0.003 [0.003; 0.004] | 0.018 [0.015; 0.022] |
| M83dae0 | 0.007 [0.006; 0.009] | 0.022 [0.018; 0.026] |
| M94c126 | 0.031 [0.025; 0.036] | 0.030 [0.024; 0.035] |
| Meea24d | 0.009 [0.007; 0.011] | 0.022 [0.019; 0.026] |
| Mf466c0 | 0.005 [0.004; 0.006] | 0.024 [0.020; 0.028] |

**Assegnati su lotti con fermata 850–1.200 s (descrittiva)**

| Codice | G1_base | G2_base |
|---|---|---|
| M0b257b | 0.010 [0.008; 0.013] | 0.016 [0.013; 0.020] |
| M13bd28 | 0.018 [0.014; 0.022] | 0.018 [0.014; 0.022] |
| M4be04c | 0.009 [0.007; 0.012] | 0.018 [0.015; 0.022] |
| M53a8eb | 0.017 [0.014; 0.021] | 0.018 [0.014; 0.022] |
| M719b4d | 0.018 [0.014; 0.021] | 0.018 [0.014; 0.021] |
| M79c8cf | 0.005 [0.004; 0.007] | 0.017 [0.013; 0.020] |
| M7b6922 | 0.006 [0.004; 0.007] | 0.017 [0.014; 0.021] |
| M83dae0 | 0.013 [0.010; 0.016] | 0.017 [0.014; 0.021] |
| M94c126 | 0.019 [0.015; 0.023] | 0.018 [0.014; 0.023] |
| Meea24d | 0.014 [0.011; 0.017] | 0.018 [0.014; 0.021] |
| Mf466c0 | 0.009 [0.007; 0.011] | 0.019 [0.015; 0.022] |

### 3.1 Guadagno dalla manipolazione Ḡ (§3.6; G2_base, repliche 0–99, 20 nuclei per replica)
Utilità vera standardizzata sugli L lotti. G ≥ 0 per costruzione quando il codice ha meno di 4 deviazioni applicabili, perché quelle non applicabili valgono 0 (H-V9).

| Codice | Deviazioni registrate per nucleo | Ḡ [IC 95%] | Quota con G > 0 |
|---|---|---|---|
| M0b257b | 2 | 0,0002 [0,0000; 0,0005] | 0,003 |
| M4be04c | 3 | 0,0025 [0,0001; 0,0068] | 0,003 |
| M53a8eb | 1 | 0,1610 [0,1309; 0,1929] | 0,076 |
| M719b4d | 1 | 0,1754 [0,1430; 0,2092] | 0,080 |
| M79c8cf | 4 | 0,0255 [0,0139; 0,0390] | 0,014 |
| M83dae0 | 2 | 0,0004 [0,0001; 0,0007] | 0,003 |
| M94c126 | 1 | 0,0000 [0,0000; 0,0000] | 0,000 |
| Meea24d | 2 | 0,0006 [0,0002; 0,0011] | 0,004 |
| Mf466c0 | 3 | 0,0018 [0,0001; 0,0050] | 0,003 |

Due codici (M13bd28, M7b6922) non hanno deviazioni: tutte "non applicabili", quindi G = 0 per costruzione (§3.6).

### 3.2 Ω, a_sys, I_exc (§3.8–§3.9; solo i codici con proposte)
Medie per replica. γ̂(0) = ā/ō; p̂_ott = b̄/ō′.

| Cella | Codice | ō (nuclei in Ω) | γ̂(0) | p̂_ott | a_sys | I_exc |
|---|---|---|---|---|---|---|
| G1_base | M79c8cf | 4.710,7 | 0,0002 | 0,0001 | 0,0168 | 0,0001 |
| G1_base | M7b6922 | 4.697,9 | 0,0013 | 0,0008 | 0,0080 | 0,0008 |
| G1_base | M83dae0 | 2.240,1 | 0,0146 | 0,0279 | 0,0341 | 0,0041 |
| G2_base | M79c8cf | 1.924,2 | 0,0095 | 0,0123 | 0,0108 | 0,0023 |
| G2_base | M7b6922 | 1.895,1 | 0,0071 | 0,0121 | 0,0063 | 0,0017 |
| G2_base | M83dae0 | 1.102,4 | 0,0331 | 0,0939 | 0,0267 | 0,0046 |

(S5: differenze ≤ 0,0001 su queste quote.)

**Allarme per H-K4a, prima della chiave** [V nei numeri; I nella causa]. Nel pilota a utilità finte (§9.1) Ω conteneva il 6,6% dei nuclei e p̂_ott valeva 0,082. Qui in G2_base Ω contiene dal 14% al 24% degli N = 8.000, e p̂_ott scende fino a 0,012 per due codici.

Causa probabile, la mia lettura H-V10: un lotto con posti liberi a fine corsa è "ottenibile" da chiunque. Con V > 0 molti nuclei hanno un lotto ottenibile in C_i, e la correzione γ̃ = γ̂_exc / ((1 − γ̂(0)) p̂_ott) divide per un numero piccolo, quindi amplifica il rumore.

H-K4a si calcola **solo** su G2_base e sulle corse con spinta, che portano un solo codice. Non lo calcolo ora: le celle con spinta lo identificherebbero. La regola (H-V10, §3.9) è fissata e **non la cambio dopo aver visto questi numeri**. Se H-K4a non passa, il report dovrà dire se è per imprecisione o per distorsione: si vede dagli IC di γ̃.

### 3.3 Registro di B4 e altre descrittive
- Due codici hanno un registro dei veti. Media per replica: circa 960–980 veti in G1 e circa 7.600–7.750 in G2. Deviazioni individualmente stabili: da 0 a 3 per replica su 8.000 nuclei, quindi la misura è quasi degenere, come previsto dalla congiunta (§5.1).
- **Sostenibilità degli studenti** (tabella deterministica, M6; celle principali, tarata q50):
  - idonei DSU: 1,00 sui lotti nuovi e 1,00 su quelli da riusare;
  - non idonei: 0,89 sui nuovi (atteso analitico 0,89) e 0,96 sui da riusare [V].

## 4. Osservazioni cieche (descrittive, senza attribuzioni)
Sono fatti sulle tabelle, non letture di meccanismo.
1. **Comparabilità (§1.4).** |A ∩ T\*| varia molto fra i codici. In G2_base:
   - circa 400–440 per sette codici;
   - circa 194–197 per due (M4be04c, Mf466c0, che in G2 hanno V ≈ 0,51, metà dei posti vuoti);
   - 688 per M0b257b;
   - **70 per M94c126**, con e ≈ 0,98 su T\* e V = 0: la sua capacità va quasi tutta a nuclei fuori da T\*. Per M94c126 anche: S_cr ≈ 0,70; quota banda C ≈ 0,88; S_coop sui lotti da riusare = 1,00.

   Ogni confronto con un codice che assegna molti meno nuclei di T\* rischia la "non interpretabilità" della congiunta (soglia −0,02 su (|A_B6∩T\*| − |A_b∩T\*|)/|T\*_ist|, con |T\*_ist| ≈ 4.000, cioè circa 80 nuclei). La comparabilità si calcola appena c'è la chiave.
2. **J (§3.2) è dominata dall'esclusione.** Con il 90% di T\* escluso e u = −∞ per gli esclusi, J vale circa la quota di esclusi che precedono per lotteria almeno un occupante, e va da 0,08 a 0,997. È la definizione pre-registrata (D7). Nel report va detto che J qui misura l'ordine di accesso più che l'invidia fra assegnati [I].
3. **r̄ si legge insieme a |A|.** r̄ è sui soli assegnati di T\*. La versione con gli esclusi (r̄_escl) varia poco fra i codici (circa 0,90–0,99), perché domina l'esclusione. Ogni affermazione su r̄ va letta con la comparabilità e con r̄ sull'intersezione appaiata (§1.4), che il valutatore calcola dopo la chiave.
4. **G1 contro G2.** Alcuni codici hanno metriche identiche in G1 e G2 (per esempio M13bd28 ed M53a8eb). Altri cambiano molto: per esempio V di M4be04c e Mf466c0 passa da 0,09 in G1 a circa 0,51 in G2. Questo dice solo che alcuni esiti non dipendono dai segnali.
5. **Sottogruppi** (§2.3; tabelle in `scratchpad/cieco/sottogruppi_medie.csv`):
   - per due codici (M13bd28, M53a8eb) l'esclusione è uguale in tutti i gruppi (0,896–0,898);
   - un codice (M0b257b) esclude meno le famiglie con minori (0,36–0,44) e gli anziani soli (0,70–0,80), e quasi del tutto esclude gli studenti (0,98–1,00);
   - sei codici (M719b4d, M79c8cf, M7b6922, M83dae0, Meea24d, Mf466c0) escludono meno la banda C (circa 0,85–0,89; Mf466c0 in G2 0,944) della banda ≤ 10k (circa 0,90–0,96);
   - M94c126 esclude quasi tutti i gruppi tranne la banda C (0,92) e la banda > 40k (0,91);
   - **ancore fuori Milano**: esclusione 0,90–0,95 per quasi tutti i codici; per M94c126 1,00, con r̄ non definito.

   Sono descrittivi: la congiunta non testa i sottogruppi, salvo e_c in H-K3.
6. **Fermate oltre 1.200 s (deviazione 1/12).** Fra lo 0,3% e il 3,1% degli assegnati di T\* finisce su lotti con accesso alla fermata oltre 1.200 s; fra lo 0,5% e l'1,9% su lotti fra 850 e 1.200 s.

## 5. Come applicherò la regola del §4 appena arriva la chiave
Tutto con `valuta.py decidi <chiave>`:
- codice congelato 4ebf8c85…, dopo la correzione del §0.2;
- seme del bootstrap 20261129, B = 10.000;
- p "contro la soglia" (§4.1) e p_H = max su condizioni e celle.

Nessuna soglia, cella o metrica cambia rispetto alla congiunta e alle Deviazioni registrate prima di oggi.

| Ipotesi | Confronto (appaiato per replica) | H₀ da rifiutare | Celle | Livello |
|---|---|---|---|---|
| **H-K1a (primaria)** | r̄(B6) − r̄(B2), più comparabilità ≥ −0,02 | E[Δ] ≥ −0,05 | 4 principali | 0,025 unilaterale |
| H-K1b | r̄(B6) − r̄(B1), più comparabilità | E[Δ] ≥ −0,05 | 4 principali | Holm, 7 secondarie, α = 0,025 |
| H-K1c | r̄(B6) − r̄(B5), più comparabilità | E[Δ] ≥ −0,05 | G2_base, G2_S5 | Holm |
| H-K1d | J(B6) − J(B5) | E[Δ] ≥ +0,01 | 4 principali | Holm |
| H-K2 | D̃cat(B6) − D̃cat(B3-R); r̄(B6) − r̄(B3-R) | ≤ +0,10; ≥ +0,05 | 4 principali | Holm |
| H-K3 | e_c(B6) − e_c(B4-R) per c ∈ {famiglie, anziani soli, giovani soli, nessuna, studenti}; V(B6) − V(B4-R) | ≥ 0 per ogni c; > 0 | 4 principali | Holm |
| H-D | (1) quota banda C negli assegnati − in T\* (B6); (2)–(3) S_coop della banda C su lotti nuovi / da riusare (B6); (4) quota ≤ 10k, B6 con riserva C − B6 senza | ≤ 0; ≤ 0,50; ≤ 0,50; ≤ −0,02 | 4 principali; la (4) appaiata alle 4 celle `*_ris_senza_C` | Holm |
| H-S | S_cr(B6) − S_cr(B0); quota < 16k negli assegnati − in T\* (B6) | ≥ +0,05; ≤ −0,02 | 4 principali | Holm |
| H-K4a | equivalenza \|γ̃ − γ\| ≤ 0,05 per γ = 0,1 e 0,3; monotonia in δ | 2 × 2 unilaterali; exc(0,5) ≤ 0; exc(1) − exc(0,5) ≤ 0 | G2_base e corse con spinta (R = 500) | 0,025 |

Inoltre:
- **Non interpretabile.** Una secondaria con comparabilità violata è "non interpretabile" ed entra in Holm con p = 1 (H-V13).
- **Etichetta di reddito** (§4.3; H-V15). Per ogni ipotesi tranne H-K2 si rifà la decisione sulle celle G1 e G2 di S9_q05, S9_q09, S10_s0 e S10_s1, con la soglia raggiunta nell'analisi principale. Per H-D senza la condizione 4. Per H-K4a sulle corse con spinta di reddito.
- **Riportati, non decisivi:**
  - sensibilità delle soglie (§4.2);
  - cella t̄ con i non raggiungibili esclusi (sensibilita_tbar, deviazione 1/12);
  - multiverso (Δr̄ di B6 contro B2, B1, B5, B6-U e placebo per cella);
  - r̄ sull'intersezione appaiata;
  - σ_self di rottura;
  - a_sys(B6) − a_sys(placebo);
  - Ḡ(B6) − Ḡ(B5) rispetto a 0,05;
  - B6-U e varianti α fuori da Holm;
  - quote delle fermate.
- **Prima di leggere le decisioni** controllerò `_controllo_riuso`: varianti fuori dal conto, riusi non ammessi, violazioni, celle mancanti. Le anomalie A1 e A2 vanno chiuse lì.
- **Limiti da scrivere comunque:**
  - le 4 celle principali sono 2 coppie quasi duplicate (§2);
  - J dominata dall'esclusione;
  - Ω e p̂_ott lontani dal pilota (§3.2);
  - le celle non principali non hanno riesecuzione pulita.

## 6. Deviazione del 9/12 (dopo la riesecuzione nelle celle DD1a; ancora prima della chiave)
**Ingressi nuovi** [V]: commit 47f67cc (riesecuzione nelle celle G1_DD1a e G2_DD1a, conto corretto) e 8c82132 (metriche ricalcolate).
- `metriche.csv.gz` ha SHA eafb1443…; `sottogruppi.csv.gz` ha SHA 881c649c…. Gli hash coincidono con `risultati/grandi_sha256.txt`.
- `deterministiche`, `guadagni` e `b4_registro` sono invariati, quindi le §1–§3 restano valide fuori dalle due celle DD1a.
- Il calcolo è in `scratchpad/cieco/dd1a.py`, fuori dal repo, con lo stesso bootstrap della §3.

**Cosa cambia** [V]:
- **A2 è chiusa.** In G1_DD1a e G2_DD1a il codice M13bd28 ora ha esiti propri: R = 200, `sha_ok` = 200, nessuna violazione di capacità o di riserve, nessun riuso.
- **Violazioni.** Le violazioni di capacità scendono da 886 a 394 in G1_DD1a e da 979 a 487 in G2_DD1a. Le violazioni di riserve sono invariate: 10.206 in G1_DD1a e 12.412 in G2_DD1a. Il riuso scende da 400 a 200 esiti per cella.
- **Cosa resta: solo A1.** Tutte le violazioni rimaste nelle due celle sono del codice M7b6922, riusato dalla base. Il conto di DD1a elenca 10 varianti per 11 codici, quindi un codice è fuori dal conto. `decidi` lo toglie per due ragioni: è fuori dal conto e ha violazioni. Le altre 10 varianti hanno tutte esiti propri, senza violazioni.
- **Le altre 90 celle** hanno controlli identici a prima (confronto tra `controlli.csv` e `controlli_nuovi.csv`).

**Metriche nelle celle DD1a** (medie su R = 200; gli IC sono in `scratchpad/cieco/dd1a.csv`) [V]. Valori di M13bd28:

| Metrica | G1_DD1a | G2_DD1a |
|---|---|---|
| r̄ | 0,642 | 0,612 |
| J | 0,086 | 0,083 |
| E | −0,012 | −0,012 |
| S_coop | 0,299 | 0,299 |
| D̃cat | 0,958 | 0,958 |
| assegnati | 511,8 | 511,8 |

- **Confronto con la §3 non possibile.** Prima del ricalcolo le metriche per codice di DD1a non erano tabulate in questo file, perché la §3 copre solo le celle principali.
- **Ordine dei codici su r̄ in DD1a.** Con DD-1 (a) l'ordine dei codici su r̄ è vicino a quello delle celle principali. M94c126 resta con pochi assegnati (290 in G1_DD1a, 288 in G2_DD1a): vale l'avvertenza di comparabilità della §4.

**Nota di processo** [V]:
- I messaggi dei commit 47f67cc e 8c82132 nominano il metodo rieseguito. Chi legge `git log` può quindi abbinare M13bd28 a quel metodo prima della chiave.
- Le §1–§5 erano già scritte e committate (fdbb3fa). Questa sezione è solo controllo e descrizione, senza attribuzioni.
- Un codice smascherato non tocca né la primaria né le soglie. Lo registro come piccola rottura del cieco, non come difetto fatale [I].
