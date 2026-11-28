# Pilota pre-congelamento (§9 della pre-registrazione congiunta)

28/11/2026, agente `market-design-matching`. Ammesso dal §9 prima del commit: prova dei tempi e pilota di H-K4a **con utilità finte**. Non è un esito di metodo e non è una fonte.
Script `run_pilota.py` (seme pubblico 1 [H]); uscita completa in `esito_pilota.json`; riesecuzione: 12 min su Intel Xeon 2,3 GHz, 4 CPU, scipy 1.18.1 / HiGHS di scipy [V].
Cecità: nessun uso di `P_popolazione_v4/run.py`, di `_cache/` o di $S$. Dalla Base L v7 ho letto solo `cap_far1` e `cap_recupero` dei 345 lotti del bacino, usate come pesi della regola del §5.4 [V]. Nuclei, categorie, ISEE, criteri $\tilde x$, tipi di G2, pesi dichiarati e utilità sono finti [H]; le quote di categoria e di riserva vengono dalle tabelle §2.1–§2.2 della pre-registrazione [V nel file].

## 1. Prova dei tempi (mediana su 3 repliche, secondi per replica) [V]

| Metodo | 40 × 8.000 | 20 × 4.000 |
|---|---|---|
| B0 | 0,01 | < 0,01 |
| B1 | 0,01 | 0,01 |
| **B2, HiGHS con opzioni predefinite (testo del §5.1)** | **112,4, nessuna soluzione ammissibile** (3 su 3) | **11,4**, ottimo (gap 0) |
| B2, presolve spento | 4,9, ottimo (gap 0) | 0,86 |
| B2, prima il rilassamento continuo | 2,7 (rilassamento già intero 3 su 3) | 0,47 (3 su 3) |
| B3-R / B3-0 | 0,13 / 0,12 | 0,04 / 0,03 |
| B4-R / B4-0 (veto, passaggio unico, percentile su tutte le coppie) | 1,31 / 1,15 | 0,39 / 0,36 |
| B5 | 0,06 | 0,03 |
| B6 / B6-placebo (A4 finto, 2 giri di feedback) | 0,10 / 0,12 | 0,04 / 0,05 |

Q medio: 828 (40 × 8.000), 412 (20 × 4.000). Le spinte (γ) non cambiano i tempi di B6. B4-R ha gli stessi tempi di B4-0.

**Ore per agente sulla campagna** [I, conteggio]: esecuzioni = celle del §5.6 che cambiano l'input della variante × R, più le deviazioni del §3.6 (100 repliche × 20 nuclei × deviazioni che toccano l'input), sommando le varianti dello stesso agente (B3-R+B3-0, B4-R+B4-0, B6+placebo+spinte). Esecuzioni per variante: 9.200 (B0) … 22.600 (B6). Regola usata per "cambia l'input": `CELLE` e `NDEV` nello script.

| Agente | 40 × 8.000 | 20 × 4.000 |
|---|---|---|
| **B2 (§5.1 letterale)** | **425 h** (13.600 esecuzioni; e senza soluzione) | **43 h** |
| B2 presolve spento / rilassamento prima | 18,5 h / 10,1 h | 3,3 h / 1,8 h |
| B4 | 12,7 h | 3,9 h |
| B6 | 1,1 h | 0,4 h |
| B0, B1, B3, B5 | ≤ 0,9 h | ≤ 0,3 h |

Con il ripiego (2) del §5.4 (sensibilità a R = 100) B2 letterale a 40 × 8.000 resta a 337 h.

**Dimensione risultante, regola letterale del §5.4: L = 20, N = 4.000** (tutti i metodi entro 72 h; B2 a 43 h). Se prima del congelamento si fissa nel §5.1 "presolve spento" oppure "prima il rilassamento continuo, MILP solo se frazionario", **40 × 8.000 sta nel budget** (B2 18,5 h o 10,1 h). È una scelta da fare prima del commit, non dopo (vedi ambiguità 1).

## 2. Pilota di H-K4a (B6, G2 finta, forma A) [V]

500 repliche per dimensione (indici 1000–1499, diversi dalla prova dei tempi). Stimatori del §3.9 per replica; IC bootstrap percentile al 95% sulle repliche, B = 10.000, seme 20261129. $\Omega$ ricalcolato nella corsa con γ (soglie di quella corsa).

| | 40 × 8.000 | **20 × 4.000** |
|---|---|---|
| $\hat\gamma(0)$ | 0,047 [0,045; 0,049] | **0,065 [0,063; 0,068]** |
| $\hat p_{\mathrm{ott}}$ | 0,082 [0,079; 0,084] | **0,072 [0,069; 0,076]** |
| nuclei in $\Omega$ per replica (mediana) | 529 su 8.000 | 207 su 4.000 |
| nuclei senza alcun lotto ottenibile in $C_i$ (mediana) | 7.066 | 3.548 |
| $\tilde\gamma$ a γ = 0,1 | 0,095 [0,090; 0,100] passa | 0,106 [0,095; 0,117] passa (1 replica esclusa: $\hat p_{\mathrm{ott}}=0$) |
| $\tilde\gamma$ a γ = 0,3 | 0,275 [0,268; 0,283] passa | 0,280 [0,264; 0,298] passa |
| con R = 200 (prime 200): γ = 0,3 | 0,280 [0,266; 0,295] passa | **0,256 [0,232; 0,281] non passa** (p = 0,31) |
| $\Omega$ fisso dalla corsa γ = 0: γ = 0,1 / 0,3 | 0,154 / 0,401: **non passa** | 0,190 / 0,477: **non passa** |

"Passa" = equivalenza $|\tilde\gamma-\gamma|\le0{,}05$ con due test unilaterali a 0,025 (§4.2). Lo stimatore di rapporto (medie sulle repliche, poi rapporto) dà gli stessi verdetti (`esito_pilota.json`).

Lettura [I]: la spinta si recupera, con una distorsione verso il basso di circa −0,02/−0,05 a γ = 0,3 (la spinta alza le soglie dei lotti proposti, quindi $\hat p_{\mathrm{ott}}$ misurato a γ = 0 sovrastima). Con 20 × 4.000 e R = 200 il recupero a γ = 0,3 non passa per mancanza di precisione: H-K4a(i) dipende dalla dimensione d'istanza. Con le utilità vere di G2 i valori cambieranno: questi numeri valgono per il generatore finto.

## 3. Ambiguità del testo che ho dovuto risolvere

1. **B2 (§5.1).** Le opzioni di HiGHS oltre a gap e limite non sono fissate. Con quelle predefinite, a 40 × 8.000 il risolutore non trova **nessuna** soluzione ammissibile entro il limite e "la migliore soluzione trovata" non esiste; il limite di 60 s non è rispettato in tempo di orologio (108–135 s). Con presolve spento chiude all'ottimo in 5 s; il rilassamento continuo è risultato intero in 6 istanze su 6 (non è garantito: la riserva C si sovrappone alle categorie, quindi la matrice non è totalmente unimodulare [I]).
2. **B2 e il budget (§5.4).** 60 s per replica × circa 13.000 repliche = 217 h > 72 h: se il limite scatta, B2 sfora per costruzione. "B2 non si taglia" non dice se lo sforamento di B2 fa scattare il ripiego (1) per tutti. Ho applicato la lettura letterale: sì.
3. **Unità del budget.** "72 ore per metodo": per variante o per agente (B3-R+B3-0, B4-R+B4-0, B6+placebo+spinte)? Ho sommato per agente.
4. **"Circa 13.000 repliche".** Non si ricostruisce: le celle del §5.6 × R fanno 15.400; con "rifà una cella solo se cambia il suo input" (regola non specificata metodo per metodo) vanno da 9.200 (B0) a 14.600 (B6). In più le deviazioni del §3.6 sono riesecuzioni complete (2.000–8.000 per variante) e non sono nel conto. Non è detto quali deviazioni cambiano l'input di quale metodo (es. raddoppiare il peso dichiarato non cambia le liste di B1 e B5, che vengono da $\hat u$: $G=0$ banale).
5. **Q < L (§5.4).** Con le istanze piccole del §4.5 punto 4 ($L=5$, $N=30$) $Q=\mathrm{round}(15/4{,}86)=3<L$: "un posto a ogni lotto" non è applicabile. Ho usato $Q=\max(L,\cdot)$.
6. **Riserve per lotto (§5.4, §5.7).** Le quote non sommano a 1: cinque categorie 56,0% + riserva C 20,2% + "nessuna categoria" 44,0% = 120,2%, perché la banda C si sovrappone alle categorie. Il vettore da arrotondare con Hamilton non è definito. Ho usato (cinque categorie, C, resto aperto = 23,8%).
7. **Riserve morbide nei metodi a passaggio unico (B3-R, B4-R).** Il §5.1 dice che un posto riservato senza candidati diventa aperto, ma in un passaggio unico non si sa se arriveranno candidati. Non è detto quando il posto si libera. Ho lasciato i posti riservati chiusi fino alla fine: restano vuoti e finiscono in $V$, cioè proprio nella metrica di H-K3.
8. **Tasso di deviazione individualmente stabile di B4 (§5.1).** In un passaggio unico i posti si riempiono e i membri aumentano, quindi il veto per distanza non può sparire: il tasso è circa 0 per costruzione (misurato 0,0 in 6 istanze su 6). Solo il veto degli omofili può cadere. Anche il denominatore (tutti i nuclei? gli assegnati?) non è detto. La metrica registrata al posto del "fallimento" è quasi degenere [I].
9. **$\Omega$ nella corsa con spinta (§3.9).** "Le due quantità vengono dalla stessa replica" non dice con quali soglie si calcola $\Omega$ nella corsa con γ. **La scelta decide l'esito di H-K4a(i)**: $\Omega$ ricalcolato nella corsa con γ → passa; $\Omega$ fissato dalla corsa a γ = 0 → $\tilde\gamma$ circa 0,15 e 0,40, non passa.
10. **$\tilde\gamma$ per replica o rapporto delle medie.** Per replica è indefinito quando $\hat p_{\mathrm{ott}}=0$ (1 replica su 500 a 20 × 4.000). Il bootstrap "delle repliche" del §4.1 va applicato a una quantità definita.
11. **Su quali nuclei si stimano $\hat\gamma$ e $\hat p_{\mathrm{ott}}$** (tutti, T\*, assegnati?), e cosa fare se $C_i$ non contiene lotti ottenibili ($\ell^\star_i$ non esiste: circa l'88% dei nuclei). Ho usato tutti i nuclei ed escluso quelli senza $\ell^\star_i$.
12. **"Il tipo di posto di $i$"** (§3.9): un nucleo può avere diritto a più tipi (categoria, C, aperto). Ho usato "ottenibile se supera la soglia di almeno un tipo a cui ha diritto"; un tipo non saturo ha soglia infinita.
13. **Spinta di forma A** se $k^\star_i$ non è tra i 10 della lista: inserimento in testa e troncamento a 10 non sono scritti. Ho inserito e troncato.
14. **Flusso [3](c)** serve sia al feedback sia alle spinte: l'ordine delle estrazioni va fissato perché le corse con γ diversi restino appaiate. Ho estratto la spinta dopo il feedback, un numero per nucleo.
15. **Giri di B6**: $K^{(2)}$ e $K^{(3)}$ possono ripetere lotti già proposti? Non detto (ho ammesso la ripetizione).
16. **Omofili in $\ell^\star_i$** (§3.9): l'utilità vera dipende da $s$ dopo l'assegnazione (§3.0), quindi $\ell^\star_i$ richiede la quota controfattuale per ogni lotto di $C_i$. Il testo non lo dice; nel pilota ho usato $U$ ex ante.

## 4. Cosa non ho verificato

- Utilità e popolazioni vere (G1, G2, G3 della Base P): i valori di $\hat\gamma(0)$ e $\hat p_{\mathrm{ott}}$ sono del generatore finto [L].
- A4 non esiste: B6 usa un A4 finto (i primi K per $w\cdot\tilde x$); un A4 vero può costare di più [L].
- Tempi del preparatore, del simulatore come processo separato, della scrittura del sigillo e delle deviazioni rieseguite; tempi su altro hardware. Il conto delle ore è un'estrapolazione da 3 repliche [I].
- Forma B (δ) e test di monotonia di H-K4a(ii): non pilotati.
- Sostituibilità della funzione di scelta con riserve sovrapposte: non dimostrata; ho solo controllato la stabilità sulle liste su 20 istanze piccole ($L=5$, $N=30$) e il rispetto delle capacità [V].
- Che B2 con presolve spento o con il rilassamento dia sempre lo stesso ottimo del MILP: verificato solo su 3 + 3 istanze (gap 0).
- Campo "monogenitore" per B1: nel pilota non esiste (finto); non ho controllato la Base P (cecità).
