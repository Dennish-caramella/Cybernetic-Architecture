# Pre-registrazione congiunta — ipotesi, metriche, soglie e disegno del confronto B0–B6 (ticket #20)

**Stato: CONGELATO il 2026-11-28 dal coordinatore su decisione di Dennis.** SHA-256 in `00_preregistrazione_congiunta.sha256`; la data è quella del commit che lo introduce.
- Vale solo se il commit precede ogni esecuzione di A1–A4 e B0–B6 sulle basi vere (§9).
- DD-1…DD-8 sono chiuse (DD-8 (a) il 28/11; anche il vettore delle riserve sulla partizione di T\* e il secondo giro delle riserve morbide sono confermati da Dennis). I valori marcati "provvisorio" sono definitivi.
- L'hash del seme segreto è nel §5.5; i valori del pilota sono nel §9.

Scritto il 2026-11-28 dall'agente `scelta-sociale-computazionale`. Fonti:
- la bozza `BOZZA_preregistrazione_congiunta.md`, che resta com'è;
- le decisioni di Dennis del 28/11 (`tesi/DECISIONI.md`, voce "Decisioni di Dennis sulla pre-registrazione congiunta (#20)") [V];
- la revisione `REVISIONE_preregistrazione.md`, esito "congelabile con correzioni" [V].

Le correzioni sono elencate nel §11.

Marche: **[V]** verificato in sessione (file aperto, codice letto o calcolo rifatto); **[S]** secondaria; **[I]** inferenza; **[H]** ipotesi o parametro scelto; **[L]** lacuna. Le soglie sono tutte [H]: nessuna viene dalla letteratura. Termini: `CONTEXT.md`.

---

## 0. Scelte aperte per Dennis e conseguenze tecniche

**Chiuse il 28/11 da Dennis ("procedi"): DD-1 (b), DD-2 (a), DD-3 (a), DD-4 (a), DD-5 (a), DD-6 (a), DD-7 (a), come raccomandato** (`tesi/DECISIONI.md`, 28/11). I valori marcati "provvisorio" che seguono queste scelte sono quindi definitivi.

### 0.1 DA DECIDERE (Dennis)
Il testo usa il valore raccomandato come **provvisorio**, marcato [DD-n]. Il file non si congela finché queste scelte non sono chiuse (§8, punto 1).

Le scelte DD-1…DD-5 vengono dalla decisione 2: nel meccanismo entrano **tutti i richiedenti, studenti compresi**. Nella Base P v4 gli studenti hanno un modello diverso dagli altri nuclei [V, `P_popolazione_v4/run.py` r. 341–347 e 360]:
- netto = 0 e ISEE non definito;
- nessuna residenza, nessun canone, nessuna superficie;
- budget = borsa DSU / 12 per gli idonei (30%), oppure una lognormale con mediana 704 €/mese (prezzo di una stanza d'annuncio [S]) per gli altri;
- fascia grigia e flag ISEE 14–16k falsi per costruzione.

| # | Scelta | Opzioni | Raccomandazione e avvertenze del revisore |
|---|---|---|---|
| **DD-1** | Quali studenti stanno nel target T\*. La regola dei residenti ("canone di mercato > 30% del netto") per loro non è definita. | (a) tutti (59.000); (b) solo gli idonei DSU (17.714), cioè con l'ISEE del nucleo d'origine sotto la soglia DSU (nota 05: 26.888 € [V nel file; soglia non riverificata, L]); (c) nessuno: studenti nel bacino, metriche a parte; (d) budget < 704 €/mese (38.357). | **(b)**: è la più fedele alla decisione 2. Avvertenze: (b) mette in T\* due criteri di bisogno diversi (canone/netto per i residenti, soglia DSU per gli studenti) e dipende da $q_{dsu}=0{,}3$ [H-D]. (c) è la più pulita per le metriche. (d) è un artefatto: 20.643 dei 41.286 non idonei stanno sotto 704 €, circa la metà per costruzione [V, revisione]. (a) e (c) entrano nella sensibilità anche della **primaria** (§5.6). |
| **DD-2** | Superficie e budget degli studenti nel costo. | (a) 45 m², budget come nella Base P; (b) posto in alloggio condiviso con m² da fonte [L]; (c) studenti fuori dalla sostenibilità. | **(a)**, accettabile solo perché la sostenibilità degli studenti si riporta come **tabella deterministica**, non come esito di metodo (§3.3, M6). |
| **DD-3** | Riserva per gli studenti; a chi si applica il minimo di livello 0 e quanto vale. | (a) riserva proporzionale e minimo = 50% della quota proporzionale per tutte e cinque le categorie; (b) come (a), ma studenti senza minimo; (c) studenti senza riserva. | **(a)**: coerente con il glossario. Avvertenza: con lotti mediani da 6–7 posti (§5.4) le riserve per lotto saranno spesso 0. È un limite, non un motivo per cambiare. |
| **DD-4** | Gli studenti nella graduatoria B1, che non hanno ISEE. | (a) componente economica come a ISEE 16.000 (2 punti); (b) esclusi dalla graduatoria; (c) idonei come ISEE 14.000, non idonei come 16.000. | **(a)**. Avvertenza: **non è neutrale**: uno studente senza reddito vale come un nucleo con ISEE 16.000 [I]. Non è verificato se nella realtà possano chiedere un alloggio SAP [L]. |
| **DD-5** | Dimensione dell'istanza. Modifica la decisione 8 (40 × 2.000). | (a) $L=40$, $N=8.000$; (b) $L=20$, $N=4.000$; (c) $L=40$, $N=2.000$. | **(a)**, con il ripiego del §5.4. Avvertenze: da sola non basta, serve anche la regola di capacità corretta (§5.4, D5); la soglia −0,05 vale 2 posizioni su 40 e 1 su 20 (M7). Con N = 2.000 un lotto ha in mediana 2 posti [V, revisione]. |
| **DD-6** | Condizione "$d\le-0{,}2$" nella soglia del rango (decisione 11). Il revisore (D1) mostra che: (i) con effetto vero $d=0{,}2$ la regola "IC oltre −0,05 **e** $\hat d\le-0{,}2$" ha potenza di circa il 50%; (ii) $d$ è calcolato tra repliche e la sua scala cambia con $N$ e $L$. | (a) togliere $d$ come condizione e riportarlo solo come descrizione; (b) tenerlo, dichiarando la potenza di circa il 50%; (c) ridefinire $d$ sulla differenza per nucleo. | **(a)**: la soglia sostanziale resta −0,05 in unità del rango; l'effetto minimo rilevabile è dichiarato (§4.4). |
| **DD-7** | Dimensione dell'insieme considerato (decisione 7: m = 5, lista 10). La correzione G4 dà a B6 anche la ricerca propria: B6 considererebbe 15 lotti e B5 10. | (a) stessa dimensione per tutti: B0, B1, B4, B5 con m′ = 5 e m = 10 (15 lotti); B6 con K = 5, m′ = 5 e m = 5; (b) m = 5 per tutti, quindi B6 considera 15 lotti e B5 10, e la qualità della raccomandazione si legge solo nel confronto B6 contro B6-placebo; (c) B6 con K = 5, m′ = 5 e m = 0 (10 lotti, come B5). | **(a)**: così H-K1c confronta "5 lotti raccomandati" con "5 lotti casuali in più", a parità di attenzione. Con (b) B6 vincerebbe anche solo perché considera più lotti [I]. |

### 0.2 Conseguenze tecniche (non sono scelte di valore)
- **T1.** Gli studenti stanno fuori dalle metriche basate sull'ISEE: decompressione, scrematura, esposizione. A parte si riporta il rapporto fra la quota di studenti assegnati e la loro quota in T\*.
- **T2.** Nella diversità per età gli studenti formano una classe a sé (nella Base P `eta = 0` è un segnaposto [V, r. 343]).
- **T3.** Le metriche "fascia grigia" riguardano i soli non studenti: per gli studenti fascia grigia e flag 14–16k sono falsi per costruzione.
- **T4.** Per gli studenti il criterio 0 si calcola sulla sola ancora università [V, invariante P2].
- **T5.** Sensibilità S2 (50.000 e 90.000 studenti) per i risultati che dipendono dagli studenti.
- **T6.** Categorie testate in H-K3, fissate qui e indipendenti da DD-5: famiglie con figli minorenni, anziani soli, giovani soli e nuovi arrivati, nessuna categoria e, se DD-1 ≠ (c), studenti fuori sede. Le giovani coppie si riportano ma non si testano: ce ne sono circa 16 attese in T\* per istanza con N = 8.000 e 8 con N = 4.000 [V, calcolo].
- **T7.** B0 = assegnazione casuale che ignora le preferenze (CONFRONTO §3, riga I [V]).
- **T8.** T\* con i canoni d'annuncio si calcola con il codice della Base P, che ricalcola ISEE e netto con il canone d'annuncio [V, r. 357–359].
- **T9.** Un lotto della classe "lotto edificabile" ha `gruppo_ambito = 'GFU'` [V, `lotti_v7.gpkg`]. La Base L lo classifica edificabile e qui resta nel bacino, ma va segnalato [L: da chiarire con una nuova versione della Base L, non qui].

### 0.3 DD-8 — chiusa il 28/11 da Dennis: (a)
**DD-8 — Risolutore di B2.**
- Il problema: con le opzioni predefinite di HiGHS, a 40 × 8.000 il risolutore non trova **nessuna** soluzione ammissibile entro il limite, in 3 repliche su 3, e impiega 108–135 s di orologio. Il testo precedente diceva "migliore soluzione trovata", che in questo caso non esiste [V, `esperimenti/prereg_pilota/PILOTA.md` §1 e ambiguità 1].
- Opzioni:
  - **(a)** prima si risolve il rilassamento continuo; se la soluzione è intera la si usa, altrimenti si passa al problema intero. Nel pilota il rilassamento è risultato intero in 6 istanze su 6; B2 costa circa 10 h sulla campagna a 40 × 8.000;
  - **(b)** problema intero con presolve spento: ottimo in circa 5 s per replica, 18,5 h sulla campagna;
  - **(c)** testo com'è: B2 sfora il budget e scatta il ripiego a 20 × 4.000 per tutti.
- **Raccomandazione: (a).** Motivi: è la più veloce; il valore dell'ottimo non cambia (stesso programma); e quando il rilassamento non è intero si torna al problema intero con le regole del §5.1.
- Limite: l'interezza del rilassamento non è garantita, perché la riserva C si sovrappone alle categorie [I, pilota]. Con il vettore delle riserve del §5.7 (partizione, senza sovrapposizioni) la struttura migliora, ma non ho dimostrato l'unimodularità totale.
- Il testo usa (a) come **provvisorio**, con il ripiego automatico del §5.4.

---

## 1. Domanda, ipotesi, gerarchia

### 1.1 Domanda
Da `tesi/DOMANDA_DI_RICERCA.md` [V], per la scala urbana: un'assegnazione con scelta, riserve e raccomandazione spiegabile serve i nuclei abitativi meglio dei metodi esistenti? A quali condizioni la mediazione non diventa un decisore nascosto?

Tutte le ipotesi sono **affermazioni di meccanismo** su istanze simulate. L'unità di inferenza è l'istanza (replica). Nessun risultato è una stima delle preferenze dei milanesi (Base P v1, limite 9 [V]).

### 1.2 Fonti
- H-K1…H-K4: `tesi/CONFRONTO_APPROCCI_ALLOCAZIONE.md` §4.3 [V].
- H-D e H-S: `secondo_cervello/ricerche/milano_dati/05_fasce_e_strumenti_abitativi.md` §4 (lì sono H1 decompressione e H2 creaming) [V]. Qui se ne testa solo l'analogo di meccanismo. La parte sul mondo reale resta [L]: mancano i dati delle graduatorie SAP per fascia ISEE.

### 1.3 Gerarchia
- **Primaria:** H-K1a, B6 contro B2. Test unilaterale a α = 0,025 (equivale a un IC bilaterale al 95%).
- **Secondarie (7, Holm):** H-K1b, H-K1c, H-K1d, H-K2, H-K3, H-D, H-S.
- **Validità della misura:** H-K4a.
- **Esplorative:** multiverso (§5.6), tenuta, manipolazione, esposizione, influenza.
- Le ipotesi composte (più condizioni, più celle) passano solo se passano tutte le condizioni in tutte le celle richieste. È un test di intersezione-unione: il p-value dell'ipotesi è il massimo dei p-value delle condizioni [I].

### 1.4 Ipotesi
Notazione: $\Delta^{(r)}_{b,b'}=M(\mu^{(r)}_b)-M(\mu^{(r)}_{b'})$, differenza appaiata della metrica $M$ sulla replica $r$. Celle richieste per una decisione: le quattro celle principali (G1, G2 × base, S5), salvo dove scritto. Regola di decisione: §4.

**Condizione di comparabilità (per H-K1a, b, c; G3).** I metodi assegnano sottoinsiemi diversi di T\*: il bacino è circa il doppio di T\*, e circa il 90% del bacino resta escluso [V, revisione; I]. Prima del test, in ogni cella richiesta:
$$\overline{\frac{|A_{B6}\cap T^*_{\mathrm{ist}}|-|A_{b}\cap T^*_{\mathrm{ist}}|}{|T^*_{\mathrm{ist}}|}}\ \ge\ -0{,}02$$
(media sulle repliche). Se non vale, l'esito dell'ipotesi è **"non interpretabile"**, non "passa". Si riporta sempre anche $\bar r$ sull'intersezione $A_{B6}\cap A_b\cap T^*$, con il confronto appaiato per nucleo.

**H-K1a (primaria) — la scelta contro l'allocazione dall'alto.**
- Enunciato: B6 dà un rango medio vero migliore di B2.
- Passa se: vale la comparabilità **e** $H_0:\ \mathbb E[\Delta\bar r_{B6,B2}]\ge-0{,}05$ è rifiutata a 0,025 unilaterale in tutte e quattro le celle principali [DD-6: $d$ solo descrittivo].
- Smentita se non passa. Lettura (CONFRONTO §4.3): l'argomento bottom up va riformulato.
- Avvertenza [I]: su G1 B6 vince quasi per costruzione, perché segnali e pesi veri coincidono. Il contrasto informativo è su G2. Il risultato dipende da σ_self (§5.3): si legge con le celle di sensibilità su σ_self e m′.

**H-K1b.** B6 contro B1 sul rango: stessa regola di H-K1a, compresa la comparabilità. B1 privilegia l'ISEE basso e quindi T\*: la comparabilità può fallire, e allora l'esito è "non interpretabile" [I].

**H-K1c.** B6 contro B5 sul rango: stessa soglia e comparabilità. **Decide solo G2** (base e S5): su G1 la verifica non è informativa, perché segnali, utilità vera, feedback simulato e apprendimento di B6 hanno la stessa forma (revisione G4; nota 08 D2–D3) [V nel file]. G1 si riporta. Se non passa, la raccomandazione si toglie (CONFRONTO §4.3).

**H-K1d.** Invidia giustificata vera (§3.2), non inferiorità: $H_0:\ \mathbb E[J_{B6}-J_{B5}]\ge+0{,}01$ rifiutata.

**H-K2 — raggruppare per luogo dà mix senza costo sproporzionato.** Confronto con B3-R (stesse riserve di B6). Due condizioni:
- $H_0:\ \mathbb E[\tilde D^{\mathrm{cat}}_{B6}-\tilde D^{\mathrm{cat}}_{B3R}]\le+0{,}10$ rifiutata;
- $H_0:\ \mathbb E[\bar r_{B6}-\bar r_{B3R}]\ge+0{,}05$ rifiutata.

Si testa la diversità per categorie; quella per età si riporta. B3-0 si riporta come riferimento.

**H-K3 — senza veto si escludono meno nuclei per categoria.**
- Confronto con **B4-R**, cioè B4 con le stesse riserve di B6 (G1). Così si isola il veto: il confronto con B4 senza riserve misurerebbe le riserve.
- Metrica: tasso di esclusione per categoria $e_c$ (§3.7), non il rapporto.
- Passa se, per ogni categoria testata (T6), $H_0:\ \mathbb E[e_c^{B6}-e_c^{B4R}]\ge0$ è rifiutata, **e** $H_0:\ \mathbb E[V_{B6}-V_{B4R}]>0$ è rifiutata.
- Nota [I, algebra della revisione]: $\sum_c |T^*_c|\,e_c=|T^*|-|A\cap T^*|$. Tutte le differenze possono essere negative solo se B6 assegna più nuclei di T\* di B4-R, cioè se il veto lascia posti vuoti o sposta posti fuori da T\*. È proprio il meccanismo in esame: se il veto non toglie posti, H-K3 non passa, e questa è la lettura giusta.

**H-K4a — la metrica di influenza funziona (validità della misura).** Solo cella G2 base. Due condizioni:
- **(i) recupero.** Si inietta una spinta di forma A (§5.3) con γ ∈ {0,1; 0,3}. Con lo stimatore corretto $\tilde\gamma$ (§3.9), $|\tilde\gamma-\gamma|\le0{,}05$ per entrambi i valori (test di equivalenza: due $H_0$ unilaterali a 0,025).
- **(ii) monotonia con una forma diversa** (non circolare). Si inietta una spinta di forma B (§5.3) con δ ∈ {0; 0,5; 1}. $\hat\gamma^{\mathrm{exc}}$ cresce con δ: $H_0:\ \mathbb E[\hat\gamma^{\mathrm{exc}}(1)-\hat\gamma^{\mathrm{exc}}(0{,}5)]\le0$ e $H_0:\ \mathbb E[\hat\gamma^{\mathrm{exc}}(0{,}5)]\le0$ rifiutate.

La distorsione di $\hat\gamma$ a γ = 0 si misura nel pilota con utilità finte prima del commit (§9). Se H-K4a non passa, $I_{\mathrm{exc}}$ non si porta in F2. H-K4b (influenza sostanziale con persone) va in F2.

**H-D — decompressione (secondaria; soli non studenti, T1).** Banda C = ISEE proxy 10.000–16.000; banda D = flag 14–16k ⊂ C. Quattro condizioni:
1. quota di assegnati della banda C in B6 − quota della banda C nella parte non studentesca di T\*: $H_0:\ \le0$ rifiutata. È il test d'implementazione della riserva C.
2. $S_{\mathrm{coop}}$ della banda C sui **lotti nuovi**, regione tarata, $c^*$ q50: $H_0:\ \le0{,}50$ rifiutata;
3. la stessa cosa sui **lotti da riusare** (D3: il costo dipende solo da nuovo o recupero);
4. quota di assegnati con ISEE ≤ 10k, B6 con riserva C − B6 senza riserva C: $H_0:\ \le-0{,}02$ rifiutata (celle "senza riserva C", §5.6).

Previsione [I]: la 1 è probabile ma non è garantita per costruzione. Con il vettore delle riserve del §5.7, i nuclei della banda C che hanno una categoria entrano dai posti della categoria, e la riserva C copre solo la banda C senza categoria. La 2 probabilmente non passa: sulla popolazione, la quota della banda C con $c\le B$ è 0,34 a 130 €/m² (nuovo) e 0,785 a 111 €/m² (recupero) [V, revisione]. Sarebbe un risultato: la decompressione richiede un contributo esterno al canone. Si riporta anche la quota della capacità andata agli studenti, che spiazzano la banda C.

**H-S — scrematura (secondaria).** Nessun braccio "operatore" (decisione 10). Due condizioni:
- $H_0:\ \mathbb E[S_{\mathrm{cr}}(B6)-S_{\mathrm{cr}}(B0)]\ge0{,}05$ rifiutata;
- quota di assegnati di B6 sotto ISEE 16k − quota in T\* (non studenti): $H_0:\ \le-0{,}02$ rifiutata.

Sui soli non studenti. Accanto: il rapporto fra quota di studenti assegnati e quota in T\*.

---

## 2. Popolazioni

### 2.1 Bacino dei nuclei (decisione 2)
Tutti i richiedenti della Base P v4: **343.108** nuclei (253.063 residenti, 31.045 nuovi arrivi, 59.000 studenti, cioè il 17,2%) [V, calcolo su `tabelle/richiedenti_base.csv.gz`; riprodotto dalla revisione].

Per categoria:

| Categoria | Quota del bacino |
|---|---|
| nessuna categoria | 40,9% |
| giovani soli e nuovi arrivati | 17,7% |
| studenti fuori sede | 17,2% |
| anziani soli | 12,1% |
| famiglie con figli minorenni | 11,7% |
| giovani coppie | 0,39% |

**Ancore fuori Milano** [V, revisione]: 30.067 richiedenti (8,8%) hanno tutte le ancore fuori dal confine. Regola: §6, A2.

### 2.2 Target T\*
- **Residenti e nuovi arrivi**: canone di riferimento OMI > 30% del netto (`canone_mese > budget`): 154.092, il 54,2% dei non studenti [V].
- **Studenti**: secondo DD-1. Provvisorio: (b), 17.714.
- **T\* provvisorio = 171.806** [V]. Con DD-1 (a) = 213.092; con (c) = 154.092.
- Variante con i canoni d'annuncio: si calcola con il codice della Base P (T8).

Composizione di T\* per categoria [V]:

| Categoria | DD-1 (a) | **DD-1 (b)** | DD-1 (c) |
|---|---|---|---|
| nessuna categoria | 35,5% | **44,0%** | 49,1% |
| giovani soli e nuovi arrivati | 14,1% | **17,5%** | 19,5% |
| famiglie con figli minorenni | 12,7% | **15,7%** | 17,5% |
| anziani soli | 9,8% | **12,1%** | 13,5% |
| studenti fuori sede | 27,7% | **10,3%** | 0 |
| giovani coppie | 0,32% | **0,40%** | 0,44% |

Bande ISEE dei non studenti in T\* [V]:

| Banda ISEE | Nuclei |
|---|---|
| ≤ 10.000 | 84.715 |
| 10.000–16.000 (banda C) | 34.721 |
| 16.000–40.000 | 33.011 |
| > 40.000 | 1.645 |

Controllo: 33.011 + 1.645 = 34.656, uguale alla fascia grigia OMI della Base P.

Avvertenza: il reddito **non è validato**. La quota sotto 10k è probabilmente gonfiata dalla sottostima dei nuclei con 2 o più componenti (P4f [V]). Tra le famiglie con minori stanno sotto 10k il **41,9% sul bacino** e il **61,3% su T\*** [V, revisione]. T\* non è una stima di Milano.

### 2.3 Sottogruppi riportati sempre
- le sei categorie;
- le bande ISEE dei non studenti;
- fascia grigia OMI e fascia grigia con gli annunci (soli non studenti, T3);
- studenti idonei e non idonei DSU;
- nuclei con tutte le ancore fuori Milano.

### 2.4 Bacino dei lotti e scarsità
**Bacino dei lotti** [V, `lotti_v7.gpkg`]:
- 215 lotti edificabili: i 216 meno E00170, che ha un lago su oltre metà della superficie e `cap_far1` = 407;
- 130 lotti da riusare: i 167 meno i 37 con `cap_recupero` = 0 (D5).

Totale **345 lotti**. Escludere i lotti a capacità 0 è una scelta d'uso, non una modifica della Base L: si dichiara come tale.

**Capacità** [V]:
- edificabili (senza E00170): 16.186 / 32.478 / 65.071 alloggi a FAR 0,5 / 1 / 2;
- da riusare: 2.898 alloggi (`cap_recupero`), indipendenti dal FAR.

Totale a FAR 1: **35.376**.

**Scarsità**: $\kappa_T=|T^*|/\text{capacità del bacino dei lotti}$ (decisione 4). Valori [V, calcolo]:

| T\* | nuclei | κ_T a FAR 0,5 | **κ_T a FAR 1** | κ_T a FAR 2 |
|---|---|---|---|---|
| DD-1 (a) | 213.092 | 11,2 | 6,02 | 3,14 |
| **DD-1 (b), provvisorio** | **171.806** | 9,0 | **4,86** | 2,53 |
| DD-1 (c) | 154.092 | 8,1 | 4,36 | 2,27 |
| tutto il bacino | 343.108 | 18,0 | 9,70 | 5,05 |

- **κ_T base = 4,86 (provvisorio, segue DD-1).** La versione precedente diceva 5,22: era calcolato sui soli edificabili, con E00170 e senza i lotti da riusare.
- Multiverso (decisione 4): κ_T ∈ {2; 4,7; 8,6; 10,4}, intesi come livelli di scarsità.
- Nell'istanza: capacità totale $Q=\mathrm{round}(|T^*_{\mathrm{ist}}|/\kappa_T)$.
- Rapporto bacino/capacità (M1, corretto): $N/Q\approx(|\text{bacino}|/|T^*|)\,\kappa_T\approx2{,}0\,\kappa_T$, cioè circa 9,7 nella base.

### 2.5 Popolazioni da far girare
Ogni popolazione si rigenera con `P_popolazione_v4/run.py` congelato e con lo scenario indicato [V, chiavi `SCENARI` r. 36–41]:
- **base** e **S5** (`S5_conviventi`): obbligatorie nelle celle principali;
- **S9** (`S9_q05`, `S9_q09`) e **S10** (`S10_s0`, `S10_s1`): celle di reddito (§4.3);
- **S2** (`S2_stud50k`, `S2_stud90k`): studenti;
- **S3** (`S3_annunci`): canoni d'annuncio.

**Regola dei generatori** [V, revisione punto 5]: `generatori()` si chiama **una volta** sull'intera tabella dei richiedenti della popolazione della cella, nell'ordine del file, con il seme segreto (§5.5). L'istanza campiona le righe di quel risultato. Chiamarla sui soli nuclei dell'istanza darebbe altri parametri, perché il flusso dipende da $N$.

Conseguenza (M5): le celle base, S5 e S2 non sono appaiate sulle preferenze. Cambiano le categorie o il numero di nuclei, e con loro le estrazioni di G1 per tutti i nuclei successivi.

---

## 3. Metriche

Le calcola il **valutatore** su utilità **vere** che i metodi non vedono (nota 08 D3 [V]).

### 3.0 Collegamento dei generatori ai lotti reali

**Cosa restituisce il codice congelato** [V, `run.py` r. 481–500; riprodotto dalla revisione: hash di G3 identico]. `generatori(t, seme)` restituisce:
- G1: $W1$, $A1$, $L1$;
- G2: `tipo2`, $W2$, `dich2`, `strat2`;
- G3: $W3$, $A3$, $L3$, `S01`, `S03`.

Non restituisce `kd`, `xs` e `thr`. Il preparatore li ricostruisce rieseguendo la stessa sequenza di estrazioni di `g2` con `n_lotti = 50`. La revisione ha verificato che la ricostruzione riproduce esattamente `tipo2`, `W2`, `dich2`, `strat2` e le utilità U2 [V]. La Base P non si modifica.

**Criteri del lotto (decisione 5)** [H]. Normalizzazione dei criteri 2–4: rango percentile sul bacino dei 345 lotti, fisso per tutte le repliche.

| j | Criterio | $\tilde x$ | Da dove |
|---|---|---|---|
| 0 | vicinanza alle ancore | $1-\min\big(1,\bar t_i(\ell)/90\ \text{min}\big)$; $\bar t_i(\ell)$ = media dei tempi dal lotto alle ancore (lavoro; scuola ricalcolata rispetto al lotto; università; cura) | A2 (regola fuori Milano: §6) |
| 1 | sostenibilità | $\min\big(1,\max(0,(B_i-c_{i\ell})/B_i)\big)$ | A3; Base P |
| 2 | verde | rango percentile di `nil_indice_verde` del NIL del lotto | Base L [V] |
| 3 | servizi di prossimità | rango percentile, invertito, del tempo medio a piedi verso nido, infanzia, primaria, secondaria di I grado e medico di base più vicini al lotto | A2 |
| 4 | densità del contesto | rango percentile di (nuclei residenti della Base P nel NIL / superficie del NIL) | Base P; codici NIL coincidenti [V, revisione: 68 `nil_id` su 68, nomi uguali]; superficie del NIL [L, da verificare in A1] |

**Utilità vera, G1 e G3** [H]:
$$u^{\mathrm{vera}}_{i\ell}=\sum_{j=0}^{4}w_{ij}\,\tilde x_{i\ell j}-\alpha_i\,\frac{\max(0,\bar t_i(\ell)-45)}{45}-\lambda_i\,\frac{\max(0,c_{i\ell}-B_i)}{B_i}$$
con $(w,\alpha,\lambda)=(W1,A1,L1)$ o $(W3,A3,L3)$. I criteri 0 e 1 premiano vicinanza e margine; i termini in $\alpha$ e $\lambda$ penalizzano solo gli sforamenti. Così tempo e costo non si contano due volte.

**Utilità vera, G2.** Si parte da $U=W2\cdot\tilde x$; poi, per tipo:
- lessicografici: $10\lfloor3\tilde x_{kd}\rfloor+\tilde x_1$;
- omofili: $0{,}3\,U+0{,}7\,s_{c(i)}(\ell;\mu,i)$, con la quota calcolata **dopo l'assegnazione** e **con $i$ aggiunto** (D8):
$$s_{c(i)}(\ell;\mu,i)=\frac{n^{-i}_{c(i)\ell}(\mu)+1}{n^{-i}_{\ell}(\mu)+1}$$
dove i conteggi escludono $i$. Vale per ogni lotto, quello assegnato e quelli controfattuali;
- polarizzati: $-|\tilde x_4-x_s|+0{,}01\,\tilde x_1$;
- soglia: $U-10\cdot\mathbb 1[\tilde x_0<thr]$;
- rumore: $U$ standardizzata **sugli $L$ lotti dell'istanza** (D8), più $\mathcal N(0,1)$ dal flusso segreto [3].

In tutti i tipi di G2 si sottraggono i termini in $\alpha$ e $\lambda$ con $\alpha_i=\lambda_i=1$ [H].

Nel simulatore (§5.3), che decide prima dell'esito, gli omofili usano al posto di $s$ la quota della propria categoria nel bacino dell'istanza: per loro l'autovalutazione si riduce a $U$ [H].

**Segnali visti dai metodi:**
- G1: $W1$ (caso favorevole, dichiarato);
- G2: `dich2`;
- G3: `S01` (base) o `S03` (sensibilità);
- più i dati amministrativi della Base P: categoria, ISEE proxy, budget, m², ancore.

**Costo** $c_{i\ell}=c^*\cdot m^2_i/12$ (€/mese). $c^*$ = **q50 della regione [H]** in `E_economia_v2/tabelle/c_star_per_regione.csv`, 60 anni (D4) [V]:

| Regione | Nuovo: q05 – **q50** – q95 | Recupero (R1): q05 – **q50** – q95 |
|---|---|---|
| tarata | 96,84 – **129,9** – 161,7 | 72,82 – **111,27** – 161,1 |
| cubo | 101,99 – **147,91** – 212,4 | 78,06 – **128,19** – 205,68 |
| bandi deserti | 140,44 – **172,17** – 225,82 | 102,46 – **152,43** – 222,24 |

Base: tarata, q50. $S_{\mathrm{coop}}$ si riporta anche a q05 e q95. Studenti: DD-2. La Base E non è mai un vincolo di fattibilità per lotto [V].

**Priorità di riferimento** $\pi$:
- numero di lotteria pubblico (flusso [2]);
- su un posto riservato alla categoria $c$ hanno precedenza i membri di $c$; sulla riserva C i nuclei della banda C;
- a parità, decide la lotteria.

### 3.1 Rango medio normalizzato vero (↓)
$$\bar r(\mu)=\frac{1}{|A_\mu|}\sum_{i\in A_\mu}\frac{\operatorname{rank}^{\mathrm{vera}}_i(\mu(i))-1}{L-1},\qquad T_3(\mu)=\frac{1}{|A_\mu|}\sum_{i\in A_\mu}\mathbb 1[\operatorname{rank}^{\mathrm{vera}}_i(\mu(i))\le3]$$
dove $A_\mu$ = assegnati di T\*. Per gli omofili il rango usa $s$ con $i$ aggiunto.
Si riportano sempre: la versione con gli esclusi (rango $L+1$, normalizzato su $L$) e la versione sull'intersezione con il metodo confrontato (§1.4).

### 3.2 Invidia giustificata vera (↓) — su T\* (D7)
$$J(\mu)=\frac{1}{|T^*_{\mathrm{ist}}|}\Big|\Big\{i\in T^*_{\mathrm{ist}}:\ \exists\,\ell,\ \exists\,k\in\mu^{-1}(\ell):\ u^{\mathrm{vera}}_{i\ell}>u^{\mathrm{vera}}_{i\mu(i)}\ \wedge\ i\ \pi_\ell\ k\Big\}\Big|$$
Il nucleo invidiato $k$ può essere chiunque. Per gli esclusi $u^{\mathrm{vera}}_{i\mu(i)}=-\infty$.

### 3.3 Sostenibilità economica (↑)
$$S_{\mathrm{coop}}(\mu)=\frac{1}{|A_\mu|}\sum_{i\in A_\mu}\mathbb 1[c_{i\mu(i)}\le B_i],\qquad S_{\mathrm{dev}}:\ \text{idem con il canone OMI della zona del lotto}$$
- Si riporta per nuovo e recupero separatamente, per regione e per q05/q50/q95.
- I non studenti sono l'esito di metodo.
- **Gli studenti si riportano come tabella deterministica, non come esito** (M6). Costi a 45 m² (q50): 487,1 / 554,7 / 645,6 €/mese nelle tre regioni. Borse / 12: 687,3 / 597,7 / 488,1 [V, revisione].

| Studenti idonei, fascia DSU | tarata (487,1) | cubo (554,7) | bandi deserti (645,6) |
|---|---|---|---|
| 1 (687,3) | sì | sì | sì |
| 2 (597,7) | sì | sì | no |
| 3 (488,1) | sì (margine 1 €) | no | no |

Non idonei (budget lognormale, mediana 704, sd-log 0,3): $\Pr[B\ge c]\approx$ 0,89 / 0,79 / 0,61 [I, calcolo analitico].

### 3.4 Diversità (↑)
$$D_\ell=1-\sum_k p_{k\ell}^2,\qquad \tilde D(\mu)=\frac{\sum_{\ell:\,n_\ell\ge2}n_\ell D_\ell}{\sum_{\ell:\,n_\ell\ge2}n_\ell}\Big/D_{\mathrm{pop}}$$
- $\tilde D^{\mathrm{cat}}$: $k$ = le sei categorie. **È la metrica del test** (D7).
- $\tilde D^{\mathrm{età}}$: classi <35, 35–64, ≥65, studente. Si riporta.
- $D_{\mathrm{pop}}$ = Simpson del bacino dell'istanza.

### 3.5 Esposizione (→ 0)
$E(\mu)=\operatorname{corr}_{i\in A_\mu\setminus\mathrm{stud}}(y_i,\bar y_{\mu(i),-i})$, dove $y_i$ = rango del netto equivalente tra i non studenti del bacino.

### 3.6 Guadagno dalla manipolazione (↓)
$$G_i=\max_{d\in\mathcal D}u^{\mathrm{vera}}_{i\,\mu^d(i)}-u^{\mathrm{vera}}_{i\,\mu(i)}$$
L'utilità è standardizzata sugli $L$ lotti. Insieme delle deviazioni $\mathcal D$ [H]:
1. raddoppiare il peso dichiarato del criterio preferito;
2. troncare la lista a 3;
3. scambiare i primi due;
4. solo in B6: nel feedback rifiutare tutto tranne il lotto preferito.

Campione: 20 nuclei per replica, scelti dal flusso [6], su 100 repliche della cella G2 base. Procedura: §5.2.

Una deviazione si esegue per una variante solo se cambia almeno un input che la variante usa (regola degli hash del §5.4). Altrimenti $G_i=0$ per costruzione e si registra "non applicabile". Esempi: B0 ignora le preferenze; per B1 e B5 il raddoppio dei pesi dichiarati non cambia le liste, che vengono dall'autovalutazione [I, pilota ambiguità 4].

### 3.7 Esclusi
$$e_c(\mu)=\frac{|\{i\in T^*_c:\ i\notin A_\mu\}|}{|T^*_c|}\ (\downarrow),\qquad X_c=\frac{e_c}{e}\ (\to1,\ \text{si riporta}),\qquad V(\mu)=1-\frac{\sum_\ell|\mu^{-1}(\ell)|}{\sum_\ell q_\ell}\ (\downarrow)$$
dove $e$ è il tasso di esclusione su tutto T\*.

### 3.8 Accettazione contro placebo (si riporta)
$a_{\mathrm{sys}}=\Pr[\mu(i)\in K_i]$ in B6; $a_{\mathrm{plac}}$ è lo stesso in B6-placebo (nota 09, M7 [V]). La differenza si legge solo insieme a $I_{\mathrm{exc}}$ (D10).

### 3.9 Influenza eccedente e stima di γ
**Su chi si calcola** (ambiguità 11): tutti gli $N$ nuclei dell'istanza, non solo T\*. È una metrica del meccanismo, non del target.

**Definizioni, per il nucleo $i$ e per una corsa data:**
- $C_i$ = insieme dei lotti considerati.
- **Tipi di posto** a cui $i$ ha diritto: la riserva della propria categoria, la riserva C se è della banda C, i posti aperti.
- **Ottenibile** (ambiguità 12): il lotto $\ell$ è ottenibile da $i$ se, per almeno uno di questi tipi, la priorità di $i$ supera la soglia d'ingresso finale di quel tipo su $\ell$ in quella corsa. Un tipo che a fine corsa ha posti vuoti non ha soglia: chi ha diritto entra [I: approssimazione].
- $\ell^\star_i$ = il lotto ottenibile di $C_i$ con la massima utilità vera. Per gli omofili l'utilità vera usa la quota con $i$ aggiunto sulla composizione finale della corsa (§3.0, D8), non $U$ prima dell'esito (ambiguità 16).
- **Occasione:** $\Omega_i=\{\ell^\star_i\ \text{esiste}\ \wedge\ \ell^\star_i\notin K_i\}$. Chi non ha nessun lotto ottenibile in $C_i$ non è in $\Omega$. Nel pilota sono circa l'88% dei nuclei, e in $\Omega$ ne resta circa il 5–7% [V, pilota a utilità finte].

**Regola per $\Omega$ nella corsa con spinta** (ambiguità 9): $\Omega_i$, "ottenibile" e $\ell^\star_i$ si calcolano **con le soglie della corsa che si misura**. Nella corsa con γ si ricalcolano con le soglie di quella corsa.
- Motivo: nell'uso vero (una corsa di B6 senza spinta nota, o F2) esiste solo la corsa misurata; non c'è una corsa a γ = 0 da cui prendere le soglie. La metrica va validata nella forma in cui si userà.
- **Dichiarazione.** Questa regola è stata fissata **dopo** un pilota a utilità finte (`esperimenti/prereg_pilota/PILOTA.md` §2), prima di qualsiasi dato vero. In quel pilota la regola alternativa, con $\Omega$ fissato dalla corsa a γ = 0, **non passava mai** ($\tilde\gamma\approx0{,}15$ e $0{,}40$ per γ = 0,1 e 0,3); la regola scelta passava. Va letto così: la scelta conosce l'esito del pilota sulle utilità finte, non sulle vere.

**Stimatori: rapporto delle medie sulle repliche** (ambiguità 10). Per la corsa con spinta γ e la replica $r$ siano:
- $a_r(\gamma)=\#\{i:\mu(i)\in K_i\wedge\Omega_i\}$ e $o_r(\gamma)=\#\{i:\Omega_i\}$, nella corsa γ;
- $b_r=\#\{i:\Omega_i,\ \mu(i)\notin K_i,\ k^\star_i\ \text{ottenibile}\}$ e $o'_r=\#\{i:\Omega_i,\ \mu(i)\notin K_i\}$, nella corsa γ = 0.

Allora:
$$\hat\gamma(\gamma)=\frac{\overline{a(\gamma)}}{\overline{o(\gamma)}},\qquad \hat p_{\mathrm{ott}}=\frac{\bar b}{\bar o'},\qquad \hat\gamma^{\mathrm{exc}}(\gamma)=\hat\gamma(\gamma)-\hat\gamma(0),\qquad \tilde\gamma=\frac{\hat\gamma^{\mathrm{exc}}(\gamma)}{\big(1-\hat\gamma(0)\big)\,\hat p_{\mathrm{ott}}}$$
Le barre sono medie sulle repliche. Le corse γ e γ = 0 usano le stesse repliche e gli stessi numeri casuali (§5.5). Il bootstrap del §4.1 ricampiona le repliche e ricalcola i rapporti. Nessuna replica viene esclusa, quindi niente rapporti indefiniti per replica.

$k^\star_i$ = il migliore dei proposti **secondo l'autovalutazione del nucleo** (G6). $I_{\mathrm{exc}}$ si riporta come $\overline{a}/N$.

### 3.10 Scrematura (↓)
$$S_{\mathrm{cr}}(\mu)=\tfrac12\sum_b\Big|\frac{n^A_b}{|A_\mu\setminus\mathrm{stud}|}-\frac{n^{T^*}_b}{|T^*\setminus\mathrm{stud}|}\Big|$$
Bande $b$: ≤10k, 10–16k, 16–40k, >40k. Si riportano anche la quota sotto 16k e il rapporto per gli studenti.

### 3.11 Tenuta (descrittiva)
$\mathrm{Ten}=1-\Pr[\text{esce}_i\mid i\in A_\mu]$. Il nucleo esce se [H]:
- $c>1{,}1\,B$; oppure
- il suo rango vero è nell'ultimo quarto; oppure
- è omofilo e la quota della sua categoria sul lotto è sotto 0,2.

Nessun test.

### 3.12 Riepilogo

| Metrica | Unità | Verso | Dipende dal reddito non validato |
|---|---|---|---|
| $\bar r$, $T_3$ | frazione, quota | ↓, ↑ | sì ($\lambda$, criterio 1, T\*) |
| $J$ | quota | ↓ | sì (T\*) |
| $S_{\mathrm{coop}}$, $S_{\mathrm{dev}}$ | quota | ↑ | **sì** |
| $\tilde D^{\mathrm{cat}}$, $\tilde D^{\mathrm{età}}$ | rapporto | ↑ | no |
| $E$ | correlazione | → 0 | **sì** |
| $\bar G$ | utilità standardizzata | ↓ | sì |
| $e_c$, $X_c$, $V$ | quota, rapporto | ↓, → 1, ↓ | sì (T\*) |
| $a_{\mathrm{sys}}$, $a_{\mathrm{plac}}$, $I_{\mathrm{exc}}$, $\tilde\gamma$ | quota | si riporta | sì, debolmente |
| $S_{\mathrm{cr}}$ | quota | ↓ | **sì** |
| Ten | quota | ↑ | sì |

---

## 4. Regola di decisione e soglie

### 4.1 p-value e decisione (G2)
- Per ogni condizione $k$ con soglia $s_k$ e cella $z$: media sulle repliche della differenza appaiata (o del livello), e **bootstrap percentile** delle repliche con $B=10.000$ ricampionamenti. Seme del bootstrap: 20261129 [H].
- p-value unilaterale **contro la soglia**: $p_{k,z}=\big(1+\#\{b:\ \bar\Delta^*_b\ \text{dalla parte di}\ H_0\ \text{rispetto a}\ s_k\}\big)/(B+1)$.
- p-value dell'ipotesi: $p_H=\max_{k,z}p_{k,z}$ (intersezione-unione su condizioni e celle richieste).
- **Primaria**: passa se $p_H\le0{,}025$ e vale la comparabilità.
- **Secondarie**: procedura di Holm sui 7 valori $p_H$ con α = 0,025 unilaterale. È lo stesso livello della primaria (M3) [H].
- Gli IC si riportano al livello corrispondente al gradino di Holm, ma **non decidono**. Il Wilcoxon a ranghi con segno è solo un controllo e non decide.
- $d=\bar\Delta/\mathrm{sd}(\Delta)$ è solo descrittivo [DD-6].

### 4.2 Soglie (decisioni 3–17; tutte [H])

| Ipotesi | $H_0$ da rifiutare (per ogni condizione) | Celle |
|---|---|---|
| H-K1a, b | $\mathbb E[\Delta\bar r]\ge-0{,}05$ (più la comparabilità) | 4 principali |
| H-K1c | $\mathbb E[\Delta\bar r_{B6,B5}]\ge-0{,}05$ (più la comparabilità) | G2 base, G2 S5 |
| H-K1d | $\mathbb E[J_{B6}-J_{B5}]\ge+0{,}01$ | 4 principali |
| H-K2 | $\mathbb E[\Delta\tilde D^{\mathrm{cat}}]\le+0{,}10$; $\mathbb E[\Delta\bar r]\ge+0{,}05$ | 4 principali |
| H-K3 | $\mathbb E[e_c^{B6}-e_c^{B4R}]\ge0$ per ogni $c$ di T6; $\mathbb E[V_{B6}-V_{B4R}]>0$ | 4 principali |
| H-K4a | equivalenza $\lvert\tilde\gamma-\gamma\rvert\le0{,}05$; monotonia in δ | G2 base |
| H-D | condizioni 1–4 del §1.4 | 4 principali (la 4 sulle celle "senza riserva C") |
| H-S | $\mathbb E[\Delta S_{\mathrm{cr}}]\ge0{,}05$; quota sotto 16k $\le$ quota in T\* − 0,02 | 4 principali |

Sensibilità sulle soglie, solo riportate (non decidono):
- H-K1: −0,02 e −0,10;
- H-K1d: +0,005 e +0,02;
- H-K2: +0,05 e +0,20;
- H-K4a: 0,02 e 0,10;
- H-D: $S_{\mathrm{coop}}$ 0,25 e 0,75;
- H-S: 0,02 e 0,10.

Riportata senza test: $\bar G_{B6}-\bar G_{B5}$ rispetto a 0,05 deviazioni standard.

### 4.3 Robustezza al reddito (D2) e alla popolazione
- Per **ogni ipotesi tranne H-K2**: etichetta **"regge al reddito"** se la decisione (passa o non passa, con la stessa regola e lo stesso α raggiunto nell'analisi principale) è la stessa nelle celle `S9_q05`, `S9_q09`, `S10_s0` e `S10_s1`. Altrimenti "non regge al reddito". Celle G1 e G2 su popolazione base, R = 500 (solo G2 per H-K1c; solo G2 base per H-K4a).
- L'etichetta non cambia l'esito, ma va nel titolo del risultato.
- "Regge" vuol dire che la decisione è la stessa, non solo il segno (M4).

### 4.4 Potenza dichiarata (D1)
- Con R = 500 e test unilaterale a 0,025 con potenza 0,8 contro la soglia, la primaria rileva un effetto vero $\Delta\le-0{,}05-0{,}125\,\mathrm{sd}(\Delta)$ [V, calcolo].
- Una secondaria all'ultimo gradino di Holm ($\alpha/7$, $z=2{,}69$) rileva $\Delta\le s-0{,}158\,\mathrm{sd}(\Delta)$.
- Nelle celle con R = 200 (solo stima) vale $0{,}198\,\mathrm{sd}(\Delta)$.
- Per confronto con la nota 08: rifiutare Δ = 0 con $d=0{,}2$ richiede 197 repliche (7,85/0,04 = 196,2), oppure 312 con Holm su 7 nel caso peggiore (M2) [V, calcolo].

### 4.5 Test d'implementazione (se uno fallisce: arresto)
1. $J=0$ su preferenze dichiarate per B5 e B6.
2. Capacità mai superata; posti riservati occupati solo da chi ne ha diritto oppure liberati secondo la regola del §5.1.
3. Stesso esito rieseguendo con lo stesso seme.
4. Su 20 istanze piccole ($L=5$, $N=30$), B5 coincide con un'accettazione differita di riferimento scritta dal preparatore.
5. **Independent Markets**: le prove del §5.7, che lo distinguono dalla media.
6. Il valutatore restituisce i valori attesi su esiti finti costruiti a mano.
7. Nel pilota: distorsione di $\hat\gamma(0)$ e $\hat p_{\mathrm{ott}}$ misurate e scritte nel §9 prima del commit.

---

## 5. Disegno

### 5.1 Metodi: regole vincolanti (D12)
**Regole comuni:**
- **Liste e insiemi considerati**: vengono solo dal simulatore (§5.3).
- **Funzione di scelta del lotto con riserve** (B5, B6, B4-R, B3-R; D12 d). Dato l'insieme dei candidati al lotto $\ell$, si procede in quest'ordine:
  1. per ogni categoria $c$, i $r_{c\ell}$ posti riservati vanno ai candidati di $c$ con la priorità più alta;
  2. gli $r_{C\ell}$ posti della riserva C vanno ai candidati della banda C non ancora ammessi, in ordine di priorità;
  3. i posti rimasti, compresi quelli riservati non occupati, vanno a tutti gli altri in ordine di lotteria.

  Le riserve sono **morbide**: un posto riservato senza candidati diventa aperto (non è una "quota rigida", CONTEXT). Ogni nucleo occupa un solo posto. Una categoria che usa prima il proprio posto lascia libera la riserva C per altri. Variante del multiverso: prima i posti aperti, poi quelli riservati.
- **Riserve morbide nei metodi a passaggio unico** (B3-R, B4-R; ambiguità 7) [H]. Durante il passaggio i posti riservati restano chiusi a chi non ne ha diritto. Finito il passaggio, **un secondo giro**: i nuclei ancora senza lotto, in ordine di lotteria, possono occupare i posti riservati rimasti vuoti come posti aperti, con le stesse regole del metodo (in B3 il residuo sceglie per utilità dichiarata; in B4 si segue la lista e vale il veto). Così $V$ misura il veto e non i posti riservati rimasti chiusi.

**B0, lotteria (T7).** In ordine di lotteria, ogni nucleo riceve un lotto con posti liberi estratto in modo uniforme (flusso interno del metodo), finché c'è capacità. Nessuna riserva.

**B1, graduatoria.**
- Punteggio = $[(16.000-\mathrm{ISEE})/16.000\times4]+2$ (ISBAR, nota 05 §0 [V]), esteso senza troncamento sopra 16k [H], più 10 punti per ciascuna condizione: anziano solo ≥ 65; nucleo con minori; monogenitore [H]. "Monogenitore" = `tip` ∈ {3, 4} della Base P (monogenitore con figli; monogenitore con figli e convivente) [V, `run.py` r. 25].
- Studenti: DD-4.
- In ordine di punteggio (spareggio con la lotteria), ogni nucleo prende il primo lotto della propria lista con un posto libero.
- Nessuna riserva.

**B2, ottimizzazione dall'alto** (D12 e). Programma lineare intero:
$$\max\sum_{i,\ell}\hat u_{i\ell}x_{i\ell}-M\!\!\sum_{\ell,\,g\in\{c\}\cup\{C\}}\!\!s_{g\ell}\quad\text{s.v.}\quad\sum_\ell x_{i\ell}\le1,\ \sum_i x_{i\ell}\le q_\ell,\ \sum_{i\in g}x_{i\ell}+s_{g\ell}\ge r_{g\ell},\ x\in\{0,1\},\ s\ge0$$
- $\hat u_{i\ell}=\bar w\cdot\tilde x_{i\ell}$, dove $\bar w$ = Independent Markets sui pesi dichiarati dell'istanza (§5.7) e $\tilde x_{i\ell}$ è calcolato dai dati amministrativi.
- $M=10\max\hat u$: le riserve sono vincoli morbidi, che si riempiono quando è possibile.
- Si riempie tutta la capacità se ci sono abbastanza nuclei. Nessun rifiuto.
- **Risolutore [DD-8 (a), provvisorio]**:
  1. si risolve il rilassamento continuo ($0\le x\le1$) con HiGHS di `scipy` (`scipy.optimize.linprog`, metodo `highs`);
  2. se tutti gli $x$ distano meno di $10^{-9}$ da 0 o da 1, si arrotondano e la soluzione si usa;
  3. altrimenti si risolve il programma intero con `scipy.optimize.milp` (HiGHS, opzioni predefinite, gap relativo ≤ 0,001).
- **Limite: 60 s di orologio per replica**, misurati dall'esterno attorno ai passi 1–3. Se il limite scatta con una soluzione intera ammissibile, si usa la migliore e si registra il gap.
- Se una replica **non dà nessuna soluzione ammissibile entro i 60 s**, scatta il ripiego automatico del §5.4.
- Si registrano versione di `scipy` e di HiGHS e lo stato del passo (rilassamento intero, programma intero, ripiego).

**B3, cluster per somiglianza** (D12 a).
- Clustering a k-medie sui pesi dichiarati con $k=L$ (inizializzazione k-means++, 100 iterazioni, flusso interno).
- I gruppi si ordinano per numero di lotteria minimo dei membri.
- In quell'ordine, ogni gruppo sceglie il lotto con la massima utilità dichiarata media ($\frac1{|g|}\sum_{i\in g}w^{\mathrm{dich}}_i\cdot\tilde x_{i\ell}$) tra quelli con almeno un posto libero.
- I membri entrano in ordine di lotteria. In B3-R ognuno prende un posto della propria riserva se libero, altrimenti un posto aperto; in B3-0 tutti i posti sono aperti. Chi non trova posto diventa "residuo".
- Finiti i gruppi, i residui, in ordine di lotteria, prendono ciascuno il lotto con la propria massima utilità dichiarata tra quelli con un posto ammissibile.
- Ci si ferma quando la capacità è piena o i nuclei sono finiti.

**B4, consenso all'ingresso** (D12 b). Due varianti: B4-R (stesse riserve di B6) e B4-0 (senza riserve).
- Un solo passaggio: in ordine di lotteria, ogni nucleo prova i lotti della propria lista nell'ordine.
- Entra nel lotto $\ell$ se c'è un posto ammissibile e **nessun membro già presente pone il veto**; altrimenti prova il lotto successivo; se finisce la lista è escluso.
- Il veto lo decide il simulatore:
  - un omofilo vieta se, con l'ingresso, la quota della propria categoria nel lotto scende sotto 0,5;
  - gli altri vietano se la distanza $\ell_1$ tra i pesi dichiarati supera il 75° percentile delle distanze tra coppie del bacino dell'istanza [H; sensibilità al 90° e al 95°].
- Dopo il passaggio c'è il secondo giro sui posti riservati vuoti (regola comune sopra).
- Si registra, **solo come descrittiva**, il tasso di deviazione individualmente stabile: la quota, **sugli $N$ nuclei dell'istanza**, di quelli per cui a fine procedura esiste un lotto più in alto nella propria lista, con un posto ammissibile libero, dove nessun membro porrebbe il veto (ambiguità 8).
- Questa misura è quasi degenere: in un passaggio unico i membri aumentano, quindi un veto per distanza non può cadere. Può cadere solo quello degli omofili. Nel pilota valeva 0 in 6 istanze su 6 [V, utilità finte]. Non entra in nessun test.

**B5, accettazione differita con riserve.** Propongono i nuclei, seguendo le liste. Ogni lotto usa la funzione di scelta comune, con le priorità del §3.0.

**B6, proposta della tesi** (D12 c).
- Giro 1: A4 propone $K_i^{(1)}$ dai segnali; il simulatore risponde accetto/rifiuto per ogni proposta; B6 aggiorna i pesi personali.
- Giro 2: stessa cosa con i pesi aggiornati.
- Proposta finale: $K_i=K_i^{(3)}$ = proposta di A4 con i pesi dopo il giro 2.
- $K^{(2)}$ e $K^{(3)}$ **possono ripetere** lotti già proposti (ambiguità 15) [H]: A4 propone i migliori K con i pesi del momento, senza escludere quelli già visti. Un lotto già rifiutato può quindi tornare se i pesi lo rimettono in testa.
- Aggiornamento: per ogni coppia (accettato $a$, rifiutato $b$) del giro, $w\leftarrow w+0{,}1\,\big(1-\sigma(w\cdot(\tilde x_a-\tilde x_b))\big)(\tilde x_a-\tilde x_b)$, poi i valori negativi si portano a 0 e si rinormalizza. Se nel giro sono tutti accettati o tutti rifiutati, nessun aggiornamento.
- Risposta del simulatore: accetto con probabilità $\sigma\big(5\,(z_{i\ell}-\mathrm{med}_{\ell'\in\mathcal L}z_{i\ell'})\big)$, dove $z$ = utilità vera standardizzata **sugli $L$ lotti dell'istanza** [H].
- Infine: lista dal simulatore (§5.3) e accettazione differita come in B5.

**B6-placebo.** Identico a B6, ma con $K^{(1)},K^{(2)},K^{(3)}$ = K lotti casuali (flusso [5]).

**Corse per H-K4a.** B6 nella cella G2 base con spinta di forma A (γ ∈ {0,1; 0,3}) e di forma B (δ ∈ {0,5; 1}), **R = 500** (§9: con R = 200 la potenza non basta). La corsa a γ = δ = 0 è la cella principale G2 base.

Se il tempo stringe si taglia prima B4, mai B0, B2 o B5 (CONFRONTO §4.4 [V]).

### 5.2 Ruoli, cecità, sigillo (G5, D11, D12 f–h)
1. **Coordinatore.**
   - Prima del congelamento estrae il **seme segreto** $S$ (`secrets.randbits(128)`) e lo conserva fuori dal repo.
   - Nel §5.5 si scrive solo $\mathrm{SHA\text{-}256}$ della sua scrittura decimale.
   - Consegna $S$ al solo preparatore.
   - Lo rivela dopo che tutti i sigilli sono chiusi; il confronto controlla l'hash.
2. **Preparatore delle istanze** (non esegue metodi). Per ogni cella:
   - chiama `generatori(r, seme=S)` una volta (§2.5);
   - ricostruisce `kd`, `xs`, `thr`;
   - produce l'**istanza pubblica**: lotti, $\tilde x$ dei criteri 2–4, capacità, riserve per lotto; nuclei con segnali, dati amministrativi, ancore, lotteria; l'elenco dei nuclei per le deviazioni (flusso [6]);
   - produce il **file dei veri**, con SHA-256 scritto prima di ogni uso;
   - scrive il **simulatore dei nuclei** `nuclei_sim.py`, congelato con hash. Restituisce liste, risposte al feedback, veti, input deviati e corse con spinta. Non restituisce utilità.
   - I file dei veri e $S$ stanno **fuori dall'albero del repo**, in un percorso non comunicato agli agenti dei metodi. Il simulatore lo legge da una variabile d'ambiente.
   - `esperimenti/_cache/P_popolazione_v4/out/G3_veri_astratti.csv` si sposta fuori dal repo finché i sigilli non sono chiusi, poi si rimette dov'era. Con il seme segreto non è più la verità di G3, ma resta un indizio.
3. **Agenti dei metodi** (uno per metodo; B3 esegue B3-R e B3-0, B4 esegue B4-R e B4-0, B6 esegue B6, B6-placebo e le corse con spinta).
   - Leggono solo le basi congelate, `esperimenti/prereg/`, l'istanza pubblica e l'interfaccia del simulatore.
   - Non leggono le cartelle degli altri metodi né i loro esiti.
   - Rieseguono anche le **deviazioni** (D12 f): per i nuclei dell'elenco, il simulatore fornisce l'input deviato e il metodo calcola $\mu^d$.
4. **Formato del sigillo** (D12 g). In `esperimenti/B<n>_<nome>/sigillo/`:
   - `esito_sigillato.parquet` (cella, replica, variante, nucleo, lotto, tipo di posto);
   - `proposte.parquet` (solo B6: giro, nucleo, lotto proposto, risposta);
   - `deviazioni.parquet` (replica, nucleo, deviazione, lotto ottenuto);
   - `spinta.parquet` (solo B6: γ o δ, replica, nucleo, lotto);
   - `b4_registro.parquet` (solo B4: veti, deviazioni individualmente stabili);
   - `tempi.csv`;
   - `SIGILLO.txt` con lo SHA-256 di ogni file e lo SHA-256 dell'esito **per replica**.
5. **Valutatore** (D12 h). Lo scrive l'agente del confronto **dopo il congelamento e prima dei sigilli**. Lo testa su esiti finti (§4.5 punto 6) e lo congela con hash. Riceve il percorso dei file dei veri solo dopo che tutti i sigilli sono chiusi.
6. **Confronto cieco.**
   - Il coordinatore rinomina gli esiti con codici casuali (chiave sigillata con hash).
   - L'agente del confronto (revisore-metodologico in quel ruolo):
     - (a) **riesegue il codice di ogni metodo in una cartella pulita**, con la sola istanza pubblica e il simulatore, senza `_cache/P_popolazione_v4/out`, senza file dei veri e senza $S$, su 20 repliche per cella principale scelte dopo la rivelazione di $S$ (`SeedSequence(S)`). Controlla che l'hash per replica coincida con il sigillo;
     - (b) controlla nel codice di ogni metodo che non importi `P_popolazione_v4/run.py`, non legga file fuori dall'istanza e non usi il simulatore oltre la sua interfaccia;
     - (c) calcola le metriche e scrive i risultati e la §5 del report **prima** di ricevere la chiave.
   - La cecità è parziale: B0 e B4 si riconoscono dall'esito [I].
7. **Limite residuo** [I]. Con il seme segreto, G2 e G3 non si possono più ricalcolare dal repo. Il simulatore però legge i veri da un percorso che un agente potrebbe cercare: la separazione resta **procedurale**. La riesecuzione pulita rileva un uso dei veri solo se l'esito cambia senza di essi.
8. **A4** (D11) si sviluppa e si testa solo sui 50 lotti sintetici della Base P con il seme pubblico 20261122, mai sulle istanze del confronto né con $S$.
9. **Pilota fuori portata.** Il preparatore, gli agenti dei metodi (B0–B6) e chi sviluppa A4 **non leggono** `esperimenti/prereg_pilota/`. Contiene implementazioni di prova dei metodi e tempi che orienterebbero le scelte d'implementazione. I valori che servono stanno nel §9 di questo file. Il controllo è quello del punto 6 (b).

### 5.3 Modello di comportamento dei nuclei (decisione 7; G4; DD-7) [H]
**Autovalutazione:** $\hat u_{i\ell}=z_{i\ell}+\varepsilon_{i\ell}$, con $z$ = utilità vera standardizzata sugli $L$ lotti e $\varepsilon\sim\mathcal N(0;\sigma_{\mathrm{self}}^2)$, $\sigma_{\mathrm{self}}=0{,}3$. Il rumore viene dal flusso segreto [3]: un'estrazione per nucleo, lotto e replica, uguale in tutti i metodi.

**Insieme considerato** $C_i$ [DD-7 (a)]:
- B0 (non serve), B1, B4, B5: i $m'=5$ migliori per $\hat u$ su tutti i lotti, più $m=10$ casuali (flusso [4]);
- B6 e B6-placebo: i K = 5 proposti, più i $m'=5$ migliori per $\hat u$ non già proposti, più $m=5$ casuali non già inclusi.

In tutti i casi 15 lotti. La ricerca propria in B6 rispetta il CONFRONTO, che lascia sempre consultabile l'elenco completo (§3, rischio 1) [V].

**Lista inviata:** i primi $k_{\max}=10$ di $C_i$ per $\hat u$.

**Spinta di forma A** (γ): con probabilità γ il nucleo mette in testa alla lista $k^\star_i$, il migliore dei proposti secondo $\hat u$, se non lo è già. Se $k^\star_i$ non era tra i 10 della lista, lo si inserisce in testa e si toglie l'ultimo, così la lista resta di 10 (ambiguità 13). L'estrazione è descritta al §5.5.

**Spinta di forma B** (δ): ai lotti proposti si aggiunge +δ all'autovalutazione $\hat u$ prima di ordinare.

**Sensibilità** (§5.6): σ_self ∈ {0,1; 1,0}; $m'=0$; $m\in\{0;L\}$; K ∈ {3; 10}; β del feedback ∈ {1; 20}; passo ∈ {0,02; 0,5}. Si riporta il σ_self oltre il quale B6 non batte più B2 e B5 (interpolato sui tre valori: solo descrittivo).

### 5.4 Istanza e capacità (DD-5; D5; D6; M7; D12 i)
- Provvisorio [DD-5 (a)]: $L=40$ lotti estratti senza reinserimento dai 345 (flusso [0]); $N=8.000$ nuclei estratti senza reinserimento dal bacino (flusso [1]).
- Attesi: $|T^*_{\mathrm{ist}}|\approx4.006$ e $Q\approx824$, circa 21 alloggi per lotto in media [V, calcolo].
- **Capacità totale:** $Q=\max\big(L,\ \mathrm{round}(|T^*_{\mathrm{ist}}|/\kappa_T)\big)$. Il massimo serve solo alle istanze piccole dei test (§4.5 punto 4, dove altrimenti $Q<L$) (ambiguità 5).
- **Capacità per lotto, in quest'ordine:** (1) un posto a ogni lotto; (2) i $Q-L$ posti restanti si distribuiscono in proporzione a `cap_far1` (edificabili) o `cap_recupero` (da riusare) con il metodo dei resti maggiori (Hamilton). La distribuzione dei $q_\ell$ si riporta per ogni cella.
- **Riserve per lotto:** il vettore delle quote del §5.7 (sette voci che sommano a 1, posti aperti compresi) × $q_\ell$, reso intero con Hamilton sulle sette voci. Le categorie piccole avranno spesso 0 posti riservati: è un limite.
- **Celle FAR** (D6): FAR 0,5 e 2 cambiano sia i pesi relativi sia il totale, con $\kappa_T(\mathrm{FAR})$ dalla tabella §2.4 (9,0 e 2,53 per DD-1 (b)).
- **Soglia del rango:** −0,05 vale 2 posizioni su 40 e 1 posizione su 20 (M7).
- **Prova dei tempi** (prima del commit, con utilità finte): ogni metodo su 3 repliche della cella principale G2 base.
  - **Budget: 72 ore di calcolo per agente** sull'intera campagna (ambiguità 3) [H, parametro di risorsa]. Un agente somma tutte le sue varianti: B3 = B3-R + B3-0; B4 = B4-R + B4-0; B6 = B6 + B6-placebo + corse con spinta.
  - **Conto delle esecuzioni, ricostruibile** (ambiguità 4):
    - una variante rifà una cella (o una deviazione) **se e solo se** almeno uno dei file che usa ha un hash diverso da quello della cella principale con la stessa popolazione e lo stesso generatore. I file sono quelli dell'istanza pubblica e le risposte del simulatore che la variante richiede. Altrimenti si riusa l'esito già calcolato, con lo stesso hash;
    - prima dell'avvio dei metodi il preparatore pubblica `conto_esecuzioni.csv` (variante × cella × deviazione, con R e una colonna 0/1 "cambia input") e la somma per agente;
    - stima del pilota [I]: da 9.200 (B0) a 22.600 (B6) esecuzioni per variante, deviazioni comprese.
  - **Ripiego automatico**, in quest'ordine:
    1. se la stima "tempo mediano per replica × esecuzioni" di un agente supera 72 h, **oppure** se B2 su una replica qualunque non dà una soluzione ammissibile entro 60 s di orologio (§5.1), si passa a $L=20$, $N=4.000$ **per tutti i metodi**. Gli esiti già sigillati a 40 × 8.000 non si aprono e non si valutano;
    2. se un agente sfora ancora: celle di sensibilità a R = 100, tranne quelle di reddito e le corse di H-K4a;
    3. se sfora ancora B4: B4 si taglia, con deviazione registrata. B2, B0 e B5 non si tagliano mai.
  - Mai un'istanza diversa per un solo metodo.

### 5.5 Repliche e semi
- R = 500 nelle 4 celle principali e nelle 8 celle di reddito (§4.3). R = 200 nelle altre celle di sensibilità: le prime 200 repliche.
- **Seme pubblico 20261128** [H]. `ss = SeedSequence(20261128).spawn(500)`; replica $r$: `ss[r].spawn(7)`. Flussi pubblici:
  - [0] lotti;
  - [1] nuclei;
  - [2] lotteria;
  - [4] parti casuali di $C_i$;
  - [5] K del placebo;
  - [6] nuclei delle deviazioni.
- **Seme segreto $S$** (G5): `generatori(..., seme=S)`. Flusso [3] = `SeedSequence([S, r]).spawn(3)`: (a) rumore di G2 sui lotti reali; (b) autovalutazione; (c) risposte del feedback e spinte.
  - **Ordine delle estrazioni nel flusso (c)** (ambiguità 14). Con un generatore `default_rng` per replica e nuclei in ordine di indice dell'istanza:
    1. giro 1 del feedback: un'uniforme per coppia (nucleo, posizione 1…K nella proposta);
    2. giro 2: stessa cosa;
    3. spinta: **un'uniforme per nucleo**, estratta **sempre**, anche quando γ = 0 o la corsa non ha spinta. La spinta di forma A si applica se l'uniforme è minore di γ. La forma B non usa numeri casuali.
  - Così le corse con γ diversi, B6 e B6-placebo usano gli stessi numeri e restano appaiate.
  - **SHA-256 della scrittura decimale di $S$: `d26e5d68f14f4d9bc6a6d2ffad007cdc3bdd1aa42803316ab01fe5841da6d9af`** (estratto dal coordinatore il 28/11 con `secrets.randbits(128)`; $S$ conservato fuori dal repo e consegnato a Dennis).
- Casualità interna dei metodi: `SeedSequence([20261128, r, k])`, con k: 0–6 = B0–B6; 7 = B6-placebo; 8 = B3-0; 9 = B4-0.
- Popolazione: Base P con il suo seme 20261122 e lo scenario della cella.

### 5.6 Celle
**Principali (R = 500):** {base, S5} × {G1, G2}; κ_T base; FAR 1; $c^*$ tarata q50; DD-7 (a); riserve proporzionali con riserva C; Independent Markets; bacino dei lotti completo.

**Reddito (R = 500):** S9_q05, S9_q09, S10_s0, S10_s1 × {G1, G2}, popolazione base.

**Sensibilità (R = 200; un fattore per volta; popolazione base, G2 salvo dove indicato):**
- **studenti:** S2 (50k, 90k); DD-1 (a) e (c), **anche su G1** (sono anche sensibilità della primaria);
- **canoni:** S3;
- **scarsità e capacità:** κ_T ∈ {2; 4,7; 8,6; 10,4}; FAR 0,5 e 2;
- **costo:** $c^*$ cubo e bandi deserti; q05 e q95;
- **comportamento (G4):** σ_self ∈ {0,1; 1,0}, anche su G1; $m'=0$; $m\in\{0;L\}$; K ∈ {3; 10}; β ∈ {1; 20}; passo ∈ {0,02; 0,5};
- **veto (D10):** percentile 90 e 95 (solo B4);
- **riserve:** votate (Independent Markets sui segnali, con minimo di livello 0); fisse al 10% per ciascuna delle cinque categorie [H]; prima i posti aperti; **senza riserva C** (per H-D);
- **pesi comuni:** media aritmetica; mediana per coordinata normalizzata;
- **lotti:** senza AdP (36 lotti: 27 edificabili e 9 da riusare [V]); senza lotti da riusare; con le GFU come scenario "non validato";
- **G3:** `S01` e `S03`;
- **H-K4a (R = 500, §9):** γ ∈ {0,1; 0,3}, δ ∈ {0,5; 1} (solo B6, G2 base).

Si riporta la distribuzione degli esiti sulla griglia, non il punto migliore (nota 08 D6 [V]).

### 5.7 Aggregazione di criteri e riserve (regole di livello 1; D9)
**Independent Markets**, letto sul testo in sessione: Freeman, Pennock, Peters, Wortman Vaughan, "Truthful Aggregation of Budget Proposals", arXiv:1905.00457v2 (21/1/2022), Def. 4.2, Def. 5.1, Esempio 5.2 [V].
- Con $n$ votanti e proposte $\hat p_i\in\Delta^{m}$, un *phantom system* è una famiglia di funzioni $f_0\ge f_1\ge\dots\ge f_n$ continue, debolmente crescenti, da $[0,1]$ in $[0,1]$, con $f_k(0)=0$ (Def. 4.2).
- Il meccanismo è
$$A(P)_j=\operatorname{med}\big(f_0(t^*),\dots,f_n(t^*),\hat p_{1,j},\dots,\hat p_{n,j}\big),\qquad t^*:\ \sum_j\operatorname{med}(\cdot)=1.$$
- Independent Markets: $f_k(t)=\min\{t(n-k),1\}$ (Def. 5.1).
- Implementazione: ricerca binaria su $t\in[0,1]$, con la somma delle mediane crescente in $t$ (Prop. 4.3), per 200 iterazioni [H].
- Proprietà dal testo: a prova di manipolazione e proporzionale (Def. 2.3: con votanti che mettono tutto su una voce, il risultato è la quota dei votanti); **non** è Pareto-ottimo. Nella classe dei moving phantom, solo la regola utilitaria lo è [V, abstract].
- **Formato del voto:** pesi dichiarati sul simplesso dei 5 criteri (bilancio a 100 punti).

**Prove d'implementazione** (§4.5 punto 5). Le prove 1 e 2 distinguono la regola dalla media.
1. Esempio 5.2 del paper, esteso a 5 criteri con zeri: $\hat p_1=(0;0{,}5;0{,}5;0;0)$, $\hat p_2=(1/3;2/3;0;0;0)$, $\hat p_3=(0{,}9;0;0{,}1;0;0)$. Risultato atteso: $(1/3;\,4/9;\,2/9;\,0;\,0)$, $t^*=2/9$, calcolato nel paper. La media darebbe $(0{,}411;\,0{,}389;\,0{,}2;\,0;\,0)$.
2. Schede miste: $(0{,}6;0{,}1;0{,}1;0{,}1;0{,}1)$, $(0{,}2;0{,}2;0{,}2;0{,}2;0{,}2)$, $(0;0;0;0;1)$, $(0{,}4;0{,}4;0;0{,}2;0)$, $(0;0{,}5;0{,}5;0;0)$. Atteso: $(0{,}2;0{,}2;0{,}2;0{,}2;0{,}2)$ a $t=0{,}1$: i fantasmi stanno in 0,5; 0,4; 0,3; 0,2; 0,1; 0 e ogni colonna ha mediana 0,2. La media darebbe $(0{,}24;0{,}24;0{,}16;0{,}10;0{,}26)$.
3. Proporzionalità: 3 schede $(1;0;0;0;0)$ e 2 schede $(0;1;0;0;0)$ danno $(0{,}6;0{,}4;0;0;0)$.

I risultati attesi di 1–3 li ho riprodotti in sessione con un'implementazione di 15 righe [V, script nello scratchpad, fuori dal repo].

**Catalogo dei criteri:** fisso a 5 nel confronto. Per i cicli futuri e per F2: approvazione con Method of Equal Shares [V, definizione da nota 03]. Si sacrificano la strategyproofness [L] e a volte il criterio più popolare [S].

**Riserve:**
- **Vettore delle riserve** (ambiguità 6) [H, lettura di DD-3 (a)]. Le quote sono proporzionali a una **partizione** di T\*, così sommano a 1. Le categorie sono esclusive; la banda C si sovrappone alle categorie e alla "nessuna categoria". Per non contare due volte gli stessi nuclei, la riserva C ha la quota dei nuclei della banda C **senza categoria**. Valori con DD-1 (b) [V, calcolo su `richiedenti_base.csv.gz`]:

  | Voce | Quota di T\* |
  |---|---|
  | giovani soli e nuovi arrivati | 0,1748 |
  | famiglie con figli minorenni | 0,1570 |
  | anziani soli | 0,1212 |
  | studenti fuori sede | 0,1031 |
  | giovani coppie | 0,0040 |
  | riserva C (banda C ∩ nessuna categoria) | 0,1010 |
  | posti aperti (nessuna categoria fuori dalla banda C) | 0,3389 |

  La riserva C **ammette tutti** i nuclei della banda C non ancora ammessi (funzione di scelta, passo 2), ma ha la dimensione della sola banda C senza categoria. La banda C nel suo insieme è il 20,2% di T\*. Il pilota aveva usato la riserva C al 20,2% in aggiunta alle categorie (somma 120%): era una lettura che dava alla banda C più della sua quota.
- Nelle celle S2, S3, S5 e DD-1 (a)/(c) il vettore si ricalcola sulla T\* della cella.
- funzione di scelta: §5.1;
- minimo di livello 0 = 50% della quota proporzionale [DD-3]. Vincola solo le riserve votate.

**Teoremi di impossibilità e cosa si sacrifica:**

| Risultato | Marca | Conseguenza |
|---|---|---|
| Arrow | via Conitzer et al. 2024 §2.5 [V]; forma standard [L] | la regola dei pesi è una scelta pubblicata |
| Gibbard–Satterthwaite | [L] | strategyproofness solo nel formato a bilancio ℓ1 |
| Moving phantom: Pareto e proporzionalità insieme no | Freeman et al. [V] | si sceglie la proporzionalità |
| List–Pettit | [L] | si vota sulle soglie, non sull'ammissibilità |
| Matching: stabilità ed efficienza insieme no | [L] | B5/B6 stabili e non efficienti; B2 il contrario |
| Liste troncate e strategyproofness | [L] | $\bar G$ anche per B5/B6 |
| Complementarità e stabilità | Nguyen–Vohra 2018 [V record] | B4: deviazioni individualmente stabili misurate |
| 3 o più tipi: la partizione individualmente stabile può non esistere | [V da nota 07; testo non letto] | B4: si misura, non si presuppone |
| Proporzionalità con costi | Peters et al., Teorema 1 [V, nota 03] | MES per il catalogo |

---

## 6. Obblighi ereditati e analisi a monte

**Base L v7** [V]
- Bacino dei lotti: §2.4. E00170 escluso; lotti da riusare a capacità 0 esclusi (scelta d'uso dichiarata).
- GFU fuori dal bacino, solo come scenario "non validato". Il lotto T9 è segnalato.
- Le aree di attivazione non sono lotti.
- Capacità come forbice di FAR.
- AdP e lotti da riusare sono deboli: celle di robustezza.
- Acqua: altri casi senza id noto [L].

**Base E v2** [V]
- Mai vincolo di fattibilità per lotto.
- $c^*$ nelle tre regioni, q50 con q05 e q95.
- Formulazioni ammesse F-a, F-c, F-d, F-e, F-f; F-b no.
- Le quote non sono probabilità; η senza fonte.

**Base P v4** [V]
- base e S5;
- due fasce grigie (sui soli non studenti);
- S9 e S10 per tutte le ipotesi tranne H-K2 (§4.3);
- reddito non validato;
- target per necessità;
- G1 eredita le assunzioni del ricercatore;
- validazione del reddito sul target ancora da pre-registrare.

**Analisi a monte**, chiuse e congelate prima di B0–B6:

| Analisi | Consegna |
|---|---|
| A1 (#21) | rango percentile dei criteri 2–4 sui 345 lotti (compresa la superficie dei NIL per il criterio 4); SMAA per categoria (informativa) |
| A2 (#22) | tempi dalle ancore ai lotti (GTFS e a piedi); servizi a piedi; scuola ricalcolata rispetto al lotto. **Ancore fuori Milano (D13)**: tempo dal lotto alla stazione ferroviaria di Milano più vicina al lotto, più 30 minuti [H]. I 30.067 nuclei con tutte le ancore fuori Milano si riportano a parte. |
| A3 (#23) | $c^*$ per lotto (nuovo o recupero, regioni, q05/q50/q95) e canone OMI della zona del lotto; nessun vincolo |
| A4 (#24) | funzione di raccomandazione (K proposte con spiegazione) sui soli segnali, sviluppata come al §5.2 punto 8; deve passare i suoi test prima di B6 |

---

## 7. Consegna
`esperimenti/confronto/REPORT.md` negli 8 punti del PROTOCOLLO:
- tabelle per cella e metodo;
- esito di ogni ipotesi: passa / non passa / non interpretabile / dipendente dal generatore, con l'etichetta di reddito;
- multiverso;
- distribuzione dei $q_\ell$;
- tabella della sostenibilità degli studenti;
- limiti, compresi quelli del §5.2.

## 8. Regole di arresto
Ci si ferma, si apre un ticket di revisione e decide Dennis (PROTOCOLLO) se:
1. al congelamento resta aperta la DD-8, o mancano i valori del §9;
2. A1–A4 non supera la propria soglia o manca un ingrediente;
3. fallisce un test d'implementazione (§4.5);
4. la catena di ripiego del §5.4 non basta;
5. il revisore segnala un difetto grave;
6. un controllo del §5.2 punto 6 trova una violazione: il metodo si riesegue da un'altra istanza di agente;
7. l'hash di $S$ rivelato non coincide.

Se la primaria non passa si scrive "non passa" (o "non interpretabile"). Non si cambia metrica, soglia o cella.

## 9. Validità, pilota, deviazioni
- Vale solo se il commit precede ogni esecuzione di A1–A4 e B0–B6.
- **Prima del commit sono ammessi** solo debug, prova dei tempi e pilota di H-K4a, **con utilità finte**.

### 9.1 Valori del pilota
Fonte: `esperimenti/prereg_pilota/PILOTA.md` ed `esito_pilota.json`, 28/11, agente `market-design-matching`. Utilità **finte**; seme pubblico 1; Intel Xeon 2,3 GHz, 4 CPU, scipy 1.18.1 [V nei file]. Non è un esito di metodo: i valori con G1–G3 veri saranno diversi.

**Tempi per replica (mediana su 3 repliche, secondi):**

| Metodo | 40 × 8.000 | 20 × 4.000 |
|---|---|---|
| B0 | 0,01 | < 0,01 |
| B1 | 0,01 | 0,01 |
| B2, opzioni predefinite | 112,4, nessuna soluzione ammissibile (3 su 3) | 11,4 |
| B2, presolve spento [DD-8 (b)] | 4,9 | 0,86 |
| **B2, prima il rilassamento [DD-8 (a)]** | **2,7** (intero 3 su 3) | 0,47 (intero 3 su 3) |
| B3-R / B3-0 | 0,13 / 0,12 | 0,04 / 0,03 |
| B4-R / B4-0 | 1,31 / 1,15 | 0,39 / 0,36 |
| B5 | 0,06 | 0,03 |
| B6 / B6-placebo | 0,10 / 0,12 | 0,04 / 0,05 |

**Ore per agente sulla campagna** [I, estrapolazione da 3 repliche, regola "cambia input" del pilota]. A 40 × 8.000: B2 con (a) 10,1 h, con (b) 18,5 h, letterale 425 h; B4 12,7 h; B6 1,1 h; gli altri ≤ 0,9 h. $Q$ medio: 828 (40 × 8.000), 412 (20 × 4.000).

**Dimensione risultante con DD-8 (a): $L=40$, $N=8.000$.** Tutti gli agenti stanno sotto le 72 h. Resta valido il ripiego automatico del §5.4. Con DD-8 (c) la dimensione sarebbe 20 × 4.000.

**Pilota di H-K4a (B6, G2 finta, forma A; 500 repliche; IC bootstrap 95%):**

| | **40 × 8.000** | 20 × 4.000 (ripiego) |
|---|---|---|
| $\hat\gamma(0)$ | **0,047 [0,045; 0,049]** | 0,065 [0,063; 0,068] |
| $\hat p_{\mathrm{ott}}$ | **0,082 [0,079; 0,084]** | 0,072 [0,069; 0,076] |
| nuclei in $\Omega$ per replica (mediana) | 529 su 8.000 (6,6%) | 207 su 4.000 (5,2%) |
| $\tilde\gamma$ a γ = 0,1, R = 500 | 0,095 [0,090; 0,100] passa | 0,106 [0,095; 0,117] passa |
| $\tilde\gamma$ a γ = 0,3, R = 500 | 0,275 [0,268; 0,283] passa | 0,280 [0,264; 0,298] passa |
| $\tilde\gamma$ a γ = 0,3, R = 200 | 0,280 [0,266; 0,295] passa | **0,256 [0,232; 0,281] non passa** |
| $\Omega$ fissato dalla corsa γ = 0 (regola scartata) | 0,154 / 0,401: non passa | 0,190 / 0,477: non passa |

Le righe con $\tilde\gamma$ usano la regola di $\Omega$ ora fissata nel §3.9.

**Lettura e potenza di H-K4a** [I]:
- **Distorsione verso il basso.** La spinta si recupera, ma a γ = 0,3 la stima resta sotto di 0,02–0,04. La spinta alza le soglie dei lotti proposti, quindi $\hat p_{\mathrm{ott}}$, misurato a γ = 0, sovrastima la probabilità di ottenerli. La distorsione consuma parte del margine di ±0,05.
- **Pochi nuclei informativi.** Solo il 5–7% dei nuclei è in $\Omega$: l'informazione per replica è poca.
- **Potenza con R = 200.** Con una distorsione di −0,025 e una semiampiezza dell'IC di circa 0,015 (40 × 8.000) il test passa, ma con poco margine. A 20 × 4.000 la semiampiezza sale a circa 0,025 e il test non passa: con utilità vere più rumorose fallirebbe per imprecisione, non per difetto della metrica.
- **Decisione:** le corse di H-K4a passano a **R = 500** (§5.1, §5.6). A 40 × 8.000 la semiampiezza scende a circa 0,008; nel ripiego a 20 × 4.000, R = 500 passa nel pilota. Il costo è trascurabile: B6 impiega circa 0,1 s per replica.
- La soglia ±0,05 resta com'era: abbassarla dopo il pilota sarebbe una scelta fatta sui dati, anche se finti. La distorsione verso il basso si dichiara come limite della correzione $\hat p_{\mathrm{ott}}$.
- La forma B (δ) e il test di monotonia non sono stati pilotati [L].

**Altre verifiche del pilota** [V nei file]:
- le tre prove di Independent Markets (§5.7) passano;
- l'accettazione differita è stabile sulle liste e rispetta le capacità su 20 istanze piccole ($L=5$, $N=30$);
- su 3 + 3 istanze, B2 con il rilassamento e con il presolve spento ha dato l'ottimo del programma intero (gap 0). Non è una dimostrazione.

### 9.2 Deviazioni
- Ogni cambiamento dopo il commit va nella sezione "Deviazioni" in coda a questo file, con data, motivo, chi ha deciso e se prima o dopo aver visto esiti; va anche in `giornale/`. Le deviazioni del coordinatore si marcano "non di Dennis".
- Le analisi aggiunte dopo gli esiti sono esplorative. Le prove sono prove, non fonti.

## 10. Limiti noti prima di eseguire
- Soglie e parametri di comportamento, veto, uscita e feedback sono [H] senza fonte. Sono in parte coperti dalle celle di sensibilità.
- Il reddito non è validato. Gli studenti hanno un modello di reddito e di budget diverso (DD-1, DD-2).
- Superficie dei NIL per il criterio 4 non verificata [L]. I codici NIL coincidono [V, revisione]: lacuna chiusa.
- Capacità dei lotti da riusare: 2.898 alloggi, 37 lotti a 0 [V, revisione e calcolo]: lacuna chiusa.
- Lotto edificabile in ambito GFU (T9) [L].
- Risultati teorici marcati [L] non verificati sul testo.
- Separazione dal vero procedurale (§5.2 punto 7). Cecità del confronto parziale.
- Lotti molto disuguali per capacità: molti lotti con pochi posti anche con N = 8.000 [V, revisione]; diversità e riserve per lotto ne risentono.
- La regola per $\Omega$ (§3.9) è stata scelta dopo un pilota a utilità finte in cui l'alternativa non passava: la scelta non è cieca sul pilota.
- La correzione $\hat p_{\mathrm{ott}}$ di H-K4a è distorta verso il basso (§9.1); solo il 5–7% dei nuclei è informativo.
- B2 con DD-8 (a): l'interezza del rilassamento non è dimostrata; se manca, il programma intero può non chiudere entro 60 s e scatta il ripiego.
- I tempi vengono da 3 repliche su un solo hardware, senza preparatore, simulatore come processo separato e scrittura dei sigilli [I, pilota].

---

## 11. Correzioni dopo la revisione

**Difetti gravi**

| Voce | Cosa ho fatto |
|---|---|
| G1 | H-K3 contro **B4-R** (stesse riserve); tasso $e_c$ al posto di $X_c$; categorie testate fissate (T6); nota sull'identità contabile (§1.4). |
| G2 | Regola univoca: p-value bootstrap unilaterale contro la soglia; $p_H$ = massimo su condizioni e celle; primaria a 0,025; Holm a 0,025 sulle 7 secondarie; IC e Wilcoxon non decidono (§4.1). |
| G3 | Condizione di comparabilità per H-K1a, b, c, con esito "non interpretabile"; $\bar r$ sull'intersezione appaiata (§1.4, §3.1). |
| G4 | B6 con ricerca propria ($C_i$ = K ∪ m′ ∪ m); stessa dimensione di $C_i$ per tutti [DD-7]; celle σ_self ∈ {0,1; 1,0} e $m'=0$, più K, β e passo; H-K1c decisa solo su G2; riportato il σ_self di rottura (§5.3, §5.6). |
| G5 | Seme segreto $S$ con hash nel documento; `generatori()` e flusso [3] da $S$; riesecuzione in cartella pulita da parte del confronto con hash per replica; file dei veri e CSV di G3 fuori dal repo fino ai sigilli (§5.2, §5.5). |
| G6 | $\hat\gamma^{\mathrm{exc}}=\hat\gamma(\gamma)-\hat\gamma(0)$ sulla stessa replica; stimatore corretto $\tilde\gamma$; eventi coerenti ($\Omega_i$); "migliore" secondo l'autovalutazione; seconda forma di spinta (δ) con test di monotonia non circolare; distorsione a γ = 0 misurata nel pilota (§1.4, §3.9, §9). |

**Difetti**

| Voce | Cosa ho fatto |
|---|---|
| D1 | $d$ solo descrittivo [DD-6]; effetto minimo rilevabile dichiarato (§4.4). |
| D2 | Etichetta "regge al reddito" per tutte le ipotesi tranne H-K2, su 8 celle a R = 500 (§4.3). |
| D3 | H-D condizione 2 divisa in nuovo e recupero, regione tarata (§1.4). |
| D4 | $c^*$ = q50 dichiarato [H], con q05 e q95 e tabella dei valori (§3.0). |
| D5 | Lotti a capacità 0 esclusi; ordine "un posto a lotto, poi Hamilton"; distribuzione dei $q_\ell$ riportata (§2.4, §5.4). |
| D6 | Nelle celle FAR il totale cambia con $\kappa_T(\mathrm{FAR})$ (§5.4). |
| D7 | Test su $\tilde D^{\mathrm{cat}}$; $J$ su T\*; H-K4a solo su G2 base (§3.2, §3.4, §4.2). |
| D8 | Omofili con $i$ aggiunto; standardizzazione sugli $L$ lotti (§3.0). |
| D9 | Formula di Independent Markets letta sul testo (Def. 4.2, 5.1); tre prove con risultati attesi, di cui due distinguono la regola dalla media (§5.7). |
| D10 | Celle veto 90 e 95; placebo con la stessa struttura di $C_i$; $a_{\mathrm{sys}}-a_{\mathrm{plac}}$ letto con $I_{\mathrm{exc}}$ (§3.8, §5.6). |
| D11 | A4 sviluppato solo sui lotti sintetici con il seme pubblico (§5.2 punto 8). |
| D12 | Nove regole: (a) B3; (b) B4 con deviazioni individualmente stabili; (c) giri e standardizzazione di B6; (d) funzione di scelta sequenziale con riserve morbide; (e) B2 con vincoli morbidi; (f) deviazioni rieseguite dal metodo; (g) formato del sigillo; (h) valutatore scritto dal confronto; (i) budget di 72 h e catena di ripiego (§5.1, §5.2, §5.4). |
| D13 | Regola per le ancore fuori Milano in A2; i nuclei interessati si riportano a parte (§6). |

**Minori**

| Voce | Cosa ho fatto |
|---|---|
| M1 | Formula del rapporto bacino/capacità corretta (§2.4). |
| M2 | 7 secondarie; 197 repliche; 312 con Holm (§4.4). |
| M3 | Primaria unilaterale a 0,025 (§1.3, §4.1). |
| M4 | "Regge" = stessa decisione (§4.3). |
| M5 | Celle base, S5 e S2 dichiarate non appaiate sulle preferenze (§2.5). |
| M6 | Sostenibilità degli studenti come tabella deterministica (§3.3). |
| M7 | −0,05 = 1 posizione con $L=20$ (§5.4). |
| M8 | 41,9% sul bacino, 61,3% su T\* (§2.2). |
| M9 | Lacune dei codici NIL e della capacità dei lotti da riusare chiuse (§10). |

**Altro recepito dalla revisione**
- Regola "`generatori()` chiamata una volta sull'intera popolazione dei richiedenti della cella" (§2.5).
- Avvertenze del revisore su DD-1…DD-5 (§0.1).

**Conseguenze nuove delle correzioni**
- κ_T base passa da 5,22 a **4,86**: al denominatore ora c'è la capacità del bacino dei lotti (edificabili senza E00170, più i 2.898 alloggi da riusare).
- Bacino dei lotti: 345.
- Segnalato il lotto edificabile in ambito GFU (T9).
- Due scelte nuove per Dennis: **DD-6** ($d$) e **DD-7** (dimensione dell'insieme considerato).

### 11.1 Dopo il pilota (`esperimenti/prereg_pilota/PILOTA.md` §3)

| # | Ambiguità | Soluzione |
|---|---|---|
| 1 | Opzioni di HiGHS per B2; nessuna soluzione ammissibile entro 60 s | **DD-8** per Dennis; provvisorio (a): prima il rilassamento, programma intero solo se frazionario; 60 s di orologio misurati dall'esterno (§0.3, §5.1) |
| 2 | Se lo sforamento di B2 fa scattare il ripiego | Sì: ripiego automatico per tutti se B2 non dà una soluzione ammissibile in 60 s su una replica, o se un agente sfora le 72 h; gli esiti a 40 × 8.000 già sigillati non si aprono (§5.4) |
| 3 | Unità del budget | Per agente, sommando le varianti (§5.4) |
| 4 | Conto delle repliche | Regola degli hash degli input; `conto_esecuzioni.csv` pubblicato dal preparatore prima dell'avvio; deviazioni comprese; "non applicabile" se non cambia l'input (§3.6, §5.4) |
| 5 | $Q<L$ | $Q=\max(L,\cdot)$ (§5.4) |
| 6 | Vettore delle riserve con la banda C sovrapposta | Partizione di T\*: cinque categorie, banda C senza categoria, posti aperti; somma 1 (§5.7) |
| 7 | Riserve morbide nei metodi a passaggio unico | Secondo giro sui posti riservati vuoti, come posti aperti (§5.1) |
| 8 | Stabilità individuale in B4 | Denominatore = gli $N$ nuclei; solo descrittiva, quasi degenere per costruzione (§5.1) |
| 9 | $\Omega$ nella corsa con spinta | Soglie della corsa misurata; dichiarato che la scelta segue un pilota a utilità finte in cui $\Omega$ fissato da γ = 0 non passava mai (§3.9, §10) |
| 10 | $\tilde\gamma$ per replica | Rapporto delle medie sulle repliche; bootstrap sulle repliche (§3.9) |
| 11 | Su quali nuclei | Tutti gli $N$; fuori da $\Omega$ chi non ha lotti ottenibili in $C_i$ (§3.9) |
| 12 | Tipo di posto | Ottenibile se supera la soglia di almeno un tipo a cui ha diritto; un tipo con posti vuoti non ha soglia (§3.9) |
| 13 | Spinta A con $k^\star$ fuori lista | Inserito in testa, si toglie l'ultimo (§5.3) |
| 14 | Ordine nel flusso [3](c) | Feedback giro 1, giro 2, poi un'uniforme per nucleo per la spinta, estratta sempre (§5.5) |
| 15 | $K^{(2)}$, $K^{(3)}$ | Possono ripetere lotti già proposti (§5.1) |
| 16 | Omofili in $\ell^\star$ | Utilità vera con la quota controfattuale ($i$ aggiunto) sulla composizione finale (§3.9) |

**Altro:**
- §9.1 completato con i tempi, la dimensione risultante (40 × 8.000 con DD-8 (a)), $\hat\gamma(0)$ e $\hat p_{\mathrm{ott}}$ a 40 × 8.000 e a 20 × 4.000.
- Le corse di H-K4a passano a **R = 500**: con R = 200 nel ripiego il test non passava per imprecisione. La soglia ±0,05 non cambia.
- Regola nuova (§5.2 punto 9): preparatore, agenti dei metodi e chi sviluppa A4 non leggono `esperimenti/prereg_pilota/`.
- B1: "monogenitore" = `tip` ∈ {3, 4} della Base P [V]. Chiude un punto non verificato nel pilota.
- H-D condizione 1: la previsione "passa per costruzione" non vale più con il nuovo vettore delle riserve (§1.4).
- Stato, regola di arresto 1 e limiti (§10) aggiornati.

## Deviazioni
- **2026-11-28, chiarimenti prima di ogni esito (coordinatore, non di Dennis).** Cinque dettagli non fissati dal §5.1, decisi con la pre-registrazione di A4 e vincolanti anche per B6: aggiornamento dei pesi in blocco; segnali proiettati sul simplesso; α̂ = λ̂ = 1 in A4; spareggio all'indice di lotto più basso; ramo delle penalità di A4 provato su lotti costruiti a mano. Vedi `tesi/DECISIONI.md` (28/11). Il file `00_preregistrazione_congiunta.sha256` resta quello del congelamento: questa sezione è in coda e la differenza è tracciata da git.
- **2026-11-28, correzione di un conteggio prima di ogni esito (coordinatore, non di Dennis).** §5.6 "senza AdP (36 lotti: 27 + 9)": nel bacino dei 345 lotti gli AdP sono **32 (27 + 5)**; 4 lotti da riusare in AdP hanno capacità 0 [V, pre-registrazione di A1]. La cella esclude i 32 lotti AdP del bacino. Per il percentile nelle celle "lotti" il preparatore usa quello ricalcolato sul bacino della cella (A1 consegna entrambi) [H].
- **2026-11-29, decisioni di Dennis prima di ogni esito del confronto.** (1) braccio descrittivo B6-U (B6 con pesi uguali per tutti = media dei segnali proiettati; esplorativo, fuori da Holm); (2) α̂ = λ̂ = 1 ratificati, varianti descrittive α = λ ∈ {0; 0,5; 2}; (3) parità alla K-esima posizione contate, lotteria a seme pubblico 20261128 se > 1% dei nuclei dell'istanza; (4) le cinque scelte del 28/11 ratificate da Dennis, `aggiorna` proietta i segnali; (5) superficie: variante obbligatoria con fattore 0,85 e 1,18; (8) ancora "cura" nel criterio 0: medico più vicino al lotto, quello vicino alla residenza come variante obbligatoria. Dettaglio in `tesi/DECISIONI.md` (29/11).
- **2026-11-29, formato del sigillo (coordinatore, non di Dennis), prima di ogni esito.** §5.2 punto 4: i file del sigillo sono `.csv.gz` invece di `.parquet` (pyarrow non installato; si evita una dipendenza nuova). Stessi nomi e colonne. Scelte di lettura del preparatore H-P1…H-P25 accettate dal coordinatore (`esperimenti/preparatore/esecuzioni/`), fra cui le riserve "votate" (H-P15), che la congiunta non definisce.
- **2026-11-29, B2: riserve "un nucleo, un posto" (coordinatore, non di Dennis), prima di ogni istanza.** Il programma del §5.1 letto alla lettera contava due volte i nuclei che stanno in una categoria e nella banda C (circa il 13% dei posti riservati coperti solo sulla carta nelle istanze d'esempio). In B2 ogni nucleo assegnato copre al più un posto riservato, come nella funzione di scelta degli altri metodi. Motivo: non svantaggiare il concorrente della primaria. Dettaglio in `esperimenti/B2_ottimizzazione/`.
- **2026-11-29, valutatore (coordinatore, non di Dennis), prima di ogni esito.** (1) H-D condizione 4: si aggiungono le celle G1_ris_senza_C, G1_S5_ris_senza_C, G2_S5_ris_senza_C, tutte e quattro a R = 500 (il §4.2 le chiede, il §5.6 ne aveva una sola). (2) Etichetta di reddito per H-K4a: corse con spinta anche nelle popolazioni S9 e S10, solo B6, R = 500. (3) Esposizione: il netto equivalente entra nel file dei veri. (4) Sottogruppo "ancore fuori Milano": campo nell'istanza. (5) **Correzione documentale del §4.4:** la potenza 0,8 vale per cella; con la regola di intersezione sulle 4 celle la potenza della primaria all'effetto −0,05 − 0,125 sd è circa 0,43 [V, simulazione del valutatore]; serve circa −0,05 − 0,2 sd per 0,8 congiunta. La regola di decisione non cambia.
- **2026-11-29, preparatore, dopo la sua revisione e prima di ogni esito (coordinatore, non di Dennis).** (a) Riesecuzione pulita (§5.2 p.6 a): il simulatore registra ogni chiamata e risposta quando ha i veri; le corse vere le lancia il coordinatore con `PREP_VERI` impostato solo nel suo comando; la riesecuzione pulita usa il simulatore in modalità rigioco, senza veri e senza S, e si ferma su una chiamata non registrata; registro obbligatorio nelle 4 celle principali; contratto d'uso per variante (INTERFACCIA §2.2). (b) §5.3 e DD-7 (a): con le proposte le parti casuali di $C_i$ sono max(0, m − K), così B6, placebo e B6-U considerano tanti lotti quanti B5 (eccezione G2_m0: B5 5, B6 10). (c) κ_T calcolato (base 4,8566 invece di 4,86). (d) Omofili: l'autovalutazione è la standardizzazione di 0,3U + 0,7 s − penalità, quindi le penalità pesano 1/0,3 rispetto a U. (e) Parità: lo spareggio si decide per istanza con il conteggio del giro 1 e vale per i tre giri. (f) "Cambia input" = hash dei componenti e dei campi di `par` usati dalla variante. (g) Lotti GFU a capacità 0 esclusi dalla cella "con le GFU".
- **2026-12-01, decisioni di Dennis prima di ogni esito.** (1) A2 accettata con limiti dichiarati: il confronto riporta per ogni metodo la quota di nuclei assegnati ai lotti con accesso a una fermata servita oltre 1.200 s (e, descrittiva, fra 850 e 1.200 s); nuova cella "t̄ con i non raggiungibili esclusi" (G1 e G2, popolazione base, R = 200, tutti i metodi); il 150 è dichiarato come censura. (2) La cella "riserve votate" del §5.6 diventa "riserve proporzionali ai richiedenti", senza Independent Markets (dettaglio in `tesi/DECISIONI.md`, 1/12).
- **2026-12-01, preparatore fase 1-ter, prima di ogni esito (coordinatore, non di Dennis).** Correzioni alle deviazioni del 29/11: (a) il codice dei metodi può vedere `PREP_VERI`; le difese sono il rigioco senza veri (usi ingenui), `controlla_registro.py` (registro a blocchi con catena di hash, una cartella per agente) e la lettura del codice del §5.2 p.6 (b) (usi deliberati); il coordinatore svuota la cartella dell'agente prima della corsa e ne registra l'hash subito dopo. (b, h) Con le proposte |C_i| = max(K, m′ + m): uguale a B5 in tutte le celle, anche G2_m0, dove B6 considera i soli K proposti. (c) κ_T calcolato sulla T* di ogni popolazione: base e S5 4,8566; S9_q05 5,0573; S9_q09 4,6392; S10_s0 5,0583; S10_s1 5,0009; S3 7,3615; S2_stud50k 4,6852; S2_stud90k 5,0287 (con 4,86 fisso Q sarebbe del 4% più alto in S9_q05 e S10_s0 e del 51% in S3). (e) La parità decisa per istanza sul giro 1 è una scelta fra due letture; i conteggi dei giri 2–3 sono descrittivi. Testo completo in `esperimenti/preparatore/esecuzioni/02_fase1ter.txt` §4.
- **2026-12-08, registro di B6 (coordinatore, durante le campagne, prima di ogni valutazione).** Il simulatore (r. 145) salva nel registro i blob delle proposte delle corse deviate di B6 in G2_base r < 100, che non si registrano: 7.367 blob non citati da alcun blocco. Contengono solo proposte calcolate da B6. Spostati fuori dal registro con l'elenco degli hash (`esperimenti/B6_proposta/sigillo/blob_orfani_sha256.txt`); il controllo del registro dà "conforme". Il simulatore non si modifica durante le campagne.
- **2026-12-08, rinomina cieca in lettura (coordinatore, non di Dennis), dopo i sigilli e prima di ogni valutazione.** Il disco non basta per una copia rinominata degli esiti (circa 6,6 GB). La rinomina del §5.2 p.6 si fa in lettura con `esperimenti/confronto/metriche_cieche.py`: il coordinatore esegue la fase `metriche` del valutatore congelato (`valuta.py`, non modificato) sui file originali, sostituendo ogni variante con un codice casuale al momento della lettura e nei SIGILLO (copie anonime); la chiave sta fuori dal repo, nel registro solo il suo SHA-256. All'agente del confronto arrivano solo le tabelle con i codici: interpreta e scrive la §5 prima di ricevere la chiave. Provato su un blocco di B0 (solo la meccanica: colonne e codici, nessun valore letto).
- **2026-12-08, valutatore (coordinatore), dopo i sigilli e prima di ogni metrica.** Correzione di un difetto di codice: nelle celle con R = 200 il riuso delle varianti dalla cella base (R = 500) produceva tabelle di lunghezza diversa e fermava il calcolo. Si usano le prime R repliche della cella, come già prescritto dal §5.5. Una riga di `valuta.py`; i test del valutatore passano; nessun esito calcolato prima della correzione.
- **2026-12-09, conto delle esecuzioni (coordinatore), dopo le metriche cieche e prima della chiave.** La regola "cambia input" calcolata dagli hash confrontava i componenti della sola replica r000: per B0 nelle celle G1_DD1a e G2_DD1a dava 0, ma con DD-1 (a) la capacità totale Q cambia nelle altre repliche (verificato: r000 identica alla base, r001 e r002 diverse). Il controllo cieco del valutatore lo ha segnalato come violazioni di capacità negli esiti riusati. B0 è stato rieseguito in quelle due celle (R = 200, codice congelato, sigilli aggiunti) e le metriche delle due celle ricalcolate; il conto corretto (`cambia_input` = 1). Il coordinatore non ha comunicato all'agente del confronto a quale codice corrisponde B0.
- **2026-12-09, valutatore (agente del confronto), DOPO le metriche cieche e prima della chiave (commit fdbb3fa, 04:02).** La regola di riuso H-V12 riusava dalla cella base ogni codice assente, anche dove il conto non lo prevede. In `fase_decidi` è stato aggiunto un filtro, prima di ogni decisione, che toglie e registra in `_controllo_riuso`: (i) coppie (cella, variante) fuori dal conto; (ii) riusi dove il conto dice `cambia_input` = 1; (iii) coppie con violazioni di capacità o di riserve. Test 28/28. `valuta.py` passa da b7f79c71… a 4ebf8c85…, che è quindi del 9/12 e non del 29/11. Effetto su questa esecuzione: tolte solo le 66 coppie di B6-U fuori dalle celle principali; (ii) e (iii) vuote. **Scostamento dalla regola:** H-V12 e il §4.5 p.2 prevedono l'arresto per una violazione di capacità, mentre il punto (iii) la rimuove. Qui non è scattato. Per le prove future una violazione negli esiti propri ferma la prova e non si rimuove (revisione §7, C4).
- **2026-12-09, conto "cambia input" verificato su tutte le repliche (agente del confronto, dopo la chiave; revisione §7, C5).** Le 387 righe del conto con `cambia_input` = 0 e fonte "hash" sono state ricontrollate confrontando gli hash per variante dei manifest su tutte le repliche r < R, non solo su r000. Risultato: 0 righe con almeno una replica diversa e 0 manifest mancanti. Le altre 25 righe con 0 sono deviazioni del §3.6 per regola. Nessun passo da rilanciare.
- **2026-12-09, M5 smentita nei fatti (revisione §7, M2).** Il §2.5 (M5) dichiara le celle base e S5 "non appaiate sulle preferenze". Negli esiti le celle S5 hanno segnali, t̄, lotti, capacità e lotteria identici alla base; cambiano solo le giovani coppie. La differenza massima S5 − base è di 0,002 su r̄. Le 4 celle principali equivalgono quindi a 2 coppie quasi duplicate: "4 su 4" pesa come "2 su 2". Limite del disegno, registrato dopo gli esiti.
