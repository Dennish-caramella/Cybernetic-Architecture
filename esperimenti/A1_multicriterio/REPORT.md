# A1 multicriterio — PRIMO TEMPO, in attesa di A2 (ticket #21)

**Stato: primo tempo eseguito il 28/11/2026 (DA-1 (b), scelta provvisoria del coordinatore, non di Dennis). A1 non "passa" finché il secondo tempo non chiude K1–K2.** Il secondo tempo aggiunge il criterio 3 (servizi) e il criterio 0 (ancore) da A2. Testo preparato dall'agente `analista-decisionale-mcda` e scritto nel file dal coordinatore.

Regole: `esecuzioni/00_preregistrazione.txt`, SHA-256 `68e47177…a459`, commit `61f2503` (19:53:43Z), prima di ogni calcolo. Passi: `esecuzioni/registro.txt`. Marche: [V] verificato in sessione; [S] secondaria; [I] inferenza; [H] scelta; [L] lacuna.

## 1. Ipotesi e soglia (fissate prima)
A1 è un'analisi a monte e non ha ipotesi da testare. Due consegne (prereg §1):
- **C1, vincolante per B0–B6.** Rango percentile dei criteri 2 (verde), 3 (servizi) e 4 (densità) sui 345 lotti, compresa la superficie dei NIL per il criterio 4.
- **C2, informativa.** SMAA per categoria.

Criteri di accettazione (prereg §6): invarianti I1–I10; riproducibilità R1 (tabelle con hash identico), R2 (stesso seme, uscite identiche), R3 (semi diversi, |Δ| ≤ 0,011); consegna completa K1–K2. Le etichette di robustezza hanno soglie [H] e sono descrittive.

## 2. Dati e fonti

| Dato | Fonte | Marca |
|---|---|---|
| Lotti, classe, NIL, `nil_indice_verde`, `gruppo_ambito` | Base L v7, `lotti_v7.gpkg`, SHA-256 `5d464a3c…22ac` = VERSIONE.md | [V] |
| Indice di verde per NIL | ds2813, Comune di Milano, luglio 2024, CC BY 4.0 (già nella Base L) | [V nella Base L] |
| Poligoni e superficie dei NIL | ds964 "NIL vigenti PGT 2030", Comune di Milano, CC BY; riscaricato il 28/11 alle 19:55Z, SHA-256 `780dfb9b…cd4d`, identico alla copia del 22/11 della Base P | [V] |
| Confine comunale (I4) | ds2841, cache della Base P, SHA-256 `7417f88f…3ec1` | [V] |
| Nuclei residenti per NIL | Base P v4, base, seme 20261122; rigenerata con il codice congelato, hash `61373daf…d11f` = VERSIONE.md; conteggi identici alla cache (`verifica_p.py`) | [V] |
| Categorie, budget, m², T\* | Base P v4 `richiedenti_base.csv.gz`, SHA-256 `5afda2b7…5b7c` | [V] |
| c\* (60 anni, nuovo e R1) | Base E v2 `c_star_per_regione.csv`, SHA-256 `0c44a0f4…a09a` | [V] |
| Criteri 0 e 3 | A2 (#22), in corso | **[L], secondo tempo** |

Non usati: il seme segreto S, `generatori()`, `G3_veri_astratti.csv`, `prereg_pilota/`.

## 3. Metodo
**Rango percentile** [H, prereg §3]. Per un valore $v$ e un bacino $R$ con $n$ lotti:
$$\tilde x(v)=\frac{\#\{r<v\}+\tfrac12(\#\{r=v\}-1)}{n-1}\in[0,1]$$
Per i lotti del bacino coincide con $(\bar r-1)/(n-1)$, con $\bar r$ rango medio. $\tilde x_2$ = percentile di `nil_indice_verde`; $\tilde x_4$ = percentile di (nuclei residenti / km² del NIL), area in EPSG:32632.

**Criterio 1** (congiunta §3.0): $\tilde x_{1,i\ell}=\min\big(1,\max(0,(B_i-c^*m^2_i/12)/B_i)\big)$; c\* "nuovo" per edificabili e GFU [H], "R1 recupero" per i lotti da riusare; studenti a 45 m² (DD-2).

**SMAA-2 a livello di nucleo** (DA-3, prereg §4): nucleo $i$ uniforme nella categoria; pesi $w\sim\mathrm{Dirichlet}(1,1,1)$ su {1, 2, 4} (marginale esatta della forma G1 della Base P per tutte le categorie: $\alpha_0$ cade con il criterio 0 [I]); pari merito rotti a caso. $u=\sum_j w_j\tilde x_j$; $M=100.000$, seme 2121. Uscite: accettabilità di rango $b^r_\ell$ e nei primi 10 $a^{(10)}_\ell$, con intervalli di Wilson; pesi centrali; fattore di confidenza su 20.000 nuclei, pari merito contati in modo esatto. Prima dell'ordinamento un filtro di dominanza esatto toglie i lotti che almeno 10 lotti superano per ogni peso e nucleo (registro, punto 4).

**Sensibilità** (un fattore per volta; prereg §5): filtri F1–F6 con percentile ricalcolato; N1 min–max; D1 densità come costo; P1 densità con i nuovi arrivi; T1 nuclei in T\*; c\* cubo e bandi deserti, tarata q05 e q95; V-media. Stabilità sui lotti comuni: Spearman di $a^{(10)}$, Jaccard di $\{a^{(10)}\ge0{,}5\}$, max $|\Delta a^{(10)}|$.

**Sobol'**: primo ordine (Saltelli 2010) e totale (Jansen) [S]; $Y=\mathbb 1[\ell\text{ nei primi 10}]$; fattori $G_1,G_2,G_4\sim\Gamma(1)$ e il nucleo; $N=2^{14}$, 1.000 bootstrap.

## 4. Risultati

### 4.1 C1: criteri 2 e 4, superficie dei NIL [V]
- `tabelle/criteri_2_4.csv`: 345 lotti in 66 NIL; criteri 2 e 4 con 66 valori distinti ciascuno (costanti nel NIL). `x3_servizi` vuota fino ad A2. Spearman fra $\tilde x_2$ e $\tilde x_4$: −0,245.
- `tabelle/nil.csv`: 88 NIL, 181,76 km². `Shape_Area` coincide con l'area in EPSG:32632 (scarto 0) [I sul sistema dell'attributo]. Somma contro unione: 1·10⁻⁸; contro ds2841: 2,7·10⁻⁵. Parco Sempione ha 0 residenti, nessun lotto del bacino.
- `tabelle/percentile_per_bacino.csv` (DA-2): percentile fisso e ricalcolato per F1–F6. Scarto massimo: F5 con GFU 0,071 (verde) e 0,060 (densità); F4 senza riuso 0,082 (densità); F3 senza AdP 0,047; F1, F6 < 0,003.

### 4.2 C2: SMAA parziale {1, 2, 4} (`tabelle/smaa.csv.gz`, `fig/a10_per_categoria.png`)
**Categorie quasi indistinguibili, come previsto (prereg §4).** Differenza massima di $a^{(10)}$ fra le sei categorie: 0,116 (E00223, più bassa per gli studenti); di $b^1$: 0,052. In ogni categoria: 24 lotti con $b^1>0$, 2 con $a^{(10)}\ge0{,}5$, 29 (33 per gli studenti) con $a^{(10)}\ge0{,}1$.

Categoria "tutti", per gruppi di lotti identici (stesso NIL e classe; lettura descrittiva aggiunta dopo gli esiti [I]):

| Gruppo (classe, NIL) | lotti | $b^1$ del gruppo | $a^{(10)}$ per lotto | $\tilde x_2$ | $\tilde x_4$ |
|---|---|---|---|---|---|
| da riusare, Comasina (R00010, R00019) | 2 | 0,403 | 0,528 [0,525; 0,531] | 0,910 | 0,756 |
| da riusare, Padova–Turro–Crescenzago | 3 | 0,269 | 0,336 | 0,552 | 0,962 |
| da riusare, Bovisasca | 2 | 0,114 | 0,259 | 0,990 | 0,289 |
| da riusare, Affori | 8 | 0,085 | 0,478 | 0,763 | 0,859 |
| da riusare, Loreto–Casoretto–NoLo | 5 | 0,059 | 0,158 | 0,074 | 0,993 |
| edificabile, Comasina | 1 | 0,038 | 0,315 | 0,910 | 0,756 |
| da riusare, Parco Nord | 2 | 0,030 | 0,122 | 0,999 | 0,013 |
| edificabile, Loreto–Casoretto–NoLo | 1 | 0,003 | 0,062 | 0,074 | 0,993 |

- Dei 24 lotti con $b^1>0$, 22 sono da riusare; dei 29 con $a^{(10)}\ge0{,}1$, 27. Il criterio 1 dipende solo dalla classe e c\* del recupero è sotto quello del nuovo (media di $\tilde x_1$: 0,234 nuovo, 0,301 recupero): fra i NIL migliori vince il lotto da riusare [I].
- Pesi centrali: Comasina (0,33; 0,42; 0,25) su (sostenibilità; verde; densità); Affori (0,33; 0,25; 0,42).
- Fattore di confidenza: 0,45 per i due lotti di Comasina, 0,125 per gli 8 di Affori: misura soprattutto i pari merito.
- Dominanza (V-media): 33 lotti non dominati in tutte le categorie; 266 dominati da almeno 10 lotti, con $a^{(10)}=0$.

### 4.3 Sensibilità (`tabelle/stabilita.csv`; intervallo sulle 7 categorie)

| Variante | Spearman $a^{(10)}$ | Jaccard | max $\lvert\Delta a^{(10)}\rvert$ |
|---|---|---|---|
| F1 + E00170 | 1,000 | 1 | 0,009 |
| F2 + 37 da riusare a capacità 0 | 0,990–0,992 | 1 | 0,108 |
| F3 senza AdP (−32) | 0,992–0,994 | 1 | 0,034 |
| **F4 senza lotti da riusare** | **0,642–0,645** | **0** | **0,557** |
| F5 + 50 GFU | 0,958–0,959 | 0 | 0,127 |
| F6 senza E00205 | 1,000 | 1 | 0,013 |
| **N1 min–max** | **0,750–0,755** | **0** | **0,500** |
| **D1 densità come costo** | **0,228–0,232** | **0** | **0,879** |
| P1 densità con i nuovi arrivi | 1,000 | 1 | 0,007 |
| T1 nuclei in T\* | 1,000 | 1 | 0,065 |
| c\* cubo / bandi deserti | 1,000 / 0,999–1,000 | 1 | 0,037 / 0,098 |
| c\* tarata q05 / q95 | 1,000 / 0,986–0,999 | 1 / 0,667–1 | 0,111 / 0,254 |
| V-media | 0,999–1,000 | 1 | 0,062 |

- Tutte le categorie sono **"sensibili ai filtri"** [H]; il filtro peggiore è F4. Senza i lotti da riusare il primo è E00223 ($b^1=0{,}625$).
- Con F5 il percentile ricalcolato fa scendere Comasina sotto 0,5 e vince Affori ($a^{(10)}\approx0{,}54$); nessun lotto GFU entra fra i primi.
- Nessun lotto è "robusto" (`etichette_lotti.csv`): 27 "dipende dai pesi" (31 per gli studenti), 316 "raro" (312).
- "Stesso primo lotto" cambia anche fra lotti identici per rumore di Monte Carlo: va letta per gruppi.

### 4.4 Sobol' (`tabelle/sobol.csv`; mediana sui lotti selezionati)

| Fattore | $S_1$ ("tutti") | $S_T$ ("tutti") | $S_T$ sulle categorie |
|---|---|---|---|
| peso del verde | 0,158 | 0,835 | 0,835–0,844 |
| peso della densità | 0,162 | 0,856 | 0,849–0,881 |
| peso della sostenibilità | 0,000 | 0,006 | 0,004–0,008 |
| nucleo | 0,000 | 0,011 | 0,004–0,011 |

L'ingresso fra i primi 10 dipende dal **rapporto** fra peso del verde e della densità (interazioni forti); sostenibilità e nucleo quasi non contano, perché il criterio 1 separa solo le due classi [I].

### 4.5 Test e riproducibilità (`tabelle/test_esito.json`, `tabelle/R3_semi.json`)

| | Esito | Dettaglio |
|---|---|---|
| I1–I10 | tutti passano | I8: $b^1$ = 0,498 / 0,502 nel caso simmetrico; 1 / 0 / 0 nel dominante |
| R1, R2 | passano | due corse da zero (3 min 37 s e 3 min 33 s), hash identici |
| R3 | passa | max $\lvert\Delta a^{(10)}\rvert$ = 0,0060, max $\lvert\Delta b^1\rvert$ = 0,0042 fra i semi 2121–2123 (soglia 0,011) |

## 5. Esito
**Primo tempo completo.** I1–I10 e R1–R3 passano. Consegnati: criteri 2 e 4, superficie dei NIL, entrambe le versioni del percentile, C2 parziale.

**A1 non ancora "passa", ma non è un arresto:** mancano il criterio 3 (K1) e il criterio 0 per la SMAA completa (K2), come previsto da DA-1 (b).

C2 parziale (informativa): con i soli criteri {1, 2, 4} la SMAA è **quasi degenere**, dominata da un artefatto di classe (recupero più economico), **sensibile ai filtri** (F4), **alla normalizzazione** (N1) e soprattutto **al verso della densità** (D1). Non va letta come "dove vince ciascuna categoria".

## 6. Limiti
- **Criteri parziali.** Senza i criteri 0 e 3 le categorie differiscono solo per il budget; i risultati SMAA del primo tempo non descrivono preferenze di categoria.
- **Verso della densità.** È la scelta di valore che pesa di più (D1: Spearman 0,23). La congiunta la fissa come beneficio; "densità alta = meglio" non è neutrale.
- **Granularità NIL.** Criteri 2 e 4 costanti nel NIL: gruppi di lotti identici e pari merito (fino a 8 lotti); un NIL con molti lotti pesa di più nel percentile.
- **Filtri interni della Base L** (soglie di area, uso del suolo, stato fisico) non variati: la base è congelata [L].
- **Reddito non validato** (Base P v4) nel criterio 1; studenti con modello di budget diverso (DD-1, DD-2).
- **Densità** da nuclei sintetici della Base P, non residenti osservati.
- **Modifiche al codice dopo la prova a vuoto con M = 5.000** (registro, punto 4): gzip con mtime 0, confidenza con pari merito esatti, filtro di dominanza. Nessuna cambia una scelta pre-registrata.
- **Lettura per gruppi** (§4.2) aggiunta dopo gli esiti, descrittiva.
- **Riferimenti [S] non riletti**: Lahdelma e Salminen 2001; Saltelli 2010; Jansen 1999.
- **Non verificato**: sistema di riferimento dichiarato di `Shape_Area`; formato delle consegne di A2; esecuzione da cartella pulita senza cache.

## 7. Revisione indipendente
*(da scrivere a cura del `revisore-metodologico`, che non ha eseguito la prova)*

## 8. Cosa passa alla prova successiva
- **Al preparatore (B0–B6).** `tabelle/criteri_2_4.csv` (`x2_verde`, `x4_densita`); `tabelle/percentile_per_bacino.csv`, criteri "2" e "4": nelle celle "lotti" (F3 senza AdP, 32 lotti; F4 senza riuso; F5 con GFU) il preparatore usa `x_ricalcolato` (DA-2). "4_arrivi" è solo una sensibilità di A1. `x3_servizi` arriva col secondo tempo.
- **Ad A2.** Servono il tempo medio a piedi verso i servizi per i 345 lotti (e i 50 GFU, per F5) e i tempi dalle ancore ai lotti per i 343.108 richiedenti, o la loro media per nucleo.
- **Alla tesi** (non citare come risultato prima del secondo tempo e della revisione): con criteri solo di contesto la "classifica dei lotti" dipende più da classe del lotto, filtri, normalizzazione e verso della densità che dai pesi; coincide con l'avvertenza del CONFRONTO, riga C [S].
- **Superficie dei NIL**: lacuna della congiunta §3.0 e §10 chiusa [V].
