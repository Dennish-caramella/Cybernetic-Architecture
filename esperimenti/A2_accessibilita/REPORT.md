# A2: accessibilità dei lotti alle ancore dei nuclei (ticket #22). Report di laboratorio

Testo preparato dall'istanza esecutrice (`analista-accessibilita`) e scritto nel file dal coordinatore (lo strumento impedisce ai subagenti di scrivere REPORT.md). La versione per le esecuzioni 1–3, con la sua revisione, è nella storia di git e in `REVISIONE_esec1-3.md`.

Esecuzioni valide:
- **esecuzione 4**, 2026-11-29, 09:39Z–10:52Z;
- **esecuzione 5**, 10:53Z–12:08Z, che serve per I6.

Le esecuzioni 4 e 5 seguono la **deviazione 01** (`esecuzioni/01_deviazione.txt`, commit ddba084, SHA-256 d16098b3…), cioè le correzioni decise da Dennis il 29/11 (`tesi/DECISIONI.md`, punti 6–8). Pre-registrazione: `esecuzioni/00_preregistrazione.txt` (12d848f, SHA-256 23878812…). Registro: `esecuzioni/registro.txt`, punti 1–26.

Marche: [V] verificato in sessione; [S] fonte secondaria; [I] inferenza; [H] ipotesi; [L] lacuna. Ogni numero viene da `tabelle/esito.json`, dalle tabelle in `tabelle/` o dal registro [V].

**Esito in breve: NON PASSA.** Falliscono I1 (0,740%) e A-V1 (14,9 p.p.). Dopo la correzione porta a porta passano I2a e I6. Scatta la regola di arresto (§5).

### Storia in breve (esecuzioni 1–3)
- **Esecuzione 1:** invalidata da un difetto di codice. r5py mette a 0 il tempo quando `from_id == to_id`, e origini e destinazioni avevano entrambe gli id da 0 (registro, punto 13).
- **Esecuzioni 2 e 3:** NON PASSA, con I1 0,842%, I2a 255 violazioni e A-V1 12,75 p.p.; I6 passava. La revisione indipendente (`REVISIONE_esec1-3.md`) ha confermato il NON PASSA e ha individuato:
  - D1: la diagnostica dell'accesso era in minuti e contava fermate senza servizio;
  - D2: i tempi non erano porta a porta;
  - D3: A-V1 non distingue l'errore del motore dalla composizione per mezzo;
  - D4: la regola della cura era decisiva;
  - D5: due destinazioni erano agganciate a frammenti isolati della rete.
- **Decisione di Dennis:** rieseguire con le sole correzioni legittime. Restano respinti: H5 a 25 min, tolleranza di I2a allargata, H3 = P10, un altro riferimento ISTAT, esclusione di lotti.

## 1. Ipotesi e soglia (fissate prima)
Soglie della pre-registrazione §4, **invariate** dalla deviazione 01 (§0):
- I1: coppie non raggiungibili ≤ 0,5%.
- I2a: tempo a piedi ≥ linea d'aria / 4,5 km/h − 1 min.
- I2b: tempo multimodale ≤ tempo a piedi + 1 min.
- I3: ancora fuori Milano = stazione + 30 min.
- I4: una scuola per minore, del livello giusto.
- I5: conteggi esatti e t̄ finito.
- I6: stesso hash in due esecuzioni.
- A-R: riproducibilità.
- A-V1: ≤ 10 p.p. in ogni classe di tempo ISTAT 2011 e stessa classe mediana.

A2 passa solo se passano A-I, A-R e A-V1. Le sensibilità sono descrittive: "robusto" se lo Spearman è ≥ 0,90.

Per decisione di Dennis (punto 7), A-V1 resta "non passa" anche se il nuovo valore rientrasse nella soglia, perché è stata ricalcolata dopo una deviazione.

**A-V2.** Prima che esistessero dati umani, la deviazione 01 §8 ha fissato la soglia della validazione umana cieca: errore assoluto mediano ≤ 5 min **e** |Δ| ≤ 10 min in almeno 24 coppie su 30. È stato tolto il criterio relativo del 20% della pre-registrazione, che era solo informativo; nessun esito di A-V2 esisteva al momento della modifica.

**Previsioni dichiarate prima dell'esecuzione 4** (deviazione §9):
- I1 tra 0,5% e 0,85%, quindi non passa;
- I2a a 0, al massimo qualche decina di violazioni;
- A-V1 fuori soglia, peggiore di 0–3 p.p.;
- S8 con il medico vicino alla residenza fragile per gli anziani soli.

## 2. Dati e fonti
Come nella pre-registrazione §1: GTFS ATM ds929 (feed 425) e Trenord; OSM Lombardia (OpenStreetMap France, 27/11/2026) ritagliato al confine di Milano più 5 km; servizi e ancore della Base P v4; ISTAT pendolarismo 2011. Gli hash si verificano a ogni esecuzione [V].

Novità della deviazione:
- **Hash dei file derivati (M1)** [V]: ritaglio OSM 5e8a8d6d…; contenuto del GTFS ATM ricostruito d1d10843…; grafo pedonale 64012930…; agganci dei lotti 1afcc069…; agganci delle destinazioni 42373f58….
- **Grafo pedonale** dal ritaglio OSM, con una regola di camminabilità [H] (deviazione §1): 732.783 nodi, 834.858 archi, 1.378 componenti; la componente principale contiene il 98,0% dei nodi [V].
- **Fermate servite** tra le 07:00 e le 09:00 di martedì 17/11/2026 (ATM più Trenord): 5.159 [V].
- **Basi:** Base L v7, 433 lotti di cui 345 nel bacino; Base P v4, 343.108 richiedenti e 449.956 ancore.
- **Popolazioni di scenario:** rigenerate con `P_popolazione_v4/run.py` congelato (`genera`, seme 20261122). La rigenerazione della base riproduce esattamente le ancore versionate [V].

## 3. Metodo
**Invariato dalla pre-registrazione:**
- R5 con trasporto pubblico più cammino, partenze ogni minuto tra le 07:00 e le 09:00 di martedì 17/11/2026, mediana sulla finestra (salvati anche il 10° e il 90° percentile);
- 4,5 km/h; accesso ed egresso ≤ 20 min (H5); tempo massimo 150 min;
- tempo consegnato $=\min(T,W)$, multimodale contro solo cammino;
- t̄ = media dei tempi verso le ancore del nucleo; le coppie non raggiungibili valgono 150 min;
- scuola = la più vicina in tempo; ancora fuori Milano = stazione più vicina in tempo + 30 min.

**Correzioni della deviazione 01:**
- **D5.** Ogni punto si aggancia prima al punto più vicino della componente principale e poi a R5. Il calcolo usa `snap_to_network=False`.
- **Punto d'accesso del lotto.** È il punto del bordo più vicino alla componente principale. Se la rete tocca il lotto, è il punto di rete nel lotto più vicino al vecchio punto interno. La regola è la stessa per tutti i 433 lotti.
- **D2, porta a porta.**
  $$T=T^{R5}+\frac{a_o+a_d}{v},\qquad W=W^{R5}+\frac{a_o+a_d}{v},$$
  dove $a$ = aggancio al grafo più residuo di R5, in metri.
- **D1.** Accesso in secondi alla fermata servita più vicina, con Dijkstra sul grafo pedonale.
- **Cura (punto 8 di Dennis).** Nella base il medico è quello più vicino al lotto in tempo, comprese le 13 ancore che stavano fuori Milano. La variante obbligatoria `S8_mmg_residenza` usa il medico della Base P.
- **Minori M2–M4.**
  - M2: i test ricalcolano gli invarianti dalle matrici, t̄ su 105.230 nuclei e la lista completa di I1.
  - M3: sensibilità S10 con il valore dei non raggiungibili a 120 min, a 180 min ed "escluso dalla media".
  - M4: Spearman per nucleo per la variante S8.

**A-V1.** Stesso campione di 5.000 coppie residenza→lavoro (seme 20261128). Le residenze si agganciano come le destinazioni.

## 4. Risultati
**Invarianti** (esecuzione 4; `test_a2.py` ricalcolato dalle matrici) [V]

| Invariante | Valore | Soglia | Esito |
|---|---|---|---|
| I1, coppie non raggiungibili | **0,740%** (17.872 coppie; elenco in `tabelle/I1_coppie_non_raggiungibili.csv`) | ≤ 0,5% | **non passa** |
| I2a, cammino sotto la linea d'aria −1 min | **0** (prima 255) | 0 | passa |
| I2b, multimodale ≤ piedi + 1 | per costruzione; R5 da solo supera il cammino in 11.846 coppie | — | passa |
| I3 / I4 / cura | ricalcolo esatto su 2.000 nuclei casuali, 74.324 solo-cura e 30.054 tutti-fuori senza cura | esatto | passa |
| I5, conteggi | 343.108; 30.067; 345; 24 stazioni; t̄ finito | esatti | passa |
| I6, esecuzione 5 contro 4 | esito.json identico in tutte le chiavi (`sha_tbar_base` 89f55879…, T1 9eb77f48…); 10 CSV identici byte per byte | stesso hash | passa |
| A-R | rifatto da zero dalla cache con verifica degli hash | — | passa |

**Previsioni contro esiti:**
- I1 previsto tra 0,5% e 0,85%: risultato 0,740%;
- I2a previsto 0: risultato 0;
- A-V1 previsto peggiore di 0–3 p.p.: +2,2 p.p. nella classe 31–60. Il cambio di classe mediana non era previsto.

**Diagnosi di I1** [V]:
- Quattro lotti pesano quasi tutto: E00187 (69,0%), E00188 (68,8%), E00169 (58,8%), E00366 (31,7%).
- Senza di loro la quota è 0,079%.
- Sono esattamente i lotti del bacino con accesso a piedi a una fermata servita oltre 1.200 s:

  | Lotto | Accesso alla fermata servita | Destinazioni in cui il trasporto pubblico non serve |
  |---|---|---|
  | E00169 | 1.221 s | 100% |
  | E00366 | 1.230 s | 100% |
  | E00188 | 1.268 s | 100% |
  | E00187 | 1.278 s | 100% |
  | tutti gli altri lotti (mediana) | — | 3,0% |

- La mediana dell'accesso sul bacino è 173 s.
- Rispetto all'esecuzione 2, E00185 ed E00369 scendono sotto il limite grazie al nuovo punto d'accesso; E00187 sale sopra il limite.
- Nessuna destinazione resta irraggiungibile da tutti i lotti (D5: 0, prima 2).
- Interpretazione [I]: il fallimento viene dal taglio di H5 (1.200 s) su lotti che stanno a 20–22 min di cammino da una fermata servita. Per E00366 la fermata vicina non ha corse il 17/11. H5 non si cambia (decisione di Dennis).

**Agganci** [V]:
- residuo di R5: mediana 0,02 m, 99° percentile 4,86 m; 75 punti oltre 5 m (14 lotti e 61 destinazioni, massimo 181,8 m), elencati in `agganci_lotti.csv` e in `out/agganci_destinazioni.csv`;
- aggancio dei lotti: mediana 1,1 m, massimo 242,9 m; in 155 lotti la rete tocca il lotto;
- aggancio delle destinazioni: mediana 20,6 m, massimo 286 m.

**A-V1** [V]

| Classe | ISTAT 2011 (146.780 individui stimati) | Modello, esecuzione 4 | Differenza |
|---|---|---|---|
| ≤ 15 min | 26,0% | 17,6% | −8,4 p.p. |
| 16–30 | 37,4% | 31,9% | −5,5 p.p. |
| 31–60 | 33,3% | 48,2% | **+14,9 p.p.** |
| > 60 | 3,4% | 2,4% | −1,0 p.p. |

- Mediana del modello 30,3 min, quindi la classe mediana diventa 31–60 contro 16–30 dell'ISTAT. 3 coppie su 5.000 non sono raggiungibili.
- **Non passa**, e peggiora rispetto all'esecuzione 2 (12,75 p.p.) perché l'aggancio aggiunge tempo a ogni coppia.
- I limiti di interpretazione (D3) restano: il riferimento è selezionato per mezzo, al 27% "a piedi".

**A-V2:** non ancora eseguita. Dennis usa solo `tabelle/AV2_campione_cieco.csv` (30 coppie permutate con il seme 20261128). La corrispondenza e i tempi del modello stanno solo in cache, e l'agente non li ha guardati. Le coordinate sono il vecchio punto interno del lotto: è un errore dichiarato a sfavore del modello.

**A-V3** (informativo): il 95,98% delle coppie verso i servizi entro 2 km ha un rapporto fra cammino in rete e linea d'aria tra 1 e 2 (mediana 1,295) [V].

**Criterio 0 per categoria**, mediana sui lotti della mediana di t̄ (minuti; `tabelle/T4_categoria_lotto.csv`) [V]:

| Categoria | Nuclei | Mediana | 10°–90° percentile sui lotti | Lotto migliore | Lotto peggiore |
|---|---|---|---|---|---|
| anziani soli | 41.568 | 7,2 | 3,1–14,7 | 0,2 | 68,1 |
| famiglie con figli minorenni | 40.144 | 24,7 | 19,8–31,7 | 14,7 | 99,0 |
| nessuna categoria | 121.934 | 36,1 | 27,8–45,9 | 20,8 | 148,2 |
| giovani soli e nuovi arrivati | 49.184 | 40,1 | 31,5–50,0 | 24,4 | 150 |
| studenti fuori sede | 59.000 | 40,1 | 32,0–51,5 | 24,3 | 150 |
| giovani coppie | 1.211 | 41,2 | 33,1–51,0 | 27,0 | 148,6 |

Con la regola della cura base, t̄ degli anziani soli è un attributo del lotto: il tempo al medico più vicino.

**Nuclei con tutte le ancore fuori Milano** (30.067; `tabelle/T4_tutte_ancore_fuori_milano.csv`):
- t̄ mediano sui lotti 45,3 min (intervallo 31,2–126,1);
- i 13 nuclei che hanno anche un'ancora di cura usano ora il medico vicino al lotto, quindi gli 8 anziani soli fra loro hanno mediana 7,2 min.

**Criterio 3** (`tabelle/criterio3_servizi_piedi.csv`), porta a porta:
- tempo medio sui 345 lotti: mediana 7,7 min, quartili 6,0–10,6, massimo 65,9 (E00187);
- sovrapposizione fra la cura (criterio 0) e `t_mmg`: Spearman 0,994, differenza mediana 0,0 min [V]. A1 la deve dichiarare.

**Incertezza**, come variazione della mediana di categoria sui lotti:
- finestra (10° e 90° percentile): da −3,0 a +3,0 min;
- mercoledì: 0;
- sabato: da 0 a +0,2 min, Spearman ≥ 0,983;
- ore 10–12: da 0 a +0,4 min;
- ritardi: lacuna (H8).

**Sensibilità** (`tabelle/sensibilita.csv`): Spearman minimo 0,983 in tutte le varianti, **tranne `S8_mmg_residenza` per gli anziani soli**.
- Anziani soli: Spearman 0,498, +35,8 min. Per nessuna categoria: Spearman 0,994, +5,4 min.
- Per nucleo (M4), Spearman fra 10° e 90° percentile:
  - anziani soli: 0,245–0,441, mediana 0,384;
  - solo-cura: 0,238–0,443, mediana 0,380;
  - nessuna categoria: 10° percentile 0,333;
  - le altre categorie: 1,0.
- S10 (valore dei non raggiungibili 120, 180 o escluso): Spearman 1,000, variazione ≤ 0,001 min.
- S4 (3,6 km/h): da +2,0 a +4,0 min. S9 (criterio 3 a 3,6 km/h): Spearman 0,998.

**Popolazioni di scenario** (aggiunta a registro, punti 24–26; `tabelle/esito_scenari.json`):

| Scenario | Richiedenti | Ancore | Tutte fuori Milano |
|---|---|---|---|
| S9_q05 | 343.108 | 442.101 | 30.657 |
| S9_q09 | 343.108 | 457.830 | 29.824 |
| S2_stud50k | 323.108 | 429.956 | 30.067 |
| S2_stud90k | 363.108 | 469.956 | 30.067 |

- t̄ è finito in tutti gli scenari.
- 163 punti ancora nuovi, instradati con le stesse regole: verso di loro dal bacino lo 0,94% delle coppie non è raggiungibile.
- S5_conviventi, S10_s0, S10_s1 e S3_annunci hanno ancore identiche alla base, quindi si usa `tbar_base.npy`.

## 5. Esito rispetto alla soglia
**NON PASSA.** I1 (0,740% contro 0,5%) e A-V1 (14,9 p.p. contro 10; classe mediana diversa) falliscono. I2a, I2b, I3–I6 e A-R passano.
- Regola di arresto (PROTOCOLLO; congiunta §8 punto 2): ci si ferma, si aggiorna il ticket di revisione e decide Dennis.
- Le consegne per A1 esistono ma restano **non accettate** finché Dennis non decide:
  - per il criterio 0 se procedere con il limite dichiarato di I1, cioè quattro lotti oltre 20 min di cammino da una fermata servita;
  - per A-V1 se procedere sulla base di A-V2, la validazione umana cieca, con la soglia fissata prima.

## 6. Limiti
- Orari programmati, nessun ritardo [L]. Il feed ATM scade il 30/11/2026: la copia in cache è l'unico riferimento.
- La regola di camminabilità del grafo è dell'esecutore [H] e può differire da quella di R5: 75 punti hanno un residuo d'aggancio oltre 5 m.
- Il ritaglio OSM scarta le relazioni, comprese le aree pedonali multipoligono [L, M6].
- Il punto d'accesso sta sul bordo del lotto: il tragitto interno non è contato.
- Le barriere OSM vicino ai lotti di I1 non sono verificate sul posto [L].
- Il riferimento ISTAT è del 2011, dichiarato e selezionato per mezzo (D3). Il campione A-V1 comprende il 13,3% di nuovi arrivati (M5).
- Regola della cura: nella base il criterio 0 degli anziani coincide quasi con `t_mmg`; con il medico vicino alla residenza misura il radicamento (D4). La variante è obbligatoria a valle.
- Nidi 2018/19 [L]. Nessuna capacità dei servizi, nessun 2SFCA; nessun indice di esposizione (lo calcola il valutatore, congiunta §3.5).
- Incidenti: memoria condivisa, interruzioni per limite d'uso e riavvii della macchina (registro, punti 8–12, 16, 23, 26). Nessuno ha toccato le esecuzioni valide.

## 7. Revisione indipendente
Testo completo in `REVISIONE.md` (`revisore-metodologico`, esecuzioni 4–5; altra istanza dello stesso sistema, non una verifica umana); la revisione delle esecuzioni 1–3 è in `REVISIONE_esec1-3.md`. **Esito proposto: NON PASSA, confermato**; regola di arresto, decide Dennis.
- **Ordine dei fatti [V].** La deviazione 01 (ddba084, 09:33:37Z) precede la modifica di `run.py` (09:37:55Z) e l'esecuzione 4 (09:39:24Z); soglie invariate; nessun id di lotto nel codice. Il codice è stato committato a esecuzione in corso (24c4197) e da lì non è cambiato (M1).
- **Riprodotti dalla cache [V]:** hash di T1, `tbar_base`, S8 e del grafo rifatto da zero; I1 0,740% (0,079% senza i 4 lotti); I2a 0; D5 0; hash dei 4 scenari; Spearman cura/`t_mmg` 0,994; A-V1 coerente su 1.000 coppie.
- **D1–D5 e M1, M2, M4 della revisione precedente risolti come prescritto**, senza adattamenti ex post; M3 in parte.
- **Distorsioni delle correzioni modeste:** punto d'accesso spostato di 37 m in mediana (massimo 394 m), aggancio +0,45 min in mediana; l'elenco dei lotti di I1 dipende dalla regola di camminabilità, il fatto robusto è l'area.
- **I1:** i 4 lotti sono davvero a 20–21 min di cammino da una fermata servita (mediana del bacino 173 s), ma t̄ = 150 è una **censura** che esagera lo svantaggio (x̃₀ medio 0,06–0,21 contro 0,66; con "escluso" 0,15–0,30). Valgono il 2,6–2,8% della capacità a FAR 1. Da segnalare anche i lotti fra 850 e 1.200 s (R00001, E00171, E00185, E00371).
- **A-V1:** "peggiora per l'aggancio" regge (11,3 → 13,5 p.p. sullo stesso sottocampione); il cambio di classe mediana è un effetto di confine (30,0 → 30,28 min). Fallirebbe comunque.
- **D1, grave per il confronto:** dichiarare il 150 come censura; pre-registrare per ogni metodo la quota di nuclei assegnati ai 4 lotti e una cella con i non raggiungibili esclusi, senza togliere i lotti dall'istanza.
- **D2, grave per A1:** con la cura (b) i 74.324 nuclei solo-cura (21,7%, tutti gli anziani soli) hanno t̄ uguale a `t_mmg`: doppio conteggio del medico e nessuna personalizzazione del criterio 0 per loro. A1 deve decidere prima di girare (la sua deviazione 01 tiene `t_mmg` e aggiunge la variante C3m senza medico).
- **Raccomandazione:** (a) accettare con limiti dichiarati è legittimo come decisione di Dennis, alle condizioni D1 e D2; A-V1 resta "non passa" e A-V2 informa la decisione senza trasformare A2 in "passa". (b) Altre strade legittime: A2-bis pre-registrata con H5 su una griglia; verifica delle barriere per i lotti oltre 850 s. (c) Adattamento ex post, da respingere: H5 a 25 min, escludere lotti, toccare soglie o classi, usare "escluso" come base, cambiare la regola della cura dopo gli esiti.
- **Scenari coerenti.** Negli S2 gli id degli studenti sono riusati con ancore diverse: a valle non vanno uniti alla base per id (M7).

## 8. Cosa passa alla prova successiva
Niente, finché Dennis non decide. Se le consegne vengono accettate, A1 e il preparatore leggono:
- **criterio 3:** `tabelle/criterio3_servizi_piedi.csv`, colonna `t_medio`;
- **criterio 0:**
  - base: `_cache/A2_accessibilita/out/tbar_base.npy` (343.108 × 433);
  - variante obbligatoria: `tbar_S8_residenza.npy`;
  - scenari: `tbar_<scenario>.npy`;
  - ordine delle righe e delle colonne in `README.md`, hash in `esito.json` ed `esito_scenari.json`.

Da portare avanti in ogni caso:
- i 30.067 nuclei con tutte le ancore fuori Milano vanno riportati a parte;
- i quattro lotti di I1 vanno segnalati (`tabelle/accesso_fermate.csv`);
- `S8_mmg_residenza` va tenuta come cella di robustezza per gli anziani soli e per i nuclei solo-cura;
- la sovrapposizione fra cura e `t_mmg` va dichiarata in A1;
- A-V2 resta da fare, da parte di Dennis, sul file cieco.
