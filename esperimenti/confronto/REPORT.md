# Confronto B0–B6: valutatore — report di sviluppo (esiti finti)

Testo preparato dall'agente del confronto (`revisore-metodologico` in quel ruolo) e scritto nel file dal coordinatore. Nessun esito vero, nessun seme S. Marche [V] [S] [I] [H] [L].

## 1. Ipotesi e soglia
Il valutatore restituisce i valori attesi su esiti finti costruiti a mano (congiunta §4.5 p.6). Soglia: tutti i controlli passano. Le soglie del confronto sono quelle del §4.2, non toccate.

## 2. Dati e fonti
Istanze d'esempio del preparatore (seme finto 12345, ingressi PROVVISORI); veri finti fuori dal repo; congiunta, INTERFACCIA.md e registro del preparatore [V]. Nessun esito vero, nessun seme S.

## 3. Metodo
- Due fasi: `metriche` sui soli codici anonimi; `decidi` dopo la chiave della rinomina.
- p bootstrap contro la soglia: $p=(1+\#\{b:\bar\Delta^*_b\in H_0\})/(B+1)$, con $B=10^4$ e seme 20261129; $p_H=\max_{k,z}p_{k,z}$; Holm a 0,025 sulle 7 secondarie.
- Letture [H] H-V1…H-V21 in `esecuzioni/00_preregistrazione.txt`.

## 4. Risultati
- 19/19 controlli passano [V]: funzioni di base contro versioni a forza bruta; metriche a mano; violazioni di capacità e riserve rilevate; sigilli finti da capo a fondo (cecità della fase 1, hash per replica, metodo casuale ≈ atteso, primaria che passa e che non passa con la chiave scambiata, secondarie, H-K4a, etichetta di reddito). Il test ha trovato un errore reale (minimo globale invece che del nucleo per gli esclusi in G), corretto.
- **Taglia e potenza della primaria** [V, simulazione, R = 500, Δ ~ N(μ; 0,2), 4 celle]: taglia per cella 0,025; a −0,05 − 0,125 sd potenza 0,816 per cella ma **0,430 sulle 4 celle insieme**; a −0,05 − 0,2 sd 0,988.
- Tempi stimati: metriche circa 4,4 h, decisione circa 1 min; disco circa 2,8 GB di cache [I].

## 5. Esito
**Sviluppo e congelamento.**
- 29/11: il valutatore passa in sviluppo (19/19). Poi cambia con il simulatore definitivo (1-bis, 1/12, 1-quater) e con la correzione R = 200 (8/12).
- 9/12, 04:02, **dopo le metriche cieche e prima della chiave:** aggiunto il filtro del riuso in `fase_decidi` (commit fdbb3fa; deviazione nella congiunta). Da qui l'hash attuale `valuta.py` 4ebf8c85…, 28/28 test.

**Confronto (9/12).**
- Le decisioni vengono da `valuta.py decidi`, eseguito con la chiave ecec996f… dopo il commit della §5 cieca. Dettagli in `risultati_ciechi.md` (prima della chiave) e `risultati_decisi.md` (dopo); tabelle in `risultati/decisi/`.
- **Riuso [V].**
  - Nessuna violazione e nessun riuso non ammesso. Tolte le 66 coppie di B6-U fuori dalle celle principali.
  - Il conto "cambia input" è verificato su tutte le repliche r < R (387 righe, 0 differenze; revisione C5). Il multiverso e le sensibilità sotto si possono quindi citare.

| Ipotesi | Decisione [V] | Numeri chiave [V] |
|---|---|---|
| **H-K1a (primaria)** | **passa** (p = 0,0001) | Δr̄(B6 − B2) da −0,256 a −0,273, soglia −0,05; comparabilità +0,06/+0,08; regge al reddito |
| H-K1c (B6 contro B5, G2) | passa (Holm, 1° gradino) | Δr̄ = −0,071; sull'intersezione −0,023 |
| H-K1b (B6 contro B1) | non interpretabile; in Holm con p = 1 [H] | comparabilità da −0,072 a −0,083 |
| H-K1d, H-K2, H-K3, H-D, H-S | non passano | p = 1, effetti di segno contrario (`risultati_decisi.md` §3) |
| H-K4a | passa, non regge al reddito, validità debole (p = 0,0043) | vedi (e) |
| B6 contro B6-U (descrittivo) | — | Δr̄ da −0,005 a −0,010 |

**Letture.**

**(d) H-K1a: il B2 pre-registrato è un avversario debole** [V, poi I; revisione C1].
- **Dati [V].**
  - **B2 serve poco T\*.** B2 assegna 70–72 nuclei di T\* (la lotteria B0 ne assegna 414, B6 304–399).
  - **Rango sugli assegnati.** r̄(B2) è di poco migliore della lotteria: B2 − B0 = −0,067 (G1) e −0,036 (G2).
  - **Rango con gli esclusi:** B2 è **peggiore** della lotteria, B2 − B0 = +0,030 (G1) e +0,034 (G2).
  - **B5 batte B2:** B5 − B2 = −0,11 (G1) e −0,19 (G2).
  - **Con gli esclusi (congiunta §3.1), Δ(B6 − B2) vale solo −0,045 (G1, IC [−0,046; −0,044]) e −0,061 (G2, IC [−0,061; −0,060]),** cioè intorno alla soglia.
  - **L'intersezione appaiata A_B6 ∩ A_B2 ∩ T\* conta in media 8,6 nuclei per replica in G1 e 10,1 in G2 (minimo 1).** Il −0,17/−0,19 sull'intersezione poggia quindi su circa 10 nuclei per replica: non basta a escludere un effetto di composizione.
- **Lettura [I].**
  - Per regola l'argomento bottom up non va riformulato.
  - Il test però non aveva potere di smentita contro un'allocazione dall'alto mirata a T\*: qualunque metodo con liste individuali batte questo B2.
  - La comparabilità pre-registrata è asimmetrica: protegge solo dal caso in cui B6 copra meno.
  - Un B2 mirato va pre-registrato da capo in F2, non aggiunto ora.

**(h) H-K1c: vantaggio su B5 piccolo e condizionato** [V, poi I; revisione C2].
- **Composizione [V].**
  - L'intersezione A_B6 ∩ A_B5 ∩ T\* conta in media 309 nuclei per replica in G2. Lì Δr̄ = −0,023: meno della soglia di 0,05. Il vantaggio è quindi in gran parte di composizione.
  - Con gli esclusi, B6 − B5 = −0,003 in G2 e +0,001 in G1.
- **σ_self di rottura contro B5 [V]:** 0,68 in G2 e 0,95 in G1.
- **Ricerca propria [V].** Senza ricerca propria (G2_m1_0) B6 − B5 = +0,019. Nel multiverso 8 celle su 72 non superano −0,05.
- **Lettura [I].** Per regola la raccomandazione non si toglie. Il vantaggio però è piccolo sui nuclei comuni e dipende da σ_self ≤ 0,68 e dalla ricerca propria.

**(e) H-K4a: passa, non regge al reddito, validità debole** [V, poi I; revisione C3].
- **Divisore piccolo [V].**
  - p̂_ott = 0,012, contro 0,082 nel pilota; γ̂(0) = 0,0095.
  - Il divisore (1 − γ̂(0))·p̂_ott = 0,0122 moltiplica per circa 82 un eccesso assoluto di circa 0,003.
- **Regime non pilotato [V].** I nuclei in Ω sono il 23,8% (mediana), contro il 6,6% del pilota.
- **Margine [V].**
  - Lo scarto a γ = 0,3 usa il 72% della banda; il margine sul bordo è 0,004.
  - Il p dipende dal seme del bootstrap: 0,0043, contro 0,0054 nella revisione. La decisione no.
- **Lettura [I].** Prima di usare I_exc in F2 come misura validata serve un pilota nel regime osservato.

**(f) Pesi personali e meccanismo** [I, esplorativa, non pre-registrata; revisione 7.5].
- **Pesi personali.** B6-U è quasi uguale a B6, quindi i pesi personali contano poco nelle celle principali.
- **Meccanismo di proposta.** B6 contro placebo vale da −0,06 a −0,15. L'idea che "conti il meccanismo di proposta" è però contraddetta da G2_m1_0: senza ricerca propria B6 − B5 = +0,019 e B6 − B2 = −0,035. Il vantaggio dipende anche dalla ricerca propria, non dalla sola proposta.

**(a) S5 quasi duplicata [V].**
- S5 cambia solo le giovani coppie: la differenza massima con la base è di 0,002 su r̄.
- "4 celle su 4" pesa come "2 su 2". Lo smentisce anche la congiunta §2.5 (M5): vedi le Deviazioni del 9/12.

**(b) Potenza [V, simulazione; poi I].**
- La potenza congiunta della primaria è 0,43, a −0,05 − 0,125 sd.
- Sul rango degli assegnati lo scarto osservato è di circa 5 volte la soglia, ma con gli esclusi è vicino alla soglia (d).
- Le secondarie che non passano hanno p = 1 per effetti di segno contrario.

**(c) J dominata dall'esclusione [V].** Circa il 90% di T\* resta escluso, e J va da 0,08 (B0) a 0,997 (B2).

**(g) Cecità [V, poi I].**
- **Cosa era visibile prima della chiave.**
  - B0 era identificabile dai messaggi di commit e dal conto.
  - B6 si riconosce per costruzione: Ω, a_sys e le corse con spinta esistono solo per i suoi codici.
  - B2 si riconosce dai pochi assegnati.
- **Su cosa poggia la garanzia.** Sulla regola meccanica (codice e soglie fissati prima), non sulla cecità.
- **Riesecuzione pulita.** Le celle non principali e le corse deviate di B6 non ce l'hanno.

**Lettura per CONFRONTO §4.3 [I].**
- **Argomento bottom up.** Per regola non va riformulato, ma il test non poteva smentirlo contro un'allocazione dall'alto mirata (d).
- **Raccomandazione contro B5.** Per regola non si toglie. Il vantaggio è piccolo sui nuclei comuni e dipende da σ_self e dalla ricerca propria (h).
- **Affermazioni non sostenute.** I dati simulati non sostengono le affermazioni su invidia, diversità, esposizione, decompressione e scrematura.

## 6. Limiti
- **Riesecuzione pulita.** Il §5.2 p.6 (a) copre solo 20 repliche per cella principale. Mancano le celle non principali e le corse deviate di B6, quindi il guadagno dalla manipolazione di B6 (esplorativo) è senza riesecuzione pulita.
- **Comparabilità asimmetrica** e B2 non mirato a T\* (§5 d): limite del disegno.
- **Celle principali non indipendenti** (S5 ≈ base; congiunta, Deviazioni del 9/12, M5).
- **J dominata dall'esclusione; H-K4a fuori dal regime del pilota.**
- **Esposizione E.** Usa `netto_eq` se è nei veri, altrimenti l'ISEE proxy. Non ho controllato quale dei due sia stato usato, perché i veri sono fuori dal mio perimetro [L].
- **Indipendenza (M3).** Valutatore, controllo del codice, riesecuzione pulita e decisioni sono dello stesso agente. La revisione del §7 è di una sessione diversa.
- **Mondo reale.** Le metriche sono simulate: per H-D e H-S la parte sul mondo reale resta [L].

## 7. Revisione indipendente
Scritta il 9/12 dal `revisore-metodologico`, in una sessione che non ha scritto `valuta.py` e non ha eseguito né metodi né metriche. Ho letto: congiunta §1–§5, §8, §9 e Deviazioni; questo REPORT; `risultati_ciechi.md`; `risultati_decisi.md`; `risultati/decisi/` (CSV, JSON, SHA256); `controllo_codice.md`; `riesecuzione_pulita.md`; i diff di `valuta.py` e `test_valuta.py`; i commit da fdbb3fa a 3a8377f. Non ho letto `prereg_pilota/` né `/root/prep_privato` (quindi neppure la chiave).

**Verdetto: accettato con riserve.** La regola pre-registrata è applicata correttamente e i numeri decisivi si riproducono. Nessun difetto grave invalida le decisioni, quindi la regola d'arresto (§8 p.5) non scatta. La lettura del §5, però, è in più punti più forte dei dati. Le correzioni C1–C5 vanno fatte prima della Sintesi.

### 7.1 Verifiche eseguite
- **Integrità [V].** Gli SHA-256 dei 7 file in `risultati/decisi/` coincidono con `SHA256.txt`. `valuta.py` = 4ebf8c85…; `metriche.csv.gz` = eafb1443…, uguale a `grandi_sha256.txt`. Lo SHA della chiave (ecec996f…) è nel registro dal commit d7b5d76 (8/12, 21:58), prima delle metriche.
- **Regola [V, confronto con la congiunta §1.3, §1.4, §4.1–§4.3].** Coincidono: soglie, p bootstrap contro la soglia con B = 10.000, p_H come massimo, comparabilità ≥ −0,02 con esito "non interpretabile", Holm a 0,025 su 7 (1° gradino α = 0,00357), IC al livello del gradino, H-K1c solo su G2, etichetta di reddito sulle 4 celle S9/S10. Una lettura non scritta nella congiunta: H-K1b "non interpretabile" entra in Holm con p = 1. È conservativa e non cambia nulla [I].
- **Ricalcolo indipendente** [V; script mio, fuori dal repo, `scratchpad/rev7/ricalcolo.py`, con bootstrap a seme 7, diverso da quello del valutatore]. L'ho fatto sulle metriche per replica, usando le corrispondenze codice→metodo di `risultati_decisi.md` §0. Con quelle corrispondenze ritrovo i valori di `condizioni.csv` alla 4ª cifra: è un riscontro di coerenza, non una verifica della chiave [I].
  - **H-K1a.** Δr̄ = −0,2727 / −0,2562 / −0,2705 / −0,2559, con p = 0,0001 in tutte e 4 le celle. Comparabilità +0,058 / +0,082. In **nessuna** delle 2.000 repliche Δr̄ supera −0,063.
  - **H-K4a.** γ̂(0) = 0,0095; p̂_ott = 0,0123; γ̃(0,1) = 0,0885; γ̃(0,3) = 0,2638; exc(0,5) = 0,0113; exc(1) − exc(0,5) = 0,0069. Al bordo inferiore di γ = 0,3 trovo p = 0,0054 (il valutatore dà 0,0043); IC 95% [0,2536; 0,2740]. Stessa decisione.
- **Non verificato [L].** Non ho rieseguito `valuta.py decidi`, perché la chiave è fuori dal mio perimetro. Non ho rieseguito `test_valuta.py`: non ho trovato i veri finti. Mi mancano anche le dimensioni dell'intersezione appaiata B6∩B2∩T\*, che `intersezione.csv` non riporta.

### 7.2 Difetti gravi
Nessuno che invalidi l'applicazione della regola o le decisioni.

### 7.3 Da correggere
1. **La primaria ha un avversario debole: il risultato vale per la regola, ma dice poco sulla tesi.**
   - **Dati [V, `riepilogo.csv`, celle base].**
     - r̄(B2) = 0,58: vicino alla lotteria (B0 0,615–0,648) e a B3 (0,56–0,59).
     - B2 assegna 70–72 nuclei di T\* su circa 825 posti; la lotteria ne assegna 414.
     - Anche B5 batte B2 di −0,11 (G1) e −0,19 (G2).
     - Sul rango **con gli esclusi**, che la congiunta §3.1 chiede di riportare sempre, Δ(B6 − B2) vale solo −0,045 (G1) e −0,061 (G2), cioè intorno alla soglia. Il §5 non lo riporta.
   - **Lettura [I].** Il contrasto confronta "liste individuali" con "un solo vettore w̄ e un obiettivo che sceglie fuori da T\*". Qualunque metodo con liste individuali lo vince (B1, B4, B5). La comparabilità pre-registrata è asimmetrica: protegge solo dal caso in cui B6 copre meno. È un limite del disegno, non un errore di esecuzione. L'intersezione (−0,17/−0,19) esclude un effetto di sola composizione, ma su un numero di nuclei che non conosciamo.
   - **Cosa può dire:** sotto la regola, B6 batte il B2 pre-registrato in modo netto e robusto (reddito, t̄, σ_self, 71/72 celle del multiverso).
   - **Cosa non può dire:** che la scelta batta un'allocazione dall'alto ragionevole, cioè un B2 che miri a T\* o usi i segnali individuali.
   - **Correzione C1.** Nel §5:
     - riportare Δr̄ con gli esclusi, il confronto B2 ≈ B0, B5 − B2 e la dimensione dell'intersezione;
     - riscrivere la lettura per CONFRONTO §4.3 così: "per regola non va riformulato; il test non aveva potere di smentita contro un'allocazione dall'alto mirata a T\*";
     - un B2 mirato va pre-registrato da capo in F2, non aggiunto ora.
2. **H-K1c è letta in modo troppo forte.** "La raccomandazione contro B5 resta in piedi" non regge così com'è.
   - **Composizione.** Sull'intersezione la differenza è solo −0,023, meno della soglia: il vantaggio è in gran parte di composizione.
   - **σ_self di rottura [V, `sigma_rottura.csv`].** In G2 B6 smette di battere B5 di 0,05 a **σ_self ≈ 0,68** (in G1 a 0,95). La congiunta §5.3 chiede di riportarlo, ma il REPORT e `risultati_decisi.md` lo danno solo per B2.
   - **Ricerca propria.** Senza ricerca propria (G2_m1_0) B6 fa peggio di B5: +0,019. 8 celle su 72 non superano la soglia.
   - **Correzione C2.** Riportare il σ_self di rottura contro B5. Scrivere "non si toglie per regola; vantaggio piccolo sui nuclei comuni, dipendente da σ_self ≤ 0,68 e dalla ricerca propria".
3. **H-K4a è fragile.** Confermo il §5 (e) e aggiungo tre dati.
   - **Divisore piccolo [V].** (1 − γ̂(0))·p̂_ott = 0,0122: la correzione moltiplica l'eccesso per circa 82, e l'eccesso a γ = 0,3 vale circa 0,003 in termini assoluti.
   - **Regime non pilotato [V].** I nuclei in Ω sono una mediana di 1.902 su 8.000 per replica (23,8%), contro il 6,6% del pilota.
   - **Margine.** Il margine sul bordo inferiore è 0,004, e il p dipende dal seme del bootstrap (0,0043 contro 0,0054), anche se la decisione no.
   - **Correzione C3.** Titolo "passa, non regge al reddito, validità debole". Prima di usare I_exc in F2 come misura validata, rifare un pilota nel regime osservato.
4. **Valutatore modificato dopo le tabelle cieche, senza deviazione nella congiunta.**
   - **Cosa è cambiato [V, diff fdbb3fa].** Il 9/12 alle 04:02 `fase_decidi` è stato cambiato dopo le metriche cieche e prima della chiave: un filtro che toglie varianti fuori dal conto, riusi non ammessi e coppie con violazioni.
   - **Cosa diceva la regola.** H-V12 (`esecuzioni/00_preregistrazione.txt`) diceva "anomalia da fermare (§8)"; la congiunta §4.5 p.2 prevede l'arresto se la capacità è superata. Il filtro (c) sostituisce un arresto con una rimozione silenziosa.
   - **Effetto in questa esecuzione [V, `decisioni.json`].** Nullo sulle decisioni: `violazioni_tolte` e `riuso_non_ammesso_tolto` sono vuoti; tolte solo le 66 coppie B6-U.
   - **Dove non è documentato.** Il cambiamento è solo in `risultati_ciechi.md` §0.2 e nel registro, non nella sezione Deviazioni della congiunta né in `giornale/`. Inoltre il §5 ("Sviluppo (29/11)… congelato: 4ebf8c85…") fa credere a un congelamento del 29/11, mentre quell'hash è del 9/12.
   - **Correzione C4.** Registrare la deviazione con data, autore e il fatto che è avvenuta dopo le metriche cieche. Correggere la frase. Per il futuro, una violazione negli esiti propri deve far scattare l'arresto, non la rimozione.
5. **Conto "cambia input" calcolato sulla sola r000.**
   - **Il problema [V, `conto_esecuzioni.csv`].** 412 righe hanno `cambia_input` = 0, decise con la stessa regola che in DD1a ha sbagliato. Gli altri casi sono controllati solo dall'assenza di violazioni, e questo non rileva un riuso con input diverso che resta dentro i vincoli.
   - **Portata [I].** Tocca solo le celle non principali (multiverso, σ di rottura, sensibilità), non le decisioni. Le 4 principali non hanno riuso; nelle celle di reddito e in quelle senza riserva C le grandezze decisive sono di B6, che ha esiti propri.
   - **Correzione C5.** Ricalcolare il conto sugli hash di tutte le repliche prima di citare il multiverso. Fino ad allora, nel §5 "controllo del riuso pulito" diventa "nessuna violazione rilevata; conto verificato solo sulla r000".

### 7.4 Rottura del cieco (punto 5) e deviazioni (punto 6)
- **Il cieco [V].**
  - I commit 47f67cc e 8c82132, e la riga di Deviazioni aggiunta in 47f67cc, nominano B0 e le celle DD1a. Il conto pubblico, che prima della correzione aveva una sola variante con `cambia_input` = 0 in DD1a, lo lasciava già dedurre.
  - Inoltre il codice di B6 si riconosce per costruzione: Ω, a_sys e le corse con spinta esistono solo per i codici di B6 (`CONFRONTO_SPINTA_VARIANTE`). B2 si riconosce dai pochi assegnati.
  - Tempi: la §1–§5 cieca è stata committata in fdbb3fa (04:02:46), 67 s prima di 47f67cc. Dopo la fuga è stata scritta solo la §6 descrittiva.
- **Impatto [I].** Nessuno sulle decisioni: sono meccaniche, prese da codice e soglie fissati prima. B0 entra solo in H-S, che non passa con p = 1. La garanzia quindi poggia sulla regola meccanica, non sulla cecità, che per B6 era di fatto nulla. Va scritto così nel §5 (g). La frase della deviazione del 9/12 ("non ha comunicato…") è vera alla lettera, ma fuorviante.
- **Riesecuzione di B0 nelle celle DD1a: legittima [V].** Codice congelato, metodo deterministico, prima della chiave, registrata nella congiunta, A2 chiusa (200/200 `sha_ok`, nessuna violazione).
- **Correzione R = 200: legittima.** Fatta prima delle metriche e conforme al §5.5 (prime R repliche).
- **Blob orfani di B6: legittimi e verificabili.** C'è l'elenco di 7.367 hash. Però "registro conforme" vale solo dopo averli tolti, e le corse deviate di B6 non si rigiocano: il guadagno dalla manipolazione di B6 (esplorativo) resta senza riesecuzione pulita [I].
- **Rinomina in lettura: legittima.** Registrata prima delle metriche, con l'hash della chiave messo prima dell'uso.

### 7.5 Affermazioni più forti dei dati (punto 7)
- "La raccomandazione contro B5 resta in piedi": vedi 7.3 punto 2.
- "L'argomento bottom up non va riformulato": vero per regola, ma da accompagnare con 7.3 punto 1.
- (f) "Conta il meccanismo di proposta": è esplorativa ed è contraddetta da G2_m1_0, dove senza ricerca propria B6 − B5 = +0,019 e B6 − B2 = −0,035. Va marcata [I] con questo controesempio, oppure tolta.
- (g) "Senza effetto sulla primaria": è vero solo perché la regola è meccanica (7.4).

### 7.6 Minori
- **M1.** Il §6 Limiti è ancora quello dello sviluppo ("G1 e G3 non collaudati", "`b4_registro` non letto", "R = 200 non provate"): va aggiornato al confronto.
- **M2.** Base e S5 hanno segnali identici. L'affermazione della congiunta §2.5 (M5, "non appaiate") è smentita nei fatti: va nei limiti della congiunta, non solo nell'avvertenza (a).
- **M3.** Riesecuzione pulita, controllo del codice e decisioni sono dello stesso agente che ha scritto `valuta.py`. È dichiarato; resta una dipendenza.
- **M4.** H-K1b entra in Holm con p = 1: dichiararlo come lettura [H].

### 7.7 Correzioni richieste (sintesi)
- **C1–C3:** riscrivere le letture del §5 e aggiungere i numeri mancanti (Δr̄ con gli esclusi, B2 contro B0, B5 − B2, dimensione dell'intersezione, σ_self di rottura contro B5).
- **C4:** deviazione del valutatore del 9/12 nella congiunta e in `giornale/`.
- **C5:** conto ricalcolato su tutte le repliche prima di citare il multiverso.
- **M1–M4.**

Nessuna richiede di rieseguire metodi o di cambiare decisioni.

## 8. Cosa passa alla prova successiva
Fatto: revisione indipendente (§7), "accettato con riserve". Risposte punto per punto (9/12, agente del confronto):
- **C1.** Fatto nel §5 (d): aggiunti Δr̄ con gli esclusi (−0,045 in G1, −0,061 in G2), B2 contro B0 (−0,067/−0,036; con gli esclusi +0,030/+0,034), B5 − B2 (−0,11/−0,19) e la dimensione dell'intersezione (8,6/10,1 nuclei per replica). Lettura riscritta.
- **C2.** Fatto nel §5 (h): σ_self di rottura contro B5 (0,68 in G2, 0,95 in G1), intersezione (309 nuclei, −0,023), G2_m1_0 (+0,019). "Resta in piedi" sostituito con "non si toglie per regola; vantaggio piccolo e condizionato".
- **C3.** Fatto nel §5 (e): titolo "validità debole", divisore 0,0122, Ω al 23,8%, margine 0,004, dipendenza del p dal seme; serve un pilota nel regime osservato prima di F2.
- **C4.** Aggiunta la deviazione datata nella congiunta (filtro di `fase_decidi`, dopo le metriche cieche, con lo scostamento dall'arresto del §4.5 p.2). Corretta la frase sul congelamento. Il giornale lo aggiorna il coordinatore.
- **C5.** Conto "cambia input" ricontrollato su tutte le repliche: 387 righe, 0 differenze, nessun manifest mancante. Niente da rilanciare; deviazione registrata. Script in scratchpad, fuori dal repo.
- **M1.** §6 aggiornato al confronto.
- **M2.** Deviazione del 9/12 nella congiunta (M5 smentita nei fatti).
- **M3.** Dichiarato nel §6.
- **M4.** H-K1b in Holm con p = 1 marcata [H] nella tabella del §5.
- **(f) e (g).** Corrette secondo il §7.5 e il §7.4.
- **Decisioni.** Nessuna cambia.
Prossima prova: Sintesi; in F2 un B2 mirato a T\* pre-registrato da capo e un pilota di H-K4a nel regime osservato.
Uso: `PREP_VERI=<veri> CONFRONTO_LAVORO=<cache fuori repo> python3 -I valuta.py metriche <dati>::<SIGILLO.txt> ...`; poi `python3 -I valuta.py decidi <chiave.json>`. Test: `PREP_VERI=<veri finti> python3 -I test_valuta.py <cartella>`.
