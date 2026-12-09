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
**Sviluppo (29/11).** Il valutatore passa in sviluppo, poi viene congelato: `valuta.py` 4ebf8c85…, dopo la correzione del riuso del 9/12, 28/28 test.

**Confronto (9/12).** Le decisioni vengono da `valuta.py decidi`, eseguito sulla chiave ecec996f… dopo il commit della §5 cieca. Dettagli in `risultati_ciechi.md` (prima della chiave) e `risultati_decisi.md` (dopo); tabelle in `risultati/decisi/`. Controllo del riuso pulito: tolte solo le 66 celle non principali di B6-U, fuori dal conto [V].

| Ipotesi | Decisione [V] | Numeri chiave [V] |
|---|---|---|
| **H-K1a (primaria)** | **passa** (p = 0,0001) | Δr̄(B6 − B2) da −0,256 a −0,273, soglia −0,05; comparabilità +0,06/+0,08; regge al reddito |
| H-K1c (B6 contro B5, G2) | passa (Holm, 1° gradino) | Δr̄ = −0,071; intersezione −0,023 |
| H-K1b (B6 contro B1) | non interpretabile | comparabilità da −0,072 a −0,083 |
| H-K1d, H-K2, H-K3, H-D, H-S | non passano | p = 1, direzione contraria (vedi `risultati_decisi.md` §3) |
| H-K4a | passa (p = 0,0043) | non regge al reddito; misura fragile |
| B6 contro B6-U (descrittivo) | — | Δr̄ da −0,005 a −0,010 |

**Avvertenze che accompagnano ogni lettura:**
- **(a) S5 quasi duplicata [V].** S5 cambia solo le giovani coppie. La differenza massima con la base è di 0,002 su r̄. Le 4 celle principali sono quindi 2 coppie quasi duplicate, e "4 celle su 4" pesa come "2 su 2".
- **(b) Potenza [V, simulazione].** La potenza congiunta della primaria è 0,43 a −0,05 − 0,125 sd. Qui non conta: lo scarto osservato è di circa 5 volte la soglia. Le secondarie che non passano hanno p = 1 per effetti di segno contrario, non per mancanza di potenza [I].
- **(c) J dominata dall'esclusione [V].** Circa il 90% di T\* resta escluso. J va da 0,08 (B0) a 0,997 (B2) e misura soprattutto chi resta fuori. H-K1d si legge con questa avvertenza.
- **(d) Comparabilità [V, poi I].**
  - B2 assegna solo circa 70 nuclei di T\*, con J = 0,997 e scrematura 0,70.
  - La primaria regge sull'intersezione appaiata (−0,17/−0,19), ma vale per questo B2 e non per l'allocazione dall'alto in generale.
  - H-K1b non è interpretabile.
- **(e) Fragilità di H-K4a [V, poi I].**
  - p̂_ott = 0,012, contro 0,082 nel pilota; γ̂(0) = 0,0095.
  - Lo scarto a γ = 0,3 usa il 72% della banda.
  - Non regge al reddito.
  - Vale come validità debole della misura di influenza.
- **(f) [I] I pesi personali di B6 contano poco** (B6-U quasi uguale a B6). Conta il meccanismo di proposta (B6 contro placebo: da −0,06 a −0,15). È una lettura dei dati, non un'ipotesi pre-registrata.
- **(g) Celle senza riesecuzione pulita; cecità parziale [V].** Le celle non principali non hanno riesecuzione pulita. Un codice è stato rivelato dai messaggi di commit prima della chiave, senza effetto sulla primaria.

Lettura per CONFRONTO §4.3 [I]:
- l'argomento bottom up **non** va riformulato contro questo B2;
- la raccomandazione contro B5 resta in piedi (H-K1c);
- le affermazioni su invidia, diversità, esposizione, decompressione e scrematura **non** sono sostenute dai dati simulati.

## 6. Limiti
- G1 e G3 non collaudati (mancano veri finti); celle a R = 200 con riuso reale non provate; `b4_registro` non letto.
- Esposizione E con l'ISEE come proxy finché `netto_eq` non è nei veri.
- La potenza dichiarata nel §4.4 vale per cella, non per la primaria sulle 4 celle (sopra).
- Cecità parziale (§5.2 p.6).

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
Fatto: valutatore congelato (4ebf8c85…) e decisioni prese il 9/12. Prossima prova: revisione indipendente (§7) dei risultati decisi da parte di un revisore che non ha scritto valuta.py. I percorsi dei veri si ricevono solo dopo la chiusura di tutti i sigilli.
Uso: `PREP_VERI=<veri> CONFRONTO_LAVORO=<cache fuori repo> python3 -I valuta.py metriche <dati>::<SIGILLO.txt> ...`; poi `python3 -I valuta.py decidi <chiave.json>`. Test: `PREP_VERI=<veri finti> python3 -I test_valuta.py <cartella>`.
