# BOZZA — Pre-registrazione congiunta (ticket #20)

**Stato: BOZZA DA DISCUTERE CON DENNIS.** Non è la pre-registrazione. Niente hash, niente commit. Vale solo come base di discussione. Le scelte finali sono di Dennis: ogni voce marcata **DA DECIDERE (Dennis)** ha opzioni e una raccomandazione; l'elenco completo è al §8.

Scritta il 2026-11-28 dall'agente `scelta-sociale-computazionale`.

Marche: **[V]** verificato in questa sessione (file aperto o calcolo rifatto qui); **[S]** fonte secondaria; **[I]** inferenza; **[H]** ipotesi o parametro scelto; **[L]** lacuna. Le soglie numeriche proposte sono tutte [H] salvo dove indicato: nessuna viene dalla letteratura.

**Letti in sessione** [V]: `esperimenti/PROTOCOLLO_LABORATORIO.md`; `CONTEXT.md`; `tesi/DECISIONI.md` (tutto, in particolare 10/11 e 22–28/11); `tesi/CONFRONTO_APPROCCI_ALLOCAZIONE.md`; `tesi/DOMANDA_DI_RICERCA.md`; ticket #15, #20 (nessun commento), #21–#32 (corpo); `VERSIONE.md` di L v7, E v2, P v4; `P_popolazione_v4/REPORT.md` e `esecuzioni/00_preregistrazione.txt`; `P_popolazione/esecuzioni/00_preregistrazione.txt` (§4, §8, §9); `P_popolazione_v4/run.py` righe 478–520 (generatori); `E_economia_v2/REPORT.md` (formulazioni ammesse); schema di `lotti_v7.gpkg`; note `03_scelta_sociale_computazionale.md`, `08_critica_metodologica.md`, `09_critica_potere_governance.md` (§1–2.3); `milano_dati/05_fasce_e_strumenti_abitativi.md` (§0, §3, §4); intestazioni e tabella H1–H8 di `reports/Frontiere modelli matching e scelta sociale.md`.

**Calcoli rifatti in sessione** [V, calcolo]: conteggi del §2 su `P_popolazione_v4/tabelle/richiedenti_base.csv.gz` (script nello scratchpad, non nel repo); rapporti domanda/capacità; numerosità del §5.5. Nessun metodo B0–B6 è stato eseguito; nessuna metrica è stata calcolata su esiti.

---

## 0. Tre problemi da risolvere prima di qualsiasi soglia

Li metto in testa perché cambiano il senso di tutte le ipotesi. Non sono già risolti nei documenti.

**P-A. Il confronto B5–B6 è deciso dal modello di attenzione dei nuclei simulati [I].** Se un nucleo simulato conosce la propria utilità vera su tutti i lotti e li ordina tutti, B5 (accettazione differita con preferenze vere complete) non si può battere sul rango vero: la raccomandazione di B6 può solo aggiungere rumore. B6 può vincere solo se in B5 i nuclei ordinano male o pochi lotti. È proprio l'argomento del CONFRONTO §3 ("J assume che le famiglie sappiano già ordinare 2.291 lotti") [V nel file]. Ma allora l'esito di H-K1 contro B5 dipende da un parametro scelto da noi: quanti lotti un nucleo riesce a considerare e con quale errore. Va dichiarato e fatto variare (§5.3). Senza questo, H-K1 contro B5 è vero o falso per costruzione.

**P-B. L'influenza del sistema (H-K4) in simulazione misura il modello di comportamento, non il sistema [I].** Se il nucleo simulato sceglie per utilità vera, segue la proposta solo quando è giusta: l'influenza "eccedente" è zero per costruzione. Se sceglie solo tra i lotti proposti, è totale per costruzione. In simulazione H-K4 può verificare solo che **la metrica funziona** (test di recupero: si inietta un effetto di spinta noto e si misura se la metrica lo ritrova). Il test sostanziale di H-K4 è nella prova con persone (F2). Propongo di scriverlo così (§1, H-K4).

**P-C. I generatori della Base P sono definiti su 5 criteri astratti e 50 lotti sintetici, non sulla Base L [V, `run.py` r. 481–500].** La pre-registrazione della Base P v1 rinvia a questo documento l'elenco dei criteri (D9) [V]. Nel codice congelato: il criterio 0 è "vicinanza alle ancore" (peso doppio in G1 per famiglie con minori e anziani soli), il criterio 1 è "budget" (spareggio per lessicografiche e polarizzate), il criterio 4 è quello della minoranza polarizzata a punto ideale [V, commenti nel codice]. Inoltre l'utilità vera usata in P5 è solo $W\cdot x$: $\alpha$ e $\lambda$ sono estratti ma non entrano in $U$ [V, r. 486–487]. E gli "omofili" usano una quota casuale fissa per lotto, non la composizione vera dell'assegnazione [V, r. 492]. Quindi questo documento deve fissare: (i) quali attributi della Base L e di A2–A3 diventano i criteri 0–4; (ii) la forma completa dell'utilità vera; (iii) che per gli omofili la quota è calcolata dal valutatore sulla composizione vera di $\mu$. Proposta al §3.0.

---

## 1. Domanda e ipotesi

### 1.1 Domanda (dalla bozza di base, non riscritta)
Fonte: `tesi/DOMANDA_DI_RICERCA.md` [V]. Per la scala urbana la parte operativa è: un'assegnazione con scelta, riserve e raccomandazione spiegabile produce esiti "più aderenti alle esigenze" e "più accessibili" dei metodi esistenti, e a quali condizioni la mediazione non diventa un decisore nascosto.

Tipo di affermazione [I, da nota 08 D5]: tutte le ipotesi qui sono **affermazioni di meccanismo** su istanze simulate. Unità di inferenza: l'istanza (replica). Nessuna è una stima delle preferenze dei milanesi (Base P v1, limite 9 [V]).

### 1.2 Ipotesi: da dove vengono
- **H-K1…H-K4**: `tesi/CONFRONTO_APPROCCI_ALLOCAZIONE.md` §4.3 [V]. Testo originale riportato sotto, poi la forma falsificabile proposta.
- **Decompressione (H-D)** e **scrematura (H-S)**: `secondo_cervello/ricerche/milano_dati/05_fasce_e_strumenti_abitativi.md` §4, dove si chiamano H1 e H2 ("creaming") [V]. Le formulazioni originali sono ipotesi sul mondo reale (graduatorie SAP, operatori). In simulazione se ne può testare solo un **analogo di meccanismo** (sotto). La parte sul mondo reale resta [L]: i dati sulla composizione delle graduatorie SAP di Milano non sono disponibili (nota 05 §5.2) [V nel file].
- Non uso H1–H8 della nota 08 come ipotesi nuove. Ne riprendo metriche e soglie dove coincidono (H2 della nota 08 ≈ H-K1; H7 come analisi esplorativa).

### 1.3 Ipotesi in forma falsificabile

Notazione: $\mu_b$ assegnazione del metodo $b\in\{B0,\dots,B6\}$ sulla stessa istanza; metriche del §3; $\Delta_{b,b'}=$ differenza appaiata tra metodi sulla stessa replica. "Regge" = vale su G1 **e** su G2 (regola del CONFRONTO §4.1 e della nota 08 §3.2 [V]).

**H-K1 — la scelta con raccomandazione serve meglio i nuclei.**
- Originale [V]: "B6 ottiene un rango medio migliore di B2 e B1, con invidia giustificata non superiore a B5." Falsificazione nel CONFRONTO: "se B6 non batte B5, la raccomandazione non serve e si toglie; se non batte B2 sul rango medio, l'argomento bottom up va riformulato".
- Proposta: tre contrasti sul rango medio normalizzato vero $\bar r$ (più basso = meglio): B6 contro B2, B6 contro B1, B6 contro B5; più un contrasto di non inferiorità sull'invidia giustificata vera $J$: B6 contro B5.
- Previsione: $\Delta\bar r_{B6,B2}<0$, $\Delta\bar r_{B6,B1}<0$ e $\Delta\bar r_{B6,B5}<0$ oltre la soglia sostanziale (§4); $J_{B6}-J_{B5}\le$ margine.
- Smentita se: per un contrasto l'intervallo di confidenza al 95% (corretto Holm) contiene la soglia sostanziale o sta dalla parte sbagliata, su G1 o su G2. Lettura: contro B5 → la raccomandazione si toglie (CONFRONTO); contro B2 → l'argomento bottom up va riformulato.
- Avvertenza [I]: contro B5 vale P-A; contro B2 vale un'altra quasi-circolarità: B6 usa pesi personali, B2 pesi aggregati. Su G1 (utilità additiva, pesi dichiarati = veri) B6 vince quasi per costruzione. Il contrasto informativo è su G2.

**H-K2 — raggruppare per luogo dà mix senza costo sproporzionato.**
- Originale [V]: "con lo stesso vincolo di riserve, raggruppare per ancore (B6) produce diversità per lotto maggiore di B3 senza peggiorare il rango medio oltre una soglia fissata ex ante".
- Proposta: superiorità sulla diversità normalizzata $\tilde D$ (B6 − B3 ≥ soglia) **e** non inferiorità sul rango ($\bar r_{B6}-\bar r_{B3}\le$ margine).
- Nota [I]: "lo stesso vincolo di riserve" impone che B3 sia eseguito con le stesse riserve di B6. Il ticket #28 non lo dice [V corpo del ticket]. DA DECIDERE (Dennis), domanda 9.
- Smentita se: $\tilde D_{B6}-\tilde D_{B3}$ sotto la soglia, oppure il rango peggiora oltre il margine.

**H-K3 — senza veto si escludono meno nuclei per categoria.**
- Originale [V]: "B6 ha meno esclusi per categoria di B4 (dove il veto esclude)".
- Proposta: per ogni categoria $c$, il tasso di esclusione relativo $X_c$ (§3.7) di B6 è minore di quello di B4; in più la capacità lasciata vuota da B6 non supera quella di B4.
- Smentita se: in almeno una categoria $X_c^{B6}\ge X_c^{B4}$ (IC al 95%), su G1 o G2.
- Avvertenza [I]: con domanda superiore alla capacità (κ > 1) il numero totale di esclusi è quasi fisso per ogni metodo che riempie i lotti. La differenza sta in **chi** è escluso e nei posti lasciati vuoti. Per questo propongo il tasso relativo e la capacità vuota, non il totale.

**H-K4 — l'influenza della raccomandazione si misura e si riporta.**
- Originale [V]: "l'influenza del sistema su B6 (quota di scelte che seguono la proposta) è significativamente diversa dal placebo, ed è riportata comunque, in ogni caso".
- Problema [I]: così com'è non ha un verso. Una buona raccomandazione **deve** essere seguita più di un placebo. La parte critica (rischio 1 del CONFRONTO, M7 della nota 09) è l'influenza **non giustificata dalle preferenze**.
- Proposta in due parti:
  - **H-K4a (simulazione, validità della misura).** Si inietta nei nuclei simulati una spinta nota $\gamma$ verso i lotti proposti (probabilità di scegliere un lotto proposto anche se non è il migliore tra quelli considerati). Previsione: la metrica di influenza eccedente $I_{exc}$ (§3.9) recupera $\gamma$ con errore assoluto ≤ soglia per $\gamma\in\{0;0,1;0,3\}$. Smentita se non la recupera: la metrica non serve e non si porta in F2.
  - **H-K4b (F2, sostanziale).** Rinviata alla prova con persone. Qui si fissa solo che $a_{sys}$, $a_{plac}$ e $I_{exc}$ si riportano sempre.

**H-D — decompressione (analogo di meccanismo).**
- Originale [V, nota 05 §4]: "un'offerta stabile a costo/cooperativa con canone ≤ 90 €/m²/anno, aperta alla banda ISEE ~10-16k (inclusa la sovrapposizione 14-16k), riduce la domanda SAP effettiva senza ridurre l'accesso dei più poveri".
- Cosa non si può testare qui [L]: la riduzione della domanda SAP (servono graduatorie, controlli, dati nel tempo). Inoltre il canone di 90 €/m²/anno non regge nemmeno con suolo gratuito secondo la Base E v2: il canone di pareggio a 60 anni è 130 / 148 / 172 €/m²/anno [V, `E_economia_v2/VERSIONE.md`].
- Proposta per la simulazione: con una riserva per la banda C/D (ISEE proxy 10–16k e flag 14–16k), B5 e B6 assegnano alla banda una quota non inferiore alla sua quota nel bacino; e la quota di assegnati di quella banda per cui il canone è sostenibile ($c\le B$) supera una soglia; e la quota di assegnati con ISEE ≤ 10k non scende rispetto alla variante senza quella riserva.
- Previsione [I]: la prima parte passa per costruzione della riserva (è un test di implementazione); la seconda probabilmente **non** passa con $c^*$ della Base E, perché per redditi della banda C il canone a costo supera il 30% del netto. È un esito utile: dice che la decompressione richiede un contributo esterno al canone.
- Smentita se: la quota sostenibile nella banda C/D è sotto soglia in tutte e tre le regioni di $c^*$, oppure la riserva riduce l'accesso di chi ha ISEE ≤ 10k oltre il margine.
- Dipende dal reddito **non validato**: si riporta sempre con S9 e S10 (§6).

**H-S — scrematura.**
- Originale [V, nota 05 §4]: "se l'operatore seleziona gli inquilini, la popolazione servita si concentra sul limite alto (ISEE 30-40k …)". Falsificata nella nota se "gli ingressi sotto ISEE 16k sono ≥ la loro quota tra i candidati e il tasso di rifiuto non cresce al diminuire dell'ISEE".
- Problema [I]: nessun braccio B0–B6 è "un operatore che seleziona". B2 lo diventa se la sua funzione obiettivo premia la solvibilità. DA DECIDERE (Dennis), domanda 10.
- Proposta: indice di scrematura $S_{cr}$ (§3.10) di ogni metodo contro la lotteria B0 (che non screma per costruzione). Previsione: B5 e B6 non scremano oltre la soglia; un'eventuale variante "operatore" screma.
- Smentita se: $S_{cr}$ di B6 supera la soglia rispetto a B0 (IC 95%).
- Dipende dal reddito non validato: S9, S10 obbligatori.

### 1.4 Gerarchia (contro la molteplicità)
Proposta [H, da nota 08 §1 "Molteplicità"]: un'ipotesi primaria, le altre secondarie con correzione di Holm, H-K4a e le analisi multiverso esplorative. DA DECIDERE (Dennis), domanda 1.

---

## 2. Popolazione target

### 2.1 Il vincolo
Dennis, 28/11 [V, `DECISIONI.md`]: il target non è chi guadagna molto ma la fetta maggioritaria della popolazione, in base a necessità e dati. Il reddito della Base P v4 **non è validato**: i nuclei di 2+ componenti stanno al 60–74% del Nord-ovest, le persone sole al 113% [V, REPORT P v4, P4f]. Ogni soglia di reddito eredita questo difetto.

### 2.2 Cosa dicono i dati della Base P (calcolo in sessione)
Su `richiedenti_base.csv.gz` (343.108 richiedenti; 59.000 studenti fuori sede, 253.063 residenti, 31.045 nuovi arrivi) [V, calcolo]. Fuori gli studenti: 284.108 nuclei.

| ISEE proxy | Nuclei | Quota | Con canone OMI > 30% del netto |
|---|---|---|---|
| ≤ 10.000 | 85.221 | 30,0% | 84.715 |
| 10.000–16.000 | 38.635 | 13,6% | 34.721 |
| 16.000–40.000 | 95.208 | 33,5% | 33.011 |
| > 40.000 | 65.044 | 22,9% | 1.645 |
| **Totale** | **284.108** | | **154.092 (54,2%)** |

[V, calcolo; "canone OMI > 30% del netto" = `canone_mese > budget`]. Controllo: 33.011 + 1.645 = 34.656 = fascia grigia OMI della Base P [V]. Ho provato a rifare anche la definizione con gli annunci (23,3 €/m²/mese × m²) e ottengo 118.849 invece di 117.608: la mia ricostruzione non coincide, quindi non la uso [L].

Lettura [I]:
- I nuclei con canone di mercato oltre il 30% del netto sono la **maggioranza** dei richiedenti non studenti (54%). È la "fetta maggioritaria in base a necessità" più vicina alle parole di Dennis.
- La fascia grigia del glossario (sopra ISEE 16k e in difficoltà) è solo il 12% (OMI) o il 41% (annunci).
- La quota sotto ISEE 10k (30%) è probabilmente gonfiata dal difetto del reddito: tra le famiglie con minori è il 42% (16.837 su 40.144) [V, calcolo], e sono proprio i nuclei con più componenti a essere sottostimati [I].

### 2.3 Proposta operativa (tre livelli)
- **Bacino dei candidati (chi entra nel meccanismo)**: tutti i richiedenti non studenti della Base P. Motivo [I]: (i) la regola d'ingresso non dipende da una soglia di reddito non validata; (ii) solo un bacino che contiene anche redditi più alti permette di misurare la scrematura (H-S) e il mirare al bersaglio (nota 08 D1(c)).
- **Target T\* (dove si misurano le metriche principali)**: nuclei del bacino con canone di riferimento OMI > 30% del netto. Definizione "per necessità", 154.092 nuclei in base [V, calcolo]. Variante obbligatoria con i canoni d'annuncio.
- **Sottogruppi riportati sempre**: bande ISEE proxy (≤10k; 10–16k = banda C; flag 14–16k = banda D; 16–40k; >40k); fascia grigia OMI e annunci; le cinque categorie della Base P più "nessuna categoria".
- **Studenti fuori sede**: fuori dal confronto principale (popolazione temporanea, nota 05 §3 riga F [V]); eventuale analisi separata.

Alternative: (b) bacino = T\*, (c) bacino = sola fascia grigia. DA DECIDERE (Dennis), domanda 2.

Avvertenza da scrivere nel testo definitivo: T\* è definito con un reddito non validato. Si riporta con S9 e S10, e il conteggio T\* non va letto come stima di Milano (`P_popolazione_v4/VERSIONE.md`) [V].

### 2.4 Scarsità: quanta domanda per quanta capacità
Rapporto κ = nuclei / alloggi, sulla capacità dei soli lotti edificabili (Base L v7: 16.389 / 32.885 / 65.885 alloggi a FAR 0,5 / 1 / 2 [V, VERSIONE L v7]) [I, calcolo]:

| Popolazione | Nuclei | κ a FAR 0,5 | κ a FAR 1 | κ a FAR 2 |
|---|---|---|---|---|
| richiedenti non studenti | 284.108 | 17,3 | 8,6 | 4,3 |
| T\* | 154.092 | 9,4 | 4,7 | 2,3 |
| T\* con ISEE > 10k | 69.377 | 4,2 | 2,1 | 1,1 |
| fascia grigia OMI | 34.656 | 2,1 | 1,05 | 0,5 |
| fascia grigia annunci | 117.608 | 7,2 | 3,6 | 1,8 |

La capacità dei lotti da riusare non è nel `VERSIONE.md` (c'è la colonna `cap_recupero` nel gpkg) [L]: va aggiunta alla somma.
Conseguenza [I]: la scarsità decide gran parte di "esclusi" e "sostenibilità". κ va dichiarato e fatto variare. DA DECIDERE (Dennis), domanda 4.

---

## 3. Metriche

### 3.0 Ingredienti comuni (proposta)

**Istanza (replica) $r$.** Un campione di $L$ lotti dalla Base L e di $N$ nuclei dal bacino; capacità $q_\ell$ riscalata in modo che $\sum_\ell q_\ell = N/\kappa$, proporzionale a `cap_far1` (forbice FAR come sensibilità) [H]. Tutti i metodi ricevono la stessa istanza.

**Criteri del lotto (P-C).** Proposta per i 5 criteri del codice congelato [H]:

| j | Nel codice P | Proposta | Da dove |
|---|---|---|---|
| 0 | vicinanza alle ancore | tempo medio verso le ancore del nucleo, invertito e normalizzato | A2 (#22) |
| 1 | budget | sostenibilità: $-\max(0, c_{i\ell}-B_i)/B_i$, troncata a [0,1] dopo normalizzazione | A3 (#23) + Base P |
| 2 | (astratto) | verde del quartiere | Base L, `nil_indice_verde` [V colonna] |
| 3 | (astratto) | servizi di prossimità (scuole, sanità) a piedi | A2 [L: non ancora calcolato] |
| 4 | (astratto; punto ideale dei polarizzati) | densità del contesto (abitanti o volume costruito nel NIL) | [L: non è nella Base L; da Base P o dati del NIL] |

Il criterio 4 deve essere continuo e sensato con un punto ideale: la densità lo è (c'è chi vuole "né troppo né poco") [I]. DA DECIDERE (Dennis), domanda 5.

**Utilità vera (valutatore)** [H, forma del CONFRONTO §2]:
$$u^{\mathrm{vera}}_{i\ell}=\sum_{j} w_{ij}\,\tilde x_{i\ell j}\;-\;\alpha_i\,\bar t_i(\ell)\;-\;\lambda_i\,\frac{\max(0,\,c_{i\ell}-B_i)}{B_i}$$
per G1 e G3 (con $w,\alpha,\lambda$ dai file congelati), e le forme non additive di G2 per i suoi cinque tipi, applicate a $\tilde x$ reali al posto di quelli sintetici. Per gli **omofili** la quota della propria categoria sul lotto è calcolata **ex post sulla composizione di $\mu$** (il meccanismo non la vede). Nota: se il criterio 0 contiene già il tempo alle ancore, il termine $\alpha$ lo conta due volte. Proposta: tenere il criterio 0 (per coerenza con il codice congelato) e porre il termine $\alpha$ solo come penalità per i tempi oltre una soglia [H]. DA DECIDERE (Dennis), domanda 5.

**Segnali (ciò che vedono i metodi).** G1: pesi dichiarati = veri (caso favorevole, dichiarato). G2: `dich2` del codice congelato (rumore + 10% strategici) [V]. G3: `S01` e `S03` [V]. Le utilità vere e il seme dei generatori **non** si danno agli agenti dei metodi (§5.2).

**Costo $c_{i\ell}$ (€/mese).** $c_{i\ell}=c^*_{\text{reg}}\cdot m^2_i/12$, con $c^*$ della Base E v2, formulazione F-c (suolo gratuito): nuovo a 60 anni 130 / 148 / 172 €/m²/anno nelle tre regioni; recupero 111 / 128 / 152 per i lotti da riusare [V, REPORT E v2 §4]. $m^2_i$ e $B_i$ dalla Base P (45–95 m², 30% del netto) [V, prereg P v1 §4.5]. Conseguenza [I]: $c$ non dipende dal lotto (salvo nuovo/recupero), quindi la Base E **non** fa da vincolo di fattibilità per lotto, come richiede la sua avvertenza. Il costo di mercato del lotto (canone OMI della zona del lotto, `tabelle/lotti_omi.csv` della Base E [V nome file]) serve solo come confronto "developer" nella metrica 3.3.

**Priorità di riferimento $\pi$** (serve all'invidia giustificata per **tutti** i metodi, anche quelli senza priorità proprie): numero di lotteria unico per nucleo, estratto dal seme dell'istanza e uguale per tutti i metodi, più l'idoneità alle riserve [H]. Per B1 si riporta anche $J$ rispetto alla sua graduatoria.

### 3.1 Rango medio normalizzato (più basso = meglio)
$$\bar r(\mu)=\frac{1}{|A_\mu|}\sum_{i\in A_\mu}\frac{\operatorname{rank}^{\mathrm{vera}}_i(\mu(i))-1}{L-1}\in[0,1]$$
$A_\mu$ = assegnati in T\*. $\operatorname{rank}$ sull'utilità vera tra gli $L$ lotti dell'istanza. Unità: frazione della lista. Più $T_3(\mu)$ = quota di assegnati con rango vero ≤ 3 (nota 08 H2 [V]).
Variante con esclusi: rango $L+1$ per chi non ha lotto. DA DECIDERE (Dennis), domanda 6.
Ingredienti: utilità vera (Base P + A2 + A3 + Base L).

### 3.2 Invidia giustificata vera (più basso = meglio)
$$J(\mu)=\frac{1}{N}\,\Big|\Big\{i:\ \exists\,\ell,\ \exists\,k\in\mu^{-1}(\ell):\ u^{\mathrm{vera}}_{i\ell}>u^{\mathrm{vera}}_{i\mu(i)}\ \wedge\ i\ \pi_\ell\ k\Big\}\Big|$$
Unità: quota di nuclei con almeno un'invidia giustificata. $\pi_\ell$ tiene conto del posto (riservato o aperto) occupato da $k$.
Nota [I]: su preferenze **dichiarate** B5 e B6 hanno $J=0$ per costruzione (stabilità dell'accettazione differita): è un **test di implementazione**, non un risultato. Su preferenze **vere** $J>0$ è possibile per tutti.

### 3.3 Sostenibilità economica (più alto = meglio)
$$S_{\mathrm{coop}}(\mu)=\frac{1}{|A_\mu|}\sum_{i\in A_\mu}\mathbb 1\big[c_{i\mu(i)}\le B_i\big],\qquad S_{\mathrm{dev}}(\mu)=\text{idem con } c^{\mathrm{OMI}}_{i\mu(i)}$$
Tre valori di $S_{\mathrm{coop}}$ (regioni di $c^*$). Unità: quota. Ingredienti: Base E (F-c), Base P (reddito **non validato**).
Avvertenza [I]: con $c$ quasi uguale per tutti i lotti, $S_{\mathrm{coop}}$ misura **chi** viene assegnato, non dove. È una metrica di mira, non di qualità del lotto. Il confronto cooperativa contro developer qui è solo descrittivo: la sua parte robusta è il gap fondiario della Base E (nota 08 D1) [V nel file].

### 3.4 Diversità per lotto (più alto = più mix)
$$D_\ell=1-\sum_k p_{k\ell}^2,\qquad \tilde D(\mu)=\frac{\sum_\ell n_\ell D_\ell}{\sum_\ell n_\ell}\Big/D_{\mathrm{pop}}$$
$k$ = categorie della Base P (6) e, separatamente, classi d'età del capofamiglia. $D_{\mathrm{pop}}$ = Simpson del bacino dell'istanza: $\tilde D=1$ vuol dire "mix come la popolazione". Unità: rapporto. Ingredienti: Base P.

### 3.5 Esposizione (segregazione per reddito; più vicino a 0 = meglio)
$$E(\mu)=\operatorname{corr}_{i\in A_\mu}\Big(y_i,\ \bar y_{\mu(i),-i}\Big)$$
$y_i$ = rango del reddito netto equivalente nel bacino (rango, non euro, per attenuare il difetto di livello) [H]. Ingredienti: Base P, reddito **non validato** → S9, S10.

### 3.6 Guadagno dalla manipolazione (più basso = meglio)
$$G_i=\max_{d\in\mathcal D}\ u^{\mathrm{vera}}_{i\,\mu^{d}(i)}-u^{\mathrm{vera}}_{i\,\mu(i)},\qquad \bar G=\text{media su un campione di } n_G \text{ nuclei per replica}$$
$\mu^d$ = esito quando solo $i$ devia con $d$, gli altri dicono il vero. $\mathcal D$ finito [H]: esagerare il peso del criterio preferito; troncare la lista; scambiare i primi due; dichiarare la categoria che dà riserva (solo dove l'attributo è autodichiarato); in B6, rifiuti strategici nel feedback per "insegnare" al sistema (rischio 4 del CONFRONTO [V]). Unità: utilità vera standardizzata per nucleo. Riportare anche la quota di nuclei con $G_i>0$.
Teoria [L, non verificata in sessione]: l'accettazione differita è a prova di manipolazione per chi propone con liste complete; con liste troncate non lo è più. Il guadagno atteso di B5/B6 quindi non è zero se si tronca la lista.

### 3.7 Esclusi (più basso = meglio)
$$X_c(\mu)=\frac{|\{i\in T^*_c: i\notin A_\mu\}|/|T^*_c|}{|\{i\in T^*: i\notin A_\mu\}|/|T^*|},\qquad V(\mu)=1-\frac{\sum_\ell|\mu^{-1}(\ell)|}{\sum_\ell q_\ell}$$
$X_c$ = esclusione della categoria $c$ rispetto alla media ($>1$ = categoria penalizzata). $V$ = capacità lasciata vuota. Ingredienti: Base P, Base L.

### 3.8 Influenza del sistema: accettazione contro placebo (solo B6)
$$a_{\mathrm{sys}}=\Pr\big[\mu(i)\in K_i\big],\qquad a_{\mathrm{plac}}=\Pr\big[\mu^{\mathrm{plac}}(i)\in K^{\mathrm{plac}}_i\big]$$
$K_i$ = i K lotti proposti da A4; $K^{\mathrm{plac}}_i$ = K lotti casuali, a parità di tutto il resto (braccio B6-placebo). Da nota 09 M7 [V nel file].

### 3.9 Influenza eccedente (per H-K4a)
$$I_{\mathrm{exc}}=\Pr\Big[\mu(i)\in K_i\ \wedge\ \exists\,\ell\in C_i\setminus K_i:\ u^{\mathrm{vera}}_{i\ell}>u^{\mathrm{vera}}_{i\mu(i)}\ \wedge\ \ell \text{ era ottenibile}\Big]$$
$C_i$ = insieme dei lotti considerati dal nucleo. "Ottenibile" = il nucleo avrebbe avuto il posto proponendolo (verificato con un'esecuzione controfattuale) [H]. Misura le scelte che seguono la proposta contro l'interesse vero.

### 3.10 Scrematura (per H-S)
$$S_{\mathrm{cr}}(\mu)=\tfrac12\sum_{b}\Big|\frac{n^{A}_b}{|A_\mu|}-\frac{n^{T^*}_b}{|T^*|}\Big|,\qquad \Delta S_{\mathrm{cr}}=S_{\mathrm{cr}}(\mu_b)-S_{\mathrm{cr}}(\mu_{B0})$$
Indice di dissimilarità sulle bande ISEE ($b$); più la quota di assegnati sotto ISEE 16k contro la stessa quota in T\* (nota 05 §4 H2(a) [V]). Reddito non validato → S9, S10.

### 3.11 Tenuta (più alto = meglio)
$$\mathrm{Ten}(\mu)=1-\frac{1}{|A_\mu|}\sum_{i\in A_\mu}\mathbb 1\big[\text{esce}_i\big]$$
Regola di uscita simulata [H]: il nucleo esce se (a) $c_{i\mu(i)}>B_i$ oltre una tolleranza, oppure (b) il rango vero è nell'ultimo quarto, oppure (c) per gli omofili, la quota della propria categoria sul lotto è sotto la soglia del loro tipo.
Avvertenza [I]: la tenuta in simulazione ripete le regole di uscita che scriviamo. È una metrica **secondaria e descrittiva**. Il test vero della tenuta è in F2 o dopo.

### 3.12 Riepilogo

| Metrica | Unità | Verso buono | Ingredienti | Dipende dal reddito non validato |
|---|---|---|---|---|
| $\bar r$, $T_3$ | frazione, quota | ↓, ↑ | P, L, A2, A3 | sì, tramite $\lambda$ |
| $J$ | quota | ↓ | P, L, $\pi$ | debolmente |
| $S_{\mathrm{coop}}$, $S_{\mathrm{dev}}$ | quota | ↑ | E, P | **sì** |
| $\tilde D$ | rapporto | ↑ | P | no |
| $E$ | correlazione | → 0 | P | **sì** |
| $\bar G$ | utilità std. | ↓ | P, metodi | sì, tramite $\lambda$ |
| $X_c$, $V$ | rapporto, quota | → 1, ↓ | P, L | no (sì se T\* per reddito) |
| $a_{\mathrm{sys}}$, $a_{\mathrm{plac}}$, $I_{\mathrm{exc}}$ | quota | si riporta; $I_{\mathrm{exc}}$ ↓ | A4, P | no |
| $S_{\mathrm{cr}}$ | quota | ↓ | P | **sì** |
| Ten | quota | ↑ | P, E | sì |

Tutte su preferenze vere che il meccanismo non vede (nota 08 D3 [V]).

---

## 4. Soglie "passa / non passa"

Nessuna soglia ha una fonte. Tutte [H], con motivazione. Ognuna ha una sensibilità.

### 4.1 Regola statistica comune [H]
- Confronti appaiati sulla stessa replica. Stima: differenza media con IC 95% bootstrap (10.000 ricampionamenti delle repliche) [H]; test di Wilcoxon a ranghi con segno come controllo.
- Correzione di Holm sulle secondarie.
- "Passa" = IC corretto interamente oltre la **soglia sostanziale** (non solo oltre 0). Con molte repliche qualunque differenza diventa significativa (nota 08 §3.4 [V]): conta la soglia sostanziale.
- Non inferiorità: limite superiore dell'IC sotto il margine.
- Regola di robustezza: passa solo se passa su G1 **e** G2, sulla popolazione base **e** su S5 (obbligo della Base P [V]). Se passa su una sola: "dipendente dal generatore" o "dipendente dalla popolazione".

### 4.2 Tabella delle soglie proposte

| Ipotesi | Metrica | Soglia proposta [H] | Motivo | Sensibilità |
|---|---|---|---|---|
| H-K1 | $\Delta\bar r$ (B6 − B2, B1, B5) | ≤ −0,05 (5% della lista) **e** $d$ appaiato ≥ 0,2 | 0,2 = "piccolo" convenzionale, già in nota 08; 5% = 2 posizioni su 40 lotti, minimo percepibile | −0,02; −0,10 |
| H-K1 | $J_{B6}-J_{B5}$ | ≤ +0,01 | non inferiorità stretta: entrambi stabili sulle dichiarate | +0,005; +0,02 |
| H-K2 | $\tilde D_{B6}-\tilde D_{B3}$ | ≥ +0,10 | nota 08 H4 propone +0,2 su Simpson assoluto; su scala normalizzata dimezzo [I] | +0,05; +0,20 |
| H-K2 | $\bar r_{B6}-\bar r_{B3}$ | ≤ +0,05 | stesso valore di H-K1, simmetrico | +0,02; +0,10 |
| H-K3 | $X_c^{B6}-X_c^{B4}$ | < 0 per ogni categoria; $V_{B6}\le V_{B4}$ | il veto esclude: basta il segno, su tutte le categorie | soglia −0,1 |
| H-K4a | errore di recupero di $\gamma$ | ≤ 0,05 assoluto | metà del $\gamma$ più piccolo non nullo | 0,02; 0,10 |
| H-D | quota banda C/D assegnata − quota in T\* | ≥ 0 | la riserva deve almeno non sotto-servire | — |
| H-D | $S_{\mathrm{coop}}$ nella banda C/D | ≥ 0,50 in almeno una regione di $c^*$ | "la maggioranza degli assegnati della banda regge il canone" [H] | 0,25; 0,75 |
| H-D | variazione accesso ISEE ≤ 10k | ≥ −0,02 | "senza ridurre l'accesso dei più poveri" (nota 05) | −0,05 |
| H-S | $\Delta S_{\mathrm{cr}}$ (B6 − B0) | ≤ 0,05 | dissimilarità di 5 punti = scostamento piccolo | 0,02; 0,10 |
| H-S | quota sotto 16k, B6 contro T\* | ≥ quota in T\* − 0,02 | criterio della nota 05, con tolleranza | 0; −0,05 |

Metriche senza soglia (si riportano sempre): $E$, $\bar G$, $a_{\mathrm{sys}}$, $a_{\mathrm{plac}}$, $I_{\mathrm{exc}}$ su B6, $T_3$, Ten, $S_{\mathrm{dev}}$.
Proposta aggiuntiva [H]: $\bar G$ di B6 non deve superare quello di B5 di oltre 0,05 deviazioni standard (il feedback non deve aprire un canale di manipolazione). DA DECIDERE (Dennis), domanda 11.

Test di implementazione (non ipotesi; se falliscono ci si ferma): $J=0$ su preferenze dichiarate per B5 e B6; capacità mai superata; riserve rispettate; esito identico rieseguendo con lo stesso seme; su istanze piccole, l'esito di B5 coincide con l'accettazione differita calcolata a forza bruta.

---

## 5. Disegno

### 5.1 I sette metodi (dal CONFRONTO §4.1 [V])

| Braccio | Metodo | Cosa riceve in più | Nota |
|---|---|---|---|
| B0 | lotteria unica | numero di lotteria | riferimento minimo; mai tagliato |
| B1 | graduatoria a punteggio (ERP) | punteggio da attributi dichiarati | regola del punteggio da fissare (ISBAR semplificato?) [L] |
| B2 | ottimizzazione dall'alto (MILP del Lab) | pesi aggregati; A1 | funzione obiettivo da fissare; mai tagliato |
| B3 | cluster per somiglianza + assegnazione | pesi dichiarati | con o senza riserve (domanda 9) |
| B4 | gruppi con consenso all'ingresso | preferenze sui compagni | primo da tagliare se il tempo stringe [V CONFRONTO §4.4] |
| B5 | accettazione differita con riserve | liste dichiarate | mai tagliato |
| B6 | A4 + accettazione differita con riserve + feedback | A4, feedback simulato | più il braccio B6-placebo (K casuali) |

Taglio in ritardo: prima B4 e gli agenti LLM, mai B0, B2, B5 [V CONFRONTO §4.4].

### 5.2 Indipendenza e sigillo (PROTOCOLLO [V])
1. Un agente per metodo. Non legge le cartelle degli altri metodi né i loro esiti. Input: solo basi congelate e `esperimenti/prereg/`.
2. **Separazione generatore / meccanismo / valutatore** (nota 08 §3.1 [V]). Un agente "preparatore delle istanze" (non esegue metodi) produce per ogni replica: lotti con criteri, nuclei con **segnali**, numero di lotteria. Le utilità vere vanno in un file a parte con SHA-256 scritto prima di ogni uso (come G3 nella Base P [V]).
3. **Rischio che resta** [I]: il seme e il codice dei generatori sono nel repo. Un agente di metodo potrebbe ricalcolare le utilità vere. Mitigazione: divieto scritto; l'agente del confronto controlla il codice di ogni metodo (nessuna importazione di `run.py` della Base P, nessuna lettura della cache dei veri). Va dichiarato come limite.
4. Uscita: `esito_sigillato.parquet` + hash in `SIGILLO.txt`.
5. Lo script delle metriche si scrive, si testa su esiti finti e si congela (hash) **prima** che esista un esito vero (nota 08 §3.6 [V]).

### 5.3 Modello di comportamento dei nuclei simulati (decide P-A e P-B)
Proposta [H]:
- Ogni nucleo considera un insieme $C_i$ di lotti: in B5, $m$ lotti a caso più i $m'$ migliori secondo una valutazione rumorosa di sé (rumore $\sigma_{\mathrm{self}}$); in B6, i K proposti più $m$ a caso. Lista inviata: i migliori $k_{\max}$ di $C_i$ secondo i segnali.
- Base: $K=5$, $m=5$, $m'=5$, $k_{\max}=10$, $\sigma_{\mathrm{self}}=0,3$ [H]. Sensibilità: $m\in\{0,5,L\}$ ($L$ = considera tutto: qui B6 non può battere B5, ed è giusto dirlo).
- Feedback di B6: accetto/rifiuto con probabilità $\sigma(\beta\,\Delta u^{\mathrm{vera}})$, $\beta$ [H].
- Spinta $\gamma$ verso i proposti: 0 in base; $\{0,1;0,3\}$ solo per H-K4a.
DA DECIDERE (Dennis), domanda 7.

### 5.4 Confronto cieco
- Il coordinatore rinomina gli esiti con codici casuali (chiave sigillata) prima di darli all'agente del confronto [H].
- L'agente del confronto (revisore-metodologico in quel ruolo, PROTOCOLLO [V]) calcola le metriche con lo script congelato e scrive esiti e §5 del report **prima** di ricevere la chiave.
- Limite [I]: alcuni metodi si riconoscono dall'esito (B0 ha diversità vicina alla popolazione; B4 lascia posti vuoti). La cecità è parziale: va dichiarato.

### 5.5 Repliche, semi, celle
- Numerosità [I, calcolo]: confronto appaiato, $\alpha=0,05$ bilaterale, potenza 0,8: $R\approx 7,85/d^2$, cioè 196 per $d=0,2$. Con Holm su $m$ contrasti, nel caso peggiore $\alpha/m$: 279 ($m=4$), 303 ($m=6$), 320 ($m=8$).
- Proposta [H]: **R = 500** repliche nella cella principale; **R = 200** nelle celle di sensibilità (lì si stima, non si testa).
- Cella principale [H]: popolazione base **e** S5; G1 **e** G2; κ base; FAR 1; $c^*$ regione tarata; $L=40$ lotti, $N=2.000$ nuclei. G3 solo per i test di recupero.
- Dimensione dell'istanza: B4 (giochi edonici) e B2 (MILP) possono non scalare a $N=2.000$. Se un metodo non gira sulla cella principale, **non** si riduce l'istanza solo per lui: si riduce per tutti, o il metodo esce con deviazione registrata. DA DECIDERE (Dennis), domanda 8.
- Semi [H]: un seme principale dichiarato (es. 20261201), diviso con `numpy.random.SeedSequence(seme).spawn(R)`; ogni replica genera con lo stesso flusso l'istanza e il numero di lotteria; ogni metodo ha un flusso proprio derivato dalla replica e dal nome del metodo. Il seme della Base P (20261122) resta quello della popolazione [V].
- Multiverso (nota 08 D6 [V]): griglia su κ, FAR, regione di $c^*$, $m$, ordine delle riserve, regola di aggregazione dei pesi. Si riporta la distribuzione degli esiti, non il punto migliore.

### 5.6 Analisi a monte A1–A4: cosa consegnano
Vanno chiuse e congelate **prima** di B0–B6. Ognuna con report e revisione (PROTOCOLLO).

| Analisi | Consegna | Chi la usa | Vincolo |
|---|---|---|---|
| A1 SMAA per categoria (#21) | criteri normalizzati $\tilde x_{\ell j}$; classifiche per categoria con indici di accettabilità | B2 (obiettivo del pianificatore), B1 (eventuale), valutatore ($\tilde x$) | nessun lotto GFU; forbice di capacità |
| A2 accessibilità (#22) | tempi $t(a,\ell)$ dalle ancore ai lotti (GTFS, pedonale); servizi a piedi | criteri 0 e 3; termine $\alpha$ | le ancore di scuola: ricalcolo rispetto al lotto? (prereg P v1 §4.6 rinvia qui [V]) |
| A3 fattibilità (#23) | $c^*$ per lotto (nuovo/recupero, tre regioni, regime del suolo) | criterio 1, $S_{\mathrm{coop}}$, Ten | **mai** vincolo di fattibilità per lotto in B0–B6 |
| A4 raccomandazione (#24) | funzione che dati i segnali propone K lotti con spiegazione | solo B6 (e B6-placebo) | deve passare i suoi test (coerenza, stabilità) prima di B6 |

Le ancore di scuola: propongo di ricalcolarle rispetto al lotto (servizio più vicino al lotto), perché chi trasloca cambia scuola [H]. DA DECIDERE (Dennis), domanda 5.

### 5.7 Come si aggregano criteri e riserve (regole di livello 1)
Il livello 1 della costituzione minima (nota 09 §2.1 [V]) contiene il catalogo dei criteri, le soglie di diversità e le riserve, la regola di aggregazione dentro l'insieme ammesso. Nel confronto servono **pesi comuni** (per B1 e B2) e **riserve** (per B3?, B5, B6). Proposta:

**(a) Pesi comuni sui criteri.** Formato: bilancio a 100 punti tra i 5 criteri (nota 09, livello 0 [V]). Regola: **Independent Markets** (moving phantom). Garanzie dall'abstract di Freeman et al. 2021: a prova di manipolazione e proporzionale [V abstract, nota 03]. Si sacrifica: l'efficienza di Pareto (nella classe dei moving phantom solo la regola utilitaria lo è) [V abstract]. Forma esatta dei fantasmi da verificare sul testo [L]. Alternative per il multiverso: media aritmetica (manipolabile) e mediana coordinata per coordinata (non proporzionale) [L per le proprietà esatte dopo la normalizzazione].

**(b) Inclusione dei criteri nel catalogo** (oltre i 5 iniziali, solo per cicli futuri e per F2): voto di approvazione con **Method of Equal Shares** (definizione letta sul PDF [V, nota 03]). Si sacrifica: la strategyproofness [L] e a volte il criterio più popolare (caso Aarau [S]).

**(c) Riserve.** Il vettore delle quote di capacità per categoria (più la quota aperta) è anch'esso un bilancio sul simplesso. Tre opzioni:
1. quote = quota della categoria in T\* (proporzionali alla necessità, nessun voto) [H];
2. quote votate con Independent Markets sui segnali dei nuclei simulati;
3. quote fisse scelte dal progettista, con sensibilità.
Raccomandazione: (1) in base, (2) e (3) nel multiverso. Motivo: (1) non dipende da una scelta del progettista ed è pubblica; (2) misura cosa sceglierebbe il processo.
- **Ordine di elaborazione delle riserve**: è un peso nascosto (nota 08 D6, da nota 02 [I]). Va fissato e fatto variare (riservati prima / aperti prima).
- **Riserva per la banda C/D**: la fascia ISEE 14–16k è un flag trasversale e si sovrappone alle categorie [V, prereg P v1 §4.4]. Le riserve si sovrappongono: serve una regola di scelta per riserve sovrapposte (letteratura Sönmez–Yenmez 2022 [S, non letto]). Proposta semplice [H]: un nucleo occupa un solo posto riservato, quello della riserva più piccola ancora libera.
- **Riserve minime come livello 0**: propongo che un minimo per le categorie protette sia di livello 0 (non votabile nel ciclo), per evitare che una maggioranza azzeri la protezione [I]. DA DECIDERE (Dennis), domanda 12.

**(d) Teoremi di impossibilità e cosa si sacrifica** (da dichiarare nel testo)

| Risultato | Fonte e marca | Cosa si sacrifica qui |
|---|---|---|
| Arrow | via Conitzer et al. 2024 §2.5 [V]; forma standard [L] | la regola dei pesi non è "neutra": la scegliamo e la pubblichiamo |
| Gibbard–Satterthwaite | forma standard [L] | strategyproofness solo in formati ristretti (bilancio ℓ1) |
| Moving phantom: Pareto e proporzionalità insieme no | Freeman et al. [V abstract] | Pareto, per avere proporzionalità |
| List–Pettit (aggregazione di giudizi) | [L] | si vota sulle premesse (soglie), non sui lotti ammissibili; dichiarato prima |
| Stabilità ed efficienza insieme no nel matching | [L, risultato noto, non verificato qui] | B5/B6 rinunciano all'efficienza per stabilità e incentivi; B2 il contrario |
| Liste troncate rompono la strategyproofness dell'accettazione differita | [L] | $\bar G$ si misura anche per B5/B6 |
| Con complementarità la stabilità può mancare | Nguyen–Vohra 2018 [V record, nota 08] | B4 e gruppi: si misura, non si presuppone |
| Con 3+ tipi una partizione individualmente stabile può non esistere | Bredereck et al. [V da nota 07, testo non letto] | B4 può non trovare soluzione: registrare quante volte |
| MES non a prova di manipolazione | [L] | catalogo dei criteri manipolabile |
| Proporzionalità con costi richiede informazione sui costi | Peters et al. Teorema 1 [V, nota 03] | MES e non PAV per il catalogo |

---

## 6. Obblighi ereditati dalle basi

**Base L v7** [V, VERSIONE]
- Bacino dei lotti: 216 edificabili + 167 da riusare. **GFU (50) fuori dal bacino**; scenario con GFU solo come sensibilità, marcato "non validato".
- Aree di attivazione (268): non sono lotti; non entrano come lotti. Eventuale uso come criterio: [L], non deciso (#15 "Not yet specified").
- Capacità come **forbice** (FAR 0,5 / 1 / 2); mai un valore unico.
- **AdP** (0,49) e **riuso** (0,55–0,59) deboli: analisi di robustezza senza lotti AdP e senza lotti da riusare; si riporta se l'esito cambia [H].
- **Acqua**: maschera dei corpi idrici non fatta; E00170 ha un lago su oltre metà [V]. Proposta: E00170 escluso o con capacità sulla sola parte a terra; altri casi segnalati (C761) senza id del lotto noto qui [L].
- Banco e risultati: non mostrare le GFU come edificabili validate.

**Base E v2** [V, VERSIONE]
- **Non è vincolo di fattibilità per lotto in B0–B6.** Nessun metodo scarta un lotto per la Base E.
- $c^*$ sempre nelle tre regioni (tarata / cubo / bandi deserti).
- Formulazioni ammesse F-a, F-c, F-d, F-e, F-f; **F-b non ammessa**.
- Le quote sono quote della regione dei parametri, non probabilità. η senza fonte. Errore di taratura non misurato.

**Base P v4** [V, VERSIONE]
- **Due popolazioni**: base e S5. Ogni ipotesi si valuta su entrambe.
- **Due fasce grigie**: OMI (34.656) e annunci (117.608), sempre.
- **S9** (q2 = 0,5 e 0,9) e **S10** (s = 0 e s = 1) per ogni risultato che dipende dal reddito: H-D, H-S, $S_{\mathrm{coop}}$, $E$, Ten, e T\* stesso. Proposta [H]: cella principale rifatta sulle quattro popolazioni S9/S10 con R = 200.
- Reddito dichiarato **non validato**; le mediane non sono stime di Milano.
- Target: la fetta maggioritaria per necessità (§2).
- Validazione del reddito sul target ancora da pre-registrare [V, VERSIONE P v4]: finché non c'è, H-D e H-S restano **secondarie e condizionate**. DA DECIDERE (Dennis), domanda 3.
- Generatori: G1 eredita le assunzioni del ricercatore; nessun risultato si legge come preferenza dei milanesi [V, prereg P v1, limite 9].

---

## 7. Regole di arresto e deviazioni

1. Pre-registrazione definitiva: file datato in `esperimenti/prereg/`, hash e commit **prima** di qualsiasi esecuzione di A1–A4 e B0–B6 (PROTOCOLLO; nota 08 §3.6) [V].
2. Pilota ammesso solo per il debug, su istanze minime, con utilità vere **finte**. Nessuna metrica vera nel pilota.
3. Arresto se: un test di implementazione (§4.2) fallisce; una analisi A1–A4 non supera la propria soglia; il revisore segnala un difetto grave; un metodo non gira sulla cella principale. Si apre un ticket di revisione e decide Dennis (PROTOCOLLO).
4. Se l'ipotesi primaria non passa: si scrive "non passa". Non si cambia metrica, soglia o cella. L'esito è pubblicabile (CONFRONTO §4.3 [V]).
5. Deviazioni: ogni cambiamento dopo il commit va in una sezione "Deviazioni" con data, motivo, chi l'ha deciso, e se è stato fatto prima o dopo aver visto esiti. Anche in `giornale/`. Una deviazione decisa dal coordinatore va marcata "non di Dennis" (come in `DECISIONI.md`).
6. Nessuna nuova analisi confermativa dopo aver visto gli esiti: solo esplorativa, marcata come tale.
7. Le prove sono prove, non fonti: ogni risultato è una proprietà del sistema simulato (CLAUDE.md; nota 08 §3.6).

---

## 8. Domande per Dennis

Ogni domanda: opzioni e raccomandazione. Servono tutte per chiudere la pre-registrazione.

1. **Ipotesi primaria.** (a) H-K1, B6 contro B2 (la scelta contro l'alto); (b) H-K1, B6 contro B5 (serve la raccomandazione?); (c) famiglia H-K1 con i tre contrasti e Holm. *Raccomando (a)*: è la tesi bottom up e dipende meno dal modello di attenzione (P-A) di (b). B6 contro B5 resta secondaria, letta con la sensibilità su $m$.
2. **Chi entra nel meccanismo.** (a) tutti i richiedenti non studenti, metriche su T\*; (b) solo T\*; (c) solo la fascia grigia. *Raccomando (a)*: non mette una soglia di reddito non validato nella regola d'ingresso e permette di misurare la scrematura.
3. **Peso di H-D e H-S.** (a) secondarie e condizionate al reddito non validato, con S9/S10; (b) solo esplorative finché non c'è la validazione del reddito sul target; (c) aspettare la validazione prima di pre-registrarle. *Raccomando (a)*, con la frase "condizionate" nel titolo.
4. **Scarsità κ di base.** (a) dai dati: T\* / capacità a FAR 1 ≈ 4,7; (b) richiedenti / capacità a FAR 1 ≈ 8,6; (c) κ = 2 (scarsità moderata, più informativa sulle differenze tra metodi). *Raccomando (a)* in base, con (b) e κ ∈ {1,2; 2} nel multiverso.
5. **Criteri del lotto e utilità vera.** (a) i cinque della tabella §3.0 (ancore, sostenibilità, verde, servizi, densità), criterio 0 tenuto e $\alpha$ solo oltre una soglia di tempo; (b) quattro criteri del lotto + ancore solo nel termine $\alpha$ (cambia il codice congelato: serve una Base P v5); (c) altra lista proposta da Dennis. *Raccomando (a)*: rispetta il codice congelato. Con la stessa domanda: ancore di scuola ricalcolate rispetto al lotto (raccomando sì).
6. **Rango con gli esclusi.** (a) rango solo sugli assegnati + metrica esclusi a parte; (b) esclusi al rango $L+1$; (c) entrambi, (a) per le ipotesi. *Raccomando (c)*.
7. **Modello di attenzione dei nuclei.** (a) insieme considerato limitato ($m=5$, $k_{\max}=10$) con sensibilità $m\in\{0,5,L\}$; (b) tutti considerano tutto (B5 è l'ottimo, B6 non può vincere); (c) parametri tarati su studi di scelta [L: nessuna fonte trovata]. *Raccomando (a)*, dichiarando che il contrasto B6–B5 dipende da $m$.
8. **Dimensione dell'istanza.** (a) $L=40$, $N=2.000$ per tutti; se B4 o B2 non scalano, istanza più piccola per tutti; (b) due taglie, con B4 solo sulla piccola; (c) taglia piccola ($L=20$, $N=300$) per tutti. *Raccomando (a)*, con prova di tempi prima del commit.
9. **B3 con le riserve?** (a) sì, stesse riserve di B6 (come dice H-K2); (b) no, B3 puro come Housing Prime; (c) entrambi. *Raccomando (c)*: (a) per H-K2, (b) come riferimento.
10. **Braccio "operatore che seleziona" per H-S.** (a) variante di B2 con obiettivo di solvibilità; (b) nessun braccio nuovo, H-S solo come controllo che B5/B6 non scremano; (c) braccio nuovo B7. *Raccomando (b)*: non aggiunge un metodo; la nota 05 resta per F2.
11. **Soglie.** Accettare la tabella §4.2 come base, con le sensibilità; oppure fissare valori diversi per H-K1 (rango −0,05; $d$ 0,2), H-K2 (+0,10), H-S (0,05). *Raccomando*: decidere almeno queste tre; le altre possono restare come proposte.
12. **Riserve.** (a) quote proporzionali alla categoria in T\* (base), votate e fisse nel multiverso; (b) quote votate (Independent Markets) in base; (c) quote fisse del progettista. Più: minimo di livello 0 per le categorie protette (sì/no). *Raccomando (a) + minimo di livello 0 sì*.
13. **Regola dei pesi comuni.** (a) Independent Markets in base, media e mediana nel multiverso; (b) media in base (come il Lab); (c) solo mediana coordinata. *Raccomando (a)*: dichiarare che si perde Pareto.
14. **Numero di repliche.** (a) 500 principali / 200 sensibilità; (b) 1.000 / 200; (c) 300 / 100. *Raccomando (a)*: copre Holm fino a 8 contrasti per $d=0,2$ con margine.
15. **Tenuta.** (a) secondaria descrittiva con regole di uscita [H]; (b) tolta dalla simulazione e rinviata a F2; (c) ipotesi con soglia. *Raccomando (a)*.
16. **Lotti deboli e acqua.** (a) bacino completo + robustezza senza AdP e senza riuso; E00170 escluso; (b) bacino senza AdP; (c) solo edificabili fuori ambito. *Raccomando (a)*.
17. **H-K4.** Accetti la divisione H-K4a (simulazione, validità della metrica) e H-K4b (F2)? *Raccomando sì*: in simulazione l'influenza vera non è osservabile.

---

## Limiti di questa bozza
- Le soglie non hanno fonte [H]. Le metriche $I_{\mathrm{exc}}$, Ten, $X_c$, $\tilde D$ sono proposte mie.
- Risultati teorici marcati [L] (stabilità contro efficienza; liste troncate; MES manipolabile; forma dei moving phantom) non verificati sul testo in sessione.
- Non ho controllato tempi di calcolo reali di B2 e B4: la domanda 8 resta aperta senza dati.
- La ricostruzione della fascia grigia con gli annunci non coincide con la Base P (118.849 contro 117.608): non ho trovato il motivo [L].
- La capacità dei lotti da riusare non è nel `VERSIONE.md` della Base L: κ al §2.4 usa solo gli edificabili.
- Ticket #20 senza commenti: nessuna indicazione di Dennis oltre a `DECISIONI.md`.
