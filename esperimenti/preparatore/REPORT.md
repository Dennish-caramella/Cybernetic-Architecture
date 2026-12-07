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
Testo completo in `REVISIONE.md` (`revisore-metodologico`; altra istanza dello stesso sistema, non una verifica umana). **Esito proposto: non passa nella versione attuale; fase 1 da ripetere in forma ridotta** (regola di arresto). Nessuna istanza vera era stata costruita.
- Riproduzione [V]: esempio identico byte per byte con gli stessi ingressi; 12/12 test; conto identico.
- Conformi [V]: Q e Hamilton, riserve e funzione di scelta, Independent Markets, flussi pubblici e ordine del flusso segreto, ricostruzione kd/xs/thr, utilità vera del §3.0.
- **D1 (grave):** con le proposte il simulatore aggiunge m = 10 lotti casuali invece di 5: B6, placebo e B6-U considerano 20 lotti contro 15, il vantaggio che DD-7 (a) voleva togliere.
- **D2 (grave):** il simulatore non restituisce utilità ma le espone nello stesso processo (`_S` con z, û e tipo vero; `veri.utilita` chiamabile); `segnale_deviato`, `veti` e `lista` con δ grande fanno da oracolo sui veri. Correzioni: nuclei limitati a `dev`, registro delle chiamate, contratto d'uso per variante, corse lanciate dal coordinatore; la riesecuzione "senza veri" del §5.2 p.6 (a) va corretta con una deviazione.
- **D3 (grave):** `veti` costa 0,63 ms per chiamata (rinormalizza ogni volta la matrice dei segnali): le 13,6 h stimate per B4 non sono credibili.
- **D4:** H-P15 trasforma le riserve "votate" nelle quote del bacino (studenti 0,177 invece di 0,103; famiglie 0,115 invece di 0,157; banda C 0,054 invece di 0,101): decide Dennis.
- **D5** ingressi senza controllo di hash (A2 li ha già cambiati); **D6** "cambia input" non ricalcolabile dai soli hash dei componenti; **D7** popolazioni di scenario (anche S5) per una strada mai eseguita; **D8** istanze piccole senza riserve.
- Seme: S non esce dal preparatore [V]; gli stati PCG64 stanno accanto ai veri, quindi il rischio vero è D2.
- Blocco su t̄ di S9 e S2 confermato [V].
- Minori: H-P10 e H-P18 come deviazioni dichiarate; H-P24 per giro invece che per istanza; 11 GFU a capacità 0 con un posto; campo `seme_vero` nel MANIFEST.

## 8. Cosa passa alla prova successiva
Agli agenti dei metodi e al valutatore: `INTERFACCIA.md`, `nuclei_sim.py`, `istanza_esempio/` (veri finti fuori dal repo, rigenerabili con `PREP_VERI=<cartella> python3 -I prepara.py esempio`) e `conto_esecuzioni.csv`. Al coordinatore: i punti bloccanti del §5 e l'ordine dell'esecuzione vera (§7 di `00_preregistrazione.txt`).

## Fase 1-bis — correzioni dopo la revisione (29/11)
Testo preparato dal preparatore e scritto nel file dal coordinatore. Revisione: "non passa" (D1–D3 gravi). Correzioni e aggiunte del coordinatore registrate in `esecuzioni/01_fase1bis.txt`, prima di ogni istanza vera. Seme finto 12345, ingressi A2 provvisori controllati per hash.

**Correzioni.**
- **D1.** Con le proposte le parti casuali sono max(0, m − K): $|C_i|$ di B6, B6-placebo e B6-U è uguale a quello di B5 in tutte le celle tranne `G2_m0` (B5 5, B6 10, perché B6 ne ha almeno K + m′) [V, t13].
- **D2.** Il simulatore è la classe `Corsa`, con un contratto d'uso per variante: deviazioni solo sui nuclei `dev`; veti solo sui membri ammessi; placebo e B6-U controllati; γ e δ presi dalla cella. Registra ogni chiamata quando ha i veri e, senza veri, risponde solo dal registro: la riesecuzione pulita del §5.2 p.6 (a) diventa eseguibile [V, t07–t09, t14–t15].
- **D3.** Veto a 0,044 ms per chiamata; un passaggio di tipo B4 fa 17.656–27.173 chiamate per replica, circa 1 s [V].
- **D5.** Controllo per hash di tutti gli ingressi [V, t17]. **D6.** Hash per variante nel manifest [V, t18].
- **D7.** Popolazioni di scenario rigenerate con `run.py` congelato: la base rifatta così è identica byte per byte; S5 ha le ancore della base; S9_q05 no. Circa 3 min e 1,5 GB ciascuna [V].
- **D8.** Istanze piccole con q > 1 e riserve occupate [V, t10].
- **Minori.** M6, M7, M8 corretti; M1, M2, M3 dichiarati come deviazioni nella congiunta.

**Aggiunte del coordinatore.** Celle `ris_senza_C` a R = 500; spinte nelle popolazioni S9 e S10 (solo B6); `netto_eq` nei veri (netto / scala ISEE della Base P [H]; alternativa OCSE modificata); `fuori_milano` nell'istanza; tempi aggiornati. Registro delle chiamate obbligatorio nelle 4 celle principali (circa 5 GB solo per B4 [I]).

**Esito della fase 1-bis.** 21 test su 21 passano. Conto: 90 celle, 28.800 repliche-cella; ore stimate per agente B0 0,1; B1 0,7; B2 41,0; B3 15,4; B4 28,6; B5 1,3; B6 10,4, tutti sotto le 72 h [I]. L'interfaccia (`INTERFACCIA.md`, versione 1-bis) è chiusa: l'API del simulatore è cambiata e B0–B6 devono adattarsi.

**Restano.** A1 (secondo tempo) e A2 accettati (A2 ha già consegnato t̄ e `nuclei_ordine` per S9 e S2: da collegare); D4 da decidere da Dennis; `G3_veri_astratti.csv` da spostare fuori dal repo prima delle istanze vere. Il formato del sigillo è deciso (`.csv.gz`, deviazione del 29/11).

**Non verificato.** Comportamento con il seme vero; S10, S3 e S2 per la strada di `genera()`; tempi del preparatore sull'intera campagna.

**Revisione.** Da fare sul solo diff.

### Revisione della fase 1-bis
Testo completo in `REVISIONE_1bis.md` (`revisore-metodologico`, revisione del solo diff). **Esito proposto: passa con correzioni** (C1–C3 prima delle istanze vere, 10 minori).
- Riproduzione [V]: esempio rigenerato identico; 21/21; conto identico (90 celle, 28.800 repliche-cella).
- D1 risolto (|C_i| uguale fra B5 e B6 tranne G2_m0; la regola max(K, m′ + m) eliminerebbe anche l'eccezione).
- D2: API pubblica chiusa, il rigioco rileva un uso ingenuo dei veri [V]. **Resta:** un uso deliberato (attributi privati, file depositati nel registro) passa il rigioco con lo stesso hash; più `Corsa` sulla stessa replica azzerano il registro [V]. La separazione resta procedurale (§5.2 p.7) più la lettura del codice.
- **C1** registro a prova di manomissione (registrare `ammetti`, una riga per Corsa, registro per agente, controllo del registro nel confronto) e correzione della frase su `PREP_VERI`; **C2** `genera_scenario` scrive la popolazione prima di controllare le ancore; **C3** la deviazione (c) della congiunta non riporta l'effetto su S9 (κ da 4,857 a 5,057).
- Deviazioni (a)–(g): letture fedeli, nessuna cambia un'ipotesi primaria.
- Tempi: B4 circa 39 h (simulatore 1,4–2,2 s per replica); B2 supera le 72 h solo sopra 15,8 s per esecuzione; **registro di B4 circa 21 GB** se registra anche le deviazioni [I]: troppo per il disco.
- Minori: ingresso di A1 spostato in `primo_tempo/` (oggi `prepara.py` si ferma), t̄ di S9 e S2 da aggiungere agli ingressi con hash, INTERFACCIA §3 dice ancora parquet, il simulatore non controlla quali veri legge.

## Fase 1-ter — correzioni dopo la revisione del diff (1/12)
Testo preparato dal preparatore e scritto nel file dal coordinatore. Revisione 1-bis: "passa con correzioni" (C1–C3 e minori). Correzioni registrate in `esecuzioni/02_fase1ter.txt`, prima di ogni istanza vera. Seme finto.

**Correzioni.**
- **C1.** Registro a blocchi per Corsa (gzip in coda, mai sovrascritto), con catena di hash e cartella per agente; `ammetti` registrate. Il rigioco legge solo blocchi integri e blob citati. `controlla_registro.py` per il confronto. Il testo dichiara che la separazione dal vero è procedurale e indica le tre difese: rigioco, controllo del registro, lettura del codice [V, t15, t22, t23].
- **C2.** Controllo delle ancore prima di scrivere in cache e a ogni lettura, con gli hash delle popolazioni (`tabelle/popolazioni_sha256.json`). Le 8 popolazioni di scenario rigenerate (circa 170 s e 1,5 GB ciascuna) [V, t24].
- **C3.** Deviazione (c) completa, con κ per popolazione: base e S5 4,8566; S9_q05 5,0573; S9_q09 4,6392; S10_s0 5,0583; S10_s1 5,0009; **S3 7,3615**; S2_stud50k 4,6852; S2_stud90k 5,0287 [V].
- **Disco.** Registro di circa 0,72 MB per replica principale con tutte le varianti; circa 1,5–2,1 GB in tutto [V su 3 repliche; I sul totale].
- **Difetto segnalato da B6** (registro su array piccoli): risposte (N, K) ora nei blob con forma e tipo [V, t23].
- **Minori m1–m10.** |C_i| con proposte = max(K, m′ + m), che toglie l'eccezione `G2_m0`; ordine dei giri imposto; il simulatore controlla di leggere i veri con cui è stata costruita l'istanza; ingressi di A1 e A2 aggiornati (A2 accettata, marche PROVVISORIO tolte); `netto_eq_ocse` nei veri.
- **Decisioni di Dennis del 1/12.** Celle `G1_tbar_raggiungibili` e `G2_tbar_raggiungibili` (con `tbar_na_escluso.npy`); `G2_ris_proporzionali_richiedenti`; campo `accesso_fermata_s`.

**Esito.** 23 test su 23 passano. Conto: 92 celle, 29.200 repliche-cella; ore stimate B0 0,1; B1 0,7; B2 42; B3 15,8; B4 29,1; B5 1,3; B6 10,6 [I]. Hash finale del simulatore `54c3532d…`.

**Restano.** A1 secondo tempo (consegna da collegare in `prepara.py`, blocco DA AGGIORNARE); tempi veri di B4 con il secondo giro [L]; `G3_veri_astratti.csv` da spostare fuori dal repo.

**Non verificato.** Seme vero; rigioco su 20 repliche per tutte le varianti dei metodi veri.

### Revisione della fase 1-ter
Testo completo in `REVISIONE_1ter.md` (`revisore-metodologico`, 1/12). **Esito proposto: passa con correzioni.**
- Riprodotti esempio (identico) e test (23/23); ricalcolati i κ di S3, S9_q05 e S2_stud50k [V]. C2 e C3 risolti [V].
- C1 risolto in parte: il registro rileva più Corse sulla stessa replica, membri forzati con un numero diverso e depositi in `_blob/` [V]. **Restano due vie** che passano controllo e rigioco: membri del veto scambiati a parità di numero (tipo omofilo indovinato sul 99,3% di 300 nuclei) e depositi fuori da `_blob/` [V]. `controlla_registro` dà "conforme" anche su una cartella vuota.
- Correzioni prima delle istanze vere: **R1** hash dei membri nel record del veto, confrontato con le `ammetti`; **R2** controllo dei file attesi (tutti e nessuno in più), elenco della lettura del codice allargato (`os.environ`, `os._exit`, `weakref`, scritture su file), rigioco in ambiente pulito.
- m1 non cambia la sostanza di DD-7 (a); in `G2_m0` il contrasto B6–B5 va etichettato "raccomandati contro i migliori propri".
- Disco: 0,62 MB per (cella, replica), circa 1,3–2,1 GB in tutto; liberi 15 GB [V/I]. Celle nuove del 1/12 corrette [V].
- Effetto collaterale: la prova del revisore aveva scritto 80 file di registro (veri finti) in `_cache/preparatore/registro/`; spostati dal coordinatore nello scratchpad prima di ogni corsa vera.

## Fase 1-quater — correzioni dopo la revisione 1-ter (1/12)
Testo preparato dal preparatore e scritto nel file dal coordinatore. Revisione 1-ter: "passa con correzioni" (R1, R2 e minori). Registrate in `esecuzioni/03_fase1quater.txt`, prima di ogni istanza vera. Seme finto.
- **R1.** Il veto registra numero e hash dei membri: lo scambio di membri a pari numero è rilevato dal controllo e rifiutato nel rigioco [V, t25].
- **R2.** `controlla_registro.py` verifica che ci siano esattamente i file attesi e nessun altro (una cartella vuota non è conforme); le variabili del simulatore si leggono all'import; `rigioco_pulito.sh` esegue il rigioco da git, in un ambiente nuovo e senza veri; elenco per la lettura del codice allargato (INTERFACCIA, difesa 3) [V, t25].
- **Minori.** Veti sempre in linea; rigenerazioni delle popolazioni confrontate con il contenuto registrato; `PREP_REGISTRO` obbligatoria (niente cartella predefinita nel repo); procedura di ripartenza; test a mano della regola "richiedenti" [V, t26]; `G2_m0` etichettata "raccomandati contro i migliori propri".
- **Esito.** 25 test su 25 passano. Hash finali: `nuclei_sim.py` 3fdb8c90…, `controlla_registro.py` f304c6c1….
- **Restano.** A1 secondo tempo; secondo giro di B4 non misurato [L]; tempi per esecuzione [S]; seme vero non verificato.

## Pronti per l'esecuzione vera (7/12)
- **Ingressi.** A1 secondo tempo negli ingressi controllati per hash (percentili per bacino, criteri 2–4, NIL); tolto il criterio 3 provvisorio (differiva da A1 di al massimo 5·10⁻⁷). A2 accettata [V].
- **Test.** 26 su 26 passano, compreso t27 (coerenza di A1, criterio 3 invertito) [V].
- **Esecuzione.** La lancia il coordinatore secondo `ESECUZIONE_VERA.md`: S solo nella sua shell e solo per il passo `veri`; MANIFEST dei veri a registro prima di ogni uso; istanze verificate con `prepara.py verifica --hash`; conto ricalcolato dagli hash. Stime [I]: circa 6 h e 6 GB, più il registro dei metodi.
- **Restano.** Correzione D1 di A1 (percentili a precisione piena): cambiano gli hash di due ingressi, da aggiornare con esempio e test; secondo giro di B4 non misurato [L]; tempi per esecuzione [S].
