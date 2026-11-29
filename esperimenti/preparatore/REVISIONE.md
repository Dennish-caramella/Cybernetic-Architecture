# Revisione indipendente — preparatore delle istanze, fase 1

Revisore: `revisore-metodologico`. Non ho scritto né eseguito il preparatore. Data: 2026-11-29.
Letti: `REPORT.md`, `esecuzioni/00_preregistrazione.txt` (H-P1…H-P25), `esecuzioni/registro.txt`, `prepara.py`, `nuclei_sim.py`, `veri.py`, `INTERFACCIA.md`, `test_prepara.py`, `conto_esecuzioni.csv`, `istanza_esempio/LEGGIMI.md`; congiunta §0, §2, §3.0–§3.11, §4.5, §5.1–§5.7, §9.1, §11, "Deviazioni"; `tesi/DECISIONI.md` (29/11); `P_popolazione_v4/run.py` (generatori, genera, ancore, esegui); `A4_raccomandazione/a4.py` (proietta, proponi). **Non letto**: `esperimenti/prereg_pilota/`.
Marche: [V] verificato in questa sessione; [I] inferenza; [H] scelta; [L] lacuna.

## 0. Cosa ho rieseguito

Tutto in una copia nello scratchpad, con collegamenti in sola lettura alle basi; nessun file del repo sovrascritto.

- **Esempio rigenerato** (`prepara.py esempio`, seme finto 12345). Con gli ingressi A2 del commit 06a4662 (`lotti_ordine.csv` f869301f…, `criterio3_servizi_piedi.csv` 45a7c01a…), manifest, `_comp/` (142 file) e `da_atteso.npz` coincidono **byte per byte** con il repo [V]. Con gli ingressi A2 di oggi no: vedi D5.
- **Test**: `test_prepara.py` dà 12/12 "passa" sulla copia, in 13 s [V].
- **Conto**: `prepara.py conto` riproduce identico `conto_esecuzioni.csv`. Risultano 71 celle e 19.000 repliche-cella; le somme per agente sono quelle del REPORT [V].
- **Controlli miei** (script in `…/scratchpad/rev_prep/script/c1.py`, `c2.py`, `c3.py`):
  - dimensione di $C_i$;
  - accesso allo stato interno del simulatore;
  - oracoli dell'API;
  - tempi di `veti`;
  - riserve nelle istanze piccole;
  - vettore "votate";
  - GFU a capacità 0.

## 1. Risposte alle domande

**1. Conformità alla congiunta.** Corretti [V, codice e test]:
- Q e Hamilton (§5.4);
- vettore delle riserve (riproduce i valori del §5.7);
- funzione di scelta (§5.1);
- Independent Markets (prove 1–3 del §5.7);
- flussi pubblici (`spawn_key=(r,k)`, uguale a `spawn(500)[r].spawn(7)[k]`);
- flusso segreto [3] con l'ordine (a), (b), (c) del §5.5: giro 1 (N,K), giro 2 (N,K), un'uniforme per nucleo sempre estratta;
- ricostruzione di kd/xs/thr (t06 su seme pubblico; `generatori` ripetuto in `scrivi_veri` con assert);
- utilità vera del §3.0: criteri, penalità α e λ, G1/G3, i cinque tipi di G2, omofili con $i$ aggiunto (t12).

Non conformi:
- **(i)** la dimensione di $C_i$ in B6, B6-placebo e B6-U (D1);
- **(ii)** il simulatore: non restituisce utilità, ma le lascia leggibili nel processo del metodo, e tre funzioni pubbliche funzionano da oracolo sui veri (D2).

**2. Le scelte H-P.** Quasi tutte sono letture ragionevoli. Cambiano la sostanza:
- **H-P15**: le riserve "votate" diventano "proporzionali al bacino invece che a T\*" (D4);
- **H-P10** nelle celle di popolazione e **H-P18**: sono letture, ma vanno dichiarate (M1, M2);
- **H-P24**: la parità si decide per giro e non per istanza come in DECISIONI 29/11 p.3 (M3);
- **H-P19, H-P20, H-P22, H-P23, H-P25**: accettabili (M4, M5).

**3. Conto e tempi.**
- Il conto riproduce i numeri dichiarati e la logica per campi è corretta.
- La promessa di ricalcolarlo "dagli hash dei componenti" non è realizzabile così (D6).
- Le ore di B4 non sono credibili: il simulatore costa 0,63 ms per chiamata di `veti` (D3).

**4. Seme e cecità.**
- S non esce dal preparatore: si legge solo da `PREP_SEME` nel passo `veri` e non si scrive mai [V, codice].
- Gli stati PCG64 in `$PREP_VERI/stati.json` (128 bit di stato più l'incremento, per r = 0…499 e j = a, b, c) ricostruiscono **esattamente** tutto il rumore (a), (b), (c) a chi li legge [V, t04]. Stanno però nella stessa cartella dei parametri veri: chi la legge ha già la verità, e S non aggiunge nulla.
- Il punto debole è un altro: li legge `veri.py`, importato da `nuclei_sim.py` **nel processo dell'agente del metodo**, che quindi deve avere `PREP_VERI` nell'ambiente (D2).

**5. Blocco sui t̄ di S9 e S2.** Il blocco è reale [V, `run.py`]:
- **S9** cambia `q2` (r. 312–314), quindi `percettori`, quindi il numero di ancore di lavoro estratte da R[4] (r. 376–377): tutte le estrazioni successive si spostano.
- **S2** cambia il numero di studenti (R[5], r. 342): cambiano le righe dei richiedenti e le ancore università. Le ancore dei residenti, per lettura del codice, restano uguali [I].
- `prepara.py` si ferma se manca `tbar_<pop>.npy` [V].

---

## 7. Revisione indipendente

### Difetti gravi (da correggere prima di ogni istanza vera)

**D1 — B6, B6-placebo e B6-U considerano 20 lotti invece di 15 (DD-7 (a)).**

*Prova.* `nuclei_sim.lista` usa per i casuali `p["m"]` = 10 anche quando ci sono le proposte (r. 57). La congiunta (§5.3 e DD-7 (a)) chiede per B6 K = 5, m′ = 5, **m = 5**, "in tutti i casi 15 lotti". Contando i lotti ammessi con `kmax` = L sull'esempio:
- senza proposte, $|C_i|$ = 15 per tutti;
- con 5 proposte, $|C_i|$ = **20 per tutti** [V, c1.py].

`INTERFACCIA.md` (§2, "più `m` casuali") lo prescrive agli agenti. t08 controlla solo che la lista abbia 10 lotti distinti e non lo vede.

*Effetto.* È esattamente il vantaggio che DD-7 (a) voleva togliere: "B6 vincerebbe anche solo perché considera più lotti". Tocca H-K1c e tutte le comparazioni B6–B5.

*Correzione.* Con proposte, i casuali sono $m_{B6}=\max(0,m-K)$; nella cella `G2_mL` restano tutti i lotti. Va deciso e scritto il caso delle celle K = 3, K = 10, m′ = 0 e m = 0: propongo "$|C_i|$ di B6 = $|C_i|$ di B5 quando possibile". Poi:
- un test che verifichi $|C_i|$ uguale per B5 e B6 in ogni cella;
- correzione di INTERFACCIA §2.

**D2 — Il simulatore non restituisce utilità ma le espone. Tre funzioni pubbliche sono oracoli sui veri.**

*Prove* [V, c1.py, c2.py, solo chiamate pubbliche o attributi del modulo]:
- (a) `nuclei_sim._S` contiene `z` (utilità vera standardizzata), `uhat`, `omofilo` (tipo vero), `jpref` e `lpref`. `veri.utilita(ist)` si può chiamare nel processo del metodo, e `PREP_VERI` è nell'ambiente. t08 stesso legge `ns._S["uhat"]`.
- (b) `segnale_deviato(cella, r, i)` accetta **qualunque** nucleo, non solo `dev`. Dal rapporto con il segnale proiettato rivela l'argmax dei pesi veri per 7.978 nuclei su 7.980.
- (c) `veti(cella, r, [i, x], y)`, con x e y di altre categorie e y vicino a i nei segnali, indovina il tipo omofilo vero nel **100%** dei primi 2.000 nuclei.
- (d) `lista(…, proposte=blocchi, delta=1e6)` restituisce l'ordine di $\hat u$ dentro ogni blocco di 5: con 8 chiamate si ha l'ordine per blocchi, con poche altre l'ordine completo.
- (e) `risposte` si può chiamare quante volte si vuole con gli stessi uniformi: proposte diverse sondano $z$.

Un metodo (per esempio B2 o B3) potrebbe usare questi canali "dentro l'interfaccia": il controllo §5.2 p.6 (b), che cerca l'uso "oltre l'interfaccia", non li vedrebbe.

*Inoltre.* La riesecuzione pulita del §5.2 p.6 (a) ("con la sola istanza pubblica e il simulatore, … senza file dei veri e senza S") **non è eseguibile**: il simulatore senza `PREP_VERI` non produce liste né risposte.

*Correzione minima.*
- (1) `segnale_deviato` e il parametro `devia` di `lista` e `risposte` accettano solo nuclei in `ist["dev"]` e solo nella cella `G2_base`, r < 100.
- (2) Il simulatore registra ogni chiamata (cella, r, funzione, hash degli argomenti) in un registro accanto ai veri. Il confronto confronta il registro con un **contratto d'uso per variante**, da scrivere in INTERFACCIA:
  - B6: `risposte` una volta per giro;
  - B6: `lista` una volta con $K^{(3)}$, più una per γ e una per δ;
  - B1, B4, B5: `lista` senza proposte;
  - B4: solo `veti`;
  - B2 e B3: nessuna chiamata oltre `istanza` e `criteri`.
- (3) Le corse vere le lancia il coordinatore con `PREP_VERI` impostato. Gli agenti dei metodi consegnano codice e non conoscono il percorso; in alternativa, il simulatore gira in un processo separato.
- (4) Una deviazione della congiunta riscrive il §5.2 p.6 (a): la riesecuzione pulita usa il simulatore con i veri, e il registro delle chiamate fa da controllo.

Non serve rendere crittografica la separazione: il §5.2 p.7 la dichiara procedurale. Ma oggi la procedura ha buchi aperti dall'API stessa.

**D3 — `veti` costa 0,63 ms per chiamata: il conto delle ore di B4 non regge e può far scattare il ripiego per tutti.**

*Prova.*
- 627,7 µs per chiamata con 20 membri [V, c3.py].
- Di questi, 567,7 µs servono a troncare e rinormalizzare **tutta** la matrice N×5 dei segnali a ogni chiamata (r. 95). Le distanze sui membri costano 5,2 µs [V].
- B4 chiama `veti` a ogni tentativo d'ingresso. Il numero di chiamate per replica non è misurato [L]; il limite superiore è N × kmax = 80.000, cioè circa 50 s per replica.
- Già con 8.000 chiamate (circa 5 s) le 39.600 esecuzioni di B4 vanno a circa 55 h; con più tentativi passano le 72 h. Il §5.4 farebbe allora scattare il ripiego (taglio di B4, o 20 × 4.000 **per tutti**) per un costo del simulatore, non del metodo [I].
- Le 13,57 h dichiarate usano i tempi del pilota, che non contavano il simulatore (il REPORT lo dice).

*Correzione.*
- Calcolare i segnali proiettati una volta in `_stato`, e una volta per matrice `segnali` deviata.
- Rimisurare B4 con il simulatore su 3 repliche prima del conto finale.
- Aggiungere a `T_REP` il costo del simulatore (stato 0,29 s per (cella, r) [V]).

### Difetti da correggere

**D4 — H-P15: le riserve "votate" sono le quote del bacino, non un voto. Cambia la sostanza e serve una decisione di Dennis.**

*Prova.* Con voti a una voce, IM restituisce la quota dei votanti (Def. 2.3). I votanti sono **tutti gli N** nuclei dell'istanza, non T\*. Sulla replica 0 [V]:

| | studenti | famiglie | anziani | coppie | giovani soli | C | aperti |
|---|---|---|---|---|---|---|---|
| "votate" | 0,177 | 0,115 | 0,120 | 0,004 | 0,176 | 0,054 | 0,352 |
| proporzionali (T\*) | 0,103 | 0,157 | 0,121 | 0,004 | 0,175 | 0,101 | 0,339 |

Il risultato coincide con le quote della partizione sull'intero bacino (0,172 / 0,117 / 0,121 / 0,004 / 0,177 / 0,056 / 0,353).

*Effetto.* La cella sposta riserve dalle famiglie e dalla banda C agli studenti, e il minimo di livello 0 non vincola mai. IM è decorativo: la cella misura "base di proporzionalità bacino contro T\*". La contraddizione della congiunta (i segnali pesano criteri, non riserve) è reale e segnalata bene dal preparatore. La soluzione però è una scelta di valore, accettata dal solo coordinatore.

*Correzione.* Decide Dennis, con una riga nelle Deviazioni:
- (a) rinominare la cella "riserve proporzionali al bacino" e togliere IM;
- (b) definire un vero formato di voto sulle 7 voci;
- (c) togliere la cella.

**D5 — Gli ingressi non sono controllati dal codice. L'esempio non si riproduce già oggi.**

*Prova.* `prepara.py` non verifica nessuno SHA-256 degli ingressi. Dopo il commit del preparatore, A2 ha riscritto `lotti_ordine.csv` (oggi 122d8381…, la pre-registrazione dice f869301f…) e `criterio3_servizi_piedi.csv` (oggi 29c96ba0…, dice 45a7c01a…). Con gli ingressi correnti l'esempio cambia `lotti_x` in tutte le 23 repliche, in silenzio [V]. t11 fallirebbe nel repo [I]. Anche `tbar_*.npy` sarà sostituito dalla riesecuzione di A2, e nessun controllo lega le 433 colonne di t̄ a `lotti_ordine.csv`.

*Correzione.*
- Un dizionario `INGRESSI = {percorso: sha256}` in testa a `prepara.py`, con arresto se un hash è diverso.
- Per l'esecuzione vera, riscriverlo come deviazione datata (il §7 di `00_preregistrazione.txt` lo prevede, ma solo a parole).
- Un assert su forma di t̄ (righe = richiedenti, colonne = 433) e sull'ordine degli id.

**D6 — La regola "cambia input" non si può ricalcolare "dagli hash dei componenti" come promesso.**

*Prova.*
- Le celle σ, m′, m, K, β, passo, veto, α̂, γ e δ cambiano solo `par` nel manifest. I 7 componenti hanno hash uguali a `G2_base`. Un conto per hash di componente direbbe "non cambia" anche per B6 nella cella K = 3 [V, codice: quei campi non entrano in `comp`].
- Al contrario, le celle `sup` cambiano il componente `nuclei` (`mq`), che B0 usa per `lotteria`. Per hash B0 rieseguirebbe, mentre il conto per campi dice di no.

Il conto pubblicato (per campi) è sensato. Ma la congiunta (§5.4) parla di hash dei file che la variante usa, **comprese le risposte del simulatore**.

*Correzione.*
- Definire l'hash d'ingresso per variante come hash dei componenti usati più i campi di `par` usati (le liste `USA` di `prepara.py`). Pubblicarlo nel manifest per variante.
- Dichiararlo nelle Deviazioni come lettura del §5.4.

**D7 — Le popolazioni di scenario passano per una strada mai eseguita e con altra precisione (anche S5, cella principale).**

*Prova.*
- Per la base, `popolazione()` legge `richiedenti_base.csv.gz`, scritto da `run.esegui` con `float_format="%.2f"`.
- Per gli scenari (S5, S9, S10, S2, S3) usa l'uscita in memoria di `run.genera`, con valori non arrotondati e senza il `tip.astype(int)` e la selezione di colonne di `esegui` [V, `run.py` r. 539–551].
- `in_tstar` (`canone_mese > budget`) e le bande ISEE possono quindi cambiare ai bordi tra base e S5 per sola precisione [I].
- Il ramo non è mai stato eseguito né cronometrato (REPORT §6) [V]; lo stesso vale per il controllo delle ancore.

*Correzione.*
- Eseguire `popolazione("base")` per la strada di `genera` e verificare che coincida con `richiedenti_base.csv.gz` dopo lo stesso arrotondamento.
- Arrotondare gli scenari allo stesso modo, oppure scriverli con `run.py esegui --scrivi`.
- Eseguire una volta S5, S10 e S3 per provare il controllo delle ancore.

**D8 — Il test di B5 sulle istanze piccole (§4.5 p.4) non esercita le riserve.**

*Prova.*
- Nelle 20 istanze piccole Q = 5 = L, quindi q = 1 per ogni lotto, e Hamilton dà a ogni lotto un solo posto "aperto".
- Tutti i 100 posti sono di tipo 2: nessuna riserva, nessuna riserva C [V].
- L'accettazione differita di riferimento coincide quindi con una DA senza riserve. La funzione di scelta è provata solo su due casi a mano (t10).

È una conseguenza della congiunta (L = 5, N = 30, κ = 4,86), non un errore di codice. Ma il §4.5 p.2 ("posti riservati occupati solo da chi ne ha diritto") resta senza prova a livello di agente.

*Correzione.* Aggiungere 20 istanze piccole con κ della cella abbassato (per esempio Q = 15, qualche lotto con q ≥ 3 e riserve non nulle), e la variante `aperti_prima`, con il loro `da_atteso`.

### Minori

- **M1 (H-P10).** Nelle celle di popolazione (S9, S10, S3, S2, DD-1) κ si ricalcola sulla T\* della popolazione. La capacità resta quindi fissa e la scarsità cambia, mentre la congiunta dice "κ_T base". Fisicamente è la lettura giusta (i lotti non cambiano) [I], ma va scritta come tale nelle Deviazioni.
- **M2 (H-P18).** Per gli omofili $z=\mathrm{std}(0{,}3U-P)$: le penalità pesano 3,3 volte rispetto a $U$, contro il "si riduce a U" del §3.0. È coerente con l'utilità vera prima dell'esito, ma è una deviazione dalla lettera e va nominata.
- **M3 (H-P24).** DECISIONI 29/11 p.3 dice "lo spareggio per quell'istanza"; H-P24 lo decide per giro. Basta scegliere e dichiarare.
- **M4 (H-P19, H-P20).**
  - "Scende sotto 0,5" letto come "è sotto dopo l'ingresso": un omofilo già in minoranza vieta sempre. Lettura accettabile, ma va detta.
  - "Criterio preferito" = argmax di $W2$ anche per i tipi lessicografici e polarizzati, per i quali $W2$ non è l'utilità. Alternativa: `kd` per i lessicografici.
- **M5 (H-P22, H-P23, H-P25).** Celle ed R ragionevoli per varianti descrittive. B6-U eredita D1.
- **M6.** `veti` normalizza con `clip/somma` e lascia a zero le righe tutte ≤ 0. `a4.proietta`, usato per le soglie del veto, le rende uniformi. Le due cose differiscono solo nelle celle G3; vanno allineate.
- **M7 (H-P12).** Nella cella F5, 11 lotti GFU su 50 hanno `cap_scen_far1` = 0 e ricevono 1 posto [V]. Questo contrasta con D5 della congiunta ("lotti a capacità 0 esclusi"). Propongo di escluderli.
- **M8.** Il MANIFEST dei veri non registra se il seme era vero (`PREP_FINTO`). `istanze` non lo controlla: una cartella di veri finti si potrebbe usare per errore. Va aggiunto un campo `seme_vero` (booleano, non S).
- **M9.** t04 usa `PREP_SEME_TEST` = 12345: sulle istanze vere fallisce, oppure richiede S nell'ambiente dei test. Va detto nel piano del §7.
- **M10.** `G3_veri_astratti.csv` è ancora su disco in `_cache/P_popolazione_v4/out/` (ignorato da git, ma leggibile) [V]. Lo spostamento resta a carico del coordinatore.
- **M11.** Le istanze vere occupano circa 2,5 MB per replica nuova (esempio: `casuali` 1,37 MB, `tbar` 0,67 MB) [V]. `PREP_ISTANZE` va fissata fuori dal repo e dichiarata.
- **M12.** Non verificati da me: le 128 parità di G3_S03 e le stime di 4,5–5 h del preparatore [L].

### Esito proposto: **non passa nella versione attuale; ripetere in forma ridotta** (protocollo, regola di arresto)

D1, D2 e D3 sono gravi:
- D1 dà a B6 un vantaggio strutturale proprio sull'ipotesi principale;
- D2 apre canali verso la verità dentro l'interfaccia;
- D3 può far scattare il ripiego globale.

Le correzioni sono piccole e non è stata costruita nessuna istanza vera: il costo di fermarsi è basso. Per richiudere la fase 1 servono:
- correzione di D1, D2 (punti 1–3), D3, D5, D6, D7, D8;
- test nuovi per D1 ($|C_i|$), D2 (rifiuto dei nuclei fuori da `dev`; registro delle chiamate) e D8;
- le decisioni di Dennis su D4 (H-P15) e la deviazione per D2 (4), M1, M2 e M3;
- una revisione del solo diff.

Resta in ogni caso bloccante il punto 5: t̄ di S9_q05, S9_q09, S2_stud50k e S2_stud90k da A2, con A2 e A1 secondo tempo accettati.

*Non verificato:*
- il comportamento con il seme vero;
- la strada delle popolazioni di scenario;
- il numero reale di chiamate a `veti` in B4;
- la potenza dei test con la correzione di D1.
