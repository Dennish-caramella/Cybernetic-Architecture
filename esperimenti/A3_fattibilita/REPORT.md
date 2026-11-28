# Report di laboratorio — A3: fattibilità economica per lotto e regime del suolo (ticket #23)

Stato: **passa con correzioni** (revisione indipendente, §7; correzioni D2–D4, M1, M4, M5 applicate dal coordinatore il 28/11; D1 da decidere da Dennis). Eseguita il 28/11/2026 dall'agente `economista-abitativo`; testo scritto nel file dal coordinatore. A3-0…A3-6 passano: A3-0 con una deviazione registrata (registro, voce 5), accettata dal coordinatore (non da Dennis); A3-6 vedi `esito_criteri.json`. Le scelte DA-1…DA-3 sono provvisorie del coordinatore, **non di Dennis** (registro, voce 2).

## 1. Ipotesi e soglia
La pre-registrazione è `esecuzioni/00_preregistrazione.txt` (SHA-256 `bd403613…8dfe`, commit `02443ee`), scritta prima di ogni calcolo. A3 è un'analisi a monte, non verifica un'ipotesi. Criteri di accettazione:
- A3-0: integrità degli input;
- A3-1: coerenza con `c_star_per_regione.csv`;
- A3-2: ricostruzione della taratura;
- A3-3: coerenza con `delta_L_lotti.csv.gz`;
- A3-4: coerenza OMI;
- A3-5: invarianti I1–I8;
- A3-6: riproducibilità.

Le tolleranze (A3-H9) sono state fissate prima. Formulazioni ammesse: F-a, F-c…F-f e G-1…G-4. **F-b è vietata.**

## 2. Dati e fonti
Tutti gli input sono in sola lettura e verificati per hash dallo script [V]:
- **Base E v2** (congelata il 23/11): `run.py`, `c_star_per_regione.csv`, `delta_L_lotti.csv.gz`, `lotti_omi.csv`, `esito_criteri.json`; cache OMI 2025/2 in `_cache/E_economia/`.
- **Base L v7**: `lotti_v7.gpkg`, verificato dal motore della Base E.
- **Base P v4**: `richiedenti_base.csv.gz`, 343.108 nuclei.
- **Pre-registrazione congiunta**: si verifica la parte congelata (primi 77.323 byte, `5940e7cd…`). In coda c'è la sezione "Deviazioni" (commit `f2ad5bf` e `61f2503`, coordinatore), che non tocca A3. È il motivo della deviazione di A3-0 (registro, voce 5).

**Superficie `mq` della Base P (verifica chiesta).**
- `mq` = 45 / 60 / 75 / 85 / 95 m² per 1 / 2 / 3 / 4 / 5+ componenti; 65 per un genitore solo con un figlio [V, `P_popolazione_v4/run.py` r. 43 e 336].
- È un'ipotesi della Base P v1 ("i primi quattro dalla nota 02, gli altri scelti") [V, `P_popolazione/esecuzioni/00_preregistrazione.txt` r. 120]. Nessun file della Base P dice se la superficie è utile, commerciale o locabile [L].
- Nella Base P `mq` moltiplica i €/m² dell'OMI. Nella Base E c₀ e c* sono per m² di superficie locabile η·SL [V, `noi1()`].
- La formula congelata $c_{i\ell}=c^*\,m^2_i/12$ usa quindi la stessa `mq` su due misure di superficie forse diverse. Non si corregge: va nei limiti (§6).

Nessuna fonte nuova e nessuno scaricamento.

## 3. Metodo
Il motore della Base E si importa senza modifiche (`sys.dont_write_bytecode`). Seme 4519, 20.000 punti; nessuna estrazione nuova. Per lotto $\ell$, regime $g$ e punto $\theta$:
$$c^*_g(\theta)=\frac{L_g(\theta)-L^*(\theta;c_0=0)}{L^*(\theta;c_0=1)-L^*(\theta;c_0=0)}$$

| Regime | $L_g$ |
|---|---|
| cessione | $0$ |
| diritto di superficie, α = 0 | area/SL (1 €/m² di area) |
| diritto di superficie, α = 0,5 e 0,8 | $\alpha L_{mkt}$ |
| acquisto | $(1+\tau)L_{mkt}$, con valore finale VF0 / VFs / VFe |

- $L_{mkt}=\max(\mathrm{VRA},0)$, con **margine del developer su ricavo** (π_R tra 0,10 e 0,20).
- Quantili 5–50–95% nelle tre regioni: tarata Θ*_cal (10.912 punti), cubo Θ* (18.982), bandi deserti Θ_rov* (9.419).
- Variante: lotto edificabile → nuovo (FAR 1; 0,5 e 2 come sensibilità); lotto da riusare → recupero R1.
- T = 60 primaria; 30 e 90 sensibilità.

Canone OMI della zona del lotto, Abitazioni civili, €/m²/mese:
- `canone_omi_P` (primaria, DA-1): media di Loc_min e Loc_max in stato NORMALE, come la Base P. Ripiego sulla media OTTIMO nelle zone C13 e D39 (13 lotti).
- `canone_omi_E`: Loc_max NORMALE, come la Base E.

Tabella per categoria: quota dei nuclei con $c^*\,m^2_i/12\le B_i$ (cooperativa) e con canone OMI × $m^2_i\le B_i$ (developer). Studenti a 45 m². Per i regimi che dipendono dal lotto, media sui 345 lotti pesata con `cap_far1` o `cap_recupero`; accanto la non pesata. L'acquisto è informativo solo nelle fasce B, C, D e dove la mediana di $L_{mkt}$ nella regione è > 0 (A3-H6).

## 4. Risultati
Tabelle in `tabelle/` (nessuna figura): `A3_ingresso_metodi.csv` (345 lotti, l'unica che entra nei metodi), `canone_omi_lotti.csv`, `cstar_lotti_regimi.csv.gz`, `quote_dL_lotti.csv.gz`, `sostenibilita_categorie.csv`, `sostenibilita_studenti.csv`, `sensibilita_cstar.csv`. Hash di contenuto `f2d594fbf18f9287ebf8c71d7b99f8ebb529caa057ddffd8eb82eba2d037c0c1`.

**4.1 Ingresso dei metodi (G-1).** Valori copiati da `c_star_per_regione.csv`, identici al §3.0 della congiunta. Suolo gratuito, T = 60 (€/m²/anno, q50 con q05–q95):

| Regione | Nuovo | Recupero (R1) |
|---|---|---|
| tarata | 129,9 (96,8–161,7) | 111,3 (72,8–161,1) |
| cubo | 147,9 (102,0–212,4) | 128,2 (78,1–205,7) |
| bandi deserti | 172,2 (140,4–225,8) | 152,4 (102,5–222,2) |

Il valore è uguale per tutti i lotti della stessa variante (I3): la Base E non distingue le zone dal lato cooperativa.

Canone OMI sui 345 lotti (mediana, €/m²/mese):

| Fascia | Lotti | `canone_omi_P` | `canone_omi_E` |
|---|---|---|---|
| B | 8 | 22,5 | 26,7 |
| C | 30 | 15,75 | 18,0 |
| D | 291 | 12,7 | 14,5 |
| E | 16 | 10,4 | 11,8 |

Rapporto E/P tra 1,07 e 1,21. Nei 13 lotti con ripiego P può superare E (massimo di P 34,0 contro 28,0) [corretto dopo la revisione, M1].

**4.2 Canone di pareggio per regime del suolo (G-2).** Mediana sui lotti della q50, T = 60, FAR 1 o R1, €/m²/anno; acquisto solo sui lotti informativi.

| Regione tarata | B | C | D | E |
|---|---|---|---|---|
| nuovo: cessione | 129,9 | 129,9 | 129,9 | 129,9 |
| nuovo: diritto di superficie, α = 0,5 / 0,8 | 211 / 260 | 165 / 185 | 142 / 148 | 132 / 133 |
| nuovo: acquisto VF0 / VFs / VFe | 305 / 226 / 230 | 204 / 171 / 157 | 156 / 145 / 122 | non informativo |
| recupero: cessione | 111,3 | 111,3 | 111,3 | 111,3 |
| recupero: diritto di superficie, α = 0,5 / 0,8 | 201 / 253 | 171 / 205 | 136 / 150 | 116 / 118 |
| recupero: acquisto VF0 / VFs / VFe | 301 / 216 / 226 | 237 / 181 / 180 | 162 / 141 / 125 | non informativo |

Lotti con acquisto informativo: regione tarata 170 edificabili su 215 (in fascia D 145 su 176: 31 hanno mediana di $L_{mkt}$ = 0) e 128 da riusare su 130; regione dei bandi deserti 125 e 122. Le mediane dell'acquisto escludono i lotti a suolo di mercato nullo e sono spostate verso l'alto [I].

Regione dei bandi deserti: cessione 172,2 (nuovo) e 152,4 (recupero); acquisto VF0 in fascia D 193,6 (nuovo) e 191,4 (recupero). Il diritto di superficie con α = 0 coincide con la cessione entro 0,1.

**4.3 Gap fondiario e quote (G-3, F-a).** Da `delta_L_lotti`, riprodotto esattamente (A3-3). Mediana sui lotti del bacino, c₀ = 90, T = 60, VF = 0.

Quota della regione tarata con ΔL ≤ 0 (in parentesi bandi deserti):

| Regime | Nuovo | Recupero |
|---|---|---|
| cessione | 0,021 (0) | 0,21 (0,009) |
| diritto di superficie, α = 0,5 | 0,002 | 0,016 |
| acquisto | 0,0005 | 0,0006 |

ΔL mediano a c₀ = 90, €/m² di area:

| Regime | Nuovo | Recupero |
|---|---|---|
| cessione | 995 | 515 |
| acquisto | 1.691 | 1.849 |

Sono quote della regione dei parametri, non probabilità; l'errore di taratura non è misurato. A T = 90 la cessione ha quota 0,17 (nuovo) e 0,46 (recupero) nella regione tarata, 0 e 0,07 nei bandi deserti: solo come quota, **dipendente da η e non robusta (F-b vietata)**.

**4.4 Per categoria (G-4).** Popolazione sintetica della Base P v4, reddito non validato; non è una stima di Milano. T\* = 154.092 non studenti + 17.714 studenti, uguale alla congiunta [V]. Quota di T\* con costo ≤ budget, c* q50, **regime: cessione (suolo gratuito)** [M5]:

| Gruppo (T\*) | n | coop. nuovo: tarata / cubo / bandi deserti | coop. recupero: tarata / bandi deserti | OMI P | OMI E |
|---|---|---|---|---|---|
| famiglie con figli minorenni | 26.980 | 0,270 / 0,131 / 0,046 | 0,434 / 0,106 | 0,102 | 0,046 |
| anziani soli | 20.817 | 0,264 / 0,166 / 0,089 | 0,420 / 0,146 | 0,133 | 0,080 |
| giovani soli e nuovi arrivati | 30.032 | 0,323 / 0,186 / 0,101 | 0,477 / 0,169 | 0,153 | 0,090 |
| giovani coppie | 683 | 0,331 / 0,204 / 0,097 | 0,492 / 0,177 | 0,155 | 0,085 |
| nessuna categoria | 75.580 | 0,275 / 0,147 / 0,068 | 0,424 / 0,128 | 0,119 | 0,064 |
| banda C (ISEE 10–16k) | 34.721 | 0,342 / 0,027 / 0,000 | 0,781 / 0,016 | 0,056 | 0,015 |
| tutti i non studenti | 154.092 | 0,282 / 0,155 / 0,074 | 0,436 / 0,134 | 0,125 | 0,068 |

- **Per regime del suolo** (tutti i lotti, non studenti di T\*, tarata, q50): cessione 0,295; diritto di superficie α = 0,5 0,220, α = 0,8 0,193; acquisto VF0 / VFs / VFe 0,144 / 0,187 / 0,349. Che VFe superi la cessione dipende solo dal fatto che il valore finale entra nel solo regime di acquisto [M4].
- **Forbice q05–q95** della cessione: 0,566–0,101.
- **Banda C**: la sostenibilità crolla tra q05 e q95 (nuovo, tarata: 0,951 / 0,342 / 0,004). Concorda con 0,34 e 0,785 della revisione della congiunta [I].
- **Confronto con il mercato (da rileggere, revisione D3).** T\* è definito proprio con il canone OMI P della zona di residenza: su T\* il mercato è sostenibile solo se il lotto sta in una zona più economica, quindi S_dev su T\* è basso in parte per costruzione. Sul bacino dei richiedenti S_dev vale 0,460, su T\* 0,125 [V, revisione]. Nella regione tarata la cooperativa a suolo gratuito supera il canone OMI P per tutte le categorie; nella regione dei bandi deserti, per il nuovo, sta sotto (0,074 contro 0,125 sui non studenti). Il confronto risente della lacuna sulle superfici (§2).
- **Studenti** (deterministico; idonei / non idonei, nuovo): tarata 1,000 / 0,890; cubo 0,664 / 0,786; bandi deserti 0,328 / 0,613. Coerente con il §3.3 della congiunta.

**4.5 Sensibilità.** c* q50 con suolo gratuito, tarata, T = 60, per terzili dei parametri:

| Parametro | Nuovo | Recupero |
|---|---|---|
| costo di costruzione c_new | 119 → 140 | 103 → 121 |
| ρ | — | 90 → 137 |
| manutenzione δ | 124 → 135 | 105 → 118 |
| η | 137 → 123 | 118 → 106 |
| i_D | 125 → 134 | 109 → 115 |
| i_E | 126 → 134 | 108 → 115 |
| D | 127 → 133 | 109 → 114 |

Durata (T = 30 / 60 / 90) e prezzo del suolo (regimi, VF, FAR) in `cstar_lotti_regimi.csv.gz`. Il PRCC è quello della Base E.

## 5. Esito
**Passa** rispetto ai criteri pre-registrati:

| Criterio | Esito |
|---|---|
| A3-0 | passa, con la deviazione della voce 5 |
| A3-1 | scarto massimo 0,00; n_punti uguali |
| A3-2 | 18.982 / 10.912 / 9.419 uguali |
| A3-3 | 138.180 righe su 138.180, scarto 0 su c*, quote, ΔL, VRA, L*, L_mkt |
| A3-4 | passa, ripiego in 13 lotti |
| A3-5 | I1–I8 passano, compresi I4 e I5 su tutti i θ |
| A3-6 | hash `f2d594fb…` identico in tre esecuzioni |

La deviazione di A3-0 (verifica dei soli byte congelati della congiunta) è stata decisa dall'agente prima di ogni esito e accettata dal coordinatore.

## 6. Limiti
- Errore di taratura non misurato; K1 è un vincolo di segno, in parte contraddetto dai bandi deserti [S].
- η è senza fonte ed è decisivo (§4.5).
- Il ramo developer non è tarato su compravendite: tocca acquisto e diritto di superficie.
- **[L] Superfici.** `mq` della Base P è un'ipotesi senza definizione di superficie; c* è per m² locabile η·SL. Il verso dell'errore è indeterminato: con un fattore 0,85–1,18 sulla superficie la quota sostenibile in cooperativa (nuovo, tarata, T\*) va da 0,44 a 0,13 contro 0,28 [V, revisione D1]: pesa quanto la scelta della regione. **Da decidere da Dennis prima di B0–B6.** Vale per tutte le quote della §4.4 e per il criterio 1 dei metodi.
- **[L] Statistica OMI.** Le due basi usano statistiche OMI diverse e c'è un solo semestre (2025/2). Il canone OMI è dello stock esistente, non del nuovo.
- L'acquisto si legge solo nelle fasce B, C, D e sui lotti informativi; in fascia B ci sono 8 lotti.
- Il c* per diritto di superficie e acquisto nelle regioni cubo e bandi deserti è un calcolo nuovo con il motore congelato; A3-3 lo verifica solo nella regione tarata [I].
- La media sui lotti pesata con la capacità è una scelta [H]; la non pesata sta accanto.
- Reddito della Base P non validato; la quota di T\* sotto 10k è probabilmente gonfiata (congiunta §2.2).
- La skill ponytail non era disponibile come strumento all'agente: regole seguite a mano.

## 7. Revisione indipendente
Testo completo in `REVISIONE.md` (`revisore-metodologico`; altra istanza dello stesso sistema, non una verifica umana). **Esito proposto: passa con correzioni.** Nessun difetto grave.
- Riproduzione [V]: `test_a3.py` 4/4, `run.py` in copia isolata, hash `f2d594fb…` identico, tabelle identiche byte per byte; c\* per regime coerente con le quote della Base E in tutte le regioni (0 violazioni su 256.725 confronti); tabella per categoria rifatta con codice indipendente, coincide.
- Deviazione su A3-0 legittima nel merito (i primi 77.323 byte coincidono con il file congelato); l'accettazione del coordinatore va registrata (M2: fatto nel registro). Git non dimostra l'assenza di esecuzioni prima del commit [L].
- D1 lacuna sulle superfici: pesa quanto la regione, verso indeterminato; decide Dennis prima di B0–B6. D2 frasi del §8 non sostenute: corrette. D3 S_dev su T\* in parte per costruzione: nota e valori sul bacino aggiunti. D4 canone primario: marcato.
- Minori: M1 corretto; M3 merge vuoto in A3-3(a) passerebbe in silenzio (oggi tutte le righe accoppiate); M4, M5 note aggiunte; M6 hash su file gzip dipende da zlib; M7 nella Base E il ramo "margine su costo" di `vra()` coincide con quello su ricavo (non usato).

## 8. Cosa passa alla prova successiva
- **Ai metodi B0–B6 e al valutatore**, solo `tabelle/A3_ingresso_metodi.csv`: c* con suolo gratuito per variante, tre regioni, q05/q50/q95, T = 60; `canone_omi_P` (**primaria per S_dev**, DA-1 provvisoria del coordinatore) e `canone_omi_E` (sensibilità) [D4]. **Non è un vincolo di fattibilità** (F-f).
- **Alla tesi**, con le forme G-1…G-4:
  - a T = 60 e c₀ = 90, con suolo gratuito, il nuovo non regge in quasi tutta la regione dei parametri (quota con ΔL ≤ 0: 0,021 tarata, 0 bandi deserti); il recupero regge in una quota non piccola della regione tarata (0,21) e quasi mai nei bandi deserti (0,009) [corretto dopo la revisione, D2];
  - il regime del suolo e la regione pesano entrambi: in fascia D, regione tarata, il nuovo passa da 130 (cessione) a 156 (acquisto VF0) €/m²/anno (+26), contro +42 passando dalla regione tarata a quella dei bandi deserti in cessione; il peso del regime cambia con la fascia e con il valore finale [corretto, D2];
  - la sostenibilità per categoria dipende più dal quantile e dalla regione che dalla categoria.
- **Da decidere (Dennis):** DA-1…DA-3 sono provvisorie del coordinatore; la lacuna sulle superfici va chiusa in una nuova versione della Base P o della congiunta, non qui.
