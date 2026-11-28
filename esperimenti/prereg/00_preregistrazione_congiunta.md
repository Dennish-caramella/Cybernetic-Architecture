# Pre-registrazione congiunta — ipotesi, metriche, soglie e disegno del confronto B0–B6 (ticket #20)

**Stato: testo definitivo da revisionare. Non ancora congelato.** Niente hash, niente commit: lo congela il coordinatore dopo la revisione. Vale solo se il commit precede ogni esecuzione di A1–A4 e B0–B6, piloti compresi (§9).

Scritto il 2026-11-28 dall'agente `scelta-sociale-computazionale`. Deriva dalla bozza `BOZZA_preregistrazione_congiunta.md` (resta com'è) e dalle decisioni di Dennis del 28/11 (`tesi/DECISIONI.md`, voce "Decisioni di Dennis sulla pre-registrazione congiunta (#20)") [V].

Marche: **[V]** verificato in sessione (file aperto, codice letto o calcolo rifatto); **[S]** secondaria; **[I]** inferenza; **[H]** ipotesi o parametro scelto; **[L]** lacuna. Le soglie sono tutte [H]: nessuna viene dalla letteratura. Termini: `CONTEXT.md`.

---

## DA DECIDERE (Dennis) — conseguenze nuove della decisione 2 (studenti compresi)

Dennis ha deciso che nel meccanismo entrano **tutti i richiedenti, studenti compresi**. Nella Base P v4 gli studenti fuori sede hanno un modello diverso [V, `P_popolazione_v4/run.py` r. 341–347 e 360]: nessun reddito proprio (netto = 0, ISEE non definito), nessuna residenza, nessun canone né superficie, budget = borsa DSU / 12 per gli idonei (30%) o una lognormale con mediana 704 €/mese (prezzo di una stanza d'annuncio [S]) per gli altri; fascia grigia e flag ISEE 14–16k posti a falso **per costruzione**. Da qui cinque scelte nuove. Il testo sotto usa il valore raccomandato come **provvisorio**, marcato [DD-n]. La pre-registrazione non si congela finché Dennis non le chiude.

| # | Scelta | Opzioni | Raccomandazione |
|---|---|---|---|
| **DD-1** | Quali studenti stanno nel target T\* (dove si misurano le metriche). La regola dei residenti ("canone di mercato > 30% del netto") per loro non è definita. | (a) tutti gli studenti (59.000); (b) solo gli idonei DSU (17.714), cioè un criterio di bisogno ufficiale (ISEE del nucleo d'origine ≤ 26.888 €, nota 05 [V nel file]); (c) nessuno: studenti nel bacino ma metriche riportate a parte; (d) la regola dei residenti con il prezzo della stanza: budget < 704 €/mese (38.357). | **(b)**, con (a) e (c) in sensibilità. Motivo: è un criterio di bisogno, come per i residenti. Contro: la quota di idonei (0,3) è una scelta [H-D] della Base P, non un dato. (d) è formalmente coerente ma per i non idonei il budget è estratto attorno a 704, quindi la metà "in bisogno" è un artefatto del rumore [I]. |
| **DD-2** | Superficie e budget degli studenti nel costo $c_{i\ell}$. Nella Base P non hanno m². | (a) 45 m² come una persona sola (il minimo della Base P), budget come nella Base P; (b) posto in alloggio condiviso con m² per posto da fonte [L: nessuna fonte trovata]; (c) studenti esclusi dalla metrica di sostenibilità. | **(a)** in base; (b) quando ci sarà una fonte. Avvertenza: il budget degli studenti non è il 30% di un reddito (per gli idonei è l'intera borsa, che copre anche il vitto) [I]: la sostenibilità degli studenti si riporta sempre a parte. |
| **DD-3** | Riserve: gli studenti hanno una riserva? E il minimo di livello 0 a chi si applica e quanto vale? | (a) riserva proporzionale per tutte e cinque le categorie (studenti compresi), minimo di livello 0 = 50% della quota proporzionale per tutte e cinque; (b) come (a) ma studenti senza minimo di livello 0; (c) studenti senza riserva (competono solo sui posti aperti). | **(a)**: le cinque categorie sono quelle del glossario; nessuna esclusa per scelta del progettista. Il minimo conta solo nelle celle con riserve votate (§5.7). |
| **DD-4** | Gli studenti nella graduatoria B1 (punteggio ERP), dato che non hanno ISEE. | (a) componente economica come a ISEE 16.000 (2 punti, neutrale); (b) studenti esclusi dalla graduatoria (tutti esclusi in B1); (c) idonei DSU come ISEE 14.000, non idonei come 16.000 [H]. | **(a)**. Se nella realtà gli studenti fuori sede non possano chiedere un alloggio SAP non è verificato [L]. |
| **DD-5** | Dimensione dell'istanza. Con gli studenti la scarsità di base sale (§2.4) e con $N = 2.000$ restano circa 190 alloggi su 40 lotti, **circa 5 per lotto**: la diversità per lotto e le riserve per categoria perdono senso [I, calcolo]. | (a) $L = 40$, $N = 8.000$ (circa 19 alloggi per lotto), se la prova dei tempi lo consente; (b) $L = 20$, $N = 4.000$; (c) $L = 40$, $N = 2.000$, con la diversità calcolata solo sui lotti con almeno 10 alloggi. | **(a)**, con ripiego su (b) se la prova dei tempi fallisce per B2 o B4. È una modifica della decisione 8 ("40 × 2.000 dopo la prova dei tempi"): serve il sì di Dennis. |

**Conseguenze tecniche già applicate** (da confermare in revisione; non sono scelte di valore):
- T1. Gli studenti stanno fuori dalle metriche basate sull'ISEE: decompressione, scrematura, esposizione (§3.5, §3.10). Si riporta a parte la **quota di studenti assegnati contro la loro quota in T\***, così si vede se un metodo li favorisce o li spiazza.
- T2. Nella diversità per età gli studenti formano una classe propria. Nella Base P `eta = 0` è un segnaposto [V, r. 343].
- T3. Fascia grigia e flag 14–16k sono falsi per gli studenti per costruzione. Le metriche "fascia grigia" sono quindi metriche sui soli non studenti, e va scritto così.
- T4. Gli studenti hanno un'ancora (l'università) e nessuna scuola né cura: il criterio 0 si calcola sulla sola università [V, invariante P2 "studente → 1 ancora università"].
- T5. Numero di studenti [S]/[H] (Base P v1, limite 5): si aggiunge la sensibilità S2 della Base P (50.000 e 90.000 studenti) per i risultati che dipendono dagli studenti.
- T6. Le categorie con meno di 10 nuclei di T\* attesi per istanza (le giovani coppie nella popolazione base) si riportano ma non si testano in H-K3.
- T7. B0 è definito come assegnazione casuale che ignora le preferenze (CONFRONTO §3, riga I: "ignora le preferenze") [V]. L'alternativa (ordine di lotteria in cui ciascuno sceglie dalla propria lista) è quasi B5 senza riserve.
- T8. Il mio conteggio della fascia grigia con gli annunci (118.849) non coincideva con la Base P (117.608). Il motivo è ora chiaro: la Base P ricalcola ISEE e netto con il canone d'annuncio [V, r. 357–359]. T\* con gli annunci va quindi calcolato con il codice della Base P, non con una mia approssimazione.

---

## 1. Domanda, ipotesi, gerarchia

### 1.1 Domanda
Da `tesi/DOMANDA_DI_RICERCA.md` [V], per la scala urbana: un'assegnazione con scelta, riserve e raccomandazione spiegabile serve i nuclei abitativi meglio dei metodi esistenti? A quali condizioni la mediazione non diventa un decisore nascosto?
Tutte le ipotesi sono **affermazioni di meccanismo** su istanze simulate. Unità di inferenza: l'istanza (replica). Nessun risultato è una stima delle preferenze dei milanesi (Base P v1, limite 9 [V]).

### 1.2 Fonti delle ipotesi
- H-K1…H-K4: `tesi/CONFRONTO_APPROCCI_ALLOCAZIONE.md` §4.3 [V].
- H-D (decompressione) e H-S (scrematura): `secondo_cervello/ricerche/milano_dati/05_fasce_e_strumenti_abitativi.md` §4 (lì H1 e H2) [V]. Qui se ne testa solo l'**analogo di meccanismo**. La parte sul mondo reale (domanda SAP, graduatorie) resta [L]: i dati delle graduatorie di Milano per fascia ISEE non sono disponibili (nota 05 §5.2) [V nel file].

### 1.3 Gerarchia (decisioni 1 e 3 di Dennis)
- **Primaria (una sola):** H-K1a, B6 contro B2 sul rango medio vero. Livello α = 0,05, senza correzione.
- **Secondarie (famiglia con correzione di Holm):** H-K1b (B6 contro B1), H-K1c (B6 contro B5), H-K1d (invidia B6 contro B5), H-K2, H-K3, H-D, H-S. H-D e H-S sono **condizionate al reddito non validato** e si riportano con S9 e S10.
- **Validità della misura:** H-K4a.
- **Esplorative:** multiverso (§5.6), tenuta, manipolazione, esposizione, influenza.
- Le ipotesi composte (più condizioni) passano solo se passano **tutte** le condizioni. È un test di intersezione-unione: non serve un'ulteriore correzione [I].

### 1.4 Ipotesi

Notazione: $\Delta^{(r)}_{b,b'}=M(\mu^{(r)}_b)-M(\mu^{(r)}_{b'})$, differenza appaiata della metrica $M$ sulla replica $r$. Regola di robustezza (§4.1): passa solo su G1 **e** G2, popolazione base **e** S5.

**H-K1a (primaria) — la scelta contro l'allocazione dall'alto.**
- Enunciato: B6 dà un rango medio vero migliore di B2.
- Previsione: $\Delta\bar r_{B6,B2}<0$.
- Passa se: l'IC 95% di $\Delta\bar r_{B6,B2}$ sta tutto sotto −0,05 **e** $d=\overline{\Delta}/\mathrm{sd}(\Delta)\le -0,2$.
- Smentita se non passa. Lettura (CONFRONTO §4.3): l'argomento bottom up va riformulato.
- Avvertenza [I]: B6 usa pesi personali, B2 pesi aggregati. Su G1 (pesi dichiarati = veri) B6 vince quasi per costruzione. Il contrasto informativo è su G2: per questo la regola di robustezza chiede entrambi.

**H-K1b.** B6 contro B1 sul rango: stessa soglia di H-K1a.

**H-K1c.** B6 contro B5 sul rango: stessa soglia. Se non passa, la raccomandazione si toglie (CONFRONTO §4.3). Il risultato dipende dal modello di attenzione (§5.3): si legge insieme alla sensibilità su $m$. Con $m=L$ (ognuno considera tutti i lotti) ci si attende che **non** passi [I].

**H-K1d.** Invidia giustificata vera, non inferiorità: il limite superiore dell'IC di $J_{B6}-J_{B5}$ è ≤ +0,01.

**H-K2 — raggruppare per luogo dà mix senza costo sproporzionato.**
- Confronto con B3 **con le stesse riserve** di B6 (B3-R; decisione 9).
- Passa se: il limite inferiore dell'IC di $\tilde D_{B6}-\tilde D_{B3R}$ è ≥ +0,10 **e** il limite superiore dell'IC di $\bar r_{B6}-\bar r_{B3R}$ è ≤ +0,05.
- B3 senza riserve (B3-0) si riporta come riferimento, senza test.

**H-K3 — senza veto si escludono meno nuclei per categoria.**
- Passa se: per ogni categoria testabile (T6) il limite superiore dell'IC di $X_c^{B6}-X_c^{B4}$ è < 0 **e** il limite superiore dell'IC di $V_{B6}-V_{B4}$ è ≤ 0.
- Con κ > 1 il totale degli esclusi è quasi fisso: contano **chi** è escluso e i posti lasciati vuoti [I].

**H-K4a — la metrica di influenza funziona (validità della misura).**
- Nei nuclei simulati si inietta una spinta nota $\gamma$ verso i lotti proposti (§5.3).
- Passa se: per $\gamma\in\{0;\,0,1;\,0,3\}$, $|\hat\gamma-\gamma|\le 0,05$ (media sulle repliche, IC 95% dentro ±0,05).
- Se non passa, la metrica $I_{\mathrm{exc}}$ non si porta in F2.
- **H-K4b** (influenza sostanziale con persone) è rinviata a F2. Qui si fissa solo l'obbligo di riportare sempre $a_{\mathrm{sys}}$, $a_{\mathrm{plac}}$ e $I_{\mathrm{exc}}$.

**H-D — decompressione (analogo di meccanismo; secondaria, condizionata).**
- Popolazione: soli non studenti (T1). Banda C = ISEE proxy 10.000–16.000; banda D = flag 14–16k ⊂ C.
- Tre condizioni, tutte necessarie:
  1. quota di assegnati della banda C in B6 − quota della banda C nella parte non studentesca di T\*: limite inferiore dell'IC ≥ 0 (test d'implementazione della riserva C);
  2. $S_{\mathrm{coop}}$ della banda C in B6 ≥ 0,50 in almeno una delle tre regioni di $c^*$ (stima puntuale, IC riportato);
  3. quota di assegnati con ISEE ≤ 10k: B6 con riserva C − B6 senza riserva C ≥ −0,02 (limite inferiore dell'IC; celle R = 200 del §5.6).
- Previsione [I]: la 1 passa per costruzione; la 2 probabilmente **non** passa, perché il canone di pareggio con suolo gratuito (130–172 €/m²/anno a 60 anni [V, VERSIONE E v2]) supera il 30% del netto della banda C. Sarebbe un risultato: la decompressione richiede un contributo esterno al canone.
- Gli studenti spiazzano la banda C: ricevono la loro riserva (DD-3). Si riporta la quota della capacità andata agli studenti.

**H-S — scrematura (secondaria, condizionata).**
- Nessun braccio "operatore" (decisione 10). H-S controlla che B6 non scremi rispetto alla lotteria B0.
- Passa se: il limite superiore dell'IC di $S_{\mathrm{cr}}(B6)-S_{\mathrm{cr}}(B0)$ è ≤ 0,05 **e** quota di assegnati di B6 sotto ISEE 16k ≥ quota in T\* (non studenti) − 0,02 (limite inferiore dell'IC).
- Calcolata sui soli non studenti (T1). Accanto: rapporto quota studenti assegnati / quota studenti in T\*. Un metodo può "scremare" verso gli studenti senza che l'indice ISEE lo veda [I].

---

## 2. Popolazioni

### 2.1 Bacino (chi entra nel meccanismo) — decisione 2
**Tutti i richiedenti della Base P v4**: 343.108 nuclei (253.063 residenti, 31.045 nuovi arrivi, 59.000 studenti fuori sede) [V, calcolo su `tabelle/richiedenti_base.csv.gz`]. Gli studenti sono il 17,2% del bacino.
Popolazione per categoria nel bacino [V, calcolo]: nessuna categoria 40,9%; giovani soli e nuovi arrivati 17,7%; studenti 17,2%; anziani soli 12,1%; famiglie con figli minorenni 11,7%; giovani coppie 0,39%.

### 2.2 Target T\* (dove si misurano le metriche)
- Residenti e nuovi arrivi: canone di riferimento OMI > 30% del netto (`canone_mese > budget`). Sono 154.092, il 54,2% dei non studenti [V, calcolo].
- Studenti: secondo DD-1. Provvisorio: (b), gli idonei DSU, 17.714.
- **T\* provvisorio = 171.806 nuclei** [V, calcolo]. Con DD-1 (a): 213.092; con (c): 154.092.
- Variante obbligatoria: T\* con i canoni d'annuncio, calcolato con il codice della Base P (T8). Una mia stima approssimata è circa 242.700 non studenti [I]: non vale come numero.

Composizione di T\* per categoria [V, calcolo]:

| Categoria | DD-1 (a) | **DD-1 (b)** | DD-1 (c) |
|---|---|---|---|
| nessuna categoria | 35,5% | **44,0%** | 49,1% |
| giovani soli e nuovi arrivati | 14,1% | **17,5%** | 19,5% |
| famiglie con figli minorenni | 12,7% | **15,7%** | 17,5% |
| anziani soli | 9,8% | **12,1%** | 13,5% |
| studenti fuori sede | 27,7% | **10,3%** | 0 |
| giovani coppie | 0,32% | **0,40%** | 0,44% |

Bande ISEE dei non studenti in T\* [V, calcolo]: ≤10k 84.715; 10–16k (banda C) 34.721; 16–40k 33.011; >40k 1.645. Controllo: 33.011 + 1.645 = 34.656 = fascia grigia OMI della Base P [V].
Avvertenze: il reddito **non è validato**. La quota sotto 10k è probabilmente gonfiata: i nuclei di 2+ componenti sono sottostimati (60–74% del Nord-ovest, P4f [V]); tra le famiglie con minori il 42% sta sotto 10k [V, calcolo]. T\* non è una stima di Milano (`P_popolazione_v4/VERSIONE.md`).

### 2.3 Sottogruppi riportati sempre
Le sei categorie; le bande ISEE dei non studenti; la fascia grigia OMI e quella con gli annunci (soli non studenti, T3); studenti idonei e non idonei DSU.

### 2.4 Scarsità
Definizione: $\kappa_T = |T^*| / \text{capacità}$. È la "scarsità di base come da target" della decisione 4. Capacità dei lotti edificabili della Base L v7: 16.389 / 32.885 / 65.885 alloggi a FAR 0,5 / 1 / 2 [V, VERSIONE L v7]. La capacità dei lotti da riusare (colonna `cap_recupero`) non è sommata nel VERSIONE [L]: la calcola il preparatore e la riporta.

| T\* | nuclei | κ_T a FAR 0,5 | **κ_T a FAR 1** | κ_T a FAR 2 |
|---|---|---|---|---|
| DD-1 (a) | 213.092 | 13,0 | 6,48 | 3,23 |
| **DD-1 (b), provvisorio** | **171.806** | 10,5 | **5,22** | 2,61 |
| DD-1 (c) | 154.092 | 9,4 | 4,69 | 2,34 |
| tutto il bacino | 343.108 | 20,9 | 10,43 | 5,21 |

[V, calcolo, sui soli edificabili]
- **κ_T base = 5,22 (provvisorio, segue DD-1).** Il valore 4,7 della bozza era senza studenti.
- Multiverso (decisione 4, ora con la nuova definizione): κ_T ∈ {2; 4,7; 8,6; 10,4}. Sono **livelli di scarsità** e restano coerenti come valori. Significati: 4,7 = T\* senza studenti; 8,6 = richiedenti non studenti / capacità; 10,4 = tutto il bacino / capacità; 2 = scarsità moderata.
- Nell'istanza la capacità totale è $Q=\mathrm{round}(|T^*_{\mathrm{ist}}|/\kappa_T)$. Il rapporto bacino/capacità che ne segue è circa $10,4\cdot(5,22/\kappa_T)$ [I].

### 2.5 Popolazioni da far girare (obblighi Base P)
Ogni popolazione si rigenera con `P_popolazione_v4/run.py` congelato (seme 20261122) e con lo scenario indicato [V, chiavi `SCENARI` r. 36–41]:
- **base** e **S5** (`S5_conviventi`): obbligatorie in ogni cella principale.
- **S9** (`S9_q05`, `S9_q09`) e **S10** (`S10_s0`, `S10_s1`): obbligatorie per ogni risultato che dipende dal reddito.
- **S2** (`S2_stud50k`, `S2_stud90k`): per i risultati che dipendono dagli studenti (T5).
- **S3** (`S3_annunci`): per T\* e fasce con i canoni d'annuncio.

---

## 3. Metriche

Tutte calcolate dal **valutatore** su utilità **vere** che i metodi non vedono (nota 08 D3 [V]).

### 3.0 Collegamento dei generatori ai lotti reali

**Cosa c'è nel codice congelato** [V, `run.py` r. 481–500]. `generatori(t, seme)` restituisce, per i nuclei in ordine:
- G1: $W1$, $A1$, $L1$;
- G2: `tipo2`, $W2$, `dich2`, `strat2`;
- G3: $W3$, $A3$, $L3$, `S01`, `S03`.

Le utilità $U1$ e $U2$ sono calcolate su 50 lotti sintetici con $U=W\cdot x$: $\alpha$ e $\lambda$ non entrano. Criteri: 0 = vicinanza alle ancore (peso doppio in G1 per famiglie con minori e anziani soli), 1 = budget, 4 = criterio del punto ideale della minoranza polarizzata [V, commenti].

**Parametri di G2 non restituiti.** `kd` (criterio dominante dei lessicografici), `xs` (punto ideale dei polarizzati) e `thr` (soglia sulle ancore) non sono nel dizionario restituito. Il preparatore li ricostruisce **rieseguendo la stessa sequenza di estrazioni** di `g2`, con `n_lotti = 50` per tenere identico il flusso, e li salva. La Base P non si modifica. Il rumore dei tipi "rumore" (una matrice nuclei × 50 lotti) non si trasferisce ai lotti reali: si estrae di nuovo dal flusso [3] della replica (§5.5).

**Criteri del lotto (decisione 5)** [H]. Normalizzazione dei criteri 2–4: rango percentile (funzione di ripartizione empirica) sul bacino dei lotti (§6), fissa per tutte le repliche.

| j | Criterio | Definizione di $\tilde x$ | Da dove |
|---|---|---|---|
| 0 | vicinanza alle ancore | $\tilde x_{i\ell0}=1-\min\big(1,\ \bar t_i(\ell)/90\ \text{min}\big)$; $\bar t_i(\ell)$ = media dei tempi dal lotto alle ancore del nucleo (lavoro, scuola ricalcolata rispetto al lotto, università, cura) | A2 (#22); ancore Base P |
| 1 | sostenibilità | $\tilde x_{i\ell1}=\min\big(1,\max(0,(B_i-c_{i\ell})/B_i)\big)$, il margine che resta (0 se sopra il budget) | A3 (#23); Base P |
| 2 | verde | rango percentile di `nil_indice_verde` del NIL del lotto | Base L [V colonna] |
| 3 | servizi di prossimità | rango percentile, invertito, del tempo medio a piedi verso nido, infanzia, primaria, secondaria di I grado e medico di base più vicini al lotto | A2 |
| 4 | densità del contesto | rango percentile di nuclei residenti nel NIL (Base P, tutti gli 881.980 nuclei) / superficie del NIL | Base P; confini NIL [L: corrispondenza tra `nil_id` della Base L e `nil` della Base P da verificare] |

Ancore di scuola ricalcolate rispetto al lotto: il servizio dello stesso livello più vicino al lotto (decisione 5).

**Utilità vera, G1 e G3** [H; forma del CONFRONTO §2, divisa per non contare due volte tempo e costo]:
$$u^{\mathrm{vera}}_{i\ell}=\sum_{j=0}^{4}w_{ij}\,\tilde x_{i\ell j}\;-\;\alpha_i\,\frac{\max\big(0,\ \bar t_i(\ell)-45\big)}{45}\;-\;\lambda_i\,\frac{\max\big(0,\ c_{i\ell}-B_i\big)}{B_i}$$
con $(w,\alpha,\lambda)=(W1,A1,L1)$ per G1 e $(W3,A3,L3)$ per G3. Il criterio 0 premia la vicinanza; il termine $\alpha$ penalizza solo i tempi oltre 45 minuti [H]. Il criterio 1 premia il margine; il termine $\lambda$ penalizza solo lo sforamento.

**Utilità vera, G2** (stesse forme del codice congelato, applicate a $\tilde x$ reali). $U=W2\cdot\tilde x$, poi per tipo:
- lessicografici: $10\lfloor 3\tilde x_{kd}\rfloor+\tilde x_1$;
- omofili: $0,3\,U+0,7\,s_{c(i)}(\ell;\mu)$, dove $s_{c(i)}(\ell;\mu)$ = quota della categoria di $i$ fra gli assegnati al lotto in $\mu$. È calcolata **dopo l'assegnazione** dal valutatore; il meccanismo non la vede. Per il simulatore dei nuclei (§5.2), che decide prima dell'esito, si usa la quota della categoria nel bacino dell'istanza [H].
- polarizzati: $-|\tilde x_4-x_s|+0,01\,\tilde x_1$;
- soglia: $U-10\cdot\mathbb 1[\tilde x_0<thr]$;
- rumore: $U$ standardizzata per nucleo + $\mathcal N(0,1)$.

In tutti i tipi G2 si sottraggono i termini $\alpha$ e $\lambda$ con $\alpha_i=\lambda_i=1$ [H]: G2 non ha parametri propri per questi termini.

**Segnali visti dai metodi.** G1: $W1$ (pesi dichiarati = veri; caso favorevole, dichiarato). G2: `dich2` (rumore + 10% strategici) [V]. G3: `S01` (base), `S03` (sensibilità). Inoltre i dati amministrativi della Base P: categoria, ISEE proxy, budget, m², ancore.

**Costo** $c_{i\ell}=c^*\cdot m^2_i/12$ (€/mese). $c^*$ dalla Base E v2, formulazione F-c (suolo gratuito) [V, REPORT E v2 §4]:
- nuovo a 60 anni: 130 / 148 / 172 €/m²/anno (tarata / cubo / bandi deserti);
- recupero a 60 anni: 111 / 128 / 152, per i lotti da riusare.

Base: regione tarata. $m^2_i$ e $B_i$ dalla Base P (studenti: DD-2). Il costo non dipende dal lotto, salvo nuovo o recupero: la Base E **non** fa da vincolo di fattibilità per lotto [V, avvertenza E v2]. Confronto "developer": canone OMI della zona del lotto (`E_economia_v2/tabelle/lotti_omi.csv` [V nome]) × m².

**Priorità di riferimento** $\pi$ (per l'invidia, uguale per tutti i metodi): numero di lotteria $\ell_i\sim U(0,1)$ dal flusso [2] della replica; su un posto riservato alla categoria $c$ hanno precedenza i membri di $c$, poi la lotteria [H].

### 3.1 Rango medio normalizzato vero (↓)
$$\bar r(\mu)=\frac{1}{|A_\mu|}\sum_{i\in A_\mu}\frac{\operatorname{rank}^{\mathrm{vera}}_i(\mu(i))-1}{L-1},\qquad T_3(\mu)=\frac{1}{|A_\mu|}\sum_{i\in A_\mu}\mathbb 1\big[\operatorname{rank}^{\mathrm{vera}}_i(\mu(i))\le 3\big]$$
$A_\mu$ = assegnati di T\*. Per gli omofili il rango si calcola con le quote di $\mu$ (ogni lotto con la sua composizione finale). Versione con esclusi, riportata sempre (decisione 6): esclusi al rango $L+1$, normalizzato su $L$. Le ipotesi usano la prima.

### 3.2 Invidia giustificata vera (↓)
$$J(\mu)=\frac1N\Big|\Big\{i:\ \exists\,\ell,\ \exists\,k\in\mu^{-1}(\ell):\ u^{\mathrm{vera}}_{i\ell}>u^{\mathrm{vera}}_{i\mu(i)}\ \wedge\ i\ \pi_\ell\ k\Big\}\Big|$$
$i\ \pi_\ell\ k$: $i$ ha precedenza su $k$ per il posto (riservato o aperto) che $k$ occupa. Gli esclusi possono invidiare. Su preferenze **dichiarate**, B5 e B6 danno $J=0$ (test d'implementazione, §4.3).

### 3.3 Sostenibilità economica (↑)
$$S_{\mathrm{coop}}(\mu)=\frac{1}{|A_\mu|}\sum_{i\in A_\mu}\mathbb 1\big[c_{i\mu(i)}\le B_i\big],\qquad S_{\mathrm{dev}}\ \text{idem con il canone OMI del lotto}$$
Si calcola nelle tre regioni di $c^*$, sempre separata in studenti e non studenti (DD-2).

### 3.4 Diversità (↑)
$$D_\ell=1-\sum_k p_{k\ell}^2,\qquad \tilde D(\mu)=\frac{\sum_\ell n_\ell D_\ell}{\sum_\ell n_\ell}\Big/D_{\mathrm{pop}}$$
$k$ = le sei categorie; separatamente, le classi d'età del capofamiglia (<35, 35–64, ≥65, studente; T2). $D_{\mathrm{pop}}$ = Simpson del bacino dell'istanza. Si calcola sui lotti con $n_\ell\ge 2$.

### 3.5 Esposizione (→ 0)
$$E(\mu)=\operatorname{corr}_{i\in A_\mu\setminus\mathrm{stud}}\Big(y_i,\ \bar y_{\mu(i),-i}\Big)$$
$y_i$ = rango del netto equivalente (scala ISEE della Base P) tra i non studenti del bacino. Sui soli non studenti (T1).

### 3.6 Guadagno dalla manipolazione (↓)
$$G_i=\max_{d\in\mathcal D}\ u^{\mathrm{vera}}_{i\,\mu^{d}(i)}-u^{\mathrm{vera}}_{i\,\mu(i)}$$
L'utilità è standardizzata per nucleo. $\mu^d$ = esito quando devia solo $i$.
$\mathcal D$ [H]:
1. raddoppiare il peso dichiarato del criterio preferito;
2. troncare la lista a 3;
3. scambiare i primi due;
4. in B6, rifiutare nel feedback tutte le proposte tranne il lotto preferito.

Campione: $n_G=20$ nuclei per replica, su 100 repliche della cella principale [H]. Si riportano $\bar G$ e la quota con $G_i>0$.

### 3.7 Esclusi (→ 1; ↓)
$$X_c(\mu)=\frac{|\{i\in T^*_c:\ i\notin A_\mu\}|\,/\,|T^*_c|}{|\{i\in T^*:\ i\notin A_\mu\}|\,/\,|T^*|},\qquad V(\mu)=1-\frac{\sum_\ell|\mu^{-1}(\ell)|}{\sum_\ell q_\ell}$$

### 3.8 Accettazione contro placebo (si riporta; solo B6)
$a_{\mathrm{sys}}=\Pr[\mu(i)\in K_i]$ in B6; $a_{\mathrm{plac}}=\Pr[\mu(i)\in K^{\mathrm{plac}}_i]$ in B6-placebo (K lotti casuali dal flusso [5]) (nota 09, M7 [V]).

### 3.9 Influenza eccedente (↓) e stima di γ
$$I_{\mathrm{exc}}=\Pr\Big[\mu(i)\in K_i\ \wedge\ \exists\,\ell\in C_i\setminus K_i:\ u^{\mathrm{vera}}_{i\ell}>u^{\mathrm{vera}}_{i\mu(i)}\ \wedge\ \ell\ \text{ottenibile da } i\Big]$$
$$O=\Pr\Big[\exists\,\ell\in C_i\setminus K_i \text{ ottenibile},\ u^{\mathrm{vera}}_{i\ell}>\max_{k\in K_i}u^{\mathrm{vera}}_{ik}\Big],\qquad \hat\gamma=I_{\mathrm{exc}}/O$$
"Ottenibile": la priorità di $i$ su $\ell$ supera la soglia d'ingresso finale di $\ell$ (la priorità più bassa ammessa sul tipo di posto di $i$), oppure $\ell$ ha posti vuoti. Con priorità fisse e accettazione differita è un'approssimazione [I].

### 3.10 Scrematura (↓)
$$S_{\mathrm{cr}}(\mu)=\tfrac12\sum_{b}\Big|\frac{n^{A}_b}{|A_\mu\setminus\mathrm{stud}|}-\frac{n^{T^*}_b}{|T^*\setminus\mathrm{stud}|}\Big|$$
Bande ISEE $b$: ≤10k, 10–16k, 16–40k, >40k. Più: quota di assegnati sotto ISEE 16k e rapporto quota studenti assegnati / quota studenti in T\*.

### 3.11 Tenuta (↑, descrittiva; decisione 15)
$\mathrm{Ten}(\mu)=1-\Pr[\text{esce}_i\mid i\in A_\mu]$. Regola di uscita [H]: il nucleo esce se (a) $c_{i\mu(i)}>1,1\,B_i$; oppure (b) il rango vero è nell'ultimo quarto; oppure (c) è omofilo e la quota della sua categoria sul lotto è sotto 0,2. In simulazione ripete le regole che scriviamo [I]: nessun test.

### 3.12 Riepilogo

| Metrica | Unità | Verso | Basi | Reddito non validato |
|---|---|---|---|---|
| $\bar r$, $T_3$ | frazione, quota | ↓, ↑ | P, L, A2, A3, E | sì, tramite $\lambda$ e criterio 1 |
| $J$ | quota | ↓ | P, L | debolmente |
| $S_{\mathrm{coop}}$, $S_{\mathrm{dev}}$ | quota | ↑ | E, P | **sì** |
| $\tilde D$ | rapporto | ↑ | P | no |
| $E$ | correlazione | → 0 | P | **sì** |
| $\bar G$ | utilità standardizzata | ↓ | P | sì |
| $X_c$, $V$ | rapporto, quota | → 1, ↓ | P, L | sì, tramite T\* |
| $a_{\mathrm{sys}}$, $a_{\mathrm{plac}}$, $I_{\mathrm{exc}}$, $\hat\gamma$ | quota | si riporta; ↓ | A4, P | no |
| $S_{\mathrm{cr}}$ | quota | ↓ | P | **sì** |
| Ten | quota | ↑ | P, E | sì |

---

## 4. Soglie e statistica

### 4.1 Regole comuni
- Confronti appaiati sulla stessa replica.
- Stima: differenza media con IC 95% bootstrap percentile, 10.000 ricampionamenti delle repliche, seme del bootstrap = seme principale + 1 [H]. Controllo: Wilcoxon a ranghi con segno.
- $d$ = media / deviazione standard delle differenze appaiate.
- Secondarie: Holm sulla famiglia del §1.3. Un'ipotesi composta entra nella famiglia con il p-value più grande tra le sue condizioni.
- "Passa" vuol dire che l'IC sta tutto oltre la soglia sostanziale, non solo oltre 0 (nota 08 §3.4 [V]).
- **Robustezza**: passa solo se passa in tutte e quattro le celle principali (G1 e G2 × base e S5). Se passa in una parte sola: "dipendente dal generatore" o "dipendente dalla popolazione".
- Per H-D e H-S: l'esito si riporta per base, S9 e S10. Si dice "regge" solo se il segno è lo stesso in tutte.

### 4.2 Soglie (decisioni 3–17; tutte [H])

| Ipotesi | Condizione per "passa" | Sensibilità riportata |
|---|---|---|
| H-K1a, b, c | IC di $\Delta\bar r$ tutto sotto −0,05 **e** $d\le-0,2$ | −0,02; −0,10 |
| H-K1d | limite superiore dell'IC di $J_{B6}-J_{B5}$ ≤ +0,01 | +0,005; +0,02 |
| H-K2 | limite inferiore dell'IC di $\Delta\tilde D_{B6,B3R}$ ≥ +0,10 **e** limite superiore di $\Delta\bar r_{B6,B3R}$ ≤ +0,05 | +0,05; +0,20 |
| H-K3 | per ogni categoria testabile, limite superiore di $\Delta X_c$ < 0; limite superiore di $\Delta V$ ≤ 0 | −0,1 |
| H-K4a | $\lvert\hat\gamma-\gamma\rvert\le0,05$ per γ ∈ {0; 0,1; 0,3} | 0,02; 0,10 |
| H-D | le tre condizioni del §1.4 | $S_{\mathrm{coop}}$ 0,25 e 0,75; accesso ≤10k −0,05 |
| H-S | limite superiore di $\Delta S_{\mathrm{cr}}$ ≤ 0,05 **e** quota sotto 16k ≥ quota in T\* − 0,02 | 0,02 e 0,10; 0 e −0,05 |
| (riportata) | $\bar G_{B6}-\bar G_{B5}\le 0,05$ deviazioni standard | — |

### 4.3 Test d'implementazione (se uno fallisce: arresto, §8)
1. $J=0$ su preferenze **dichiarate** per B5 e B6.
2. Capacità mai superata. Riserve rispettate (posti riservati occupati solo dalla categoria, o liberati secondo la regola).
3. Stesso esito rieseguendo con lo stesso seme.
4. Su 20 istanze piccole ($L=5$, $N=30$), l'accettazione differita di B5 coincide con un'implementazione di riferimento scritta dal preparatore.
5. Independent Markets: se ogni votante mette tutto il peso su un solo criterio, l'esito dà a ogni criterio la quota dei votanti che l'hanno scelto. È la proprietà di proporzionalità (nota 03 [L, definizione da verificare]). Se non regge, l'implementazione è sbagliata.
6. Il valutatore, su esiti finti costruiti a mano, restituisce i valori attesi per ogni metrica.

---

## 5. Disegno

### 5.1 Metodi (CONFRONTO §4.1 [V]; regole minime vincolanti)
Ogni agente di metodo scrive i dettagli d'implementazione nel proprio README **prima** di eseguire, dentro queste regole.

- **B0 lotteria** (T7): nuclei in ordine di lotteria; ognuno riceve un lotto con posti liberi estratto a caso, finché c'è capacità. Ignora le preferenze.
- **B1 graduatoria** [H]:
  - punteggio = $[(16.000-\mathrm{ISEE})/16.000\times4]+2$, la formula ISBAR (nota 05 §0 [V]), qui **estesa** senza troncamento sopra i 16k (diventa negativa) [H];
  - più 10 punti per ciascuna condizione: anziano solo ≥ 65; nucleo con minori; monogenitore [H: la nota 05 dà 8–13 punti per condizione, non i valori singoli];
  - studenti: DD-4;
  - in ordine di punteggio (spareggio con la lotteria), ognuno prende il primo lotto libero della propria lista;
  - nessuna riserva.
- **B2 ottimizzazione dall'alto** [H]: programma di assegnazione che massimizza $\sum_{i,\ell}x_{i\ell}\,\hat u_{i\ell}$ con $\hat u_{i\ell}=\bar w\cdot\tilde x_{i\ell}$, dove $\bar w$ sono i pesi comuni aggregati con Independent Markets (§5.7) e $\tilde x_{i\ell}$ usa i dati amministrativi del nucleo. Vincoli:
  - $\sum_\ell x_{i\ell}\le1$;
  - $\sum_i x_{i\ell}\le q_\ell$;
  - riserve uguali a B5 e B6;
  - capacità riempita al massimo.

  Nessun rifiuto. È un problema di trasporto: si risolve con programmazione lineare.
- **B3 cluster per somiglianza** [H]: k-medie sui pesi dichiarati, con $k=L$. I gruppi, in ordine di lotteria del primo membro, scelgono il lotto con la massima utilità dichiarata media tra quelli con posti. Chi non entra passa al gruppo successivo. Due varianti: B3-R (stesse riserve di B6) e B3-0 (senza).
- **B4 consenso all'ingresso** [H]:
  - si formano gruppi lotto per lotto, in ordine di lotteria;
  - un nucleo entra solo se nessun membro pone il veto;
  - il veto lo decide il simulatore dei nuclei: un omofilo vieta se l'ingresso abbassa la quota della propria categoria sotto 0,5; gli altri vietano se la distanza $\ell_1$ tra i pesi dichiarati supera il 75° percentile delle distanze nel bacino dell'istanza;
  - chi viene rifiutato prova il lotto successivo della propria lista;
  - si registra quante volte non si raggiunge una partizione stabile.
- **B5 accettazione differita con riserve**: propongono i nuclei; le liste vengono dal simulatore (§5.3); priorità = riserve + lotteria (§3.0).
- **B6 proposta della tesi**:
  - A4 propone K = 5 lotti;
  - due giri di feedback: il simulatore accetta o rifiuta ogni proposta con probabilità $\sigma(5\,(u^{\mathrm{vera}}_{i\ell}-\mathrm{med}_{C_i}u^{\mathrm{vera}}))$ su utilità standardizzate [H];
  - B6 aggiorna i pesi personali con un passo di gradiente logistico sulle coppie accettato ≻ rifiutato, passo 0,1 [H];
  - poi lista dal simulatore e accettazione differita come B5.
- **B6-placebo**: B6 con K lotti casuali. Lo esegue lo stesso agente di B6.

Se il tempo stringe si taglia prima B4, mai B0, B2, B5 (CONFRONTO §4.4 [V]).

### 5.2 Ruoli, indipendenza, sigillo
1. **Preparatore delle istanze** (un agente che non esegue metodi). Per ogni cella e replica produce:
   - (a) **istanza pubblica**: lotti con $\tilde x$ dei criteri 2–4, capacità, riserve per lotto; nuclei con segnali, dati amministrativi, ancore, numero di lotteria;
   - (b) **file dei veri**: parametri veri e matrici di utilità vera, con SHA-256 scritto prima di ogni uso (come G3 nella Base P [V]);
   - (c) **simulatore dei nuclei** (`nuclei_sim.py`, congelato con hash): l'unico modo per ottenere i comportamenti che dipendono dal vero. Restituisce liste, risposte al feedback, veti e deviazioni strategiche; non restituisce utilità.
2. **Agenti dei metodi**: uno per metodo. Leggono solo le basi congelate, `esperimenti/prereg/`, l'istanza pubblica e l'interfaccia del simulatore. Non leggono le cartelle degli altri metodi né i loro esiti. Uscita: `esito_sigillato.parquet` (replica, nucleo, lotto, tipo di posto) + SHA-256 in `SIGILLO.txt`.
3. **Valutatore**: lo script delle metriche si scrive, si testa su esiti finti (§4.3 punto 6) e si congela con hash **prima** che esista un esito vero (nota 08 §3.6 [V]).
4. **Confronto cieco**:
   - il coordinatore rinomina gli esiti con codici casuali (chiave in busta sigillata, con hash);
   - l'agente del confronto (revisore-metodologico in quel ruolo; PROTOCOLLO) calcola le metriche e scrive i risultati e la §5 del report **prima** di ricevere la chiave;
   - la cecità è parziale: B0 e B4 si riconoscono dall'esito [I]. Va dichiarato.

**Limite: seme e codice sono visibili** [I]. Il seme (20261122) e il codice dei generatori della Base P stanno nel repo; il seme di questa pre-registrazione ci starà dopo il commit. Un agente di metodo potrebbe quindi ricalcolare le utilità vere, o leggere il file dei veri o l'interno del simulatore. La separazione è **procedurale, non tecnica**. Mitigazioni:
- divieto scritto nel prompt di ogni agente di metodo;
- l'agente del confronto controlla il codice di ogni metodo: nessuna importazione di `P_popolazione_v4/run.py` o del simulatore oltre la sua interfaccia, nessuna lettura dei file dei veri o della cache della Base P;
- si registrano i file letti da ogni agente, se l'ambiente lo permette.

Va scritto nei limiti del report.

### 5.3 Modello di comportamento dei nuclei (decisione 7) [H]
- **Insieme considerato $C_i$.** In B0, B1, B5: $m=5$ lotti casuali più i $m'=5$ migliori secondo un'autovalutazione rumorosa su tutti i lotti ($u^{\mathrm{vera}}$ standardizzata + $\mathcal N(0;\,0{,}3^2)$). In B6: i K = 5 proposti più $m=5$ casuali.
- **Lista inviata**: i primi $k_{\max}=10$ di $C_i$ secondo l'autovalutazione rumorosa (un'estrazione di rumore per nucleo e replica, uguale in tutti i metodi).
- **Spinta γ** (solo per H-K4a; 0 altrove): con probabilità γ il nucleo mette in testa alla lista il migliore dei proposti, se non lo è già.
- **Sensibilità**: $m\in\{0;5;L\}$. Con $m=L$ ognuno considera tutti i lotti e B6 non dovrebbe battere B5 [I].

### 5.4 Dimensione dell'istanza (DD-5)
Provvisorio: $L=40$ lotti estratti senza reinserimento dal bacino dei lotti (§6); $N=8.000$ nuclei estratti senza reinserimento dal bacino dei nuclei. Capacità:
- $q_\ell$ proporzionale a `cap_far1` (edificabili) o a `cap_recupero` (da riusare);
- riscalata a $Q=\mathrm{round}(|T^*_{\mathrm{ist}}|/\kappa_T)$;
- intera con il metodo dei resti maggiori (Hamilton) e minimo 1.

Riserve per lotto: quote del §5.7 × $q_\ell$, rese intere con Hamilton. Le categorie piccole hanno spesso 0 posti riservati su un lotto: è un limite.
**Prova dei tempi** prima del commit, con utilità finte: tutti i metodi sulla cella principale, una replica. Se B2 o B4 non stanno sotto un tempo fissato dal coordinatore, si passa a $L=20$, $N=4.000$ **per tutti**. Mai un'istanza diversa per un solo metodo.

### 5.5 Repliche e semi (decisione 14)
- $R=500$ nelle celle principali; $R=200$ nelle celle di sensibilità (le prime 200 repliche, stesse istanze). Numerosità [I, calcolo]: per un confronto appaiato con $d=0,2$, α = 0,05 e potenza 0,8 servono 196 repliche; con Holm su 8 contrasti, nel caso peggiore, 320. 500 dà margine.
- **Seme principale: 20261128** [H]. `ss = numpy.random.SeedSequence(20261128).spawn(500)`. Per la replica $r$: `ss[r].spawn(6)`, con i flussi:
  - [0] campione dei lotti;
  - [1] campione dei nuclei;
  - [2] lotteria;
  - [3] rumore di G2 sui lotti reali e autovalutazione;
  - [4] insiemi considerati;
  - [5] K del placebo e risposte casuali del feedback.
- Lo stesso indice di replica dà la stessa istanza in tutte le celle con la stessa popolazione.
- La casualità interna di ogni metodo: `SeedSequence([20261128, r, indice_metodo])`, con indice 0–6 per B0–B6, 7 per B6-placebo, 8 per B3-0.
- La popolazione: Base P con il suo seme 20261122 e lo scenario della cella [V].

### 5.6 Celle
**Principali** (R = 500): {base, S5} × {G1, G2}; κ_T base; FAR 1; $c^*$ tarata; $m=5$; riserve proporzionali; Independent Markets; bacino completo dei lotti.
**Sensibilità** (R = 200, un fattore per volta, popolazione base, G2; e G1 dove indicato):
- reddito: S9 (`q05`, `q09`), S10 (`s0`, `s1`) — su G1 e G2;
- studenti: S2 (50k, 90k); DD-1 (a) e (c);
- canoni: S3 (T\* e fasce con gli annunci);
- scarsità: κ_T ∈ {2; 4,7; 8,6; 10,4};
- capacità: FAR 0,5 e 2;
- costo: $c^*$ cubo e bandi deserti;
- attenzione: $m\in\{0;L\}$;
- riserve: votate (Independent Markets sui segnali) con minimo di livello 0; fisse [H: 10% per ciascuna delle cinque categorie]; ordine riservati prima contro aperti prima; senza riserva C (per H-D);
- pesi comuni: media aritmetica; mediana per coordinata normalizzata;
- lotti: senza AdP (`gruppo_ambito`); senza lotti da riusare; con le GFU (scenario, marcato "non validato");
- G3 con `S01` e `S03` (recupero dei parametri);
- H-K4a: γ ∈ {0,1; 0,3} (solo B6).

Si riporta la distribuzione degli esiti sulla griglia, non il punto migliore (nota 08 D6 [V]).

### 5.7 Aggregazione di criteri e riserve (regole di livello 1; decisioni 12–13)
Il livello 1 della costituzione minima comprende il catalogo dei criteri, le riserve e la scelta della regola dentro l'insieme ammesso (nota 09 §2.1 [V]).
- **Pesi comuni** (servono a B2 e alla variante "riserve votate"). Formato: bilancio a 100 punti sui 5 criteri. Regola: **Independent Markets**, un moving phantom (Freeman et al. 2021: a prova di manipolazione e proporzionale [V abstract, nota 03]). La forma dei fantasmi va verificata sul testo prima di implementarla [L]; la verifica è il test 5 del §4.3. **Si sacrifica l'efficienza di Pareto** (nella classe, solo la regola utilitaria lo è [V abstract]).
- **Catalogo dei criteri**: nel confronto è fisso (5 criteri). Per cicli futuri e F2: approvazione con Method of Equal Shares (definizione letta sul PDF [V, nota 03]); si sacrificano la strategyproofness [L] e a volte il criterio più popolare [S, Aarau].
- **Riserve** (B2, B3-R, B5, B6):
  - quota della categoria $c$ = quota di $c$ in T\* (§2.2) per famiglie con minori, anziani soli, giovani coppie, giovani soli e nuovi arrivati, studenti (DD-3); "nessuna categoria" = posti aperti;
  - **riserva C** (banda ISEE 10–16k) = quota della banda C in T\*. Si sovrappone alle categorie: un nucleo occupa un solo posto riservato, quello della riserva più piccola ancora libera [H];
  - ordine di elaborazione: prima i posti riservati, poi gli aperti [H]. L'ordine è un peso nascosto (nota 08 D6, da nota 02 [I]): l'inverso va nel multiverso;
  - minimo di livello 0: 50% della quota proporzionale per ciascuna delle cinque categorie [H, DD-3]. Vincola solo le riserve votate.

**Teoremi di impossibilità e cosa si sacrifica**

| Risultato | Marca | Conseguenza qui |
|---|---|---|
| Arrow | via Conitzer et al. 2024 §2.5 [V]; forma standard [L] | la regola dei pesi è una scelta pubblicata, non neutra |
| Gibbard–Satterthwaite | [L] | strategyproofness solo nel formato a bilancio ℓ1 |
| Moving phantom: Pareto e proporzionalità insieme no | [V abstract] | si sceglie la proporzionalità |
| List–Pettit | [L] | si vota sulle soglie (premesse), non sull'ammissibilità dei lotti |
| Matching: stabilità ed efficienza insieme no | [L] | B5/B6 stabili e non efficienti; B2 il contrario |
| Liste troncate e strategyproofness | [L] | $\bar G$ si misura anche per B5/B6 |
| Complementarità: la stabilità può mancare | Nguyen–Vohra 2018 [V record] | B4: si conta quante volte |
| 3+ tipi: la partizione individualmente stabile può non esistere | [V da nota 07; testo non letto] | B4 può fallire: si registra |
| Proporzionalità con costi | Peters et al. Teorema 1 [V, nota 03] | MES per il catalogo |

---

## 6. Obblighi ereditati dalle basi

**Base L v7** [V, VERSIONE]
- Bacino dei lotti: 216 edificabili + 167 da riusare, **meno E00170** (lago su oltre metà; decisione 16). Altri casi d'acqua senza un id noto [L].
- **Lotti GFU (50) fuori**; solo come scenario, marcato "non validato". Le aree di attivazione non sono lotti.
- Capacità come forbice (FAR 0,5 / 1 / 2).
- AdP (0,49) e riuso (0,55–0,59) deboli: celle di robustezza senza di loro (§5.6). Si dice se l'esito cambia.
- Le GFU non si mostrano mai come edificabili validate.

**Base E v2** [V, VERSIONE]
- **Mai vincolo di fattibilità per lotto in B0–B6.** Nessun metodo scarta un lotto per la Base E.
- $c^*$ sempre nelle tre regioni. Formulazioni ammesse: F-a, F-c, F-d, F-e, F-f; **F-b non ammessa**.
- Le quote sono quote della regione dei parametri, non probabilità; η senza fonte; errore di taratura non misurato.

**Base P v4** [V, VERSIONE]
- Due popolazioni, base e S5, in ogni cella principale.
- Due fasce grigie (OMI 34.656; annunci 117.608), sempre. Sono metriche sui soli non studenti (T3).
- S9 e S10 per ogni risultato che dipende dal reddito.
- Reddito **non validato**; le mediane non sono stime di Milano. H-D e H-S restano secondarie e condizionate finché non c'è una validazione del reddito sul target, pre-registrata con fonte cieca nuova.
- Target: la fetta maggioritaria per necessità (§2.2).
- G1 eredita le assunzioni del ricercatore; nessun risultato è una preferenza dei milanesi.

**Analisi a monte**, chiuse e congelate prima di B0–B6, ciascuna con report e revisione:

| Analisi | Consegna |
|---|---|
| A1 (#21) | rango percentile dei criteri 2–4 sul bacino dei lotti; classifiche SMAA per categoria (informative) |
| A2 (#22) | tempi dalle ancore ai lotti (GTFS e a piedi); tempi a piedi ai servizi; ancore di scuola rispetto al lotto |
| A3 (#23) | $c^*$ per lotto (nuovo o recupero, tre regioni) e canone OMI del lotto; nessun vincolo |
| A4 (#24) | la funzione di raccomandazione (K = 5 con spiegazione), sui soli segnali; deve passare i suoi test prima di B6 |

---

## 7. Che cosa si consegna
Report del confronto (`esperimenti/confronto/REPORT.md`, 8 punti del PROTOCOLLO) con:
- tabelle per cella e metodo;
- esito di ogni ipotesi rispetto alla soglia (passa / non passa / dipendente dal generatore / dipendente dalla popolazione);
- grafici del multiverso;
- limiti, tra cui il §5.2.

---

## 8. Regole di arresto
Ci si ferma, si apre un ticket di revisione e decide Dennis (PROTOCOLLO) se:
1. una delle scelte DD-1…DD-5 è ancora aperta al momento del congelamento;
2. A1–A4 non supera la propria soglia, o manca un ingrediente (per esempio i tempi di A2);
3. fallisce un test d'implementazione (§4.3);
4. un metodo non gira sull'istanza comune dopo il ripiego del §5.4;
5. il revisore segnala un difetto grave;
6. un controllo del §5.2 trova una violazione dell'indipendenza (quel metodo va rieseguito da un'altra istanza).

Se la primaria non passa si scrive "non passa": non si cambia metrica, soglia o cella. Il risultato è pubblicabile (CONFRONTO §4.3 [V]).

## 9. Validità, pilota, deviazioni
- Vale solo se il commit di questo file (con hash) precede ogni esecuzione di A1–A4 e B0–B6.
- Ammessi prima del commit: la prova dei tempi e il debug, **con utilità vere finte**. Nessuna metrica su utilità vere.
- Ogni cambiamento dopo il commit va in una sezione "Deviazioni" in coda a questo file (data; motivo; chi ha deciso; se prima o dopo aver visto esiti) e in `giornale/`. Una deviazione del coordinatore va marcata "non di Dennis".
- Le analisi aggiunte dopo aver visto gli esiti sono esplorative e marcate come tali.
- Le prove sono prove, non fonti: ogni risultato è una proprietà del sistema simulato.

## 10. Limiti noti prima di eseguire
- Le soglie e i parametri del comportamento ($m$, $k_{\max}$, $\sigma$, β del feedback, regole di veto e di uscita) sono [H] senza fonte. Decidono parte degli esiti di H-K1c, H-K3, H-K4a e della tenuta.
- Reddito non validato; studenti con un modello di reddito e budget diverso (DD-1, DD-2).
- Criterio 4 (densità): la corrispondenza tra i codici NIL della Base L e della Base P non è verificata [L].
- Capacità dei lotti da riusare non riportata nel VERSIONE della Base L [L].
- Risultati teorici marcati [L] non verificati sul testo in sessione.
- Separazione dal vero procedurale, non tecnica (§5.2).
- Cecità del confronto parziale.
