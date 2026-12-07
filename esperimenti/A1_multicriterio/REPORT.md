# A1 multicriterio — secondo tempo: criteri 2–4 e SMAA completa per categoria (ticket #21)

**Stato.** Eseguito il 01–07/12/2026. Usa le consegne di A2, che Dennis ha accettato con limiti dichiarati (`tesi/DECISIONI.md`, voce del 1/12, punto 1, D1–D2). Per questo l'esito è **condizionato a quei limiti**:
- A-V1 di A2 resta "non passa";
- la validazione umana A-V2 è da fare;
- 4 lotti stanno oltre 1.200 s di cammino da una fermata servita;
- il valore 150 min per i tragitti non raggiungibili è una censura.

Revisione indipendente: **passa con correzioni** (`REVISIONE.md`, 07/12). D1 è corretta (C1 a precisione piena, registro punto 13); D2, D3 e i minori sono corretti nel testo qui sotto.

Il testo è preparato dall'agente `analista-decisionale-mcda` e scritto nel file dal coordinatore. Il report del primo tempo è in `esecuzioni/primo_tempo/REPORT_primo_tempo.md`. Le regole sono due documenti:
- `esecuzioni/00_preregistrazione.txt`: SHA-256 `68e47177…a459`, commit `61f2503`;
- `esecuzioni/01_deviazione.txt`: SHA-256 `d702cb55…6eee`, commit `7340de4`, committata prima di ogni calcolo del secondo tempo.

Passi in `esecuzioni/registro.txt` (punti 1–12). Il primo tempo, con i soli criteri {1, 2, 4}, è archiviato in `tabelle/primo_tempo/`. Marche: [V] verificato in sessione; [S] fonte secondaria; [I] inferenza; [H] scelta; [L] lacuna.

## 1. Ipotesi e soglia (fissate prima)
A1 è un'analisi a monte e non ha ipotesi da testare. Ha due consegne (prereg §1):
- **C1, vincolante per B0–B6.** Il rango percentile dei criteri 2 (verde), 3 (servizi) e 4 (densità) sui 345 lotti, con la superficie dei NIL.
- **C2, informativa.** La SMAA-2 per categoria sui criteri 0–4, con sensibilità ai pesi, ai filtri iniziali e alle normalizzazioni, e gli indici di Sobol'.

Criteri di accettazione (prereg §6):
- invarianti I1–I10;
- R1: tabelle con hash identico in due corse;
- R2: stesso seme, uscite identiche;
- R3: semi diversi, |Δ| ≤ 0,011;
- consegna completa K1–K2.

Le etichette di robustezza hanno soglie [H] e sono descrittive.

La deviazione 01, scritta dopo aver visto gli esiti del primo tempo e i report di A2 ma prima di ogni calcolo del secondo tempo, aggiunge:
- la verifica degli ingressi di A2 (estende I1);
- la dichiarazione della sovrapposizione fra cura e `t_mmg`, con la variante C3m;
- la variante S8;
- il filtro F7 sui lotti mal serviti;
- la variante V0 senza criterio 0;
- sette previsioni P1–P7, che non sono soglie.

## 2. Dati e fonti

| Dato | Fonte | Marca |
|---|---|---|
| Lotti, classe, NIL, verde, AdP | Base L v7, `lotti_v7.gpkg` `5d464a3c…22ac` = VERSIONE.md | [V] |
| Poligoni e superficie dei NIL | ds964, Comune di Milano, CC BY, `780dfb9b…cd4d` | [V] |
| Confine (I4) | ds2841, `7417f88f…3ec1` | [V] |
| Nuclei residenti per NIL | Base P v4, base, seme 20261122, hash di contenuto `61373daf…d11f` | [V] |
| Categorie, budget, m², T\* | Base P v4 `richiedenti_base.csv.gz` `5afda2b7…5b7c` | [V] |
| c\* (60 anni, nuovo e R1) | Base E v2 `c_star_per_regione.csv` `0c44a0f4…a09a` | [V] |
| Criterio 3 | A2 `criterio3_servizi_piedi.csv` `29c96ba0…7970`, colonna `t_medio` (porta a porta, 4,5 km/h, media dei 5 tempi) | [V hash]; A2 accettata con limiti |
| Criterio 0 | A2 `tbar_base.npy` (343.108 × 433, SHA dei byte `89f55879…75fb`); variante `tbar_S8_residenza.npy` `33ad6a86…04ef`; colonne da `lotti_ordine.csv` `122d8381…5c66` | [V hash, forma, valori finiti, colonne 0–344 = bacino, ordine delle righe = richiedenti] |
| Lotti mal serviti (F7) | A2 `accesso_fermate.csv` `1ef0dd52…1ce0`, colonna `oltre_1200s` | [V] |

Non usati: il seme segreto S, `generatori()`, `G3_veri_astratti.csv`, `prereg_pilota/` e i file AV2_*.

## 3. Metodo
**Rango percentile** [H, prereg §3]. Il bacino $R$ ha $n$ lotti:
$$\tilde x(v)=\frac{\#\{r<v\}+\tfrac12(\#\{r=v\}-1)}{n-1}\in[0,1]$$
- $\tilde x_2$: percentile di `nil_indice_verde`;
- $\tilde x_3$: percentile di $-t_{\text{medio}}$, cioè invertito;
- $\tilde x_4$: percentile di nuclei residenti per km² del NIL.

Ogni percentile è calcolato in due versioni (DA-2): fisso sui 345 lotti e ricalcolato sul bacino di ogni variante di filtro.

**Criterio 0** (congiunta §3.0): $\tilde x_{0,i\ell}=1-\min(1,\bar t_i(\ell)/90)$.
- Per gli studenti conta la sola ancora università (A2, T4).
- Nella base il medico è quello più vicino al lotto (DECISIONI 29/11, punto 8).

**Criterio 1**: $\min\big(1,\max(0,(B_i-c^*m^2_i/12)/B_i)\big)$.
- c\* è la q50 della regione tarata, "nuovo" per i lotti edificabili e GFU, "R1 recupero" per i lotti da riusare.
- Studenti a 45 m².

**SMAA-2 a livello di nucleo** (prereg §4, DA-3). Ogni estrazione prende:
- un nucleo $i$ uniforme nella categoria;
- pesi $w\sim\mathrm{Dirichlet}(\alpha_c)$, con $\alpha_c=(2,1,1,1,1)$ per famiglie con figli minorenni e anziani soli e $(1,1,1,1,1)$ per le altre;
- una permutazione casuale per i pari merito.

Per "tutti" vale (1,1,1,1,1): è la lettura letterale di "le altre" [I].

Utilità e uscite:
- $u=\sum_{j=0}^4 w_j\tilde x_j$, senza i termini di sforamento [H];
- $M=100.000$ estrazioni, seme 2121, un flusso per (variante, categoria);
- accettabilità di rango $b^r$ e $a^{(10)}=\sum_{r\le10}b^r$, con intervalli di Wilson al 95%;
- pesi centrali;
- fattore di confidenza su 20.000 nuclei, con i pari merito contati in modo esatto.

Il filtro di dominanza del primo tempo non vale più con il criterio 0 per nucleo. È stato tolto e si ordinano tutti i lotti: la distribuzione è la stessa (deviazione §8).

**Sensibilità** (un fattore per volta).

Pre-registrate:
- filtri F1–F6;
- N1, min–max;
- D1, densità come costo;
- P1, densità con i nuovi arrivi;
- T1, nuclei in T\*;
- c\* cubo, bandi deserti, q05 e q95;
- V-media: criteri 0 e 1 come media di categoria di $\tilde x$ [H, deviazione §3];
- W1, Dirichlet(1) per tutte le categorie.

Dalla deviazione 01:
- F7: senza i lotti con accesso a una fermata servita oltre 1.200 s;
- C3m: criterio 3 senza medico, cioè media di nido, infanzia, primaria e secondaria [H];
- S8: criterio 0 con il medico vicino alla residenza;
- V0: senza criterio 0, pesi Dirichlet(1,1,1,1).

Stabilità sui lotti comuni: Spearman di $a^{(10)}$, Jaccard di $\{a^{(10)}\ge0{,}5\}$, max $|\Delta a^{(10)}|$.

**Sobol'** (descrittivo). Primo ordine (Saltelli 2010) e totale (Jansen) [S, non riletti]:
- uscita $Y=\mathbb 1[\ell\text{ nei primi 10}]$, per al più 10 lotti per categoria con $a^{(10)}\ge0{,}1$;
- fattori $G_0\dots G_4\sim\Gamma(\alpha_{cj},1)$ più il nucleo;
- $N=2^{14}$, 1.000 bootstrap;
- pari merito rotti per indice di lotto.

## 4. Risultati

### 4.1 C1: criteri 2, 3, 4 [V]
- **`criteri_2_4.csv`.** 345 lotti, nessun mancante, scritta a precisione piena (`%.17g`; registro punto 13, revisione D1). I criteri 2 e 4 sono invariati rispetto al primo tempo (scarto 0).
- **Criterio 3.**
  - Tempo medio a piedi: mediana 7,74 min, quartili 5,99–10,59, intervallo 1,89–65,86 min.
  - **Pari merito.** 22 lotti in 10 gruppi hanno lo stesso `t_medio` nel CSV di A2 (12 valori ripetuti). Tre coppie sono gemelle vere: E00285/E00289, E00372/E00374, E00373/E00375; gli altri differiscono per meno di 0,0005 min.
  - **Causa [V].** A2 calcola il suo percentile sul valore pieno (`A2_accessibilita/run.py`, r. 386) e arrotonda il CSV a 0,001 min (r. 426); A1 legge il valore arrotondato, come prescritto. Lo scarto massimo dal `x3_percentile` di A2 è 0,0048.
  - Spearman con $t_{\text{medio}}$ = −1.
- **Spearman fra i criteri** sui 345 lotti:

  | Coppia | Spearman |
  |---|---|
  | verde–servizi | −0,253 |
  | verde–densità | −0,245 |
  | servizi–densità | +0,481 |

- **`percentile_per_bacino.csv`.** Criteri 2, 3, 4 e "4_arrivi" per la principale e F1–F7. Scarto massimo fra percentile fisso e ricalcolato per il criterio 3:

  | Variante | Scarto |
  |---|---|
  | F4 e F5 | 0,058 |
  | F2 | 0,025 |
  | F3 | 0,017 |
  | F7 | 0,011 |
  | F1 e F6 | ≤ 0,003 |

- I valori esatti 1/3 (E00310 in F1, E00219 e R00030 in F2, **E00347 in F3**) sono ora scritti esatti, quindi $\lfloor 3\tilde x\rfloor = 1$; con 6 decimali valevano 0,333333 e davano 0 nel simulatore (revisione D1).
- **`nil.csv`.** Identico al primo tempo (stesso hash).

### 4.2 C2: SMAA completa {0,…,4}, analisi principale (`tabelle/smaa.csv.gz`, `fig/a10_per_categoria.png`)

| Categoria | lotti con $b^1>0$ | con $a^{(10)}\ge0{,}5$ | con $a^{(10)}\ge0{,}1$ | primo per $b^1$ | $b^1$ [IC 95%] | $a^{(10)}$ [IC 95%] |
|---|---|---|---|---|---|---|
| famiglie con figli minorenni | 163 | 3 | 26 | R00051 (Affori, da riusare) | 0,439 [0,436; 0,442] | 0,830 [0,827; 0,832] |
| anziani soli | 25 | 5 | 29 | R00046 (Affori, da riusare) | 0,318 [0,315; 0,321] | 0,826 [0,824; 0,829] |
| giovani soli e nuovi arrivati | 238 | 3 | 27 | R00051 | 0,401 | 0,791 |
| studenti fuori sede | 121 | 3 | 27 | R00051 | 0,348 | 0,788 |
| giovani coppie | 190 | 3 | 27 | R00051 | 0,434 | 0,806 |
| nessuna categoria | 225 | 3 | 27 | R00051 | 0,315 | 0,767 |
| tutti | 213 | 3 | 27 | R00051 | 0,318 [0,315; 0,321] | 0,770 [0,767; 0,773] |

**Lotti con $a^{(10)}\ge0{,}5$.** Fuori dagli anziani sono gli stessi tre in tutte le categorie: R00051 e R00046 (Affori) e R00074 (Maciachini–Maggiolina).
- R00051 e R00046 hanno gli stessi criteri 2 e 4 e differiscono per il criterio 3 (x̃₃ 0,974 contro 0,971) e per il criterio 0.
- Per gli anziani soli se ne aggiungono due: R00072 (Niguarda, $a^{(10)}$ 0,633) ed E00275 (Niguarda, edificabile, 0,553). Il primo per $b^1$ diventa R00046; R00128 (Padova–Turro) arriva a $b^1$ = 0,158.

**Classi.** In "tutti", dei 27 lotti con $a^{(10)}\ge0{,}1$, 19 sono da riusare e 8 edificabili. Nel primo tempo erano 27 su 29 da riusare.

**Le categorie si separano, ma per effetto della regola della cura** [V, revisione D3]:
- con gli anziani soli, la differenza massima di $a^{(10)}$ fra le sei categorie è **0,306** (R00067) e quella di $b^1$ è 0,438;
- **senza gli anziani soli la differenza massima di $a^{(10)}$ è 0,122** (E00249), contro 0,116 nel primo tempo e 0,076 in V0.

Con la regola (b) (medico più vicino al lotto) il criterio 0 degli anziani soli è identico per tutti i nuclei della categoria: è il tempo dal lotto al medico più vicino (Spearman 0,994 con `t_mmg`). Per loro è un attributo del lotto, un sesto criterio di servizi, non un'ancora personale; per questo solo 25 lotti hanno $b^1>0$. Le altre cinque categorie hanno classifiche quasi uguali: l'eterogeneità delle ancore pesa dentro la categoria (Sobol', §4.5), non fra le categorie.

**Pesi centrali** del primo lotto (ancore; sostenibilità; verde; servizi; densità):
- R00051 per le famiglie: (0,31; 0,17; 0,17; 0,18; 0,18);
- R00046 per gli anziani: (0,28; 0,17; 0,18; 0,18; 0,20).

**Fattore di confidenza.** R00051: 0,98 per le famiglie, 0,76 per "tutti". R00046 per gli anziani: 1,00. Lotti quasi gemelli si "rubano" la confidenza: R00046 ha 0,009 per le famiglie.

**Dominanza** (V-media, `dominanza_V_media.csv`):

| Categoria | Non dominati | Profondità ≥ 10 |
|---|---|---|
| famiglie con figli minorenni | 41 | 184 |
| anziani soli | 40 | 189 |
| giovani soli e nuovi arrivati | 53 | 165 |
| studenti fuori sede | 54 | 173 |
| giovani coppie | 53 | 164 |
| nessuna categoria | 50 | 176 |
| tutti | 47 | 181 |

Tutti i lotti con profondità ≥ 10 hanno $a^{(10)}=0$.

### 4.3 Sovrapposizione cura / `t_mmg` e lotti mal serviti (`sovrapposizione_A2.json`)
- Spearman cura–`t_mmg` secondo A2: 0,994 [V, esito.json di A2].
- Quota di nuclei "solo cura": anziani soli 1,00; nessuna categoria 0,233; altre categorie 0; tutti 0,217.
- **Quanto pesa il medico per un anziano solo.** Il suo criterio 0 coincide con il tempo al medico: con $\alpha=(2,1,1,1,1)$ il peso atteso del medico è circa $2/6+(1/6)/5\approx0{,}37$ [I, calcolo sulla forma dei pesi].
- **C3m** toglie il medico dal criterio 3, cioè **la parte minore** della sovrapposizione: Spearman di $a^{(10)}$ 0,978 per gli anziani soli e 0,982–0,986 per le altre; max $|\Delta a^{(10)}|$ 0,192; il primo lotto non cambia. C3m non misura il doppio conteggio nel suo insieme.
- **S8** (medico vicino alla residenza) toglie la parte maggiore ed è la misura della sovrapposizione: anziani soli Spearman 0,692, Jaccard 0,40, max $|\Delta a^{(10)}|$ 0,370, il primo diventa R00051 ($b^1$ 0,227, $a^{(10)}$ 0,649); nessuna categoria Spearman 0,990, max $|\Delta|$ 0,055; altre categorie Spearman ≥ 0,988, max $|\Delta|$ ≤ 0,005.
- **F7**: i lotti tolti sono E00169, E00187, E00188 ed E00366. Nell'analisi principale hanno $a^{(10)}\le0{,}0001$ e $b^1\le0{,}00002$ in tutte le categorie. Senza di loro lo Spearman va da 0,988 a 0,996 e il Jaccard è 1 (P4 confermata).

### 4.4 Sensibilità (`stabilita.csv`; intervalli sulle 7 categorie)

| Variante | Spearman $a^{(10)}$ | Jaccard | max $\lvert\Delta a^{(10)}\rvert$ | Stesso primo (su 7) |
|---|---|---|---|---|
| F1 + E00170 | 0,990–0,996 | 1 | 0,007 | 7 |
| F2 + 37 da riusare a cap. 0 | 0,984–0,992 | 1 | 0,075 | 7 |
| F3 senza AdP (−32) | 0,990–0,995 | 1 | 0,048 | 7 |
| **F4 senza lotti da riusare** | **0,803–0,942** | **0–0,167** | **0,502** | 1 |
| F5 + 50 GFU | 0,985–0,991 | 1 | 0,071 | 7 |
| F6 senza E00205 | 0,986–0,996 | 1 | 0,007 | 7 |
| F7 senza mal serviti (dev.) | 0,988–0,996 | 1 | 0,009 | 7 |
| **N1 min–max** | **0,837–0,939** | **0** | **0,656** | 0 (vince R00050) |
| **D1 densità come costo** | **0,498–0,643** | **0–0,111** | **0,700** | 0 (vince E00333) |
| P1 densità con arrivi | 0,991–0,996 | 1 | 0,020 | 7 |
| T1 nuclei in T\* | 0,986–0,996 | 1 | 0,036 | 7 |
| c\* cubo / bandi deserti | 0,986–0,996 / 0,985–0,994 | 1 | 0,021 / 0,054 | 7 / 7 |
| c\* q05 / q95 | 0,986–0,995 / 0,952–0,988 | 0,75–1 / 0,833–1 | 0,072 / 0,138 | 7 / 7 |
| V-media | 0,762–0,996 | 0,75–1 | 0,114 | 7 |
| W1 Dirichlet(1) | 0,982–0,997 | 0,75–1 | 0,104 | 7 |
| C3m (dev.) | 0,978–0,986 | 0,667–1 | 0,192 | 7 |
| S8 (dev.) | 0,692–0,995 | 0,40–1 | 0,370 | 6 |
| V0 senza criterio 0 (dev.) | 0,693–0,916 | 0,60–0,667 | 0,218 | 6 |

Per F4 il confronto è fatto sui lotti comuni, cioè fra i soli edificabili: senza i lotti da riusare vincono E00249 o E00275 al posto di E00333.

- **Etichette delle categorie** (pre-registrate, invariate). Tutte e sette risultano "sensibili ai filtri", con F4 come filtro peggiore. Ma in sei categorie su sette lo Spearman di F4 è 0,923–0,942: l'etichetta scatta solo perché il Jaccard vale 0, **per costruzione** (nella principale nessun lotto edificabile ha $a^{(10)}\ge0{,}5$, salvo E00275 per gli anziani soli; togliere i lotti da riusare libera posti nei primi 10). Solo gli anziani soli hanno Spearman < 0,9 in F4 (0,803); gli altri filtri hanno Spearman ≥ 0,984 [V, revisione D2].
- **Etichette dei lotti** (pre-registrate, invariate). Nessun lotto è "robusto", ma le 23 coppie (lotto, categoria) con $a^{(10)}\ge0{,}5$ restano ≥ 0,5 in tutti i filtri F1–F6 e **perdono l'etichetta solo per N1** (min–max; R00051 per "tutti" scende a 0,135). Lettura corretta: nessun lotto regge alla normalizzazione min–max; ai filtri reggono. Restano 23–24 lotti "dipende dai pesi" e 316–319 "raro".
- **V0** (senza criterio 0): differenza massima di $a^{(10)}$ fra le categorie 0,076, quasi degenere come nel primo tempo.
- **Le scelte che spostano di più** sono il verso della densità (D1: Spearman 0,50–0,64), la normalizzazione (N1) e, per gli anziani soli, la regola della cura (S8: Spearman 0,69). La forma della distribuzione dei pesi (W1: Spearman ≥ 0,982) e i filtri diversi da F4 spostano poco. Non si confronta con "i pesi" in generale: la SMAA integra già l'incertezza sui pesi, e i Sobol' totali dei pesi sono grandi (§4.5).

### 4.5 Sobol' (`sobol.csv`; mediana sui lotti selezionati)

| Fattore | $S_1$ "tutti" | $S_T$ "tutti" | $S_T$ sulle sei categorie |
|---|---|---|---|
| peso delle ancore ($w_0$) | 0,012 | 0,241 | 0,124–0,305 |
| peso della sostenibilità | 0,003 | 0,060 | 0,052–0,073 |
| peso del verde | 0,140 | 0,608 | 0,573–0,704 |
| peso dei servizi | 0,111 | 0,383 | 0,352–0,400 |
| peso della densità | 0,110 | 0,551 | 0,481–0,579 |
| nucleo | 0,046 | 0,305 | 0,071 (anziani soli) – 0,328 |

- Il nucleo, cioè l'eterogeneità di ancore e budget dentro la categoria, ora pesa: $S_T$ fra 0,27 e 0,33, contro ≤ 0,011 nel primo tempo (P6 confermata). Per gli anziani soli pesa poco (0,071): il loro criterio 0 dipende quasi solo dal lotto.
- Indici del primo ordine piccoli e totali grandi: contano le interazioni fra i pesi più dei singoli pesi [I].

### 4.6 Test e riproducibilità (`test_esito.json`, `R3_semi.json`, `esecuzioni/log_corse.txt`)

| Test | Esito | Dettaglio |
|---|---|---|
| I1–I10 | tutti passano | I1 comprende gli ingressi di A2 (deviazione §1); I6 comprende il criterio 3 (Spearman −1 sul bacino e per variante); dopo la revisione D1, E00347 = 1/3 esatto in F3; tolleranza della media 0,5 tornata 10⁻¹² con C1 a precisione piena (era 10⁻⁶ nelle corse del 01–07/12); I8: $b^1$ = 0,4998 / 0,5002 nel caso simmetrico, 1 / 0 / 0 nel caso dominante; I4: scarto da Shape_Area 0, dall'unione 1·10⁻⁸, dal confine 2,7·10⁻⁵ |
| R1, R2 | passano | due corse da zero (40 min 14 s e 38 min 20 s), hash identici; la corsa del 01/12 con l'etichetta di stato vecchia ha valori numerici identici |
| R3 | passa | max $\lvert\Delta a^{(10)}\rvert$ = 0,0059, max $\lvert\Delta b^1\rvert$ = 0,0038 fra i semi 2121–2123 (soglia 0,011) |

**Previsioni della deviazione** (non soglie): confermate P2, P4, P5, P6 e P7; P1 confermata nel numero (0,306 > 0,116) ma per effetto della regola della cura sugli anziani soli (senza di loro 0,122); **P3 non decisa** (0,978 contro 0,982, senza stima dell'errore di Monte Carlo). C1 rigenerata a precisione piena con `--solo-c1` in due esecuzioni con hash identici (`esecuzioni/hash_c1_precisione_piena.json`).

## 5. Esito
**PASSA**: I1–I10, R1–R3, K1 e K2 sono soddisfatti. È **condizionato ai limiti con cui A2 è stata accettata** (DECISIONI 1/12, D1–D2). C1 (criteri 2, 3, 4, superficie dei NIL ed entrambe le versioni del percentile) è pronta per il preparatore, dopo la revisione indipendente.

**C2, informativa e non decisiva:**
- le categorie si separano quasi solo per gli anziani soli, per effetto della regola della cura (b): per loro il criterio 0 è un attributo del lotto; senza di loro la separazione massima è 0,122;
- per le altre cinque categorie vincono gli stessi pochi lotti da riusare nei NIL di Affori, Maciachini e Niguarda;
- nessun lotto è "robusto", ma solo a causa della normalizzazione min–max: ai filtri reggono;
- l'etichetta "sensibile ai filtri" viene da F4 ed è meccanica (Spearman ≥ 0,9 tranne che per gli anziani soli);
- le scelte che spostano di più sono il verso della densità (D1), la normalizzazione (N1) e, per gli anziani soli, la regola della cura (S8).

Va letta come probabilità con intervalli, non come classifica.

## 6. Limiti
- **Limiti di A2, ereditati:** A-V1 "non passa", A-V2 da fare; censura a 150 min; orari programmati senza ritardi; nidi 2018/19. I 4 lotti oltre 1.200 s contano poco qui ($a^{(10)}\approx0$; F7 non cambia nulla).
- **Sovrapposizione cura / `t_mmg`.** Con la regola (b) il criterio 0 degli anziani soli è identico per tutti i nuclei e coincide quasi con `t_mmg` (peso atteso del medico circa 0,37); riguarda anche il 23% "solo cura" di "nessuna categoria". C3m ne toglie solo la parte minore; la misura è S8 (Spearman 0,69 per gli anziani soli). Nel confronto questi nuclei vanno letti sempre con la cella S8.
- **"Tutti" con α = (1,1,1,1,1)** [H]: scelta né pre-registrata né nella deviazione, nel codice dalle 19:44Z del 29/11, prima della fine della prova a vuoto. Con la mistura delle forme (α₀ = 2 per il 23,8% dei nuclei) max $|\Delta a^{(10)}|$ 0,0205, max $|\Delta b^1|$ 0,0076, Spearman 0,994, stessi tre lotti con $a^{(10)}\ge0{,}5$ [V, REVISIONE M1]. Non conta per il confronto: il preparatore usa i pesi individuali.
- **Arrotondamento di `t_medio`** a 0,001 min nel CSV di A2 [V, A2 run.py r. 426]: 12 valori ripetuti, scarto ≤ 0,005 nel percentile. Innocuo.
- **C1 a 6 decimali nelle corse del 01–07/12** (revisione D1): corretto con la riscrittura a precisione piena, senza cambiare valori (scarto ≤ 5·10⁻⁷); l'errore toccava solo $\lfloor3\tilde x\rfloor$ per i valori 1/3, e fra le celle del preparatore solo E00347 in F3.
- **Tracciabilità della deviazione** [L, REVISIONE M5]: il commit 7340de4 non nomina A1 e "prima di modificare `run.py`" non si può verificare; verificato invece l'ordine rispetto ai calcoli (prova a vuoto alle 19:42:30Z, dopo il commit delle 19:39:21Z).
- **Valore: verso della densità.** È ancora la scelta che pesa di più (D1: Spearman 0,50–0,64). "Densità alta = meglio" non è neutrale.
- **Granularità NIL.** I criteri 2 e 4 sono costanti nel NIL: lotti quasi gemelli (R00051 e R00046) si dividono $b^1$ e la confidenza. La lettura per gruppi resta consigliata.
- **Utilità solo additiva**, senza i termini di sforamento α e λ [H, prereg §4].
- **Già dichiarati nel primo tempo:** reddito non validato; densità da nuclei sintetici; filtri interni della Base L non variati [L].
- **Esecuzione:** due riavvii della macchina hanno interrotto la corsa 2; le corse valide sono complete e identiche.
- **Riferimenti [S] non riletti:** Lahdelma e Salminen 2001; Saltelli 2010; Jansen 1999.
- **Non verificato:** esecuzione da cartella pulita senza cache. `tbar_*.npy` non è versionato: lo rigenera A2.

## 7. Revisione indipendente
Testo completo in `REVISIONE.md` (`revisore-metodologico`; altra istanza dello stesso sistema, non una verifica umana). **Esito proposto: passa con correzioni.**
- **Riproduzione [V].** C1 rifatta con codice indipendente su 8 bacini × 4 criteri, in entrambe le versioni del percentile: scarto massimo 5·10⁻⁷ (arrotondamento a 6 decimali). Campione SMAA con codice proprio e seme 7777 (famiglie, anziani soli, "tutti"): scarti ≤ 0,0034 su $b^1$ e ≤ 0,0048 su $a^{(10)}$, stessi primi lotti.
- **Deviazione 01 [V]:** committata alle 19:39:21Z del 29/11, primo calcolo del secondo tempo alle 19:42:30Z; fedele, senza adattamenti ex post.
- **D1, su C1 (vincolante).** I percentili sono scritti con 6 decimali: nella cella F3 il lotto E00347 ha nel criterio 3 il valore esatto 1/3, scritto 0.333333, e il calcolo del simulatore per i nuclei lessicografici di G2, $\lfloor 3\tilde x\rfloor$, dà 0 invece di 1. Correzione: valori a precisione piena, rigenerare solo C1 e aggiornare gli hash nel preparatore.
- **D2.** "Nessun lotto robusto" dipende solo dalla normalizzazione min–max (N1): nei filtri F1–F6 i lotti migliori restano ≥ 0,5. "Sensibili ai filtri" vale solo perché il Jaccard di F4 è 0 per costruzione (Spearman 0,92–0,94). La frase "le scelte a monte spostano gli esiti più dei pesi" non è misurata: va riscritta.
- **D3.** Per gli anziani soli il criterio 0 è identico per tutti i nuclei (832 righe su 832), Spearman 0,994 con `t_mmg`. Senza di loro la separazione fra categorie scende da 0,306 a 0,122 (primo tempo 0,116): P1 è un effetto della regola della cura, non dell'eterogeneità delle ancore. La variante che conta è S8.
- **Minori:** α per "tutti" non pre-registrata ma nel codice prima della prova a vuoto (con la mistura α₀ = 2 scarto massimo 0,0205, stessi primi tre lotti) [V]; P3 "non decisa"; tolleranza di I6 passata da 10⁻¹² a 10⁻⁶ senza dirlo; causa dei pari merito verificabile ([V]).
- **Per il confronto:** gli anziani soli e il 23% "solo cura" di "nessuna categoria" si leggono sempre con la cella S8; α per "tutti" non pesa (il preparatore usa i pesi individuali).
- **Ordine:** D1 prima del congelamento del preparatore; D2 e D3 (solo testo) prima di citare C2 nella tesi.

## 8. Cosa passa alla prova successiva
- **Al preparatore (B0–B6).** Dopo la revisione D1, file a precisione piena:
  - `tabelle/criteri_2_4.csv`, SHA-256 `0d02aadd0c7734cc0422378e16c4434f2580f4d356791cc2312085c255d182aa`: `x2_verde`, `x3_servizi`, `x4_densita`, fissi sui 345;
  - `tabelle/percentile_per_bacino.csv`, SHA-256 `6c3871eb0f2a0591a33d3a47b6e8a4572910de3f4002da41dbbf4eeae1d5132a`: nelle celle "lotti" si usa `x_ricalcolato` (DA-2), alle varianti F3_senza_AdP, F4_senza_riuso e F5_con_GFU; "4_arrivi" è solo una sensibilità di A1;
  - `tabelle/nil.csv`, SHA-256 `a231ec6b…aae9`;
  - gli hash precedenti (`3786cc55…`, `356f611c…`) sono superati;
  - i criteri 0 e 1 il preparatore li calcola dalle consegne di A2 e della Base E (congiunta §3.0).
- **Al confronto** (DECISIONI 1/12, D2): la sovrapposizione cura / `t_mmg` è dichiarata qui, con le varianti C3m e S8. S8 è la cella di robustezza per gli anziani soli.
- **Alla tesi** (non citare prima della chiusura delle correzioni): con tutti i criteri la "classifica dei lotti per categoria" esiste solo come distribuzione. Pochi lotti da riusare hanno $a^{(10)}$ fra 0,5 e 0,8 e nessuno regge alla normalizzazione min–max. Le scelte che spostano di più gli esiti sono il verso della densità, la normalizzazione e, per gli anziani soli, la regola della cura; i filtri sul bacino contano solo quando tolgono un'intera classe di lotti (F4), e in modo meccanico. La separazione fra categorie viene quasi tutta dalla regola della cura (b), non dall'eterogeneità delle ancore. Coincide in parte con l'avvertenza del CONFRONTO, riga C [S].
