# Decisioni di impianto

Registro delle decisioni di direzione. Ogni voce: data, decisione, perché. Le decisioni nuove si aggiungono in fondo; quelle superate si barrano, non si cancellano.

## 2026-11-09 — Ripartenza (intervista di impianto con Claude)

### Natura e livello
- **Tesi magistrale con rigore da dottorato.** Era stata dichiarata "dottorato, un anno" il 27/10; corretto: è una tesi magistrale, ma condotta con metodo di ricerca di livello PhD, sperimentando il più possibile con l'IA.
- **Obiettivo oltre la tesi:** progetto concreto di vita e pubblicazioni scientifiche sulle scoperte e sul metodo. Pubblicare durante o dopo la tesi è indifferente.
- **Laurea entro i primi mesi del 2028.** Mezzi e policy di ateneo: nessun vincolo segnalato.

### Visione (parole di Dennis, riassunte)
La crisi abitativa di Milano. Sulla curva gaussiana, agli estremi stanno i poveri (compito primario della politica) e i ricchi (i clienti degli architetti, che hanno perso il contatto con la realtà dell'architettura, cioè le persone). La tesi guarda alla "pancia": persone comuni. Obiettivo: un nuovo modello di vivere comune che superi le politiche economiche dei developer, usando IA (LLM, RL, agenti) per ridurre il divario tra le persone. Riferimenti: Sanchez, Koehler, Philippe Morel; la cibernetica e l'utopia sociale degli anni '70; il vivere comune del villaggio verticale (MVRDV) e della città di Jane Jacobs; edifici che crescono come città medievali.

### Domanda di ricerca (bozza di base, da raffinare)
Vedi `tesi/DOMANDA_DI_RICERCA.md`. Formula: scelta (c) — **il metodo è il contributo scientifico, il progetto su un caso reale ne è la prova.**

### Struttura
- **Due scale in sequenza, un caso continuo:** (1) scala urbana: il sistema produce una serie di lotti; le persone, in base alle loro esigenze, scelgono tra i lotti; (2) scala edificio: sui lotti trovati si sviluppa un esempio di edificio.
- **Individui → gruppi → lotti.** Il vivere comune richiede gruppi; i gruppi **non** devono essere omogenei (niente ghetti di interessi uguali): mix di età e di condizioni. Come rendere operativa la diversità: si decide quando si lavora concretamente (rinviato).
- **Prima agenti, poi test reale.** Il sistema deve prima funzionare con agenti simulati; il test con persone reali ("la grande prova") viene dopo. Scelta del partner: rinviata a quando il sistema funziona.
- **Modello economico:** il più vicino possibile alla realtà e all'uso.

### Basi da tenere
- **Scala urbana:** artifact *Spatial Milano Lab* (https://claude.ai/artifact/LHHSCseATyEEmS4g7SoTW5) come infrastruttura di dati e mappa (NIL, strati, shapefile, metadati, lotti candidati), **senza** il pannello "Cooperativa ed edificio" (anticipava la scala edificio).
- **Scala edificio:** artifact *Villaggio Verticale Milano* (https://claude.ai/artifact/C6XKorgUEPVhNLztQWnhCR) resta base, da affrontare a suo tempo.
- **Modelli di analisi del Lab** (domanda, audit PGT, portafogli, SMAA, PU): non entrano come risultati. Prima una mappa critica: cosa sono, cosa dimostrano, e quali alternative consolidate o di frontiera esistono.

### Conoscenza
- Tutto ciò che è stato analizzato (schede, artifact di analisi) entra nel secondo cervello come conoscenza condivisa, **tranne l'artifact "Albero Conflitti"**.
- Nuove letture da verificare e schedare: Philippe Morel, Yona Friedman, Cybersyn (Beer/Medina), Jane Jacobs, i link di `bibliografia_consigliata.md` (pagine Notion e Box).

### Gestione dei file
- Cinque categorie (vedi `tesi/GESTIONE_FILE.md`). Ogni scelta su cosa tenere o archiviare va **comunicata a Dennis prima di essere eseguita**; prima si chiarisce a cosa serve ogni file.
- Il riordino riguarda repo e cartelle del PC (`Desktop\TESI`, `Desktop\PROVA PROGETTO`). Accesso al PC: via Remote Control dell'app Claude desktop (da aggiornare).

### Calcolo
- In cloud. Rete dell'ambiente sbloccata il 2026-11-09 per i portali dati (Comune di Milano, Regione Lombardia, ISTAT, Agenzia Entrate, MEF, Overpass) e per Notion e Box.

## 2026-11-10 — Allocazione: raccomandazione spiegabile + matching con scelta (sostituisce "individui → gruppi → lotti")

- **Decisione:** individui → lotti → comunità sul lotto. Ogni famiglia ha un vettore dei desideri (ancore di lavoro, scuola e cura; pesi sui criteri; budget). Il sistema propone i lotti migliori spiegando il perché; la famiglia sceglie; l'assegnazione usa l'accettazione differita con riserve di capacità per categoria; il feedback aggiorna solo i pesi della famiglia, le regole comuni cambiano solo per decisione collettiva.
- **Niente veto di ingresso** tra persone (scartata la stabilità individuale come regola d'ingresso): rischio di esclusione e discriminazione, e nessuna stabilità garantita con più di due tipi di famiglia. Dopo l'assegnazione: fase di conoscenza e uscita libera senza penalità.
- **Diversità** senza imposizione tra persone: raggruppamento per esigenze di luogo (non per somiglianza personale) e riserve di capacità sul lotto.
- **Perché, e confronto con gli approcci esistenti:** `tesi/CONFRONTO_APPROCCI_ALLOCAZIONE.md`. La scelta va dimostrata empiricamente con un confronto pre-registrato tra sette approcci (B0–B6) su popolazioni simulate, poi con un contrasto su persone reali in F2.
- **Chiarito:** il confronto economico cooperativa/developer va tarato su casi reali e riportato come gap fondiario ΔL (regione di parametri), non come stima puntuale.

## 2026-11-14 — Regole della Base L v6 (decisioni di Dennis sui punti del revisore, ticket #38)

- **Stato di attuazione degli ambiti (C9) non esclude nessun lotto.** Tutti i lotti restano disponibili, qualunque sia la fase (A, B, C, D, N). La fase di ogni lotto si registra come attributo, per l'analisi successiva. Per noi oggi un lotto disponibile conta come libero. Motivo: la tesi può essere attuata dopo, e così non si perdono lotti rispetto ad altre fonti.
- **Nessun controllo umano sulla dipendenza dei codificatori.** Non è richiesto.
- **Aree designate dal PGT come riuso o simili (GFU, ambiti di trasformazione) sono lotti edificabili.** Non sono più area di attivazione né "destinazione ignota".
- **Lotti da riusare: non si va oltre le informazioni disponibili.** Vuoti urbani con recinzioni o muri di confine e, all'interno, sterbaglia o terreno abbandonato, si riconoscono anche da immagini satellitari e si segnalano come **possibile area con potenziale** (attributo, non nuova classe).
- **Progetti in stato avanzato o in costruzione** diventano **tessuto urbano consolidato**: contesto su cui basare le analisi, non lotti disponibili.

Nota di metodo [I]: queste regole cambiano i criteri dopo aver visto l'esito di C9 e della revisione. Il protocollo (§6) vieta modifiche dopo l'esecuzione. Quindi la v6 va come nuova prova: nuova pre-registrazione su git prima di qualsiasi esecuzione, con la motivazione e il riferimento a v5 e alla revisione. v5 resta come prova documentata con esito "cambia".

## 2026-11-16 — Base L v7 (dopo la revisione della v6, ticket #39)

Dennis: "procedi con il nuovo passaggio". **Lettura di Claude, da confermare**: si adottano le raccomandazioni della revisione v6 (§7.12), non scelte esplicitamente da Dennis:
- **GFU** in una classe separata, "edificabile per destinazione, non verificato": fuori dai totali, capacità solo come scenario. Il glossario resta com'è (lotto edificabile = area libera o dismessa).
- **Tessuto consolidato** solo con cantiere documentato da fonte ufficiale o confermato da entrambi i codificatori del censimento. Bovisa resta "da verificare" (è una GFU); viale Molise (PA3) non è tessuto consolidato senza atto approvato.
- **C5 con codifiche nuove**: la v6 ha mostrato dove fallisce (GFU 0,26); togliere le GFU e ricalcolare C5 sulle stesse codifiche sarebbe circolare. La v7 si valida con codifiche cieche nuove, fatte da due modelli diversi da quello delle codifiche precedenti, su un campione nuovo pre-registrato.
- La verifica di Dennis sui 17 lotti GFU resta facoltativa: con le GFU fuori dai totali non blocca la base.

## 2026-11-22 — Base L v7 congelata (decisione di Dennis)
- **Regole della v7 confermate** (tacitamente col "chiudiamo la base" e poi esplicitamente col "diamo per passato"): GFU in classe separata fuori dai totali, tessuto consolidato solo con cantiere documentato.
- **Controllo umano di C5**: Dennis ha codificato 60 lotti. Quota pesata 0,737 (0,730 con la sua precisazione che "sembra agricolo" = verde curato, V): **inconcludente** per la fascia pre-registrata 0,65–0,75. Per i lotti con capacità (edificabili e da riusare) 38 su 40 liberi o dismessi (informativo).
- **Decisione di Dennis: dare il test per passato** e andare avanti con le altre basi. Registrato come **decisione, non come misura** (come C7 della v3): per la regola pre-registrata C5 resta inconcludente. Nessun secondo giro di controllo.
- Limiti che restano (REVISIONE.md v7): codificatori modelli linguistici, un solo codificatore umano, 60 lotti; aree di attivazione piccole o verdi non giudicabili da foto; lotti da riusare e AdP deboli; maschera dei corpi idrici e due scenari di capacità non fatti.

## 2026-11-22 — Base P: scelte D1–D10 accettate provvisoriamente dal coordinatore
Dennis ha chiesto di proseguire in autonomia ("continua finché non finisci i token della settimana"). Le scelte [H-D] D1–D10 della pre-registrazione della Base P (`esperimenti/P_popolazione/esecuzioni/00_preregistrazione.txt`) sono accettate **dal coordinatore, non da Dennis**, come lettura provvisoria: richiedenti = affittuari residenti + studenti fuori sede + nuovi arrivati (proprietari esclusi); categorie esclusive con precedenza e fascia ISEE 14–16k come flag; giovane < 35 anni; fascia grigia = ISEE proxy > 16.000 e canone OMI > 30% del netto; budget 30% del netto; inquilini SAP inclusi. Da confermare con Dennis; se ne cambia una, nuova pre-registrazione e nuova versione della base.

## 2026-11-22 — Base E: scelte H1–H9 accettate provvisoriamente dal coordinatore
Stessa situazione della Base P: le scelte [H] H1–H9 della pre-registrazione della Base E (`esperimenti/E_economia/esecuzioni/00_preregistrazione.txt`) sono accettate **dal coordinatore, non da Dennis**, come lettura provvisoria: η = 0,85 (0,75–0,95); prezzo del nuovo = massimo OMI "normale"; margine del developer 15% (10–20%); 40% di ERS sopra 10.000 m² di SL; costo di costruzione 2.000 €/m² (1.600–2.600); cooperativa 70% debito al 4% e capitale soci all'1,5%, 60 anni; valore di mercato del suolo = max(VRA, 0); soglie E4–E6. **Attenzione su H1**: l'agente dichiara di aver scelto η = 0,85 dopo aver visto a occhio che con 0,70 il valore residuo in periferia sarebbe quasi sempre negativo: va letta come scelta influenzata, da verificare con la sensibilità su tutto l'intervallo. Da confermare con Dennis.

## 2026-11-23 — Base E v2: raccomandazioni della revisione accettate provvisoriamente dal coordinatore
La revisione della Base E propone "ripeti" (v2, stesso motore). In assenza di Dennis (che ha chiesto di proseguire in autonomia) il coordinatore adotta provvisoriamente le raccomandazioni della revisione: (a) si fa la v2; (b) tassi della cooperativa reali con uno spread da fonte, quote stratificate per r − g; (c) K1 resta, con la regola di rifare la taratura quando escono gli esiti dei bandi del Piano Casa; (d) la Base E **non** si usa come vincolo nei metodi B0–B6 finché il valore del suolo in periferia non è risolto. Da confermare con Dennis.

H10–H19 della pre-registrazione della Base E v2 (`esperimenti/E_economia_v2/`) accettate provvisoriamente dal coordinatore il 23/11, non da Dennis: tassi reali con inflazione attesa 2,0% (BCE), debito reale 1,4–3,1%, vincolo r ≥ 0,5 punti con strati di r − g, premio del nuovo 0–40%, η 0,70–1,00, ρ 0,60–1,20, bonifica al valore atteso, tre scenari di valore finale, E6 per cella. La v2 non è cieca sui risultati della v1 (dichiarato nella §0).

## 2026-11-23 — Base P v2: scelte N1–N6 accettate provvisoriamente dal coordinatore
La Base P v1 ha esito "cambia" (P1, P3 falliscono). La v2 (`esperimenti/P_popolazione_v2/`) usa la tabella congiunta vera di ds1441 e le quote dei minori da ds139 2021; scelte N1–N6 (ripieghi per le quote dei minori, componenti adulti nelle coppie senza figli, arrotondamento controllato del titolo e dei nuovi arrivati, forma a punto ideale per la minoranza polarizzata, nuova variante S5) accettate **dal coordinatore, non da Dennis**. D1–D10 invariate. La v2 non è cieca su P1–P3 (dichiarato).

## 2026-11-23 — Base P: deviazioni registrate (dalla revisione della v3)
- Le revisioni indipendenti della v1 e della v2 non sono state fatte (decisione del coordinatore, per risparmiare risorse: entrambe fallivano per i propri criteri); nessun ticket di revisione aperto. È una deviazione dal protocollo, registrata qui.
- La scelta H-N3 della v3 (arrotondamento a due vincoli del titolo di godimento) è provvisoria del coordinatore, non di Dennis.
- L'attesa "M8 ≤ 0,5 per cella" della pre-registrazione v3 è, secondo la revisione, un'inferenza matematicamente sbagliata e non un criterio. **Da decidere da Dennis**: trattarla così e aprire P4 (raccomandazione del revisore), oppure no.

## 2026-11-23 — Decisioni di Dennis sulle basi ("le 5 decisioni su tutte sì")
1. **Base P, P4**: l'attesa "M8 ≤ 0,5 per cella" della pre-registrazione v3 è un'inferenza sbagliata, non un criterio. Si apre P4, una volta sola.
2. **Giovani coppie**: la variante S5 (coppie sposate senza figli + capofamiglia con un convivente, 2 componenti, sotto i 35 anni) è quella di riferimento; la base resta come limite inferiore.
3. **Fascia grigia**: si riportano sempre entrambe le definizioni, con i canoni OMI e con i canoni d'annuncio.
4. **Scelte provvisorie confermate da Dennis**: Base P D1–D10, N1–N6, H-N3 (titolo indipendente dall'età come base, variante per età come scenario obbligatorio a valle); Base E H1–H19.
5. **Base E v2 congelata**.
Inoltre: il banco si rifà sulla base dello Spatial Milano Lab (NIL e strati disegnati dai dati, senza sfondi esterni), come deciso il 09/11.

## 2026-11-23 — Base P v4: modello del reddito (scelta provvisoria del coordinatore)
Dennis: "procedi con i prossimi step", senza scegliere tra le strade per il reddito. Il coordinatore adotta la propria raccomandazione: **(b)** distinguere percettore principale e secondari (i redditi parziali MEF non diventano il reddito di un nucleo intero) **+ (c)** aggiungere trasferimenti e redditi non IRPEF dove c'è una fonte; (a) EU-SILC per tipo di nucleo o microdati solo come controllo se si trovano. Validazione esterna nuova del reddito da cercare (P4c non è più cieco). Da confermare con Dennis.

## 2026-11-28 — Decisione di Dennis: Base P v4, struttura congelata, reddito non validato
Dopo l'esito "cambia" della v4 (P4c e P4e falliscono) e la revisione indipendente (cambia, confermato; G1: il difetto è la composizione dei nuclei, non il numero di percettori), Dennis accetta la strada (a): si congela la struttura della popolazione (P1, P2, P3, P5, P4a, P4b) e il reddito è dichiarato **non validato**. È una **decisione, non una misura** e una deviazione dalla pre-registrazione (che non prevedeva il congelamento con P4 fallito). Obblighi a valle in `esperimenti/P_popolazione_v4/VERSIONE.md`: due fasce grigie, S9 e S10, due popolazioni (base e S5). Motivazione di Dennis: il target non è chi guadagna molto ma la fetta maggioritaria della popolazione, in base a necessità e dati; il test sulla mediana generale misura cosa vicino ma non lo stesso; resta da pre-registrare una validazione sul target. Il modello del reddito (b)+(c) del coordinatore resta provvisorio e non confermato come valido. Si passa alla pre-registrazione congiunta (#20).

## 2026-11-28 — Decisioni di Dennis sulla pre-registrazione congiunta (#20)
Sulle 17 domande della bozza (`esperimenti/prereg/BOZZA_preregistrazione_congiunta.md` §8): 1 confronto principale **B6 contro B2**; 2 entrano nel meccanismo **tutti i richiedenti, studenti compresi** (diverso dalla raccomandazione, che li escludeva); 3–17 come raccomandato nella bozza (decompressione e scrematura secondarie condizionate a S9/S10; scarsità di base come da target, altre nel multiverso; criteri del lotto ancore, sostenibilità, verde, servizi, densità; rango in due versioni; insieme considerato m = 5, lista 10; istanza 40 lotti × 2.000 nuclei dopo prova dei tempi; B3 con e senza riserve; nessun braccio "operatore"; soglie rango −0,05 con d 0,2, diversità +0,10, scrematura 0,05; riserve proporzionali + minimo livello 0; Independent Markets in base; R 500/200; tenuta descrittiva; lotti deboli: bacino completo + robustezza senza AdP e riuso, E00170 escluso; H-K4 divisa in K4a simulazione e K4b F2).

## 2026-11-28 — Decisioni di Dennis su DD-1…DD-7 della pre-registrazione congiunta
Dennis: "procedi" sulle raccomandazioni: DD-1 (b) nel target solo gli studenti idonei DSU (17.714); DD-2 (a) 45 m² e sostenibilità degli studenti come tabella a parte; DD-3 (a) riserve proporzionali con minimo al 50% per le cinque categorie; DD-4 (a) studenti in B1 come ISEE 16.000 (non neutrale, dichiarato); DD-5 (a) 40 lotti × 8.000 nuclei con ripiego 20 × 4.000; DD-6 (a) d solo descrittivo, decide la soglia −0,05; DD-7 (a) 15 lotti considerati per tutti i metodi (modifica la decisione 7 per i metodi diversi da B6). κ_T base = 4,86. Seme segreto S estratto dal coordinatore, hash nel §5.5, S consegnato a Dennis.

## 2026-11-28 — DD-8 e congelamento della pre-registrazione congiunta (#20)
Dennis: "procedi". DD-8 (a): B2 risolve prima il rilassamento continuo, il programma intero solo se frazionario; istanza 40 × 8.000 con ripiego automatico a 20 × 4.000. Confermati anche il vettore delle riserve come partizione di T* (riserva C = 10,1%) e il secondo giro delle riserve morbide. Pre-registrazione congelata (`esperimenti/prereg/00_preregistrazione_congiunta.sha256`) prima di ogni esecuzione sulle basi vere.

## 2026-11-28 — A4: interpretazioni tecniche della pre-registrazione congiunta (coordinatore, non di Dennis)
Il §5.1 della congiunta non fissa cinque dettagli che A4 e B6 devono fare allo stesso modo. Il coordinatore accetta le scelte [H] di A4 (`esperimenti/A4_raccomandazione/esecuzioni/00_preregistrazione.txt`), prima di ogni esecuzione: (1) aggiornamento dei pesi in blocco, non in sequenza; (2) segnali proiettati sul simplesso (tronco a 0 e rinormalizzo); (3) α̂ = λ̂ = 1 nell'utilità di A4; (4) spareggio all'indice di lotto più basso; (5) ramo delle penalità provato su lotti costruiti a mano (non istanze del confronto). Valgono anche per l'agente di B6 e vanno registrate nella sezione "Deviazioni" della congiunta come chiarimenti prima degli esiti.

## 2026-11-28 — A3: scelte provvisorie del coordinatore (non di Dennis)
Sulla pre-registrazione di A3 (`esperimenti/A3_fattibilita/esecuzioni/00_preregistrazione.txt`): DA-1 canone OMI primario per S_dev = media in stato normale, come la Base P che definisce T* (statistica della Base E accanto; rapporto max/media 1,07–1,21; scelta presa conoscendo la direzione dell'effetto, dichiarato nel §0 di A3); DA-2 perimetro pieno (c* per regime nelle tre regioni + tabella per categoria, solo descrittiva); DA-3 A3-H1…H9 accettate provvisoriamente. Da confermare con Dennis.

## 2026-11-28 — A1: scelte provvisorie del coordinatore (non di Dennis)
Sulla pre-registrazione di A1 (`esperimenti/A1_multicriterio/esecuzioni/00_preregistrazione.txt`): DA-1 (b) A1 in due tempi (criteri 2 e 4, superficie NIL, SMAA parziale {1,2,4} subito; criterio 3 e SMAA completa dopo A2); DA-2 A1 consegna entrambe le versioni del percentile, primaria per il preparatore quella ricalcolata sul bacino della cella [H]; DA-3 SMAA a livello di nucleo, media di categoria come variante. Da confermare con Dennis.

## 2026-11-28 — A2: scelte provvisorie del coordinatore (non di Dennis)
Sulla pre-registrazione di A2 (`esperimenti/A2_accessibilita/esecuzioni/00_preregistrazione.txt`): (1) "più vicina" = più vicina in tempo, linea d'aria come sensibilità; (2) ancora "cura": lettura letterale della congiunta (medico vicino alla residenza attuale), medico vicino al lotto come sensibilità S8; (3) le 13 ancore di cura appena fuori Milano seguono la regola letterale e si riportano; (4) esposizione e 2SFCA non sono consegne di A2; (5) nidi 2018/19 ereditati dalla Base P. Da confermare con Dennis. Il GTFS ATM in cache (validità fino al 30/11/2026) è l'unica copia: da salvare anche sul PC.

## 2026-11-29 — Decisioni di Dennis su A4 (prima di B6) e su A2 (dopo il "non passa")
Dennis: "procedi" sulle otto raccomandazioni del coordinatore, prima di ogni esito del confronto:
1. **Controllo non personale (A4, revisione G1): (a).** Nel confronto si aggiunge un braccio **descrittivo "B6-U"**: stessa procedura di B6 (K proposte, accettazione differita con riserve, stessi feedback), ma con un unico vettore di pesi per tutti i nuclei dell'istanza, la media dei segnali proiettati, senza personalizzazione né aggiornamento per nucleo. Si riporta B6 contro B6-U sulle metriche della primaria, con IC bootstrap; esplorativo, fuori dalla famiglia di Holm. A4 non si rifà.
2. **α̂ = λ̂ = 1 ratificati**, sapendo che coincidono con la verità di G2 e che B2 non ha penalità (revisione D1). Varianti descrittive obbligatorie α = λ ∈ {0; 0,5; 2}.
3. **Pari merito:** il preparatore e B6 contano nelle istanze i nuclei con parità esatta alla K-esima posizione (gap = 0). Se superano l'1% dei nuclei di un'istanza, lo spareggio per quell'istanza è una lotteria con seme pubblico 20261128, non l'indice di lotto.
4. **Ratificate da Dennis** le cinque scelte tecniche di A4 del 28/11 (aggiornamento in blocco, segnali proiettati, α̂ = λ̂ = 1, spareggio, ramo delle penalità provato a mano), che erano del coordinatore. Correzione D3: `aggiorna` proietta i segnali in ingresso; aggiunto il controllo M2 (NaN o inf in X o P).
5. **Superficie (A3): (a).** La formula c = c*·mq/12 resta com'è; variante obbligatoria a valle con fattore 0,85 e 1,18 sulla superficie.
6. **A2 si riesegue con le sole correzioni legittime** indicate dalla revisione (punto 11), registrate come deviazione prima della nuova esecuzione e applicate a tutti i 433 lotti: tempo di aggancio aggiunto ai tempi (porta a porta); punto d'accesso del lotto; diagnostica in secondi sulle sole fermate servite; aggancio delle destinazioni alla componente principale della rete. Respinte: H5 a 25 min, tolleranza di I2a allargata, H3 = P10, altro riferimento ISTAT, esclusione dei cinque lotti.
7. **A-V1 resta "non passa".** La validazione pulita è A-V2, cieca e umana, a livello di coppia: 30 tragitti (`esperimenti/A2_accessibilita/tabelle/AV2_campione_senza_tempi.csv`) da stimare a mano con un'app di percorsi, senza vedere i tempi del modello. La fa Dennis; la soglia va pre-registrata prima che Dennis inizi.
8. **Regola della cura (A2, S8): (b)** per il criterio 0, medico più vicino al lotto; **(a)** medico vicino alla residenza attuale, variante obbligatoria a valle. Fissata prima di A1 e senza guardare esiti di A1. Nota del revisore: con (b) la cura si sovrappone a `t_mmg` del criterio 3; A1 deve dichiararlo.
Restano da confermare: le scelte provvisorie di A3 (DA-1..3), di A1 e le altre di A2 (28/11).

## 2026-12-01 — Decisioni di Dennis su A2 e sulle riserve "votate"
Dopo la revisione delle esecuzioni 4–5 di A2 (non passa confermato) e la fase 1-bis del preparatore:
1. **A2 accettata con limiti dichiarati** (raccomandazione del revisore, opzione a). Le consegne di A2 (criterio 0 e criterio 3, base, variante S8 e scenari) entrano nel confronto. Condizioni registrate prima di ogni esito: (D1) il valore 150 min per i tragitti non raggiungibili è una censura; il confronto riporta, per ogni metodo, la quota di nuclei assegnati ai lotti con accesso a una fermata servita oltre 1.200 s (E00169, E00187, E00188, E00366) e, come descrittivo, a quelli fra 850 e 1.200 s; si aggiunge una cella in cui le coppie non raggiungibili sono escluse dalla media di t̄, senza togliere lotti dall'istanza; (D2) la sovrapposizione fra cura e `t_mmg` è dichiarata in A1 (deviazione 01 di A1: variante C3m senza medico). A-V1 resta "non passa"; A-V2 (validazione umana cieca, soglia fissata prima) resta da fare e informa la decisione, senza trasformare A2 in "passa".
2. **Riserve "votate": rinomina onesta.** La variante diventa "riserve proporzionali ai richiedenti" (quote delle voci fra i richiedenti dell'istanza, con il minimo di livello 0 al 50%), senza Independent Markets, che con un voto a una sola voce non cambia nulla.
