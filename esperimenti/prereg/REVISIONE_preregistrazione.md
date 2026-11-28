# Revisione indipendente della pre-registrazione congiunta (#20)

Oggetto: `esperimenti/prereg/00_preregistrazione_congiunta.md` (commit `ef33c96`, "versione definitiva da rivedere"), prima del congelamento.
Revisore: `revisore-metodologico`, 2026-11-28. Non ho scritto il documento e non ho eseguito nessuna prova A1–A4 o B0–B6.
Marche: **[V]** verificato in questa sessione (file aperto, codice letto o calcolo rifatto); **[I]** inferenza; **[H]** ipotesi o parametro scelto; **[L]** lacuna.

---

## Esito proposto: **congelabile con correzioni**

Il disegno non va rifatto: ruoli separati, valutatore congelato prima degli esiti, primaria unica, regola di robustezza G1 **e** G2, multiverso e obblighi delle basi sono impostati bene. Ci sono però **sei difetti gravi (G1–G6)**. Per la regola di arresto (PROTOCOLLO; §8.5 del documento) sono **bloccanti**: il file non si congela finché non sono corretti. Tutte le correzioni sono di testo o di parametri: nessuna cambia la domanda o i metodi. Restano aperte anche DD-1…DD-5, che decide Dennis (§8.1 del documento).

### Riproduzione dei numeri del documento
Rifatti da `P_popolazione_v4/tabelle/richiedenti_base.csv.gz` (SHA-256 `5afda2b7…`, uguale al VERSIONE) e da `run.py` (SHA-256 `a44573bb…`, uguale) [V]:
- bacino 343.108 = 253.063 residenti + 31.045 nuovi arrivi + 59.000 studenti; T\* non studenti 154.092 (54,2%); idonei DSU 17.714; studenti con budget < 704 €: 38.357; T\* provvisorio 171.806; composizione per categoria di T\* e del bacino; bande ISEE 84.715 / 34.721 / 33.011 / 1.645; fascia grigia OMI 34.656 e annunci 117.608; tutti i κ_T della tabella §2.4: **tutto si riproduce** [V].
- "42% delle famiglie con minori sotto 10k": vale sul bacino (41,9%), non su T\* (61,3%) [V]. Il testo non dice su quale insieme: va precisato.
- Generatori: chiamando `generatori()` del codice congelato sui richiedenti nell'ordine del file, l'hash di G3 coincide con `tabelle/G3_veri_astratti.sha256` (`60ad875d…`) [V]. La ricostruzione di `kd`, `xs`, `thr` ripetendo le estrazioni di `g2` con `n_lotti = 50` restituisce esattamente `tipo2`, `W2`, `dich2`, `strat2` e le utilità U2 dei tipi lessicografico, polarizzato e soglia [V]. Script: `/tmp/claude-0/-home-user-cybernetic-architecture/00956dea-f52c-5f84-b51d-e92faf8bfd02/scratchpad/rico.py` (fuori dal repo).
- Corrispondenza dei NIL tra le basi: i 68 `nil_id` dei lotti del bacino L sono tutti tra gli 87 codici della Base P, e per tutti e 68 il nome della Base L coincide con quello di ds1441 (primi 6 caratteri) [V]. La lacuna del §10 si può chiudere per i codici. La superficie dei NIL per il criterio 4 non l'ho verificata.
- Capacità dei lotti da riusare (lacuna dei §2.4 e §10): `cap_recupero` somma **2.898** alloggi sui 167 lotti da riusare; **37 lotti hanno capacità 0**; mediana 2 [V, `lotti_v7.gpkg`]. E00170 è un lotto edificabile con `cap_far1` = 407 [V].

---

## Difetti gravi (G)

**G1. H-K3 non è falsificabile così com'è: o è impossibile che passi, o passa per le riserve e non per il veto.**
Prova [V, algebra]: le categorie della Base P sono esclusive e coprono T\* ("nessuna categoria" compresa). Con $w_c=|T^*_c|/|T^*|$ vale $\sum_c w_c X_c(\mu)=1$ per ogni $\mu$, quindi $\sum_c w_c\,(X_c^{B6}-X_c^{B4})=0$: non tutte le differenze possono essere negative. Se "nessuna categoria" è tra le "categorie testabili" (il §2.3 parla di "sei categorie"), H-K3 **non può passare**. Se non lo è, passa facilmente, perché B6 ha le riserve per le cinque categorie e B4 non ne ha nessuna: misura le riserve, non l'assenza di veto. In più l'elenco delle categorie testabili dipende da DD-5: con $N=8.000$ le giovani coppie attese in T\* sono circa 16, non meno di 10 (T6 è stato scritto per $N=2.000$) [V, calcolo].
Correzione: confrontare B6 con **B4 con le stesse riserve** (B4-R), oppure B5 contro B4-R. Usare il tasso di esclusione per categoria (non il rapporto $X_c$), con l'elenco esplicito delle categorie testate fissato ora.

**G2. La regola di decisione delle secondarie non è univoca (Holm contro IC).**
Il §4.1 applica Holm ai "p-value", ma il criterio "passa" è un IC al 95% non corretto che deve stare oltre una soglia diversa da 0. Il documento non dice quale p-value si usa (bootstrap? Wilcoxon? contro 0 o contro la soglia?), né se gli IC delle secondarie si allargano al livello di Holm. La condizione 2 di H-D è una stima puntuale, senza p-value. Nella bozza l'IC era "corretto Holm" (BOZZA r. 47) [V]; nel testo definitivo la precisazione è sparita. Si può dichiarare "passa" con l'IC al 95% anche quando Holm non rigetta: è un grado di libertà nella regola.
Correzione: per ogni condizione usare il p-value unilaterale bootstrap contro la **soglia** (H0: Δ ≥ soglia). Una secondaria passa se il suo p (il massimo tra le condizioni e le quattro celle) supera Holm a α = 0,05. Gli IC si riportano al livello corrispondente. Il Wilcoxon resta un controllo che non decide nulla.

**G3. La metrica primaria è condizionata a un insieme che dipende dal metodo (selezione).**
$\bar r$ si calcola su $A_\mu$ = assegnati di T\*. Ma nel meccanismo entra tutto il bacino: T\* ne è il 50,1% [V], e il rapporto bacino/capacità è circa 10,4, quindi circa il 90% resta escluso [V, calcolo]. I metodi scelgono sottoinsiemi diversi di T\*: B1 privilegia l'ISEE basso; B2 massimizza $\hat u$, che contiene il margine di budget (criterio 1) e quindi favorisce i redditi più alti, anche fuori da T\* [I]; B5 e B6 seguono la lotteria e le riserve. Il confronto B6–B2 sul rango medio paragona medie su popolazioni diverse. La versione con gli esclusi (rango L+1), con il 90% di esclusi, comprime le differenze di circa 10 volte e rende la soglia −0,05 irraggiungibile [I]. Questo è il "filtro che decide l'esito".
Correzione: aggiungere alla primaria e a H-K1b/c una condizione di comparabilità pre-registrata: $|A_{B6}\cap T^*|\ge|A_{B2}\cap T^*|-0{,}02\,|T^*_{\mathrm{ist}}|$, altrimenti l'esito è "non interpretabile", non "passa". Riportare sempre $\bar r$ anche sull'intersezione $A_{B6}\cap A_{B2}\cap T^*$ (appaiato per nucleo).

**G4. H-K1a e H-K1c sono decise in gran parte da parametri [H] del simulatore, senza sensibilità (circolarità).**
Prove [V, §5.3]:
- nei metodi con lista, il nucleo conosce la propria utilità vera con rumore σ_self = 0,3. È proprio la premessa del bottom up: qualunque metodo con scelta parte avvantaggiato su B2, che usa solo pesi comuni [I];
- in B6 l'insieme considerato è K proposti + 5 casuali, **senza** i 5 migliori dell'autovalutazione che hanno B0, B1 e B5. B6 contro B5 si riduce quindi a "top 5 di A4 dai segnali" contro "top 5 rumorosi della verità": l'esito lo decidono σ_self e m′, non il metodo. Su G1 (segnali = pesi veri; A4 con la stessa forma dell'utilità vera; feedback logistico simulato e apprendimento logistico in B6) B6 vince per costruzione. È lo stesso errore del Lab: "il rispondente simulato usa lo stesso tipo di verosimiglianza logistica del recuperatore" (`06_riesame_spatial_milano_lab.md` §3.6 [V]; nota 08 D2–D3 [V]);
- togliere a B6 la ricerca propria contraddice anche il CONFRONTO (§3, rischio 1: "l'elenco completo resta sempre consultabile" [V]);
- la sensibilità c'è solo su $m$ (lotti casuali), non su σ_self, m′, K, β = 5 e il passo 0,1. Con $m=L$, B6 e B5 danno lo stesso esito per costruzione [I].

Correzione: in B6, $C_i$ = K ∪ m′ migliori rumorosi ∪ m casuali (stessa ricerca propria di B5). Aggiungere celle R = 200 per σ_self ∈ {0,1; 0,3; 1,0} e m′ ∈ {0; 5}. Riportare il σ_self oltre il quale B6 non batte più B2 e B5. Lasciare scritto che su G1 H-K1c non è informativa: il verdetto lo dà G2.

**G5. La verità di G2 e di G3 è ricalcolabile da qualunque agente: la cecità dei metodi è nominale.**
Prove [V]:
- `generatori(t, seme)` con seme 20261122 è nel repo. Da quel codice e dai richiedenti si ottengono `tipo2`, `W2`, `kd`, `xs`, `thr`, `W3`, `A3`, `L3` (l'ho fatto: le uscite coincidono);
- `esperimenti/_cache/P_popolazione_v4/out/G3_veri_astratti.csv` (i parametri veri di G3) sta su disco, leggibile da tutti;
- il flusso [3] (rumore di G2 e autovalutazione) deriva dal seme pubblico 20261128.

Il §5.2 lo dichiara, ma le mitigazioni proposte (divieto, ispezione del codice) non bastano su G2, che è il generatore che decide la robustezza.
Correzione, semplice e senza toccare la Base P:
- (a) il preparatore chiama `generatori(r, seme=S_segreto)`: il seme è un parametro della funzione congelata [V] e la distribuzione resta la stessa. Fa lo stesso per il flusso [3]. Nel file si pubblica solo lo SHA-256 di `S_segreto`; il seme si rivela dopo il sigillo;
- (b) l'agente del confronto **riesegue il codice di ogni metodo** in una cartella pulita, con solo l'istanza pubblica e il simulatore (senza `_cache/P_popolazione_v4/out`, file dei veri o `S_segreto`), e controlla che l'esito abbia lo stesso hash del sigillo;
- (c) i file dei veri e il CSV di G3 si spostano fuori dall'albero leggibile dagli agenti dei metodi finché i sigilli non sono chiusi.

**G6. H-K4a non valida la metrica: con γ = 0 lo stimatore è distorto dal rumore dell'autovalutazione.**
Con γ = 0 il nucleo ordina i lotti con rumore σ_self = 0,3. Mette quindi a volte un lotto proposto sopra un lotto non proposto migliore e ottenibile: $I_{\mathrm{exc}}>0$ e $\hat\gamma(0)>0$ anche senza nessuna spinta [I]. Il test |γ̂ − γ| ≤ 0,05 può fallire, o passare, per il valore di σ_self e non per la qualità della metrica. In più:
- la spinta è costruita con la stessa regola che lo stimatore inverte (validazione circolare);
- "il migliore dei proposti" non dice secondo quale utilità (vera, autovalutata o di A4);
- numeratore e denominatore usano eventi diversi ($u_{\mu(i)}$ contro $\max_{K_i}$).

Correzione: definire $\hat\gamma^{\mathrm{exc}}=\hat\gamma(\gamma)-\hat\gamma(0)$ sulla stessa replica e testare quella. Misurare la distorsione a γ = 0 nel pilota con utilità finte (ammesso dal §9) **prima** del commit. Precisare "migliore" (dico: secondo l'autovalutazione del nucleo).

---

## Difetti (D) — correzione in una riga

- **D1. La potenza dichiarata non è quella della regola di decisione.** 196/320 repliche servono a rifiutare Δ = 0 con d = 0,2. La regola però chiede l'IC sotto −0,05 **e** d̂ ≤ −0,2: se l'effetto vero è d = 0,2, la potenza è circa il 50%. Inoltre d è calcolato **tra repliche**: la sua scala dipende da N e L (DD-5), quindi la soglia cambia significato con la dimensione dell'istanza [I]. → Dichiarare l'effetto minimo rilevabile della regola vera (con R = 500, circa d ≈ 0,24 e Δ ≤ −0,05 − 0,125·sd(Δ) [I, calcolo]) e togliere d come condizione (tenerlo solo come descrizione), oppure definirlo sul nucleo.
- **D2. Obblighi della Base P sul reddito non tradotti in regola per la primaria.** T\*, il criterio 1, λ e $S_{\mathrm{coop}}$ dipendono dal reddito non validato. Il VERSIONE di P chiede S9 e S10 "per ogni risultato che dipende dal reddito" [V], ma il §4.1 dà l'etichetta "regge" solo a H-D e H-S. → Estendere a tutte le ipotesi tranne H-K2 l'etichetta "regge / non regge al reddito" (stessa decisione in S9_q05, S9_q09, S10_s0, S10_s1).
- **D3. H-D condizione 2 è quasi indipendente dal metodo e la decide il mix nuovo/recupero.** Sulla popolazione, la quota della banda C con $c\le B$ è 0,34 a 130 €/m² (nuovo, regione tarata) e 0,785 a 111 €/m² (recupero) [V, calcolo]. Il costo non dipende dal lotto, salvo nuovo o recupero: l'esito lo decide la quota della banda C finita su lotti da riusare, cioè la regola di capacità (D5), non B6. "Almeno una delle tre regioni" sceglie il caso più favorevole. → Riportarla come descrittiva per tipo di lotto, oppure richiedere ≥ 0,50 nella regione tarata **separatamente** per nuovo e recupero.
- **D4. Il valore di c\* usato è la mediana di regione: è una scelta non dichiarata.** 129,9 / 147,9 / 172,2 sono i q50 di `c_star_per_regione.csv` (q05–q95 nella tarata, nuovo: 96,8–161,7) [V]. → Scrivere "q50 di regione [H]" e riportare $S_{\mathrm{coop}}$ anche a q05 e q95.
- **D5. Regola di capacità: inventa posti e rende piccoli molti lotti.** "Minimo 1" dà un posto ai 37 lotti da riusare con capacità 0. Con DD-5 (a), in 2.000 estrazioni simulate con la regola del §5.4 (Hamilton, poi minimo 1) il 29% dei lotti ha un solo posto e la mediana per lotto è 6,5 (con N = 2.000: 48% e 2) [V, mia simulazione, ordine delle due operazioni secondo la mia lettura]. "Circa 19 per lotto" è una media. Diversità, riserve per lotto e omofilia (quota 1 se si è soli) perdono senso su questi lotti. → Escludere dal bacino i lotti con capacità 0 (deviazione dalla Base L da dichiarare) e fissare l'ordine "Hamilton, poi minimo"; riportare la distribuzione di $q_\ell$.
- **D6. La sensibilità sul FAR non cambia la capacità totale.** $Q=\mathrm{round}(|T^*_{\mathrm{ist}}|/\kappa_T)$ non dipende dal FAR: FAR 0,5 e 2 spostano solo il peso relativo tra lotti edificabili e da riusare [V, lettura del §5.4]. → Dichiararlo, oppure legare Q al FAR nella cella di sensibilità.
- **D7. Una sola metrica per ipotesi, mancano le versioni.** H-K2 non dice se $\tilde D$ si calcola sulle categorie o sulle classi d'età (§3.4). $J$ usa $1/N$ (tutta l'istanza?) mentre le altre metriche usano T\*. Per H-K4a non è detto in quali celle vale la regola di robustezza. → Fissare: $\tilde D$ sulle categorie per il test (l'età si riporta), $J$ sui soli T\*, H-K4a solo su G2 base.
- **D8. Omofili: quota ex post non definita sui lotti controfattuali.** Per classificare i lotti dove $i$ non è assegnato non si dice se $i$ si aggiunge ipoteticamente alla composizione. "Rumore: U standardizzata per nucleo" non dice su quali lotti (gli L dell'istanza o tutto il bacino). → Scrivere "con $i$ aggiunto" e "standardizzata sugli L lotti dell'istanza".
- **D9. Independent Markets non è specificato, e il test 5 non lo controlla.** La forma dei fantasmi è [L] (§5.7). Con schede che mettono tutto il peso su un solo criterio anche la media aritmetica dà le quote dei votanti [V, algebra], quindi il test 5 è necessario ma non distingue la regola. B2, cioè il comparatore della primaria, resta così una scelta lasciata all'agente. → Scrivere la formula dei fantasmi letta sul testo (Freeman et al. 2021) prima del congelamento e aggiungere un test con schede miste, con il risultato atteso calcolato a mano.
- **D10. B4 e B6-placebo contro avversari deboli per costruzione.**
  - B4: il veto (75° percentile, soglia 0,5) è [H] senza sensibilità e decide H-K3 e V [I].
  - B6-placebo: con $C_i$ fatto di 10 lotti casuali, è più debole di B5 per costruzione.

  → Celle R = 200 per il percentile del veto ∈ {75; 90; 95}. Nel report, $a_{\mathrm{sys}}-a_{\mathrm{plac}}$ si legge solo insieme a $I_{\mathrm{exc}}$.
- **D11. A4 può essere tarato sulla forma dell'utilità vera.** La forma di $u^{\mathrm{vera}}$ per G1 e G3 è pubblica e coincide con quella del CONFRONTO §2 [V]. Se A4 si sviluppa e si testa sugli stessi generatori, ricade nella nota 08 D2–D3. → A4 si sviluppa e si testa solo sui 50 lotti sintetici della Base P o con un seme diverso, mai sulle istanze del confronto.
- **D12. Eseguibilità: regole dei metodi incomplete (punto 7 della consegna).** Un agente di metodo **non** può eseguire B0–B6 in modo univoco da questo documento. Mancano:
  - (a) B3: cosa vuol dire "chi non entra passa al gruppo successivo" e come si applicano le riserve a un gruppo;
  - (b) B4: la procedura è sequenziale e non cerca una partizione stabile, quindi "quante volte non si raggiunge una partizione stabile" non è definito;
  - (c) B6: se $K$ finale = ultima proposta o unione dei giri; su quale insieme si standardizza nel feedback;
  - (d) riserva C sovrapposta: "la riserva più piccola ancora libera" (più piccola per capienza o per posti rimasti?) va scritta come funzione di scelta del lotto in DA;
  - (e) in B2 le riserve sono vincoli ≥ o posti dedicati che possono restare vuoti;
  - (f) $\bar G$: chi riesegue i metodi con le deviazioni $\mu^d$ (il confronto ha solo gli esiti sigillati);
  - (g) il formato del sigillo non contiene $K_i$, i giri di feedback, $\mu^d$, le corse con γ e i fallimenti di B4, che servono alle metriche;
  - (h) chi scrive il valutatore;
  - (i) il tempo massimo della prova dei tempi.

  → Completare il §5.1 e il §5.2 su questi nove punti.
- **D13. Ancore fuori Milano.** 30.067 richiedenti (8,8%) hanno tutte le ancore fuori Milano [V]. Per loro il criterio 0 e il termine α dipendono da come A2 calcola tempi fuori dal confine [L]. → Fissare ora la regola (per esempio tempo al punto di uscita più vicino più una costante [H]) oppure il loro trattamento separato.

---

## Minori (M)

- **M1.** La formula del §2.4 è invertita: bacino/capacità = $|N|/Q\approx 2{,}0\,\kappa_T$, cioè $10{,}4\cdot(\kappa_T/5{,}22)$, non $10{,}4\cdot(5{,}22/\kappa_T)$ [V, calcolo]. → Correggere.
- **M2.** Le secondarie sono 7 (H-K1b, c, d, H-K2, H-K3, H-D, H-S), non 8; 7,85/0,04 = 196,2, quindi 197 repliche (nota 08: 197) [V]. → Correggere.
- **M3.** La primaria "α = 0,05" con IC bilaterale al 95% è in realtà un test unilaterale a 0,025. → Scrivere "unilaterale 0,025" oppure usare un IC al 90%.
- **M4.** "Regge se il segno è lo stesso" (§4.1) non vale per ipotesi con soglie. → "Regge se la decisione (passa / non passa) è la stessa".
- **M5.** Con S5 cambiano le categorie, e quindi i parametri di Dirichlet: si desincronizza il flusso di G1. Con la stessa popolazione cambiano $W1$, $A1$, $L1$ di tutti i nuclei successivi, non solo delle giovani coppie [V su un caso giocattolo; I per la Base P]. Lo stesso vale per S2 (N diverso). → Dichiararlo: le celle base e S5 non sono appaiate sulle preferenze.
- **M6.** Studenti con DD-2 (a): la loro sostenibilità è deterministica e sta sul filo. Il costo a 45 m² è 487,1 / 554,7 / 645,6 €/mese; le borse divise per 12 sono 687,3 / 597,7 / **488,1** [V, calcolo]. Quindi $S_{\mathrm{coop}}$ degli idonei vale 1 / 2/3 / 1/3 nelle tre regioni, qualunque sia il metodo. → Riportarla come tabella, non come esito di metodo.
- **M7.** La soglia −0,05 vale "2 posizioni su 40": con il ripiego L = 20 diventa 1 posizione. → Scriverlo nel §5.4.
- **M8.** "42% sotto 10k" (§2.2): specificare "sul bacino" [V].
- **M9.** Chiudere nel §10 le lacune ormai risolte: corrispondenza dei codici NIL e capacità dei lotti da riusare (2.898; 37 a zero) [V].

---

## Valutazione delle raccomandazioni su DD-1…DD-5 (le decide Dennis)

- **DD-1 (b) idonei DSU.** Coerente come criterio di bisogno, ma mette in $\bar r$ due criteri di bisogno diversi (canone/netto per i residenti, soglia DSU per gli studenti) e dipende da q_dsu = 0,3 [H]. Ho verificato che (d) è un artefatto: 20.643 dei 41.286 non idonei stanno sotto 704 €, circa la metà per costruzione [V]. Qualunque scelta si faccia, DD-1 (a) e (c) vanno nella sensibilità anche della **primaria** (oggi ci sono, R = 200: va bene). (c) è l'alternativa più pulita per le metriche; (b) la più fedele alla decisione 2 [I].
- **DD-2 (a) 45 m².** Accettabile solo se la sostenibilità degli studenti si riporta come tabella deterministica (M6). Il bisogno di una fonte per (b) è reale [L].
- **DD-3 (a).** Coerente col glossario. Con lotti mediani da 6–7 posti (D5) le riserve per lotto saranno spesso 0: un limite, non un motivo per cambiare.
- **DD-4 (a).** Accettabile, ma non è "neutrale": uno studente senza reddito vale come un ISEE di 16.000 [I]. Va scritto così.
- **DD-5 (a) N = 8.000.** Necessaria per avere lotti non degeneri, ma da sola non basta (D5). Cambia la scala di d (D1) e l'elenco delle categorie testabili (G1). Modifica la decisione 8: serve il sì di Dennis, come dice il documento.

## Risposte ai sette punti della consegna (sintesi)
1. **Falsificabilità.** Primaria univoca, salvo G3 e D1. Secondarie non univoche (G2). H-K3 non falsificabile (G1). H-K4a distorta (G6). Potenza dichiarata sulla regola sbagliata (D1).
2. **Gradi di libertà aperti.** σ_self, m′, β, veto, Independent Markets, versione di $\tilde D$, regole di B3, B4 e B6, c\* in q50, minimo 1 (G4, D4, D5, D7, D9, D10, D12).
3. **Indipendenza e cecità.** Separazione nominale su G2 e G3. Rinforzo semplice: seme segreto con hash, riesecuzione pulita del codice dei metodi, file dei veri fuori portata (G5).
4. **Metriche e basi.** Le formule LaTeX sono corrette nell'impianto; obblighi di L ed E rispettati. Il reddito non validato è trattato bene per H-D e H-S, ma non per la primaria (D2). Studenti coerenti con la Base P (netto 0, budget DSU o lognormale, fascia grigia falsa), con l'eccezione della sostenibilità deterministica (M6).
5. **Generatori sui lotti reali.** Fattibile con il codice congelato senza modificarlo: verificato (hash G3 e ricostruzione di `kd`, `xs`, `thr`). Va scritto che `generatori()` si chiama **una volta** sui richiedenti della popolazione della cella, nell'ordine del file, e che l'istanza ne campiona le righe; chiamarla sui soli 8.000 nuclei dell'istanza darebbe altri parametri [V, il flusso dipende da N].
6. **Circolarità a favore di B6.** Sì su G1 e, per H-K1a, in parte su tutti i generatori, tramite σ_self (G4). La regola "G1 **e** G2" la contiene solo se G2 resta davvero cieco (G5).
7. **Eseguibilità.** Non ancora: mancano i nove punti di D12 e le consegne di A1–A4, che non esistono ancora.

## Cosa non ho verificato
- A1–A4 non esistono ancora: tempi GTFS, servizi, funzione di A4 [L].
- Non ho letto Freeman et al. 2021, le note 03, 05 e 09 né i teoremi marcati [L]; la soglia DSU 26.888 € non è verificata.
- Non ho rigenerato le popolazioni S5, S9, S10, S2 e S3 con `run.py`: ho usato solo il CSV base.
- La distorsione di $\hat\gamma$ a γ = 0 (G6), il vantaggio di B2 per i redditi alti (G3) e la dipendenza di d da N (D1) sono inferenze, non simulate.
- La simulazione delle capacità (D5) usa la mia lettura dell'ordine "Hamilton, poi minimo 1".
- Non ho aperto il ticket #20 su GitHub.
