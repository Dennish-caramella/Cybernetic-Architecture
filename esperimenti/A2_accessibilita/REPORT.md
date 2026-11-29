# A2: accessibilità dei lotti alle ancore dei nuclei (ticket #22). Report di laboratorio

Testo preparato dall'istanza esecutrice (`analista-accessibilita`) e scritto nel file dal coordinatore, perché lo strumento impedisce ai subagenti di scrivere REPORT.md. Il coordinatore ha controllato in `tabelle/esito.json` i numeri di I1, I2a, A-V1, A-V3 e gli SHA-256 [V].

Esecuzione valida: **esecuzione 2**, 2026-11-29, 00:59Z–02:11Z. Il determinismo (I6) è verificato con l'esecuzione 3, 02:12Z–03:26Z. Pre-registrazione: `esecuzioni/00_preregistrazione.txt`, commit 12d848f, SHA-256 23878812…. Incidenti e correzioni: `esecuzioni/registro.txt`. Marche: [V] verificato in sessione; [S] fonte secondaria; [I] inferenza; [H] ipotesi; [L] lacuna. Ogni numero viene da `tabelle/esito.json`, dalle tabelle in `tabelle/` o dalle diagnosi riportate nel registro [V].

**Esito in breve: NON PASSA.** Falliscono I1, I2a (invarianti) e A-V1 (validazione contro ISTAT 2011). Scatta la regola di arresto (§5).

## 1. Ipotesi e soglia (fissate prima)
I criteri della pre-registrazione §4, che non sono stati cambiati dopo gli esiti:
- **A-I, invarianti.**
  - I1: coppie non raggiungibili ≤ 0,5%.
  - I2a: tempo a piedi ≥ distanza in linea d'aria / 4,5 km/h − 1 min.
  - I2b: tempo multimodale ≤ tempo a piedi + 1 min.
  - I3: un'ancora fuori Milano vale esattamente il tempo fino alla stazione di Milano più vicina + 30 min.
  - I4: una scuola per minore, del livello giusto.
  - I5: i conteggi tornano e t̄ è finito.
  - I6: lo stesso hash in due esecuzioni.
- **A-R, riproducibilità.**
- **A-V1, validazione.** Distanza ≤ 10 punti percentuali in ognuna delle 4 classi di tempo ISTAT 2011 e stessa classe mediana.

A2 passa solo se passano A-I, A-R e A-V1. A-V2 e A-V3 sono informativi. Le sensibilità S1–S9 sono descrittive: "robusto" se lo Spearman è ≥ 0,90 in ogni categoria.

## 2. Dati e fonti
Dettaglio, URL e SHA-256 nella pre-registrazione §1; `run.py` verifica gli hash a ogni esecuzione [V].
- **GTFS ATM/AMAT** (Comune di Milano ds929), feed_version 425, valido dal 26/10 al 30/11/2026, licenza CC BY [V]. Il file `calendar.txt` ha solo l'intestazione e R5 lo rifiuta. Per R5 si usa quindi una copia senza quel file; tutto il servizio sta in `calendar_dates.txt` (registro, punto 6) [V].
- **GTFS Trenord**, Regione Lombardia 3z4k-mxz9, licenza CC BY 4.0. Le 24 stazioni dentro il confine di Milano sono elencate in `esito.json` [V].
- **OSM**: estratto Lombardia di OpenStreetMap France, stato del 2026-11-27T02:06Z, licenza ODbL [S]. È ritagliato al confine di Milano più 5 km (H7) con pyosmium 4.3.2 [V]. Il ritaglio si è reso necessario perché la memoria è condivisa con altri agenti (registro, punti 8–12).
- **Servizi**: nidi (filtro sull'anno scolastico 2018/19, [L]), infanzia, primarie, secondarie di I e II grado, MMG attivi. Sono gli stessi file e gli stessi filtri della Base P v4 [V].
- **Basi**: Base L v7, 433 lotti di cui 345 nel bacino; Base P v4, 343.108 richiedenti e 449.956 ancore [V].
- **Riferimento indipendente**: ISTAT, matrice del pendolarismo 2011 (record di tipo L) [V]. Licenza non riletta [L].
- **Motore**: r5py 1.1.7 (hash della ruota verificato su PyPI), jar R5 v7.5.1-r5py, OpenJDK 21 [V].

## 3. Metodo
- **Tempo multimodale (T1).** Si calcola con R5 per trasporto pubblico più cammino, con i modi TRANSIT e WALK. Partenze ogni minuto tra le 07:00 e le 09:00 di martedì 17/11/2026 [H1, H2]; si prende la mediana sulla finestra, e si salvano anche il 10° e il 90° percentile [H3]. Velocità a piedi 4,5 km/h [H4]. Cammino di accesso o egresso fino a 20 min; tempo massimo 150 min [H5].
  Il tempo consegnato è
  $$T_{\ell k}=\min\big(T^{\mathrm{R5}}_{\ell k},\,W_{\ell k}\big),$$
  dove $W$ è il tempo solo a piedi calcolato a parte. Il minimo esplicito serve perché R5 limita anche il cammino diretto a 20 min: in 12.040 coppie dava un tempo multimodale superiore al solo cammino [V].
- **Punto del lotto.** È il `representative_point` del poligono [H6]. Origini e destinazioni vengono agganciate alla rete pedonale: per i lotti, distanza di aggancio mediana 33 m, 90° percentile 89 m, massimo 258 m [V].
- **Tempo medio per nucleo e lotto (criterio 0).**
  $$\bar t_i(\ell)=\frac{1}{|A_i|}\sum_{a\in A_i}t_{ia}(\ell)$$
  - Lavoro e università dentro Milano: $T_{\ell k(a)}$.
  - Scuola: $\min_{k\in\text{scuole del livello}}T_{\ell k}$, cioè la scuola più vicina in tempo (scelta del coordinatore).
  - Cura: il MMG della Base P, cioè quello vicino alla residenza attuale (lettura letterale).
  - Ancora fuori Milano: $\min_{s\in 24\ \text{stazioni}}T_{\ell s}+30$.
  - Una coppia non raggiungibile vale 150 min (registro, punto 7b).
- **Criterio 3.** Media dei tempi **a piedi** verso nido, infanzia, primaria, secondaria di I grado e MMG più vicini in tempo. Il rango percentile invertito sui 345 lotti è $(\bar r-1)/(n-1)$.
- **Sintesi per categoria (T4).** Quartili di $\bar t$ per lotto e categoria. Ne restano fuori i 30.067 nuclei con tutte le ancore fuori Milano, che hanno una tabella a parte.
- **A-V1.** 5.000 coppie residenza→lavoro dentro Milano, estratte con il seme 20261128. Si confrontano con le quote ISTAT 2011 delle classi ≤15, 16–30, 31–60 e >60 min. Il riferimento ISTAT è filtrato così: residenti in famiglia a Milano, motivo lavoro, stesso comune, uscita tra le 7:15 e le 9:14, mezzo treno, tram, metropolitana, autobus urbano o a piedi.

## 4. Risultati
**Invarianti** [V; `test_a2.py`, lanciato come script perché pytest non è installato]

| Invariante | Valore | Soglia | Esito |
|---|---|---|---|
| I1: coppie non raggiungibili (bacino × destinazioni usate) | **0,842%** (20.354 coppie) | ≤ 0,5% | **non passa** |
| I2a: tempo a piedi sotto la linea d'aria −1 min | **255 coppie** (168 nel bacino); deficit massimo 2,9 min, distanza mediana 468 m | 0 | **non passa** |
| I2b: multimodale ≤ piedi + 1 | vale per costruzione (min esplicito) | — | passa |
| I3: fuori Milano = stazione + 30 | uguale su 200 nuclei controllati | esatto | passa |
| I4: scuola ricalcolata per livello | 65.662 ancore scuola; controllo sui nuclei con un solo livello | esatto | passa |
| I5: conteggi e t̄ finito | 343.108; 30.067; 345; 24 stazioni; t̄ finito | esatti | passa |
| I6: determinismo (esecuzione 3 contro esecuzione 2) | stessi SHA-256 di `tbar_base` (4244c10e…), di T1 (a77b8143…) e di tutte le tabelle; CSV identici byte per byte | stesso hash | passa |

**Diagnosi di I1** [V, registro]:
- Cinque lotti del bacino pesano quasi tutto:

  | Lotto | NIL | Quota non raggiungibile |
  |---|---|---|
  | E00188 | Cascina Merlata | 68,1% |
  | E00185 | Cascina Merlata | 67,5% |
  | E00169 | Assiano | 58,9% |
  | E00366 | Taliedo–Morsenchio–Forlanini | 31,7% |
  | E00369 | Taliedo–Morsenchio–Forlanini | 31,5% |

- Due destinazioni non sono mai raggiunte: (45,5052; 9,16656) e (45,48753; 9,11402). Sono 245 ancore di 244 nuclei.
- Senza i cinque lotti la quota scende a 0,097%.
- Interpretazione [I], **corretta dalla revisione (§7): non sono lotti chiusi, ma il taglio dei 20 min e una fermata senza corse il martedì.** Lettura originale: lotti chiusi, o collegati male nella rete OSM. Da E00185 le fermate a 480 m in linea d'aria distano 89–92 min a piedi (pilota). Va verificato sul posto o su OSM [L]. Non è chiarito perché `t_fermata_piedi` valga esattamente 20 min per E00169, E00185 ed E00188 [L].

**Diagnosi di I2a** [I]:
- Le violazioni sono piccole (al massimo 2,9 min) e su distanze brevi. Sono compatibili con l'aggancio dei punti alla rete (fino a 258 m) e con i minuti interi di R5. La tolleranza di 1 min fissata prima non basta.
- Nell'esecuzione 1 c'erano 688 violazioni fino a 210 min. Erano un difetto del codice: r5py mette a 0 il tempo quando `from_id == to_id` (r5py `travel_time_matrix.py`, r. 157–159 [V]), e origini e destinazioni erano numerate entrambe da 0. Il difetto è stato corretto e l'esecuzione 1 è invalidata (registro, punto 13).

**A-V1** [V]

| Classe | ISTAT 2011 (146.780 individui stimati) | Modello (5.000 coppie) | Differenza |
|---|---|---|---|
| ≤ 15 min | 26,0% | 19,0% | −7,0 p.p. |
| 16–30 | 37,4% | 32,8% | −4,6 p.p. |
| 31–60 | 33,3% | 46,0% | **+12,8 p.p.** |
| > 60 | 3,4% | 2,2% | −1,1 p.p. |

- La classe mediana è la stessa (16–30); la mediana del modello è 30 min. 8 coppie su 5.000 non sono raggiungibili.
- **Non passa.** Il modello è più lento del riferimento, al contrario di quanto atteso prima [I, pre-registrazione §4].
- Possibili cause, nessuna verificata [I]:
  - il riferimento comprende solo chi ha scelto il trasporto pubblico o il cammino, quindi viaggi selezionati per essere comodi;
  - tempi dichiarati e arrotondati;
  - la destinazione è il centroide della sezione di censimento;
  - l'accesso è limitato a 20 min e l'attesa è la mediana sulla finestra.

**A-V2**: non eseguita. Il campione di 30 coppie, senza i tempi, è in `tabelle/AV2_campione_senza_tempi.csv`; i tempi del modello sono in cache, separati.

**A-V3** (informativo):
- Rapporto fra cammino in rete e linea d'aria per i servizi entro 2 km: il 94,997% delle coppie sta tra 1 e 2 (atteso: 95%), mediana 1,285 [V].
- Il confronto con gli orari della metropolitana non è stato fatto (registro, punto 7d) [L].

**Criterio 0 per categoria**, mediana sui lotti della mediana di t̄ (minuti; `tabelle/T4_categoria_lotto.csv`) [V]:

| Categoria | Nuclei | Mediana | 10°–90° percentile sui lotti | Lotto migliore | Lotto peggiore |
|---|---|---|---|---|---|
| famiglie con figli minorenni | 40.144 | 24,5 | 19,5–31,7 | 14,3 | 98,2 |
| giovani soli e nuovi arrivati | 49.184 | 39,0 | 31,0–50,0 | 24,0 | 150 |
| studenti fuori sede | 59.000 | 40,0 | 32,0–51,0 | 24,0 | 150 |
| giovani coppie | 1.211 | 40,5 | 33,0–51,0 | 26,5 | 148 |
| nessuna categoria | 121.934 | 41,0 | 33,0–51,0 | 26,0 | 150 |
| anziani soli | 41.568 | 44,0 | 35,0–54,0 | 28,0 | 150 |

- I valori a 150 vengono dai lotti di I1, dove tutto vale 150 per costruzione.
- t̄ > 90 min nell'1,6% delle coppie nucleo × lotto del bacino [V].

**Nuclei con tutte le ancore fuori Milano** (30.067; `tabelle/T4_tutte_ancore_fuori_milano.csv`): t̄ mediano sui lotti 45 min, intervallo 31–126 min. Per costruzione è uguale per tutte le categorie, perché dipende solo dalla stazione [V].

**Criterio 3** (`tabelle/criterio3_servizi_piedi.csv`): sui 345 lotti il tempo medio a piedi ha mediana 7,8 min (quartili 6,0–10,6) e massimo 64,6 min (E00185, E00188) [V].

**Incertezza** (mediana sui lotti della variazione della mediana di categoria):
- finestra (10° e 90° percentile): da −3,0 a +3,0 min;
- mercoledì contro martedì: 0;
- sabato: 0 in mediana, Spearman ≥ 0,983;
- ritardi: lacuna (H8).

**Sensibilità** (`tabelle/sensibilita.csv`): tutte "robuste" (Spearman minimo 0,983) **tranne S8 per gli anziani soli**: Spearman **0,494**, variazione mediana **−35 min**.
- Con il medico della Base P (vicino alla residenza attuale), t̄ degli anziani misura in gran parte la distanza dal lotto alla casa di oggi.
- Con il medico più vicino al lotto, la classifica dei lotti per gli anziani cambia in modo sostanziale [V].
- È l'ambiguità segnalata in fase 1: la scelta letterale non è innocua.

## 5. Esito rispetto alla soglia
**NON PASSA.** I1 (0,842% contro 0,5%), I2a (255 contro 0) e A-V1 (12,8 p.p. contro 10) falliscono; I3–I6 e A-R passano.
- Per la regola di arresto (PROTOCOLLO; congiunta §8 punto 2) ci si ferma: va aperto un ticket di revisione e decide Dennis.
- Le consegne per A1 esistono, ma **non sono accettate**. Non vanno usate nel confronto B0–B6 finché Dennis non decide.
- Strade possibili da valutare, senza raccomandazione e ciascuna da registrare come deviazione:
  - I1: correggere o verificare l'accesso dei cinque lotti, per esempio con un punto d'accesso del lotto, oppure dichiararli esclusi;
  - I2a: rivedere la tolleranza alla luce dell'aggancio;
  - A-V1: rivedere il riferimento o i parametri H5 e H3.

## 6. Limiti
- Orari programmati: nessun ritardo [L]. Il feed ATM scade il 30/11/2026: la copia in cache è l'unico riferimento.
- Rete OSM ritagliata (Milano + 5 km): un percorso a piedi che esce dal riquadro non è rappresentato [I].
- Lotti chiusi o mal collegati in OSM (I1): per loro i tempi sono artefatti probabili [I].
- Il punto del lotto è uno solo, anche per i lotti fino a circa 10 ha (H6).
- Il riferimento ISTAT è del 2011, dichiarato dai pendolari e selezionato per mezzo. Non è un riferimento a livello di coppia.
- Medico vicino alla residenza (lettura letterale): risultato fragile per gli anziani soli (S8).
- Nidi 2018/19 [L]. Nessuna capacità dei servizi, nessun 2SFCA; nessun indice di esposizione (lo calcola il valutatore, congiunta §3.5).
- Esecuzione 1 invalidata per un difetto di codice (registro, punto 13).
- Incidenti di memoria condivisa (registro, punti 8–12): il limite di memoria di R5 era impostato dopo il primo import di r5py; corretto.
- Interruzioni per limite d'uso (registro, punti 11 e 16).

## 7. Revisione indipendente
Testo completo in `REVISIONE.md` (`revisore-metodologico`; altra istanza dello stesso sistema, non una verifica umana). **Esito proposto: NON PASSA, confermato**; regola di arresto: ticket di revisione, decide Dennis, consegne non usabili in A1 né in B0–B6.
- **Integrità [V].** SHA-256 della pre-registrazione coincidente con il commit 12d848f, che precede pilota ed esecuzione 2; run.py invariato dalle 00:59:10Z; nessuna soglia spostata.
- **Riprodotti [V]:** hash di `tbar_base` e T1; I1 0,842% (20.354 coppie); I2a 255 (168 nel bacino); riferimento ISTAT; ritaglio OSM byte per byte. A-V1 rifatta su 1.000 coppie: 19,2 / 34,4 / 44,9 / 1,5%.
- **La diagnosi di I1 del §4 va corretta.** Non sono "lotti chiusi" [V]:
  - E00169, E00185 ed E00188 arrivano alla prima fermata in poco più di 20 min (20:19 e 20:11), oltre il limite di 1.200 s di H5. R5 tronca: per pochi secondi non hanno accesso al trasporto pubblico. Questo spiega il "20 esatto".
  - E00366 ed E00369: la fermata vicina (linea 170, "arena santa giulia") non ha corse martedì 17/11.
- **D1.** La diagnostica `lotti_bacino_senza_fermata_20min` è vuota per errore (minuti interi, test `> 20`, fermate senza servizio): va rifatta in secondi, sulle sole fermate servite.
- **D2, grave per i dati.** `snap_to_network=True` toglie il tratto dal punto alla rete, quindi i tempi non sono porta a porta come prescrive T1. Spiega 255 violazioni I2a su 255 [V].
- **D3, grave per l'interpretazione.** Il riferimento di A-V1 è selezionato per mezzo (27% a piedi; il 44% degli occupati usa altri mezzi). A-V1 non distingue l'errore del motore dalla composizione per mezzo; la direzione attesa nella pre-registrazione era argomentata male.
- **D4, grave per l'uso a valle.** 74.324 nuclei hanno solo l'ancora di cura. Per gli anziani soli t̄ misura la vicinanza alla casa di oggi (Spearman per nucleo 0,79); con S8 diventa uguale per tutti e si sovrappone a `t_mmg` del criterio 3.
- **D5.** Due destinazioni (245 ancore) sono agganciate a frammenti isolati della rete e valgono 150 su tutti i lotti.
- **Strade legittime**, da registrare come deviazione prima di rieseguire, con regole generali su tutti i 433 lotti: aggiungere il tempo di aggancio; punto d'accesso del lotto; verifica OSM con un criterio che non dipenda da I1; diagnostica in secondi; aggancio alla componente principale della rete.
- **Adattamento ex post, da respingere:** tolleranza di I2a a 3 min; H5 a 25 min; H3 = P10; un riferimento ISTAT diverso; esclusione dei cinque lotti dentro A2.
- **A-V1 resta "non passa".** L'unica via è una validazione nuova a livello di coppia (A-V2 cieca e umana), pre-registrata prima: decide Dennis.
- **Regola della cura (S8):** va decisa da Dennis prima di A1, senza guardare gli esiti; rischio di circolarità se il valutatore misura il benessere con lo stesso t̄ [L].
- Minori M1–M4: hash dei file derivati non a registro; test deboli e lista di I1 non consegnata; il 150 senza sensibilità; S8 misurata solo sulle mediane di categoria.
- Non verificati dal revisore: A-V1 completa, S1–S7 e S9 rifatte da zero, barriere OSM sul posto, licenza ISTAT.

## 8. Cosa passa alla prova successiva
Niente, finché Dennis non decide sul ticket di revisione. Se le consegne vengono accettate così o con deviazioni, A1 legge:
- per il criterio 3: `tabelle/criterio3_servizi_piedi.csv`, colonna `t_medio`;
- per il criterio 0: `_cache/A2_accessibilita/out/tbar_base.npy` (343.108 × 433, float32), con l'ordine delle righe e delle colonne descritto in `README.md` e lo SHA-256 in `esito.json`.

Da portare avanti in ogni caso:
- i 30.067 nuclei con tutte le ancore fuori Milano vanno riportati a parte;
- i cinque lotti di I1 vanno segnalati;
- S8 va tenuta come cella di robustezza per gli anziani soli.
