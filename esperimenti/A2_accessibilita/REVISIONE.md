# A2: revisione indipendente (revisore-metodologico)

Data: 2026-11-29. Il revisore non ha eseguito A2 e non ne difende i risultati. Ha letto `REPORT.md`, `README.md`, `run.py`, `test_a2.py`, `requirements.txt`, `esecuzioni/00_preregistrazione.txt` (con lo `.sha256`), `esecuzioni/registro.txt`, i log `esecuzioni/log/`, tutte le tabelle in `tabelle/`, la riga del criterio 0 e la riga A2 della prereg congiunta (§3.0 r. 249, §6 r. 719). **Non** ha letto `esperimenti/prereg_pilota/` né i veri G3.
Marche: [V] verificato in questa sessione (file aperto o calcolo rifatto); [S] fonte secondaria; [I] inferenza; [H] ipotesi; [L] lacuna.
I calcoli del revisore stanno solo nello scratchpad di sessione (`/tmp/claude-0/-home-user-cybernetic-architecture/00956dea-f52c-5f84-b51d-e92faf8bfd02/scratchpad/rev/`, non versionato e cancellabile). Ogni calcolo è descritto qui in modo che si possa rifare. Non sono stati sovrascritti `_cache/` né i log.

**Esito proposto: NON PASSA confermato.** Si applica la regola di arresto. Due difetti di dati (D1, D2) e uno di specificazione (D4) vanno risolti prima di qualsiasi uso a valle, anche se Dennis decidesse di accettare A2 con deviazioni.

## 1. Integrità della pre-registrazione [V]
- SHA-256 di `00_preregistrazione.txt` = `238788124ef6ed84…d55d24a`. È uguale al file `.sha256`, al registro (punto 1) e alla versione nel commit `12d848f` (`git show 12d848f:… | sha256sum`).
- Il commit `12d848f` ha data 2026-11-28T19:56:32Z. Precede il pilota (20:01Z), l'esecuzione 1 (23:37Z) e l'esecuzione 2 (00:59Z). Le date di git le dichiara chi committa, quindi non provano l'ordine in modo indipendente [I]. Sono però coerenti con le date di modifica dei file e con il registro.
- `run.py` è stato modificato l'ultima volta alle 00:59:10Z, 2 s prima dell'avvio dell'esecuzione 2. Da `e60c990` a HEAD è invariato. L'esecuzione 2 ha quindi usato il codice versionato.
- Le soglie del REPORT §1 coincidono con la pre-registrazione §4. Non ho trovato soglie spostate dopo gli esiti.
- Le regole "min(multimodale, piedi)" e "150 per i non raggiungibili" sono a registro (punto 7, 20:05Z), prima di ogni esito. La prima applica il §2 T1 della pre-registrazione; la seconda è una [H] nuova (vedi M3).
- Nel codice non c'è alcun uso di G3, del seme segreto o di `prereg_pilota`.

## 2. Riproduzione

| Grandezza | REPORT / esito.json | Ricalcolo del revisore | Esito |
|---|---|---|---|
| SHA-256 di `tbar_base` (sui byte dell'array) | 4244c10e… | 4244c10e… (343.108 × 433, float32) | riprodotto [V] |
| SHA-256 di T1 = fmin(P50, W) da `T1.npz` | a77b8143… | a77b8143… | riprodotto [V] |
| SHA-256 delle 5 tabelle; tabelle = copia dell'esecuzione 2 | come esito.json | uguali; `cmp` identico per 7 file | riprodotto [V] |
| I1 (bacino × 7.004 destinazioni) | 0,842%, 20.354 coppie | 0,008423, 20.354 | riprodotto [V] |
| I1 senza i 5 lotti | 0,097% | 0,0967% | riprodotto [V] |
| Destinazioni mai raggiunte | 2 | 2 (k = 1568, 4550, entrambe ancore) | riprodotto [V] |
| I2a: violazioni (di cui nel bacino) | 255 (168) | 255 (168); scarto massimo da eu/v 2,91 min; distanza mediana 468 m | riprodotto [V] |
| R5 sopra il solo cammino | 12.040 | 12.040 | riprodotto [V] |
| t̄ > 90 min sulle coppie del bacino | 1,6% | 1,62% | riprodotto [V] |
| Riferimento ISTAT A-V1 | 26,0 / 37,4 / 33,3 / 3,4%; 146.780 | uguale. I campi del tracciato sono riletti nel `leggimi` ISTAT: s[4] sesso, s[5] motivo, s[6] luogo, s[10] mezzo, s[11] uscita, s[12] tempo, s[13] stima | riprodotto [V] |
| A-V1 modello (5.000 coppie) | 19,0 / 32,8 / 46,0 / 2,2% | Non rifatto per intero (circa 50 min nel log). Sulle prime 1.000 coppie della stessa estrazione (seme 20261128): 19,2 / 34,4 / 44,9 / 1,5%, mediana 29 min | coerente [V] |
| Ritaglio OSM (H7) | hash non registrato | Rigenerato da zero con lo stesso codice: SHA-256 `5e8a8d6d…`, identico al file in cache | riprodotto [V] |

I6 regge [V]. Le esecuzioni 2 e 3 hanno però riusato il ritaglio OSM e il GTFS senza `calendar.txt` creati dal pilota (M1).

## 3. Esito rispetto alle soglie e controllo del codice
- **Esito.** I1 (0,842% > 0,5%), I2a (255 > 0) e A-V1 (12,75 p.p. > 10 nella classe 31–60) falliscono rispetto alle soglie pre-registrate [V]. **Il NON PASSA è corretto.**
- **min(multimodale, piedi).** `np.fmin` dà la grandezza descritta nel §2 T1 della pre-registrazione ("R5 restituisce il minimo…"): è un'implementazione fedele, non una deviazione [V]. Sui NaN si comporta bene: dà NaN solo se lo sono tutti e due i tempi.
- **Id di r5py.** La correzione (destinazioni + 10^7) è giusta. Restano 113 coppie con W = 0 a distanze fino a 209 m: non sono i falsi zeri della diagonale, ma l'aggancio di due punti allo stesso arco (D2) [V].
- **calendar.txt rimosso.** È ammesso dallo standard GTFS se tutto il servizio sta in `calendar_dates.txt` [S, standard GTFS non riletto in sessione]. Il controllo sulla fermata "arena santa giulia" (0 corse il 17/11, 216 corse in altri giorni) mostra che `calendar_dates` si legge correttamente [V]. Lo zip ricostruito non è deterministico nei byte (data dentro lo zip), ma lo è nel contenuto (M1).
- **150 per i non raggiungibili.** Per i nuclei con una sola ancora non conta, perché x̃₀ = 1 − min(1, t̄/90) satura a 90. Pesa sui nuclei con più ancore (M3).
- **Ritaglio OSM.** Il riquadro si riproduce [V]. Scarta però tutte le relazioni, comprese le aree pedonali multipoligono; un effetto sulla connettività non si può escludere [L] (M6).
- **Errore nascosto trovato: la diagnostica `t_fermata_piedi`** (D1).

## 4. Le diagnosi [I] del REPORT

### I1: perché `t_fermata_piedi` vale esattamente 20 per E00169, E00185 ed E00188 (lacuna del REPORT chiusa)
- Non è un tetto del motore. Con velocità 3,6, 4,5 e 6,0 km/h il valore scala a 25, 20 e 15 min, quindi è un cammino reale di circa 1,5 km [V].
- Itinerari dettagliati di R5 a piedi: E00169 → "Via 4 Novembre Via Meucci (Settimo M.se)" in **20 min 19 s**, 1.509 m; E00185 → "Casa di Reclusione (Bollate)" in **20 min 11 s**, 1.493 m. E00188 è a pochi metri da E00185 e ha lo stesso esito [V].
- R5 consegna minuti interi (20), ma il limite d'accesso H5 è 1.200 s. Questi lotti quindi **mancano l'accesso al trasporto pubblico per 11–19 secondi**: per loro resta solo il cammino, e il 59–68% delle destinazioni va oltre i 150 min.
- Le fermate a 480 m da E00185 ("via pasolini r1") distano 92 min a piedi: c'è una barriera nella rete OSM [V sul tempo; se sia reale è una lacuna, L].
- **E00366 ed E00369.** La fermata più vicina, "arena santa giulia" (9 min), è servita solo dalla linea 170, con **0 corse martedì 17/11** [V, `stop_times` + `calendar_dates`]. Le fermate servite successive stanno a 20 min o più.
  - Qui l'interpretazione "lotti chiusi o collegati male" del REPORT non regge: il servizio è assente quel giorno e la rete pedonale non c'entra [V].
- **Conclusione [I].** Il fallimento di I1 viene dal taglio netto di H5 (1.200 s) applicato su minuti interi, più un giorno senza servizio a Santa Giulia. Non sono lotti irraggiungibili.
  - Diagnosi soltanto: se si alza l'accesso a 25 min per i soli 5 lotti, I1 scende a 0,096% [V]. È proprio il motivo per cui alzarlo dopo aver visto i dati è vietato (§5).
  - Anche con 25 min, il tempo mediano di questi lotti verso le destinazioni resta 65–87 min, contro 43 min degli altri lotti del bacino [V]. Sono comunque lotti mal serviti.

### I2a come artefatto dell'aggancio: **regge, ed è verificata** [V]
- `snap_to_network=True` sposta i punti sulla rete prima del calcolo. Il tratto punto→rete esce così dal tempo.
- Aggancio dei lotti: mediana 34 m, massimo 258 m. Aggancio delle destinazioni coinvolte: fino a 255 m.
- Per **255 violazioni su 255**, lo scarto (eu − W·75 m) è ≤ aggancio del lotto + aggancio della destinazione + 75 m (1 min di troncamento). Il 84,7% si spiega con il solo aggancio.
- Non è quindi un difetto della tolleranza: **il tempo consegnato non è "porta a porta"** come prescrive il §2 T1 della pre-registrazione (D2).

### A-V1 più lento del riferimento: la causa resta indeterminata, ma la previsione della pre-registrazione era mal fondata
- **Lo scarto non è rumore di campionamento [I].** Con n = 5.000 l'errore standard di una quota del 46% è circa 0,7 p.p., e lo scarto supera la soglia di 2,75 p.p.
- **Lo scarto sta in una mancanza di viaggi brevi** (≤ 30 min: −11,6 p.p.) e in un eccesso di viaggi nella classe 31–60 [V].
  - Il 13,1% dei tempi del modello cade fra 31 e 35 min, a ridosso del confine di classe [V, sottocampione da 1.000].
  - Basta qualche minuto di distorsione sistematica, per esempio l'attesa iniziale mediana, che chi dichiara il tempo di solito non conta [I], per spostare molte coppie di classe.
- **Selezione per mezzo [V sui dati ISTAT].** Il riferimento è al 27% "a piedi" (39.848 su 146.780; il 77% di loro è ≤ 15 min). I soli utenti del trasporto pubblico, senza chi va a piedi, hanno 7,1 / 44,4 / 44,3 / 4,3%.
  - Il riferimento mescola quindi due popolazioni scelte per il mezzo, mentre il modello dà il tempo del trasporto pubblico a tutte le coppie, anche a chi in realtà usa auto, moto o bici: il 44% degli occupati con uscita 7:15–9:14 [V].
  - La pre-registrazione si aspettava un modello "un po' più veloce" perché "dà il tempo migliore per tutti, auto-utenti compresi". Il ragionamento confonde il tempo del modo scelto con il tempo del trasporto pubblico: per chi usa l'auto il modello calcola il trasporto pubblico, che di solito è più lento [I].
  - **A-V1 come disegnata non distingue l'errore del motore dalla composizione per mezzo** (D3).
- **Nuovi arrivati.** Sono il 13,3% del campione. Il modello è più lento per loro (31–60: 52%), ma anche sui soli residenti (885 coppie) la classe 31–60 è al 44,0%, quindi non spiegano lo scarto [V].

## 5. Le strade del §5: cosa corregge i dati e cosa allarga la soglia

| Strada | Natura | Giudizio |
|---|---|---|
| Aggiungere a ogni tempo il tratto punto→rete (aggancio dell'origine + aggancio della destinazione)/v, oppure lasciare l'aggancio a R5 senza spostare prima i punti | Correzione di codice: riporta T e W alla definizione "porta a porta" del §2 T1 | **Legittima**, da registrare prima di ogni uso a valle. I2a va poi rivalutata con la tolleranza originale di 1 min (D2). |
| Tolleranza di I2a da 1 a 3 min | Allarga la soglia: 3 min è esattamente il valore che porta le violazioni a 0 [V] | **Adattamento ex post. Da respingere.** |
| Punto d'accesso del lotto (es. il punto del perimetro più vicino alla componente pedonale principale) | Correzione dei dati, **se** la regola è generale, si applica a tutti i 433 lotti ed è fissata senza guardare I1 | **Legittima** a queste condizioni. Usarla solo per i 5 lotti che falliscono sarebbe un filtro che decide l'esito. |
| Verificare su OSM, ortofoto o sopralluogo la barriera di Cascina Merlata e di Assiano | Verifica dei dati. Se manca un passaggio reale, correggere la rete è una correzione | **Legittima**, se il criterio di chi va controllato non dipende da I1: per esempio tutti i lotti con W/eu > 3 verso le 10 destinazioni più vicine. Se la barriera è reale, il fallimento di I1 è vero e resta. |
| Diagnostica dell'accesso in secondi e solo sulle fermate servite il giorno H1 | Correzione della diagnostica (D1) | **Legittima e necessaria.** |
| Agganciare le destinazioni solo alla componente connessa principale (2 destinazioni, 245 ancore) | Correzione dei dati (D5) | **Legittima.** |
| H5 da 20 a 21–25 min | Cambia un parametro pre-registrato dopo l'esito, e lo cambia proprio dove I1 passa (0,096% con 25 min, diagnosi del revisore) | **Adattamento. Da respingere.** Si può solo riportare come sensibilità dichiarata nuova. |
| Escludere i 5 lotti | Filtro che decide l'esito. Il bacino viene dalla Base L v7 congelata | **Non ammesso dentro A2.** Si può solo con una nuova versione della Base L, per una ragione indipendente da A2 (stato del lotto verificato) e rifacendo tutte le prove a valle. |
| A-V1: un altro riferimento (tutti i mezzi, solo residenti) o H3 = P10 | Cambia il riferimento o il parametro dopo l'esito. Con P10 la classe 31–60 sarebbe 39,4% (diagnosi del revisore, sottocampione) | **Adattamento. Da respingere.** |
| A-V1: tenere il fallimento e pre-registrare **prima** una validazione nuova (A-V2 cieca e umana sulle 30 coppie già estratte, o un riferimento a livello di coppia) | Nuova prova, non un ripescaggio | **Legittima.** È l'unica strada per sapere se il motore sbaglia. Non trasforma A-V1 in "passa": serve a Dennis per decidere se procedere con il limite dichiarato. |

**Raccomandazione.**
1. Applicare D1, D2 e D5 come correzioni di codice e di dati, a registro, con regole generali fissate prima di guardare i nuovi I1 e I2a. Rieseguire e rivalutare tutti i criteri con le **soglie originali**.
2. I lotti di Santa Giulia restano mal serviti il martedì: è un dato, non un errore.
3. A-V1 resta "non passa" in ogni caso. La decisione di Dennis è se procedere con questo limite più una validazione nuova, pre-registrata, non se il criterio "passa".
4. Nessuna modifica di tolleranza, di H5, di H3 o del riferimento.

Avviso [I]: D2 aggiunge tempo a tutte le coppie, quindi probabilmente peggiora A-V1. È un motivo in più per non trattare le correzioni come una strada verso il "passa".

## 6. S8: implicazioni per A1 e per il confronto
- **Struttura delle ancore [V].**
  - Gli anziani soli (41.576) hanno **solo** l'ancora di cura.
  - Fra i nuclei "nessuna categoria", 32.748 hanno solo la cura e 1.287 cura più lavoro.
  - In tutto 74.324 nuclei, il 21,7%, hanno t̄ che dipende soltanto dal MMG.
- **Il MMG della Base P sta vicino alla residenza attuale** (anziani soli: distanza mediana 227 m; 90° percentile 530 m) [V].
  - Lo Spearman per nucleo tra t̄ base e distanza lotto→casa attuale è 0,79 in mediana (300 anziani soli estratti, 10° percentile 0,65) [V].
  - Nella lettura letterale, il criterio 0 degli anziani misura quindi **la vicinanza alla casa di oggi**: un criterio di radicamento introdotto per un'altra via, non l'accesso alla cura [I].
- **Con S8 il t̄ è identico per tutti gli anziani soli** dello stesso lotto: il criterio 0 diventa un attributo del lotto, senza eterogeneità individuale [V per costruzione]. Si sovrappone poi alla componente `t_mmg` del criterio 3 (stesso servizio, a piedi invece che multimodale): doppio conteggio in A1 [I].
- **La metrica di S8 sottostima l'effetto** (M4). Lo Spearman 0,494 è calcolato sulle mediane di categoria per lotto. Per "nessuna categoria" la mediana nasconde 34.035 nuclei trasformati allo stesso modo (Spearman 0,993 a livello di categoria).
- **Per A1.** Prima di usare il criterio 0, Dennis decide la regola della cura. È una scelta di significato, non di soglia. Va presa **senza guardare** gli esiti di A1 o di B0–B6, e registrata come decisione. S8 resta una cella di robustezza obbligatoria.
- **Per il confronto [I].** Per gli anziani soli, una categoria con riserva, l'esito dei metodi che usano il vettore dei desideri (B6 e gli altri basati sul criterio 0) dipende quasi tutto da questa regola.
  - Se anche il valutatore misura il benessere con lo stesso t̄, c'è un rischio di circolarità: si premia il metodo per aver ottimizzato la stessa grandezza con cui lo si giudica.
  - Non ho letto G3 e non posso dire come la tratti [L]. Il confronto deve dichiarare quale t̄ usa e riportare la cella S8 per gli anziani soli e per i nuclei solo-cura.

## 7. Difetti e minori

**Difetti**
- **D1 (da correggere; tocca le consegne): la diagnostica dell'accesso nasconde i lotti senza accesso.**
  - Prova: `lotti_bacino_senza_fermata_20min` in `esito.json` è vuota, mentre E00169, E00185 ed E00188 arrivano alla prima fermata in 20:19 e 20:11 (> 1.200 s) [V]. Contraddice il registro (punto 8c) e il REPORT.
  - Cause: minuti interi più il test `> 20`, e il conteggio di fermate senza servizio il giorno H1 (Santa Giulia).
  - Correzione: tempo d'accesso in secondi, solo sulle fermate servite il 17/11, test `> 1200 s`. Elencare tutti i lotti e segnalarli nelle consegne.
- **D2 (grave per la correttezza dei dati): i tempi non sono porta a porta.**
  - Prova: `snap_to_network=True` toglie il tratto punto→rete (lotti: mediana 34 m, massimo 258 m). Spiega 255 violazioni I2a su 255 [V] e falsa anche il criterio 3, a favore dei lotti grandi lontani dalla rete.
  - Correzione: aggiungere (aggancio dell'origine + aggancio della destinazione)/v a T e W, oppure lasciare l'aggancio a R5. Registrare la correzione e rivalutare I2a con 1 min.
- **D3 (grave per l'interpretazione; disegno pre-registrato): A-V1 non può dire se il motore sbaglia.**
  - Prova: il riferimento è selezionato per mezzo (27% a piedi); il 44% degli occupati usa altri mezzi e il modello gli dà il tempo del trasporto pubblico [V]. La direzione attesa nella pre-registrazione era mal argomentata.
  - Correzione: lasciare A-V1 "non passa". Pre-registrare una validazione nuova a livello di coppia (A-V2 cieca e umana) prima di qualsiasi uso.
- **D4 (grave per l'uso a valle; specificazione): la regola della cura decide il criterio 0 di 74.324 nuclei.**
  - Prova: §6. Spearman 0,494 e −35 min per gli anziani soli.
  - Correzione: decisione di Dennis, registrata prima di A1 e di B0–B6. S8 come cella obbligatoria. Nel confronto, dichiarare quale t̄ usa il valutatore.
- **D5 (da correggere): due destinazioni sono agganciate a frammenti isolati della rete.**
  - Prova: k = 1568 e k = 4550 si agganciano, ma 0 lotti su 433 le raggiungono, né a piedi né con il trasporto pubblico [V]. Sono 245 ancore di 244 nuclei, con t̄ costante a 150 su tutti i lotti: per loro il criterio 0 non dice nulla.
  - Correzione: agganciare alla componente connessa principale.

**Minori**
- **M1. Riproducibilità da zero non esercitata nelle esecuzioni valide.**
  - Il ritaglio OSM e il GTFS senza `calendar.txt` vengono dal pilota e non hanno hash a registro. Il ritaglio si riproduce byte per byte [V].
  - Correzione: scrivere i due SHA-256 in `esito.json`; per il GTFS, l'hash del contenuto.
- **M2. I test sono deboli rispetto agli invarianti pre-registrati.**
  - I1 e I2 leggono solo `esito.json`. I3 controlla 200 nuclei. I4 controlla solo i nuclei con un unico livello di scuola (50 per livello).
  - La lista "tutte elencate" di I1 (20.354 coppie) non è consegnata.
  - Correzione: test sulle matrici e lista delle coppie in `tabelle/`.
- **M3. Il 150 per i non raggiungibili è una [H] nuova, senza sensibilità.**
  - È a registro prima degli esiti. Non conta per i nuclei con una sola ancora (tetto a 90), ma conta per le famiglie.
  - Correzione: sensibilità con 90 e con NaN escluso dalla media.
- **M4. S8 misurata solo sulle mediane di categoria.**
  - Correzione: aggiungere lo Spearman per nucleo e il gruppo dei nuclei solo-cura.
- **M5. Il campione A-V1 include i nuovi arrivati (13,3%).**
  - È conforme alla pre-registrazione, ma il riferimento sono i residenti. Non cambia l'esito [V, sottocampione].
  - Correzione: riportarlo nei limiti.
- **M6. Il ritaglio scarta le relazioni OSM** (aree pedonali multipoligono).
  - Effetto sulla connettività non verificato [L]. Da controllare insieme a D2.
- **M7. Il testo del REPORT va corretto in tre punti.**
  - "Deficit massimo 2,9 min" è lo scarto da eu/v: oltre la tolleranza è 1,9 min.
  - E00366/E00369 non sono "lotti chiusi": la fermata vicina non ha servizio quel giorno.
  - La lacuna su "20 esatti" è chiusa da questa revisione.
- **M8. Le date dei commit sono dichiarate da chi committa.** Per una prova esterna dell'ordine servirebbe un riferimento indipendente, per esempio il push sul remoto con data del server [I].

## 8. Esito proposto e regola di arresto
- **NON PASSA confermato.** I1, I2a e A-V1 falliscono sulle soglie pre-registrate, e i fallimenti si riproducono. Si aggiungono D2 (dati non conformi alla definizione pre-registrata), D3 e D4.
- Regola di arresto (PROTOCOLLO; pre-registrazione §8): ci si ferma.
  - Si apre il ticket di revisione e decide Dennis.
  - Le consegne di A2 non vanno usate in A1 né in B0–B6.
- Per una ripresa, Dennis decide:
  1. la regola della cura (D4);
  2. se procedere con A-V1 fallita, accompagnata da una validazione nuova pre-registrata (D3);
  3. le regole generali per l'accesso ai lotti e per l'aggancio (D1, D2, D5), fissate prima di rieseguire.
- La nuova esecuzione si valuta con le soglie originali.

Cosa il revisore non ha verificato:
- l'A-V1 completa sulle 5.000 coppie: rifatte solo 1.000;
- le sensibilità S1–S7 e S9 ricalcolate da zero;
- se le barriere OSM di Cascina Merlata e di Assiano esistano davvero;
- la licenza ISTAT;
- il testo dello standard GTFS su `calendar.txt` vuoto.
