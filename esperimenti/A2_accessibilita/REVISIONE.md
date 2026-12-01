# A2: revisione indipendente delle esecuzioni 4–5 (revisore-metodologico)

Data: 2026-11-29 / 2026-12-01 (interruzione per limite d'uso e riavvio della macchina in mezzo; nessun calcolo del revisore era in corso al riavvio). Il revisore non ha eseguito A2 e non ne difende i risultati.

**Letti:** `REPORT.md`, `README.md`, `run.py`, `scenari.py`, `test_a2.py`, `esecuzioni/00_preregistrazione.txt`, `esecuzioni/01_deviazione.txt` (con i `.sha256`), `esecuzioni/registro.txt` (punti 18–26), `esecuzioni/log/run4.log`, `REVISIONE_esec1-3.md`, `tabelle/` (compreso `AV2_campione_cieco.csv`, solo le coordinate), `tesi/DECISIONI.md` (voce 2026-11-29).
**Non letti:** `_cache/.../AV2_tempi_modello_esec4.csv`, `_cache/.../AV2_corrispondenza_cieca.csv`, il vecchio `AV2_tempi_modello.csv`, `esperimenti/prereg_pilota/`.

Calcoli del revisore solo in `/tmp/claude-0/-home-user-cybernetic-architecture/00956dea-f52c-5f84-b51d-e92faf8bfd02/scratchpad/rev_a2b/` (script `r1.py`–`r6.py`, `av1.py`; non versionati). Nessun file di cache o di log è stato sovrascritto.
Marche: [V] verificato in questa sessione; [S] fonte secondaria; [I] inferenza; [H] ipotesi; [L] lacuna.

**Esito proposto: NON PASSA confermato.** Nessun difetto fatale nel codice o nelle correzioni. I difetti D1 e D2 non toccano A2 in sé, ma vanno risolti a valle, prima di A1 e prima del confronto, con decisioni pre-registrate. Si applica la regola di arresto.

## 1. Integrità della deviazione e ordine temporale

- SHA-256 di `01_deviazione.txt` = `d16098b3…a7288b`. È uguale al file `.sha256` e alla versione nel commit `ddba084` (`git show ddba084:… | sha256sum`) [V].
- Ordine dei fatti:
  - commit `ddba084`: 2026-11-29T09:33:37Z, contiene solo la deviazione, il suo hash e una riga di registro [V];
  - ultima modifica di `run.py`: 09:37:55Z; di `test_a2.py`: 09:39:05Z [V, mtime];
  - prima riga di `run4.log`: 09:39:24Z [V].
  - La deviazione quindi **precede** il codice corretto e l'esecuzione 4.
- `run.py` e `test_a2.py` sono stati committati solo in `24c4197` (10:20:36Z, a esecuzione 4 in corso). Da lì a HEAD sono invariati (`git diff 24c4197 3993666` vuoto per i due file) [V]. Il codice usato è quindi quello versionato, ma non era versionato **prima** del lancio (M1).
- Valgono le cautele di M8 della revisione precedente: date di commit e mtime le dichiara chi esegue [I].
- **Nessun id di lotto o di destinazione nel codice nuovo.** L'unico id è `E00170` nella definizione del bacino, identico nella versione di `c2330f6` e ripreso dalla Base L [V, grep].
- **Soglie invariate.** Le soglie del REPORT §1 coincidono con la pre-registrazione §4 [V]. L'unica soglia nuova è A-V2 (deviazione §8). È stata fissata prima che esistessero dati umani: le colonne `tempo_stimato_min` e `app_usata` del file cieco sono vuote [V].

## 2. Riproduzione dalla cache

| Grandezza | REPORT / esito.json | Ricalcolo del revisore | Esito |
|---|---|---|---|
| SHA-256 T1 = fmin(P50 + ag, W + ag) da `T1.npz` | 9eb77f48… | 9eb77f48… | riprodotto [V] |
| SHA-256 `tbar_base` (343.108 × 433, float32) | 89f55879… | 89f55879… | riprodotto [V] |
| SHA-256 `tbar_S8_residenza` | 33ad6a86… | 33ad6a86… | riprodotto [V] |
| I1 | 0,740%, 17.872 coppie | 0,0073962, 17.872; la lista ha 17.872 righe | riprodotto [V] |
| I1 senza i 4 lotti | 0,079% | 0,0789% | riprodotto [V] |
| Coppie per lotto | E00187 69,0%, E00188 68,8%, E00169 58,8%, E00366 31,7% | 4.832 / 4.817 / 4.120 / 2.219 su 7.004 | riprodotto [V] |
| I2a | 0 | 0; margine minimo −0,85 min (dentro la tolleranza di 1 min). Sulla matrice R5 grezza, senza aggancio: 129 violazioni | riprodotto [V] |
| D5, destinazioni mai raggiunte | 0 | 0 | riprodotto [V] |
| Accesso alla fermata servita | 4 lotti oltre 1.200 s; mediana 173 s | 1.221 / 1.230 / 1.268 / 1.278 s; mediana del bacino 173 s; il primo lotto sotto il limite è a 984 s | riprodotto [V] |
| Hash derivati (M1) | grafo 64012930…, GTFS d1d10843…, ritaglio 5e8a8d6d…, agganci destinazioni 42373f58… | grafo ricostruito da zero 64012930…; GTFS (contenuto) d1d10843…; ritaglio e agganci uguali | riprodotto [V] |
| Residuo R5 oltre 5 m | 75 (14 lotti, 61 destinazioni), massimo 181,8 m | 14 lotti (10 nel bacino), 61 destinazioni, massimo 181,83 m | riprodotto [V] |
| Cura contro `t_mmg` | Spearman 0,994, differenza mediana 0,0 | 0,9944; differenza mediana circa 1e-5 min | riprodotto [V] |
| S10 (120 / 180 / escluso) | Spearman 1,000 | Ricalcolato `tbar` sui 4 lotti di I1 con `na` = 150 (uguale a `tbar_base`), 120, 180, escluso: vedi §5 | riprodotto, con effetto locale non riportato (M2) |
| A-V1 | 17,6 / 31,9 / 48,2 / 2,4%; mediana 30,28 min | Non rifatta per intero. Le prime 1.000 coppie della stessa estrazione (seme 20261128), con lo stesso codice: 17,7 / 33,7 / 46,8 / 1,8%, mediana 29,47 min, max diff 13,5 p.p. | coerente [V] |
| Scenari | SHA-256 in `esito_scenari.json` | i 4 SHA-256 coincidono; vedi §7 | riprodotto [V] |

Non rifatti: R5 intero, l'esecuzione completa di `test_a2.py` e le sensibilità S1–S7 da zero.

## 3. D1–D5 e M1–M4 della revisione precedente: risolti come prescritto?

| Punto | Prescrizione | Cosa è stato fatto | Giudizio |
|---|---|---|---|
| D1 | Accesso in secondi, solo fermate servite, test > 1.200 s, tutti i lotti elencati | `accesso_secondi`: Dijkstra sul grafo pedonale, 5.159 fermate servite il 17/11 tra le 07 e le 09, 433 lotti in `accesso_fermate.csv` | **Risolto.** Coerenza con R5 [V]: i 4 lotti oltre 1.200 s hanno il trasporto pubblico inutile verso il 100% delle destinazioni, gli altri il 3,0% in mediana. Fra 984 s e 1.221 s non c'è nessun lotto, quindi non ci sono casi al limite. Scarto minore: il codice somma `a_rete` e non il residuo di R5 (deviazione §5); vale ≤ 0,02 m sui 4 lotti (M5). |
| D2 | Porta a porta, I2a ricalcolata con 1 min | `pp()`: (a_o + a_d)/v sommato a T e W; verifica nei test | **Risolto.** Le 129 violazioni della matrice grezza vanno a 0 [V]. Vedi M4 sulla forza residua di I2a. |
| D3 | A-V1 resta "non passa"; validazione nuova pre-registrata | A-V2 con soglia nella deviazione §8, file cieco permutato | **Risolto nella forma.** L'esito di A-V2 non esiste ancora. |
| D4 | Decisione di Dennis prima di A1; S8 obbligatoria | DECISIONI punto 8: regola (b); `tbar_S8_residenza.npy` consegnato | **Risolto in A2.** Resta l'effetto a valle (D2 di questa revisione). |
| D5 | Aggancio alla componente principale | `aggancia_punti` + `r5_split`, `snap_to_network=False` | **Risolto** [V: 0 destinazioni mai raggiunte]. |
| M1 | Hash dei derivati | in `esito.json` | **Risolto** [V]. |
| M2 | Test sulle matrici; lista di I1 | `test_a2.py` ricalcola dalle matrici; 17.872 righe | **Risolto** [V, lettura del codice; lista contata]. |
| M3 | Sensibilità del 150 "con 90 e con NaN escluso" | 120, 180 ed escluso | **Risolto in parte.** Manca 90, il punto di saturazione di x̃₀. La misura per mediana di categoria nasconde l'effetto, che sta tutto su 4 lotti (M2). |
| M4 | Spearman per nucleo per S8 | 1.000 nuclei per categoria e il gruppo solo-cura | **Risolto** [V, esito.json]. |

Non ho trovato adattamenti ex post nelle correzioni:
- le regole sono generali;
- le previsioni sono scritte prima (deviazione §9);
- I1 è previsto "non passa" ed è riportato "non passa".

La deviazione **non** è cieca rispetto alle esecuzioni 1–3, e lo dichiara.

## 4. Le correzioni introducono distorsioni?

### Punto d'accesso P*
- **Spostamento rispetto al vecchio punto interno** (lotti del bacino) [V]:
  - mediana 37 m (0,5 min);
  - 90° percentile 112 m;
  - 99° percentile 251 m;
  - massimo 394 m (5,3 min).
- **P\* è un punto "migliore caso".** È il bordo più vicino alla rete, non l'ingresso reale, e il tragitto interno non è contato (dichiarato). Questo favorisce i lotti grandi e quelli che la rete non attraversa [I].
- **Asimmetria tra i due casi della regola.** Nei 155 lotti attraversati dalla rete, l'origine è il punto di rete più vicino al centro, non il bordo. Lo spostamento mediano è però simile nei due gruppi, 37 m e 38 m [V], quindi l'asimmetria pesa poco.
- **Effetto su I1 nei due sensi [V, confronto con `esec2/lotti_ordine.csv`]:**
  - E00185 passa a 971 s ed E00369 a 395 s;
  - E00187 sale a 1.278 s.
  - Quali lotti superano 1.200 s dipende dunque dalla regola [H]. Il fatto robusto è l'**area**: Cascina Merlata, Assiano, Taliedo/Santa Giulia a 16–21 min di cammino da una fermata servita. Il fatto fragile è l'elenco preciso dei 4 lotti (M6).
- **Nessun indizio di regola scelta per l'esito.** La regola non usa id e ha fatto uscire un lotto ed entrare un altro.

### Aggancio (D2)
- **Quanto aggiunge** (prime 1.000 coppie di A-V1) [V]: 0,15 / 0,45 / 0,96 min al 10°, 50° e 90° percentile; massimo 3,1 min.
- **È corretto per definizione** ("porta a porta", §2 T1 della pre-registrazione).
- **Una piccola asimmetria rispetto a H5 (1.200 s).** Il limite vale solo sul tratto in rete, mentre l'aggancio resta fuori (deviazione §4, dichiarato). Un lotto con aggancio 0 e rete 1.210 s perde il trasporto pubblico; un'origine con 240 m d'aggancio e rete 1.190 s lo tiene [I]. Sui 4 lotti di I1 l'aggancio è ≤ 8,4 m [V], quindi non è la causa del fallimento.

### Regola di camminabilità [H]
- **È ragionevole e standard nella sostanza:** esclude foot/access = no o private e i tipi motorway e trunk.
- **Differenze rispetto a R5.**
  - Include cycleway, track, corridor e platform.
  - Esclude trunk e trunk_link, anche quando hanno marciapiedi.
  - Non ho verificato le regole di attraversabilità di R5 [L].
  - La traccia osservabile di queste differenze sono i 75 punti con residuo oltre 5 m, massimo 181,8 m [V]. È poco, ed è elencato.
- **Effetto atteso [I].** Dove la mia rete è più povera di quella di R5, l'aggancio si allunga e i tempi crescono: errore a sfavore del modello, non a favore.
- **Barriere reali.** Che le barriere OSM vicino ai lotti di I1 esistano davvero resta una lacuna [L].

## 5. Il NON PASSA e le diagnosi

**NON PASSA corretto** [V]: I1 0,740% > 0,5%; A-V1 14,9 p.p. > 10. Per DECISIONI punto 7, A-V1 resterebbe "non passa" in ogni caso.

### Diagnosi di I1: regge, con una precisazione
- Quattro lotti spiegano tutto: senza di loro la quota è 0,079% [V].
- Su questi lotti [V]:
  - trasporto pubblico raggiungibile verso lo 0,0–0,1% delle destinazioni;
  - solo cammino verso il 31–68%;
  - t̄ di coppia mediano 111–125 min, contro 43,1 min degli altri lotti del bacino.
- **Precisazione: "genuinamente mal serviti" vale per il livello, non per la grandezza.**
  - Il livello è vero: sono a 20,4–21,3 min di cammino dalla prima fermata servita, contro 173 s di mediana [V].
  - La grandezza no. Il valore 150 è una **censura**, cioè "non raggiungibile entro 150 min con accesso ≤ 20 min", non un tempo. Con un accesso a 21–22 min questi lotti avrebbero il trasporto pubblico.
  - Nella revisione precedente, con accesso a 25 min e la rete dell'esecuzione 2, i tempi mediani erano 65–87 min [V allora, non rifatto ora].
  - Il modello quindi **esagera** lo svantaggio di questi lotti, anche se l'ordine (fra i peggiori) è plausibile [I].
- **Effetto sul criterio 0 nei 4 lotti** (nuclei non tutti-fuori; x̃₀ = 1 − min(1, t̄/90)) [V]:

  | Valore dei non raggiungibili | x̃₀ medio (E00169 / E00187 / E00188 / E00366) |
  |---|---|
  | 150 | 0,157 / 0,063 / 0,063 / 0,206 |
  | 120 | 0,163 / 0,065 / 0,065 / 0,209 |
  | 180 | 0,155 / 0,063 / 0,063 / 0,204 |
  | escluso | 0,303 / 0,155 / 0,155 / 0,249 |

  - Sugli altri lotti del bacino x̃₀ medio ha mediana 0,66 e 5° percentile 0,52. I 4 lotti sono al rango 0, 1, 3 e 6 su 345 [V].
  - Mediana di t̄ per categoria nei 4 lotti, con 150 contro escluso [V]:
    - giovani soli: 150 contro 108–131;
    - famiglie: 66–99 contro 59–74.
  - Anziani soli a E00187 ed E00188: 68 min, solo cammino fino al medico.
  - Il 120 e il 180 non contano per la saturazione a 90; "escluso" raddoppia x̃₀. Il riepilogo S10 ("Spearman 1,000, variazione ≤ 0,001 min") è vero sulla misura pre-registrata ma nasconde questo effetto (M2).
- **Peso nella Base L.** I 4 lotti valgono 936 alloggi su 32.885 di `cap_far1` dei lotti edificabili (2,8%), o su 35.783 contando i 2.898 di `cap_recupero` (2,6%) [V].

### Diagnosi di A-V1 ("peggiora per l'aggancio; classe mediana cambiata"): regge la prima parte, la seconda è un effetto di confine
- **Peggiora per l'aggancio: regge** [V, stesso sottocampione di 1.000 coppie e stessa matrice R5]:

  | Tempi | ≤ 15 | 16–30 | 31–60 | > 60 | Max diff | Mediana |
  |---|---|---|---|---|---|---|
  | senza aggancio | 19,1 | 34,9 | 44,6 | 1,4 | 11,3 p.p. | 29,0 |
  | porta a porta | 17,7 | 33,7 | 46,8 | 1,8 | 13,5 p.p. | 29,47 |

- **La classe mediana cambiata è un effetto di confine.**
  - L'esecuzione 2 aveva mediana esattamente 30,0 min (classe 2) [V, `esec2/esito.json`]; l'esecuzione 4 ha 30,28 min (classe 3).
  - La pre-registrazione (H9) prevedeva minuti interi. Con D2 i tempi diventano decimali, e `classi()` mette 30,28 in "31–60". Un rispondente ISTAT lo dichiarerebbe "30" [I].
  - Il 2,3% delle coppie ha un tempo R5 di esattamente 30 min e l'1,2% di esattamente 15 [V, sottocampione], e l'aggancio le sposta tutte nella classe superiore.
  - Arrotondando al minuto, nel sottocampione la mediana torna 29 e la max diff scende a 12,5 p.p.: **fallisce comunque** [V].
  - Il cambio di classe mediana va quindi descritto come effetto di confine, non come peggioramento sostanziale (M3).
  - Cambiare ora la convenzione sarebbe un adattamento ex post, ed è inutile: il fallimento su 14,9 p.p. resta, e A-V1 resta "non passa" per decisione.

## 6. Raccomandazione per Dennis

### (a) Accettare le consegne con limiti dichiarati
È una strada legittima sotto la regola di arresto, perché è una decisione di Dennis e non un "passa". Valgono queste condizioni, da registrare **prima** di A1 e di ogni esito di B0–B6.

1. **I1: i quattro lotti restano nel bacino e vengono segnalati.**
   - Nei metodi si scrive che, per le coppie da questi lotti, t̄ = 150 significa "non raggiungibile entro 150 min con accesso a piedi ≤ 20 min dalla prima fermata servita". È una censura che **esagera** lo svantaggio, non una stima del tempo.
   - Nel confronto si pre-registrano, senza escludere i lotti dall'istanza:
     - la quota di nuclei che ogni metodo assegna ai 4 lotti;
     - le metriche di benessere basate su t̄ ricalcolate anche con `S10_na_escluso`, come cella descrittiva.
   - Escludere i lotti dall'istanza resta vietato (filtro che decide l'esito).
2. **A-V1: resta "non passa".**
   - A-V2, umana e cieca, con la soglia fissata prima (deviazione §8; ordine verificato al §1), è la prova a livello di coppia su cui Dennis decide.
   - A-V2 **non** trasforma A2 in "passa".
   - Se A-V2 non passa, il criterio 0 non si usa come criterio primario senza una prova nuova (strada "cambia").
   - La soglia di A-V2 non si tocca dopo aver visto i propri tempi.
3. **Cura (D2).** Con la regola (b), i 74.324 nuclei solo-cura (21,7%, tutti i 41.576 anziani soli compresi) hanno **righe identiche** di t̄: un attributo del lotto uguale per tutti [V]. Coincide con `t_mmg` del criterio 3 (Spearman 0,994, differenza mediana circa 0) [V].
   - **Doppio conteggio in A1: sì, per la componente MMG.** `t_mmg` pesa 1/5 di `t_medio`. Per questi nuclei il criterio 0 è una trasformazione di `t_mmg`, quindi la vicinanza al medico entra due volte. Lo Spearman fra t̄ degli anziani e `t_medio` intero è 0,74 [V].
   - **Personalizzazione nulla.** Per il 21,7% dei nuclei il vettore dei desideri non porta alcuna informazione individuale sul criterio 0.
   - **A1 decide prima di girare**, ed è una decisione di A1, non di A2: dichiarare e tenere il doppio conteggio, oppure togliere `t_mmg` dal criterio 3 per tutti, con una variante obbligatoria.
   - **Nel confronto:** se il valutatore usa lo stesso t̄, resta il rischio di circolarità già segnalato. Si riporta la cella S8 per gli anziani soli e per i nuclei solo-cura.

### (b) Altre strade legittime
- **Prova nuova A2-bis** pre-registrata, non un ripescaggio:
  - H5 su una griglia dichiarata (20, 25 e 30 min) come analisi principale o di sensibilità;
  - soglia di I1 motivata prima;
  - dichiarata non cieca rispetto alle esecuzioni 1–5.
- **Verifica sul posto o su ortofoto** delle barriere pedonali per **tutti** i lotti con accesso oltre una soglia scelta prima (per esempio > 850 s: 8 lotti del bacino [V]), non solo per i 4. Se OSM sbaglia, si fa una correzione dei dati con un nuovo hash del ritaglio.
- **Nuova versione della Base L**, se lo stato dei lotti si verifica per ragioni indipendenti da A2, rifacendo tutte le prove a valle.
- **Usare il criterio 0** solo come analisi di sensibilità in A1 e B, con il criterio primario senza t̄. Va deciso prima di ogni esito.

### (c) Cosa sarebbe adattamento ex post (da respingere)
- H5 a 21–25 min.
- Escludere o pesare meno i 4 lotti.
- Alzare la soglia di I1.
- Cercare varianti della regola del punto d'accesso finché un lotto scende sotto 1.200 s.
- Cambiare la convenzione delle classi di A-V1 (arrotondamento), il riferimento o H3.
- Toccare la soglia di A-V2 o la procedura dopo aver visto i tempi.
- Usare `S10_na_escluso` come base perché "migliora" i 4 lotti.
- Cambiare la regola della cura dopo aver visto gli esiti di A1 o di B0–B6.
- Riportare le metriche del confronto solo senza i 4 lotti.

## 7. Scenari (t̄ per S9 e S2): coerenti [V]
- I 4 SHA-256 coincidono con `esito_scenari.json`. Forme: 343.108, 343.108, 323.108 e 363.108 righe × 433 colonne.
- **S2_stud50k e S2_stud90k.** Tutte le righe che non sono studenti coincidono con la base: le uniche righe diverse sono di studenti fuori sede (27.894 e 43.801). Le mediane di categoria non cambiano (studenti 40,1 min).
- **S9_q05 e S9_q09.** Le categorie hanno gli stessi conteggi della base.
  - Cambiano le righe di chi ha un'ancora di lavoro: famiglie, nessuna categoria, giovani soli, coppie. Anziani soli e studenti non cambiano.
  - Mediane di categoria: famiglie 24,0 e 25,4 contro 24,7; le altre entro ±0,2 min.
  - Coerente con S9, che cambia i percettori.
- **Formula.** `scenari.py` usa fmin(base, W) + aggancio. In float32 è identico a fmin(base + ag, W + ag), perché l'arrotondamento è monotono [I]. Il controllo per hash del revisore sugli scenari lo conferma solo indirettamente.
- **Avvertenza (M7).** Negli S2 gli id degli studenti sono riusati per studenti con ancore diverse: 27.894 e 43.801 righe con lo stesso id della base ma t̄ diverso. A valle non si devono unire studenti di S2 e della base per id.

## 8. Difetti e minori

**Difetti** (nessuno fatale per A2; tutti da risolvere a valle prima dell'uso)

- **D1 (grave per l'uso nel confronto): il valore 150 dei 4 lotti di I1 è una censura e non è trattato.**
  - Prova: §5. Il trasporto pubblico è inutile verso il 100% delle destinazioni per un accesso di 21–80 s oltre H5; x̃₀ medio 0,06–0,21 contro 0,66.
  - Correzione: dichiarare nei metodi cosa significa. Pre-registrare nel confronto la quota assegnata ai 4 lotti e la cella `S10_na_escluso`, senza escludere lotti.
- **D2 (grave per A1 e per il confronto; specificazione): con la regola (b) il criterio 0 del 21,7% dei nuclei è un attributo del lotto uguale a `t_mmg`.**
  - Prova: righe identiche per tutti i 74.324 nuclei solo-cura; Spearman 0,994 con `t_mmg` [V].
  - Correzione: decisione di A1 prima di girare (doppio conteggio dichiarato oppure `t_mmg` tolto dal criterio 3); S8 come cella obbligatoria.

**Minori**
- **M1.** `run.py` e `test_a2.py` sono stati committati a esecuzione 4 in corso (10:20Z), non prima.
  - Le mtime (09:37Z e 09:39Z) e il diff nullo fino a HEAD rendono improbabile una modifica.
  - Correzione: d'ora in poi, commit del codice prima del lancio.
- **M2.** S10 è riportata come "Spearman 1,000, ≤ 0,001 min". La misura per mediana sui lotti non può vedere un effetto concentrato su 4 lotti, e manca 90 (chiesto in M3 della revisione precedente).
  - Correzione: aggiungere al REPORT la tabella locale del §5.
- **M3.** Il cambio di classe mediana di A-V1 nasce dal confine dei 30 min con tempi non interi (30,0 → 30,28).
  - Correzione: descriverlo così nel REPORT. Non cambia l'esito.
- **M4.** Dopo D2, I2a è quasi garantita dalla disuguaglianza triangolare (linea d'aria ≤ aggancio + rete + aggancio). Rileva solo errori di velocità o di troncamento di R5 [I].
  - Correzione: dichiararlo, senza presentare "0 violazioni" come una validazione forte.
- **M5.** `accesso_secondi` somma `a_rete` e non `a_o` comprensivo del residuo di R5, come chiede la deviazione §5. Effetto ≤ 0,02 m sui 4 lotti [V].
  - Correzione: allineare il testo o il codice.
- **M6.** L'elenco dei lotti di I1 è sensibile alla regola del punto d'accesso (E00185 ed E00369 escono, E00187 entra).
  - Correzione: segnalare a valle anche i lotti fra 850 e 1.200 s (R00001 876 s, E00171 927 s, E00185 971 s, E00371 984 s [V]).
- **M7.** Negli S2 gli id degli studenti sono riusati con ancore diverse (§7).
  - Correzione: dichiararlo nel README.
- **M8.** A-V2: le coordinate del file distano dal P* usato dal modello 35 m in mediana, 133 m al 90° percentile e 267 m al massimo [V]. È rumore aggiunto, non necessariamente "a sfavore del modello": il segno dipende dalla distorsione del motore [I]. Nessuno dei 4 lotti di I1 è nel campione [V].
  - Correzione: riformulare il REPORT.
- **M9.** Imprecisioni di testo:
  - la deviazione dice "intorno alle 09:35Z", ma il commit è delle 09:33:37Z;
  - il registro (punto 23) parla di "interruzione 11:07Z–14:32Z", mentre l'esecuzione 5 finisce alle 12:08Z: si è interrotto l'agente, non il processo;
  - il REPORT scrive "t̄ su 105.230 nuclei", il registro "105.230 ancore". Non ho rifatto il conteggio esatto [L].
  - Correzione: allineare.

## 9. Esito proposto e regola di arresto
- **NON PASSA confermato** (I1, A-V1). Correzioni fedeli alla deviazione e generali; riproduzione riuscita.
- **Regola di arresto:** ci si ferma, si aggiorna il ticket di revisione, decide Dennis.
- Le consegne restano **non accettate** finché Dennis non sceglie fra (a) e (b) del §6. In caso di (a), D1 e D2 vanno registrati **prima** di A1 e di qualsiasi esito di B0–B6.

**Cosa il revisore non ha verificato:**
- A-V1 sulle 5.000 coppie (rifatte 1.000);
- `test_a2.py` eseguito per intero;
- S1–S7 e S9 da zero;
- le regole di camminabilità di R5;
- se le barriere vicino ai lotti di I1 esistano davvero;
- l'esito di A-V2, che non esiste ancora.
