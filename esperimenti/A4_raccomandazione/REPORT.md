# A4 — Raccomandazione spiegabile dal vettore dei desideri (ticket #24)

Prova di laboratorio del 2026-11-28, eseguita dall'agente `econometrico-preferenze`; testo scritto nel file dal coordinatore.
- Pre-registrazione: `esecuzioni/00_preregistrazione.txt`, commit f2ad5bf (19:52:18Z), SHA-256 `5d7e658d…`.
- Registro: `esecuzioni/registro.txt`. Esito: `tabelle/A4_esito.json`, SHA-256 `e8e377d9…`. Log: `esecuzioni/log/run.log`.

Marche: [V] verificato in sessione; [S] fonte secondaria; [I] inferenza; [H] ipotesi o parametro scelto; [L] lacuna.

**Esito dei test pre-registrati: passa** (ma la revisione metodologica ferma prima di B6, §7). Passano tutti i 19 test (I1–I6, S1–S3, C1–C5, V1–V3, F1–F2) [V]. Il risultato vale **solo** sui 50 lotti sintetici, con un unico insieme di lotti (§6).

## 1. Ipotesi e soglia (fissate prima)
**Domanda (#24).** La funzione che, dai soli segnali, propone a ogni nucleo K lotti con spiegazione e teach-back dà proposte coerenti, stabili e comprensibili?

**Test e soglie** (pre-registrazione §4, tutte [H]):
- **I, implementazione**: casi costruiti a mano, al 100%.
- **S, spiegazione**: fedeltà con errore ≤ 1e-9; teach-back fedele in almeno il 99,9% dei casi, eccezioni spiegate da parità numeriche; certificato di stabilità senza violazioni.
- **C, coerenza**: permutazione dei lotti, rimozione di un lotto non proposto, monotonia, dominanza, identità su G1, tutte al 100%.
- **V, validità su verità nota**, con guadagno normalizzato g = (0,5 − r̄_K)/(0,5 − 0,0408): V1 G3 S01 g ≥ 0,5 sull'estremo inferiore dell'IC 95%; V2 G3 S03 g > 0 e g(S01) − g(S03) > 0; V3 G2 g > 0.
- **F, feedback in due giri**: F1 G3 S03, Δ = r̄(K⁽³⁾) − r̄(K⁽¹⁾) con estremo superiore < 0; F2 G1, Δ ≤ +0,02 sull'estremo superiore.

**Regola di arresto**: se un test fallisce, A4 non passa e B6 non parte.

**Cinque dettagli non fissati dal §5.1 della congiunta** [H], accettati dal coordinatore (non da Dennis) e vincolanti anche per B6: aggiornamento in blocco; segnali proiettati sul simplesso; α̂ = λ̂ = 1; spareggio all'indice di lotto più basso; ramo delle penalità provato su lotti costruiti a mano (`tesi/DECISIONI.md`; sezione Deviazioni della congiunta) [V].

## 2. Dati e fonti
- **Popolazione**: `P_popolazione_v4/tabelle/richiedenti_base.csv.gz`, 343.108 richiedenti; SHA-256 uguale a `VERSIONE.md` [V]. Si usa solo `categoria`, richiesta da `generatori()`.
- **Generatori**: `generatori(t, seme=20261122, n_lotti=50)` della Base P v4 congelata, chiamata una volta [V]. G1: `W1` segnale, `U1` verità; G2: `dich2` segnale, `U2` verità; G3: `S01` e `S03` segnali, `W3·Xl` verità [I: sui lotti sintetici non ci sono tempi né costi].
- **Non usati**: `prereg_pilota/`, `_cache/`, il seme S [V].
- **Debug visto prima dell'esecuzione completa**: una prova sui primi 3.000 nuclei (scratchpad) ha mostrato esiti prima dell'esecuzione completa; le soglie erano già congelate (registro, riga 3). Correzione dopo il debug: NaN nel teach-back quando un peso vale 1 (inf × 0), corretto in `a4.py` senza cambiare regole.

## 3. Metodo
Specifica completa nella pre-registrazione §2. In sintesi (`a4.py`, solo numpy):
- **Proiezione dei segnali**: $w=\max(s,0)/\sum\max(s,0)$; se la somma è 0, pesi uniformi.
- **Utilità** (forma del §3.0 della congiunta):
$$\hat u_{i\ell}=\sum_j w_{ij}\tilde x_{i\ell j}-\frac{\max(0,\bar t_{i\ell}-45)}{45}-\frac{\max(0,c_{i\ell}-B_i)}{B_i}$$
- **Proposta**: i primi K lotti per $\hat u$; a parità vince l'indice minore. Deterministica e senza memoria.
- **Spiegazione**: contributi per criterio e penalità; vantaggio sul lotto medio e ragione principale; certificato: la proposta non cambia se $\lVert w'-w\rVert_1<\text{gap}$, gap = $\hat u_{(K)}-\hat u_{(K+1)}$; teach-back: per ogni criterio $j$ il minimo $t$ di $w(t)=(1-t)w+te_j$ al quale entra un lotto nuovo,
$$t^*_j=\min_{p\in K,\,e\notin K,\,A>B}\frac{\hat u_p-\hat u_e}{A-B},\quad A=w\cdot(x_p-x_e),\ B=x_{pj}-x_{ej}.$$
- **Aggiornamento** (§5.1, in blocco): $w\leftarrow\Pi\big(w+0{,}1\sum_{(a,b)}(1-\sigma(w\cdot\Delta x))\Delta x\big)$, $\Delta x=x_a-x_b$, $\Pi$ porta a 0 i negativi e rinormalizza.
- **Simulatore dei test**: accetta con probabilità $\sigma(5(z-\mathrm{med}\,z))$, $z$ = utilità vera standardizzata sui 50 lotti.
- **Semi**: `SeedSequence([20261122, 24])`, flussi [0] feedback, [1] perturbazioni, [2] permutazioni.
- **IC**: 95% normale sulle medie per nucleo (n = 343.108).

## 4. Risultati
**I — implementazione** [V]: I1 stesso esito rieseguendo nella stessa esecuzione (hash in `A4_esito.json`); I2 spareggio ed estremi (K > L) corretti; I3 proiezione corretta; I4 penalità û = −0,3666667 e 0,4333333; I5 un solo passo (0,23446192; 0,19138452 ×4), in blocco (0,3; 0,15; 0,15; 0,2; 0,2), tutti accettati o tutti rifiutati → w invariato; I6 `a4.py` importa solo numpy e non apre file. Tutti passano.

**S e C — spiegazione e coerenza.**

| Segnale | S1 errore max | S2 casi (nucleo, j) | S2 quota fedele | S3 casi sotto il gap (s = 0,01 / 0,05) | S3 violazioni | C1–C4 violazioni | Parità esatte |
|---|---|---|---|---|---|---|---|
| W1 (G1) | 5,0e-16 | 1.711.422 | 1,000000 | 73.367 / 1.419 | 0 | 0 | 0 |
| dich2 (G2) | 5,6e-16 | 1.708.109 | 1,000000 | 83.031 / 2.858 | 0 | 0 | 0 |
| S01 (G3) | 5,6e-16 | 1.709.977 | 1,000000 | 85.181 / 2.972 | 0 | 0 | 0 |
| S03 (G3) | 5,6e-16 | 1.699.804 | 1,000000 | 98.499 / 6.580 | 0 | 0 | 0 |

C5: su G1 le proposte coincidono con i primi 5 lotti veri per tutti i nuclei.

**V — validità su verità nota, primo giro** (IC 95%):

| Segnale | r̄_5 | g K = 5 | g K = 3 | g K = 10 |
|---|---|---|---|---|
| W1 (G1) | 0,0408 | 1,000 | 1,000 | 1,000 |
| S01 (G3) | 0,0536 | **0,9721** [0,9720; 0,9722] | 0,983 | 0,954 |
| S03 (G3) | 0,1002 | **0,8707** [0,8702; 0,8712] | 0,915 | 0,805 |
| dich2 (G2) | 0,2887 | **0,4602** [0,4588; 0,4616] | 0,495 | 0,418 |

V2: g(S01) − g(S03) = 0,1014 [0,1009; 0,1020]. G2 per tipo (g, K = 5; solo riportato): lessicografici 0,657; omofili 0,186; **polarizzati −0,120** (sotto il casuale, come previsto [I]); soglia 0,827; rumore 0,749. Strategici 0,433, non strategici 0,463.

**F — feedback in due giri** (Δ = r̄(K⁽³⁾) − r̄(K⁽¹⁾); IC 95%):

| Segnale | r̄ giro 0 → 1 → 2 | Δ base | K⁽¹⁾ ∩ K⁽³⁾ | Δ passo 0,02 / 0,5 | Δ β 1 / 20 | Δ K 3 / 10 |
|---|---|---|---|---|---|---|
| W1 (G1) | 0,04082 → 0,04083 → 0,04085 | **+0,00003** [+0,00003; +0,00003] | 0,999 | +0,000006 / +0,00011 | +0,0056 / 0,0000 | +0,000003 / +0,0015 |
| S03 (G3) | 0,1002 → 0,0853 → 0,0805 | **−0,0197** [−0,0199; −0,0195] | 0,951 | −0,0085 / −0,0238 | −0,0215 / −0,0166 | −0,0092 / −0,0447 |
| S01 (G3) | 0,0536 → 0,0533 → 0,0532 | −0,00046 | 0,997 | −0,00025 / −0,00035 | **+0,0007** / −0,00013 | −0,0001 / −0,0026 |
| dich2 (G2) | 0,2887 → 0,2663 → 0,2555 | −0,0332 | 0,870 | −0,0125 / −0,0369 | −0,0218 / −0,0336 | −0,0172 / −0,0545 |

Con β = 20 su G1 Δ = 0 esatto: i 5 lotti proposti sono i veri primi 5, tutti accettati, nessun aggiornamento [I].

**Recupero dei parametri** (‖w − W‖₁ medio e coseno; giri 0 → 2 → 5 → 10 → 20; esplorativo oltre 2 giri): S03 0,707 → 0,654 → 0,633 → 0,615 → 0,596, coseno 0,786 → 0,835; S01 0,325 → 0,316, coseno 0,952 → 0,954; W1 0 → 0,007 (deriva), coseno 1 → 0,9995.

**Stabilità e comprensibilità** (solo riportate; W1, con S03 tra parentesi):
- Jaccard sotto perturbazione dei pesi s = 0,01 / 0,05 / 0,1: 0,960 / 0,838 / 0,732 (0,965 / 0,850 / 0,743).
- Gap mediano 0,0155; proposte fragili (gap < 0,01): 35,8% (35,4%).
- Teach-back, punti su 100 da spostare su un criterio per cambiare la proposta: quartili 3,9 / 9,1 / 17,9; criteri per cui nessun aumento cambia la proposta: 0,24%.
- Criteri che spiegano almeno l'80% del vantaggio sul lotto medio: 1 criterio 9,2%; 2 44,8%; 3 40,2%; 4 5,8% dei lotti proposti.
- Tempo per `proponi` + `teach_back` a 8.000 × 40 (dati finti): 0,17 s. Esecuzione completa: 2.631 s, finita alle 20:39:15Z.

## 5. Esito rispetto alla soglia
**Passa**: tutti i 19 test superano le soglie pre-registrate [V].
- **Coerenza** al 100%; contro il caso la qualità segue quella del segnale: G1 1,00 > S01 0,97 > S03 0,87 > G2 0,46. **Correzione dopo la revisione (G1):** il riferimento è troppo facile. Contro un controllo non personale (stessa proposta per tutti, pesi medi) A4 perde su G2 (−0,071) e su S03 (−0,052). Questi test **non mostrano** che la personalizzazione aggiunga valore; lo misura il braccio descrittivo B6-U del confronto (decisione di Dennis del 29/11).
- **Stabilità**: certificato senza eccezioni.
- C3, C4, C5, S1 e S3 sono veri per costruzione: sono controlli del codice, non prove di qualità; la soglia di F2 è molto larga (revisione M6).
- **Comprensibilità**: solo proxy; spiegazione fedele per costruzione, 2–3 criteri bastano per l'80% del vantaggio nella maggior parte dei casi. Con persone non misurata [L, F2].

## 6. Limiti
- **Un solo insieme di 50 lotti sintetici**, criteri astratti uguali per tutti i nuclei: IC condizionati a quell'insieme, strettissimi per n = 343.108; non misurano la variabilità tra insiemi di lotti [I].
- **Nulla dice sui lotti reali**, dove i criteri 0–1 dipendono dal nucleo e le penalità contano. Ramo delle penalità verificato solo sul caso a mano I4.
- **α̂ = λ̂ = 1 senza segnale** [H, L]: su G1 e G3 reali è una mis-specificazione.
- **Test su G1 tautologici.** Su G2 i polarizzati stanno sotto il casuale (g = −0,12): A4 lineare non rappresenta un punto ideale.
- **Feedback**: migliora poco con segnali già buoni (S01), peggiora appena su G1 (+0,00003; +0,0056 con β = 1); con S01 e β = 1 Δ = +0,0007: con risposte molto rumorose il feedback può peggiorare le proposte [I]. Non è un test, ma conta per H-K1c.
- **Recupero lento**: dopo 20 giri ‖w − W3‖₁ resta 0,60 partendo da S03; da S01 resta un errore residuo di circa 0,32; la causa (proiezione sul simplesso) è un'ipotesi [H] non dimostrata (revisione M5).
- **Proposte vicine al bordo**: circa il 35% dei nuclei ha un gap < 0,01 fra il K-esimo e il (K+1)-esimo lotto. Il certificato è prudente: con una perturbazione dei pesi di 0,01 l'insieme proposto resta in media uguale al 96% (Jaccard 0,96). Non vuol dire che un terzo delle proposte sia instabile; vuol dire che per molti nuclei il quinto e il sesto lotto si equivalgono, e la spiegazione deve dirlo (revisioni: governance D3, metodologica).
- **Fedeltà al modello, non alla preferenza vera**: una spiegazione fedele di un modello sbagliato può persuadere (CONFRONTO §3, rischio 1); l'influenza si misura in B6 con H-K4a e il placebo.
- **Riproducibilità**: I1 è stato fatto nello stesso processo, non con due esecuzioni come pre-registrato (deviazione non dichiarata in origine, revisione D4). La revisione ha poi verificato due esecuzioni separate identiche bit a bit; il punto è chiuso.
- **IC condizionati a un insieme di lotti** (revisione D6): larghi circa 0,001, mentre fra insiemi di lotti g(S03) va da 0,78 a 0,87. Gli IC non misurano l'incertezza su A4.
- **C2** fatto su tutti i lotti, non su uno estratto dal flusso [2] come pre-registrato (revisione M4).
- **Esiti visti in anticipo** nel debug su 3.000 nuclei (soglie già congelate).
- **Interruzione** dell'agente per limite d'uso tra circa 20:40Z e 23:32Z, dopo la fine dell'esecuzione completa; non rilanciata (registro, riga 5).

## 7. Revisione indipendente
Due revisioni (altre istanze dello stesso sistema, non verifiche umane).

**Metodologica** (`REVISIONE_metodologica.md`). **Esito proposto: ferma prima di B6, decide Dennis.** A4 non va ripetuta.
- Riproduzione [V]: esecuzione completa ripetuta, 19/19, `A4_esito.json` identico salvo i tempi; due esecuzioni separate identiche bit a bit (stessa macchina); cronologia della pre-registrazione pulita; il debug non ha potuto orientare i test.
- **G1: il gruppo V confronta A4 solo con il caso.** Un controllo non personale (stessa proposta per tutti, pesi medi ≈ 0,2) batte A4 su G2 (A4 − controllo = −0,071 [−0,072; −0,070], K = 5) e su S03 (−0,052); dopo due giri di feedback A4 su G2 arriva a 0,5325, al livello del controllo senza feedback (0,531). Il gruppo V non mostra che la personalizzazione aggiunga valore.
- D1 α̂ = λ̂ = 1 coincide con la verità di G2, mentre B2 non ha penalità: canale di vantaggio di B6 in H-K1a non dovuto alle scelte dei nuclei, entità ignota. D2 ramo delle penalità provato su 2 lotti a mano, ma nella Base P il 39,8% dei non studenti è fuori budget. D3 `aggiorna` non proietta i pesi in ingresso. D4 I1 fatto in un solo processo (non dichiarato; la riesecuzione chiude il punto). D5 cinque scelte vincolanti non ratificate da Dennis. D6 IC per un solo insieme di lotti; fra insiemi g(S03) va da 0,78 a 0,87.
- Minori M1–M8: parità nel teach-back (181 casi con t* = 1 sulla sostenibilità); nessun controllo su NaN; S2 non verifica il lotto che esce; C2 non come pre-registrato; causa dell'errore residuo 0,32 non dimostrata; C3, C4, C5, S1, S3 veri per costruzione, soglia F2 larga; codice committato 68 s dopo l'avvio; test del tempo con penalità nulle.

**Governance ed etica** (`REVISIONE_governance.md`). **Esito proposto: passa con correzioni per B6 in simulazione; ferma per qualsiasi uso con persone o enti.**
- D1 α̂ = λ̂ = 1 è una scelta di valore da ratificare; D2 spareggio all'indice più basso: sui lotti reali le parità sono plausibili e chi ordina l'elenco sceglie, quindi contare le parità e usare una lotteria pubblica o mostrarle tutte; D3 "35% di proposte fragili" va riformulato (certificato prudente).
- Bloccano F2: D4 informare il nucleo dei pari merito; D7 il simulatore non vede la spiegazione, quindi la persuasione vale zero per costruzione. Altri: D5 polarizzati e rifiuti senza aggiornamento; D6 nessuna analisi per categoria o ISEE; D8 feedback come profilazione (GDPR art. 4.4 [S]); D9 pesi usati anche per il voto sulle regole.
- H-K4a e placebo non bastano a misurare la persuasione: per F2 quattro bracci (nessuna raccomandazione; senza spiegazione; con spiegazione; placebo con spiegazione), DPIA, comitato etico, ratifica dei pesi. AI Act art. 6.3: le misure di influenza diventerebbero anche prove giuridiche [I, L]. Fonti normative [S]: EUR-Lex bloccato, non aggirato.

**Stato:** regola di arresto prima di B6, **sciolta da Dennis il 29/11** (`tesi/DECISIONI.md`): (1) braccio descrittivo B6-U; (2) α̂ = λ̂ = 1 ratificati, varianti α = λ ∈ {0; 0,5; 2}; (3) parità contate, lotteria a seme pubblico se > 1%; (4) cinque scelte ratificate; correzione D3 applicata (`aggiorna` proietta i segnali; controllo M2 su NaN/inf), esiti invariati salvo arrotondamenti < 1e-12 (registro, 29/11); nuovo SHA-256 di `a4.py` 8059aaf1….

## 8. Cosa passa alla prova successiva
- **Per B6**: `a4.py` (SHA-256 dopo la correzione nel registro) con `proponi`, `teach_back`, `aggiorna`, `criteri01`, `proietta`, con i cinque dettagli vincolanti del §1, ratificati da Dennis; parità contate secondo la decisione del 29/11; braccio B6-U e varianti α, λ.
- **Ingressi che B6 deve calcolare**: x̃ dei criteri 2–4 (A1), tempi t̄ (A2, con le regole per studenti e ancore fuori Milano), costi c (A3).
- **Da tenere presente in B6 e nel confronto**: G2 con i polarizzati; proposte fragili; feedback che può peggiorare con β basso; assenza di α e λ nei segnali.
- **F2**: comprensibilità e teach-back con persone; eventuale aggiornamento bayesiano, esplorativo.
