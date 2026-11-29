# Preparatore delle istanze B0–B6 — fase 1 (preparazione, senza istanze vere)

Testo preparato dall'agente preparatore (`scelta-sociale-computazionale`); lo scrive nel file il coordinatore. Marche: [V] verificato in sessione; [I] inferenza; [H] scelta; [L] lacuna.

## 1. Ipotesi e soglia
Il preparatore non verifica ipotesi. Criteri di accettazione, fissati prima (congiunta §4.5 p.2–5, §5.2 p.2, §5.4, §5.5, §5.7):
- capacità mai superata, Q e Hamilton corretti;
- riserve uguali al vettore del §5.7;
- Independent Markets corretto sulle prove 1–3;
- flussi appaiati e deterministici;
- ricostruzione di kd/xs/thr che riproduce W2, dich2, strat2 e U2 della Base P;
- simulatore che non restituisce utilità;
- 20 istanze piccole L = 5, N = 30 con un'accettazione differita di riferimento per B5.

Le interpretazioni [H] (H-P1…H-P25) sono in `esecuzioni/00_preregistrazione.txt`.

## 2. Dati e fonti
- Base P v4: `run.py` a44573bb…, `richiedenti_base.csv.gz` 5afda2b7… [V = VERSIONE].
- Base L v7: `lotti_v7.gpkg` 5d464a3c… [V].
- A3: `A3_ingresso_metodi.csv` e43282f4… [V].
- A4: `a4.py` 8059aaf1… [V].
- A1: `percentile_per_bacino.csv` 5c08b082…, primo tempo, senza il criterio 3 [V].
- A2: `lotti_ordine.csv` f869301f… [V]; t̄ e criterio 3 **provvisori** (A2 in riesecuzione) [L].
- Seme: **finto, 12345**. S non usato.

## 3. Metodo
- **Istanza.** Lotti e nuclei estratti dai flussi pubblici `SeedSequence(20261128).spawn(500)[r].spawn(7)`.
- **Capacità.**
  $$Q=\max\big(L,\lfloor|T^*_{\mathrm{ist}}|/\kappa_T+\tfrac12\rfloor\big),\qquad q_\ell=1+\mathrm{Hamilton}_\ell(Q-L;\ \mathrm{cap}_\ell)$$
  Le riserve per lotto sono $\mathrm{Hamilton}(v;q_\ell)$, con $v$ il vettore della partizione di T\*.
- **Verità.** `generatori()` si chiama una volta per popolazione; kd, xs e thr vengono dalla ripetizione del flusso g2 con 50 lotti. Il flusso [3] è salvato come stati PCG64, così S non esce dal preparatore.
- **Simulatore.** $\hat u=z+\sigma\varepsilon$; liste da $C_i$ (K, m′, m); risposte $\sigma(\beta(z-\mathrm{med}\,z))$; veti; deviazioni; spinte A e B.
- **Conto.** Regola "cambia input" per componente.

## 4. Risultati
- 12 test su 12 passano (`tabelle/test_esito.json`) [V]. Due errori trovati e corretti prima di ogni uso: `spawn` su un SeedSequence conservato dava figli diversi alla seconda chiamata; κ sommava anche la `cap_far1` dei lotti da riusare (4,678 invece di 4,8566).
- Riprodotti: T\* = 171.806, bande ISEE e vettore 0,1031/0,1570/0,1212/0,0040/0,1748/0,1010/0,3389 [V].
- κ_T base = 4,8566; Q = 837, 826, 820 sulle 3 repliche di esempio [V].
- Parità alla K-esima posizione (seme finto): 6–12 su 8.000 in G2, 128 su 8.000 in G3_S03 [V].
- Conto (`conto_esecuzioni.csv`, 71 celle, 19.000 repliche-cella): B0 9.600, B1 17.000, B2 14.600 (10,95 h), B3 28.000, B4 39.600 (13,57 h), B5 17.800, B6 46.800 esecuzioni (B6 26.200, placebo 18.600, B6-U 2.000); tutti sotto le 72 h [I, tempi del pilota].
- Tempi del preparatore: `generatori()` più veri circa 10 s; replica nuova circa 1,7 s; stessa replica in un'altra cella circa 0,2 s [V]; totale stimato 4,5–5 h più la rigenerazione delle popolazioni di scenario [I, L].

## 5. Esito
**Passa la fase 1** (strumenti pronti e testati). L'esecuzione vera è bloccata in attesa di:
- A1 secondo tempo e A2 accettati;
- t̄ per S9_q05, S9_q09, S2_stud50k, S2_stud90k [L]: S9 cambia i percettori e quindi le ancore di lavoro; S2 cambia le righe [I];
- decisioni su H-P10, H-P15, H-P16, H-P22…H-P25 (prese dal coordinatore il 29/11, vedi registro);
- formato del sigillo (parquet non disponibile: deviazione a `.csv.gz`, vedi registro);
- spostamento di `G3_veri_astratti.csv` fuori dal repo prima delle istanze vere.

## 6. Limiti
- Ingressi A1 e A2 provvisori nell'esempio.
- Rigenerazione delle popolazioni di scenario non eseguita né cronometrata [L].
- Separazione dal vero solo procedurale (§5.2 p.7).
- Tempi per metodo presi dal pilota, senza i costi del simulatore e dei sigilli [I].
- Riserve "votate" non definite dalla congiunta (H-P15): lettura del coordinatore.
- GFU senza canone OMI in A3.

## 7. Revisione indipendente
(da scrivere a cura del revisore, prima delle istanze vere)

## 8. Cosa passa alla prova successiva
Agli agenti dei metodi e al valutatore: `INTERFACCIA.md`, `nuclei_sim.py`, `istanza_esempio/` (veri finti fuori dal repo, rigenerabili con `PREP_VERI=<cartella> python3 -I prepara.py esempio`) e `conto_esecuzioni.csv`. Al coordinatore: i punti bloccanti del §5 e l'ordine dell'esecuzione vera (§7 di `00_preregistrazione.txt`).
