# A1 multicriterio — revisione indipendente (primo e secondo tempo)

Revisore: `revisore-metodologico` (istanza Claude). Non ho eseguito A1. Data: 07/12/2026.
Marche: [V] verificato in questa sessione (file aperto, calcolo rifatto); [S] secondaria; [I] inferenza; [H] scelta; [L] lacuna.
Non ho letto `esperimenti/prereg_pilota/` né i file `AV2_*`. I miei calcoli stanno fuori dal repo, in
`/tmp/claude-0/-home-user-cybernetic-architecture/00956dea-f52c-5f84-b51d-e92faf8bfd02/scratchpad/rev_a1/`:
`c1.py` per C1 e `smaa_rev.py` per il campione SMAA. Ho usato un processo e un filo, e non ho rilanciato le corse da 40 minuti.

## 1. Cosa ho rifatto

| Controllo | Esito |
|---|---|
| SHA-256 di `00_preregistrazione.txt` e `01_deviazione.txt` | `68e47177…a459` e `d702cb55…6eee`, uguali ai file `.sha256` e al report [V] |
| Ordine temporale | 61f2503 alle 2026-11-28 19:53:43Z. La deviazione è nel commit 7340de4, del 2026-11-29 alle 19:39:21Z. Il primo segno di calcolo del secondo tempo viene dopo: la cartella `_cache/A1_multicriterio/prova/` è creata alle 19:42:30Z e le sue uscite alle 20:11Z. Il `run.py` del secondo tempo compare per la prima volta in git alle 19:44:10Z (commit 9de990e). Le corse valide sono del 01/12 e del 07/12 [V] |
| Hash delle uscite | i file in `tabelle/` hanno gli hash di `hash_uscite_corsa1.json` e `hash_uscite_corsa2.json`, uguali fra loro (R1, R2) [V] |
| **C1 rifatta in modo indipendente** | Ho usato `rankdata` e calcolato la mia densità da ds964 in EPSG:32632 e dalla popolazione base. Ho coperto gli 8 bacini (principale, F1–F7), i 4 criteri (2, 3, 4, 4_arrivi) e le due versioni (`x_fisso_345` e `x_ricalcolato`). Scarto massimo: 4,99·10⁻⁷, cioè solo l'arrotondamento a 6 decimali. Scarto relativo della densità: 8·10⁻⁸. Conteggi dei bacini: 345/346/382/313/215/395/344/341. Nessun mancante. `criteri_2_4.csv` coincide su `x2_verde`, `x3_servizi` e `x4_densita` [V] |
| Criterio 3 invertito | Il mio percentile di −`t_medio` coincide con `x3_servizi`. Valore minimo per il tempo più lungo [V] |
| Scarto da `x3_percentile` di A2 | 0,004826 [V]. Causa verificata: A2 usa la stessa formula sul `t_medio` non arrotondato (`A2_accessibilita/run.py`, r. 386) e poi arrotonda a 3 decimali (r. 426) [V] |
| **Campione SMAA** con codice mio | Pesi come Gamma normalizzate, seme 7777, M = 100.000, analisi principale, categorie famiglie con figli minorenni, anziani soli e "tutti". Scarto massimo di $b^1$ ≤ 0,0034 e di $a^{(10)}$ ≤ 0,0048, sotto la soglia di R3 (0,011). Stesso primo lotto (R00051, R00046, R00051) e stesso insieme con $a^{(10)}\ge0{,}5$ [V] |
| R3 | Non rilanciato. `R3_semi.json` dà 0,0059 e 0,0038, come il report [V lettura]. Il mio campione con un altro seme e altro codice fa da controllo dello stesso tipo [V] |
| Non rifatti | Sobol', fattore di confidenza, varianti di sensibilità: letti dalle tabelle, non ricalcolati [L] |

## 2. Difetti (da correggere; nessuno è fatale)

**D1 — C1, precisione del CSV: un valore sbagliato in una cella del confronto (vincolante).**
- **Prova [V].** `run.py` scrive `criteri_2_4.csv` e `percentile_per_bacino.csv` con `float_format="%.6f"` (r. 326 e 328).
  - Nei bacini con $n-1$ divisibile per 3 il rango percentile può valere esattamente 1/3, che diventa `0.333333`.
  - Il simulatore usa per i lessicografici di G2 $\lfloor 3\tilde x_{kd}\rfloor$ (`preparatore/veri.py`, r. 49; `test_prepara.py`, r. 106). Con il valore arrotondato si ottiene 0 invece di 1.
  - La cella `F3_senza_AdP`, usata dal preparatore (`prepara.py`, r. 107), ha $n = 313$. Lì il lotto **E00347** ha, per il criterio 3, `x_ricalcolato` = 0.333333, mentre il valore esatto è 104/312 = 1/3.
  - Lo stesso succede in F1 (E00310, criterio 3) e in F2 (E00219, criterio 2; R00030, criterio 3), che il preparatore non usa.
  - I valori 2/3 (`0.666667`) e la cella principale non sono toccati: con $n-1 = 344$ il valore 1/3 non può uscire.
- **Effetto [I].** Riguarda un solo lotto in una sola cella di sensibilità e solo i nuclei lessicografici con $kd = 3$: lì l'utilità vera scende di un gradino (10 punti). L'effetto è piccolo, ma l'errore sta in una consegna vincolante.
- **Correzione.**
  1. Scrivere le colonne `x_*` dei due file con una precisione che si rilegge identica (`float_format=None` o `"%.17g"`), oppure aggiungere il rango intero ($2\bar r$) e $n$.
  2. Rigenerare solo C1: un'opzione `--solo-c1` evita le corse da 40 minuti. R1 vale su due corse.
  3. Aggiornare nel preparatore gli hash di `criteri_2_4.csv` e `percentile_per_bacino.csv`, che oggi sono fissati prima di questa revisione (`prepara.py`, r. 36–37).
  - In alternativa, solo come rimedio a valle: $\lfloor 3\tilde x + 10^{-6}\rfloor$ nel simulatore, dichiarato come deviazione del preparatore.

**D2 — C2: "nessun lotto robusto" e "sensibili ai filtri" vanno riletti; la conclusione per la tesi va oltre i dati.**
- **Prova [V]** (`etichette_lotti.csv`, `smaa.csv.gz`, `stabilita.csv`).
  - Le 23 coppie (lotto, categoria) con $a^{(10)}\ge0{,}5$ perdono l'etichetta "robusto" **solo per N1** (min–max): restano ≥ 0,5 in F1–F6. Esempio: R00051 per "tutti" passa a 0,135 in N1.
  - La sensibilità ai filtri di 6 categorie su 7 viene da F4, ma con Spearman 0,923–0,942, cioè **≥ 0,9**. L'etichetta scatta solo perché il Jaccard vale 0, e vale 0 per costruzione: nella principale nessun lotto edificabile ha $a^{(10)}\ge0{,}5$ (fa eccezione E00275 per gli anziani soli). Togliendo i lotti da riusare che vincono, si liberano posti nei primi 10 e salgono E00249, E00275 ed E00292.
  - Solo gli anziani soli hanno Spearman < 0,9 in F4 (0,803).
  - Gli altri filtri (F1–F3, F5–F7) hanno Spearman ≥ 0,984.
- **Cosa va corretto [I].**
  - §4.4: "Tutte le categorie sono sensibili ai filtri".
  - §5 e §8: "nessuno regge ai filtri e alle normalizzazioni" e "le scelte a monte (quali lotti entrano, …) spostano gli esiti più dei pesi".
  - Che lotti entrano conta solo in F4, e in modo meccanico. "Più dei pesi" non è misurato: la SMAA integra già i pesi. W1 cambia solo la forma della loro distribuzione, e i Sobol' totali dei pesi sono grandi (0,38–0,61 in "tutti").
- **Correzione.** Le etichette pre-registrate restano come sono e non si cambiano. Si corregge la lettura: "nessun lotto regge alla normalizzazione min–max; l'effetto di F4 sull'etichetta è meccanico; contano il verso della densità (D1), la normalizzazione (N1) e, per gli anziani soli, la regola della cura (S8)". Nella frase per la tesi si toglie "più dei pesi", oppure si sostituisce con "più della forma della distribuzione dei pesi (W1)".

**D3 — Sovrapposizione cura / `t_mmg`: C3m ne misura la parte minore; la separazione fra categorie viene dalla regola (b).**
- **Prova [V].**
  - Per gli anziani soli il criterio 0 è identico per tutti i nuclei: su 832 righe di `tbar_base.npy` (un anziano ogni 50) le righe distinte sono 1, con scarto 0.
  - Il suo Spearman con `t_mmg` sui 345 lotti è 0,994. Per loro il criterio 0 è un attributo del lotto.
  - La differenza massima di $a^{(10)}$ fra le categorie è 0,306 con gli anziani soli. **Senza di loro scende a 0,122** (R00051/E00249), contro 0,116 del primo tempo e 0,076 di V0.
- **Cosa va corretto [I].**
  - Con α = (2,1,1,1,1) il peso atteso del medico per un anziano è circa $2/6 + (1/6)/5 \approx 0{,}37$. C3m toglie solo la parte $1/5$ del criterio 3, quindi "il doppio conteggio sposta poco (P3)" (§4.3) è fuorviante.
  - La prova della sovrapposizione è S8 (Spearman 0,692), non C3m.
  - P1 "confermata" va letta così: le categorie si separano perché con la regola (b) gli anziani soli hanno un sesto criterio di servizi, non per l'eterogeneità delle ancore.
  - Il report lo dice come [I]; ora è [V].
- **Correzione.** Riscrivere §4.3, §4.2 ("Le categorie si separano") e §5 con questi numeri. Non serve ricalcolare.

## 3. Minori

- **M1 — "tutti" con α = (1,1,1,1,1).**
  - È una scelta né pre-registrata né nella deviazione. Si trova già nel codice del 19:44:10Z, prima della fine della prova a vuoto, quindi non è ex post [V].
  - Effetto [V, `smaa_rev.py`]: con la mistura (α₀ = 2 per il 23,8% dei nuclei che sono famiglie con figli minorenni o anziani soli) contro α = 1, lo scarto massimo di $a^{(10)}$ è 0,0205 e quello di $b^1$ è 0,0076. Spearman 0,994, stessi tre lotti con $a^{(10)}\ge0{,}5$.
  - Va marcata [H] e riportata. Per il confronto non conta: il preparatore usa i pesi individuali W1.
- **M2 — Pari merito del criterio 3.**
  - Sono 12 valori ripetuti in 10 gruppi, per 22 lotti. Tre coppie sono gemelli veri, con componenti identiche: E00285/E00289, E00372/E00374, E00373/E00375. Gli altri differiscono per meno di 0,0005 min [V].
  - Il pari merito è innocuo, ma la causa scritta come "[I]" va portata a [V] (vedi §1). La frase "12 valori ripetuti" va resa precisa.
- **M3 — P3.** "Confermata con margine minimo": 0,978 contro 0,982, senza una stima dell'errore di Monte Carlo dello Spearman. Va scritta "non decisa".
- **M4 — Tolleranza di I6.** È passata da 10⁻¹² (prereg §6) a 10⁻⁶ in `test_a1.py`, per l'arrotondamento del CSV. Il motivo è giusto, ma è dichiarato solo in un commento: va nel report. Con D1 corretta si può tornare a 10⁻¹².
- **M5 — Tracciabilità della deviazione.**
  - Il commit 7340de4 si chiama "Lavoro intermedio dei metodi" e non nomina A1.
  - La frase "prima di modificare `run.py`" non si può verificare: il `run.py` nuovo (circa 24 KB) compare in git 5 minuti dopo [L].
  - L'ordine rispetto ai calcoli invece è verificato [V].
  - Il punto 8 del registro mette W1 fra i "cambi dopo la prova", ma W1 è già nel codice delle 19:44 e nelle uscite della prova: correggere la frase.
- **M6 — Prova non conservata.** Il controllo "valori identici con l'etichetta vecchia" non ha più il file vecchio: resta solo l'hash in `corsa_interrotta/` [L].
- **M7 — Hash fissati in anticipo.** Il preparatore ha già fissato gli hash di A1 "in revisione". È una questione di procedura, non di A1, ma con D1 vanno aggiornati.

## 4. Risposte ai quesiti

1. **Riproduzione.** C1 si riproduce esattamente, a meno dell'arrotondamento. Il campione SMAA si riproduce entro l'errore di Monte Carlo. R3 è coerente.
2. **C1 è corretta?** Formato, colonne, versione del percentile (`x_ricalcolato` per le celle, coerente con DA-2), criterio 3 invertito e pari merito sono corretti. Resta **D1**: la precisione a 6 decimali rompe $\lfloor3\tilde x\rfloor$ per E00347 nella cella F3. C1 è pronta **dopo D1**.
3. **Deviazione 01.** È fedele: non cambia scelte della pre-registrazione. F7 resta fuori dalle etichette. Le previsioni sono scritte prima e precedono i calcoli. Non vedo adattamenti ex post. Restano solo i minori M1 e M5.
4. **Conclusioni di C2.**
   - "La separazione viene dagli anziani soli" regge, anzi è più forte: senza di loro 0,122 (D3).
   - "Nessun lotto robusto" regge, ma solo per N1.
   - "Il peso delle scelte a monte" regge per D1, N1 e S8, non per i filtri e non "più dei pesi" (D2).
5. **Per il confronto.**
   - Leggere gli anziani soli (e il 23% "solo cura" di "nessuna categoria") sempre con la cella `cura_residenza` (S8): per loro il criterio 0 non è personale, e un "guadagno di personalizzazione" non va attribuito a un metodo.
   - α per "tutti" non conta per il confronto.

## 5. Esito

**PASSA CON CORREZIONI.** Non c'è un difetto grave. I test I1–I10 e R1–R3 tengono, e la riproduzione indipendente conferma C1 e la SMAA.
- **Prima che il preparatore congeli:** D1 (precisione di C1 e nuovi hash).
- **Prima di citare C2 nella tesi:** D2 e D3 (solo il testo del report, nessun ricalcolo).
- I minori si correggono nel report e nel registro.
