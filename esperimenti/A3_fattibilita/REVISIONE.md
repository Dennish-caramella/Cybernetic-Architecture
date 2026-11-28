# Revisione indipendente — A3: fattibilità economica per lotto e regime del suolo (ticket #23)

Revisore: `revisore-metodologico` (istanza Claude), 28/11/2026. Non ho eseguito la prova e non ne difendo i risultati. Non ho letto `esperimenti/prereg_pilota/` e non ho cercato il seme segreto S.
Marche: [V] verificato in questa sessione (file aperto, hash o calcolo rifatto); [I] inferenza; [H] ipotesi o parametro mio; [L] lacuna.

## Esito proposto: **passa con correzioni**

Il calcolo è corretto e si riproduce bit per bit. L'ingresso dei metodi è esattamente ciò che la congiunta chiede. Non trovo difetti gravi in A3.
Le correzioni riguardano il REPORT: due frasi del §8 e la lettura "cooperativa contro mercato" del §4.4 vanno oltre i numeri. Restano poi due questioni che **Dennis deve decidere prima di B0–B6**, non durante A3:
- la lacuna sulle superfici (D1), che pesa quanto la scelta della regione;
- quale statistica OMI è la primaria per S_dev (D4).

Non chiedo di fermare la prova.

## 1. Riproduzione
- **Copia isolata** [V]: ho copiato `A3_fattibilita/` nello scratchpad e collegato in sola lettura le basi `E_economia_v2`, `L_lotti_v7`, `P_popolazione_v4`, `prereg` e `_cache/E_economia`. Ho eseguito `python test_a3.py` (4/4 OK sui dati fittizi), poi `python run.py`: doppia esecuzione in processo più i test `--reali`, 20:14–20:24 UTC, codice di uscita 0.
- **Esiti** [V]:
  - hash di contenuto `f2d594fbf18f9287ebf8c71d7b99f8ebb529caa057ddffd8eb82eba2d037c0c1`, uguale a quello dichiarato;
  - le 7 tabelle sono identiche byte per byte (`cmp`) a quelle del commit `84d7b30`;
  - `esito_criteri.json` è identico.
- **Basi intatte** [V]: le basi congelate non risultano modificate (`git status` pulito; `__pycache__` della Base E datato 23/11, quindi precedente ad A3).
- **Hash degli input ricalcolati** [V]:
  - `E_economia_v2/run.py` 45cccede…; `c_star_per_regione.csv` 0c44a0f4…; `delta_L_lotti.csv.gz` 97a129ce…; `lotti_omi.csv` 135d2fef…; `esito_criteri.json` 689ea552…;
  - `lotti_v7.gpkg` 5d464a3c…, verificato anche da `check_inputs()` della Base E;
  - la pre-registrazione di A3 bd403613… coincide con il file `.sha256` e con la riga 1 del registro.
- **Controllo indipendente di c\* per regime in tutte le regioni** [V, codice mio]. Il REPORT §6 dice che A3-3 verifica c\* per diritto di superficie e acquisto solo nella regione tarata. Ho fatto un controllo di coerenza: per ogni riga di `delta_L_lotti` (varianti nuovo e R1, T ∈ {30, 60, 90}, c₀ ∈ {60…130}, tutti i regimi e i VF) ho verificato che la quota della regione con ΔL ≤ 0 stia dal lato giusto di q05, q50 e q95 di c\* in `cstar_lotti_regimi`. Su 256.725 confronti (tarata, cubo, bandi deserti) le violazioni sono 0.
- **Ricalcolo indipendente della tabella per categoria** [V, codice mio, senza `quote()` di run.py]:

  | Quota sui non studenti di T\* | Ricalcolo | REPORT |
  |---|---|---|
  | cooperativa, nuovo, tarata | 0,2825 | 0,282 |
  | cooperativa, nuovo, bandi deserti | 0,0735 | 0,074 |
  | cooperativa, R1, tarata | 0,436 | 0,436 |
  | S_dev con OMI P, pesata | 0,1247 | 0,125 |
  | S_dev con OMI P, non pesata | 0,149 | — |
  | S_dev con OMI E | 0,0682 | 0,068 |

  La somma dei pesi è 32.478 + 2.898 = 35.376, uguale alla congiunta §2.4. T\* è 154.092 + 17.714, uguale alla congiunta §2.2.
- **Numeri del REPORT** [V]: confrontati con le tabelle, coincidono tutti salvo M1:
  - §4.1: mediane OMI per fascia e rapporto E/P;
  - §4.2: tabella per fascia e conteggi dei lotti informativi (170/215, 145/176, 128/130; 125 e 122 nei bandi deserti);
  - §4.3: quote e ΔL a T = 60 e 90;
  - §4.4: categorie, regimi, forbice, banda C, studenti;
  - §4.5: terzili.

## 2. Pre-registrazione
- **Commit prima del calcolo** [V, git]:
  - la pre-registrazione è nel commit `02443ee` (19:52:39), che contiene solo `00_preregistrazione.txt` e `.sha256`; il file non è stato più toccato;
  - `run.py`, `test_a3.py` e le tabelle compaiono solo in `84d7b30` (20:12:29).

  Che il codice non sia stato scritto o eseguito prima delle 19:52 non è verificabile da git [L]: lo dice il registro, voci 3–4. Il §0 dichiara un calcolo in sessione sugli input (rapporto OMI E/P), fatto prima del commit. È dichiarato. La scelta che ne segue (P primaria) alza S_dev, quindi è la meno favorevole alla cooperativa [I]: non vedo un uso a proprio vantaggio.
- **Criteri applicati come scritti** [V, lettura di run.py]:
  - A3-1…A3-4 e I1–I8 corrispondono al §5 della pre-registrazione;
  - le tolleranze sono quelle di A3-H9;
  - A3-3 confronta per tutti i 383 lotti anche VRA, L\* e L_mkt (più di quanto chiesto);
  - I5 è controllato su Θ\*, che contiene Θ\*_cal e Θ_rov\*: coerente con "r > 0" della pre-registrazione [I].
- **Deviazione su A3-0: legittima nel merito, debole nella procedura.**
  - Nel merito [V]:
    - i primi 77.323 byte del file attuale sono identici byte per byte alla congiunta del commit di congelamento `4e58900` (`cmp`; SHA-256 5940e7cd…);
    - il resto del file comincia con `## Deviazioni` e contiene solo le due voci del 28/11 (chiarimenti A4/B6, conteggio AdP), che non toccano A3;
    - il §9.2 della congiunta prescrive proprio le deviazioni in coda, con il `.sha256` fermo al congelamento.

    Verificare la parte congelata è quindi il controllo giusto: l'hash dell'intero file sarebbe cambiato a ogni deviazione legittima.
  - Nella procedura, vedi M2:
    - il criterio è stato cambiato dopo un'esecuzione fallita: la prima corsa `--una` si è fermata su A3-0. È prima di ogni esito, perché A3-0 è il primo `assert` [V, run.py r. 43–44];
    - l'"accettazione del coordinatore" scritta nel REPORT non ha traccia né nel registro né in `tesi/DECISIONI.md`;
    - il §0 della pre-registrazione dice di aver ricalcolato 5940e7cd… sul file intero. Al commit `02443ee` il file intero aveva già un altro hash (6417385b…, per la deviazione A4 committata 21 s prima) [V]. Il ricalcolo è quindi anteriore alle 19:52:18: incongruenza di tempo, non di sostanza.

## 3. Correttezza del motore e delle formule
- **Motore senza modifiche** [V]: `run.py` della Base E si importa con `importlib` e l'hash si verifica prima. `sys.dont_write_bytecode` impedisce di scrivere nella cartella. Nessuna funzione della Base E viene ridefinita. A3 usa `sample`, `omi`, `lotti`, `taratura`, `compute`, `cstar_regioni`, `price`, `varianti`, `lot_terms`, `vra`, `cstar`.
- **c\* per regime** [V, algebra sul codice]:
  - `lstar()` è lineare in c₀: `noi1` è lineare in c₀, il VF "e" è proporzionale a `noi1`, il VF "s" non dipende da c₀;
  - quindi $c^*_g=(L_g-L^*(0))/(L^*(1)-L^*(0))$ è lo zero esatto di $\Delta L^{(g)}(c_0)$;
  - i valori di $L_g$ in run.py r. 92–94 coincidono con `regimi()` della Base E: cessione 0; α = 0 → area/SL; α > 0 → α·L_mkt; acquisto (1+τ)·L_mkt con `L_acq` per il VF;
  - `dem` non si passa, ma vale 0 sia per gli edificabili sia per R1 (`lot_terms`); R2, l'unico caso con `dem` > 0, è escluso (A3-H3);
  - lo confermano A3-3(a), con scarto 0, e il mio controllo del §1.
- **Ramo developer** [V]:
  - `vra()` si chiama con il predefinito `margine="ricavo"`: $(\mathrm{GDV}(1-m_v-\pi_R)-C-F)/K$, cioè margine su ricavo, come dichiarato;
  - s_ERS = 0,4 se SL ≥ 10.000 m², anche per R1, come in `compute()`;
  - L_mkt = max(VRA, 0).
- **Ingresso dei metodi** [V]: i valori sono copiati da `c_star_per_regione.csv`, non ricalcolati, e sono identici al §3.0 della congiunta (A3-1, scarto 0).

## 4. Tabella per categoria (§4.4)
- **Formula** [V]:
  - x = 12·B/m²; la cooperativa è sostenibile se c\* ≤ x, cioè $c^*m^2/12\le B$;
  - il developer è sostenibile se 12·canone ≤ x, cioè canone·m² ≤ B;
  - `searchsorted(side="left")` conta x ≥ soglia, quindi l'uguaglianza vale come sostenibile, come "≤ budget" nella congiunta §3.3.
- **Pesi** [V]: `cap_far1` per gli edificabili e `cap_recupero` per i lotti da riusare, sui 345 lotti; la non pesata sta accanto (A3-H8). È un'approssimazione [H] dichiarata della distribuzione dei posti del §5.4: un posto per lotto più Hamilton su 40 lotti estratti.
- **T\*** [V]: non studenti con `canone_mese > budget` più studenti idonei DSU, come DD-1 (b). `idoneo_dsu` è di tipo oggetto con NaN per i non studenti: `== True` funziona e dà 17.714.
- **Studenti** [V]: 45 m² (DD-2 (a)), solo cessione e developer, tabella a parte. Gli idonei hanno 1 / 0,664 / 0,328 sul nuovo; i non idonei 0,890 / 0,786 / 0,613. È coerente con la tabella deterministica del §3.3 della congiunta (sì/sì/sì; sì/sì/no; sì/no/no; 0,89 / 0,79 / 0,61).
- **Coerenza con T\* e circolarità di S_dev**: vedi D3.

## 5. Lacuna sulle superfici: quanto pesa
- **Le due misure** [V, codice]: c\* è per m² locabile (η·SL; `noi1` moltiplica c₀ per η), mentre `mq` della Base P è un'ipotesi (45…95 m²) senza tipo di superficie. Il REPORT §2 lo dichiara correttamente.
- **Il verso dell'errore non è determinato** [I]. Il REPORT §6 dice che, se `mq` fosse superficie utile, per η < 1 il costo sarebbe sottostimato. Non segue dai dati:
  - se `mq` fosse utile e "locabile" significasse utile, il costo sarebbe esatto;
  - se `mq` fosse commerciale, il costo sarebbe sovrastimato.

  Nessuno dei due file definisce i termini.
- **Quanto pesa** [V, calcolo mio; fattore k [H] che moltiplica il costo per nucleo]. Quota dei non studenti di T\* con costo ≤ budget:

  | k | Nuovo, tarata | Nuovo, bandi deserti | R1, tarata |
  |---|---|---|---|
  | 0,70 | 0,597 | 0,361 | 0,690 |
  | 0,85 | 0,442 | 0,163 | 0,570 |
  | 1 | 0,283 | 0,073 | 0,436 |
  | 1/0,85 | 0,133 | 0,029 | 0,273 |
  | 1/0,70 | 0,050 | 0,005 | 0,110 |

  Un errore di ±15% sulla superficie sposta la quota quanto il passaggio dalla regione tarata a quella dei bandi deserti.
- **Va fermata la prova? No.** A3 consegna c\* per m² locabile, fedele alla Base E; la formula $c_{i\ell}=c^*m^2_i/12$ è della congiunta congelata.

  Il fattore però non cambia solo i livelli. Entra nel criterio 1 e nel termine λ dell'utilità vera di tutti i metodi, e in S_coop. Prima di B0–B6 Dennis deve decidere se:
  - (a) lasciare la formula e riportare k come sensibilità dichiarata;
  - (b) correggerla con una deviazione nella congiunta.

  Vedi D1.

## 6. Formulazioni del REPORT e frasi del §8
- **Formulazioni vietate** [V, ricerca nel testo]:
  - "fattibile" compare solo nel titolo del ticket e in "non è un vincolo di fattibilità": ammesso;
  - nessun conteggio di lotti fattibili;
  - nessuna colonna binaria (I7);
  - "F-b vietata" è rispettata: la quota a T = 90 è riportata come quota, dipendente da η.
- **Frase §8.1** ("a T = 60 e c₀ = 90 la cooperativa non regge nemmeno con suolo gratuito, in nessuna regione, salvo quote piccole del recupero"): **non sostenuta nella forma**, vedi D2.
  - Il recupero in cessione ha quota 0,21 nella regione tarata e 0,12 nel cubo [V, `quote_dL_lotti`]: non è "piccola" nel senso di F-a (98%).
  - Il nuovo ha 0,021 e 0,012, cioè non 0.
  - "in nessuna regione" è un giudizio senza quota, contrario a G-3 e F-e.
- **Frase §8.2** ("il regime del suolo pesa quanto la regione"): **non sostenuta**, vedi D2.
  - I numeri citati dicono +26 €/m²/anno (cessione → acquisto VF0, fascia D, tarata) contro +42 (tarata → bandi deserti, cessione).
  - L'acquisto in fascia D è la mediana su 145 lotti su 176: i 31 con L_mkt nullo sono esclusi e la mediana è spostata in alto (lo dice il §4.2).
  - Con VFe l'acquisto in fascia D vale 122, meno della cessione (130); in fascia B vale 305.

  Il peso del regime dipende quindi dalla fascia e dal VF: è più corretto dirlo così.
- **Frase §8.3** ("la sostenibilità per categoria dipende più dal quantile e dalla regione che dalla categoria"): **sostenuta** [V].
  - Tra le categorie, nuovo, tarata, q50: da 0,264 a 0,331.
  - Tra le regioni: da 0,282 a 0,074.
  - Tra i quantili: da 0,566 a 0,101.
  - Eccezione da dire: la banda C ISEE, che non è una categoria, varia molto di più (da 0,951 a 0,004).

## 7. `A3_ingresso_metodi.csv` contro la congiunta
La congiunta §6 chiede "c\* per lotto (nuovo o recupero, regioni, q05/q50/q95) e canone OMI della zona del lotto; nessun vincolo"; §3.0 e §3.3 lo usano.

Il file [V] ha 345 righe, cioè il bacino del §2.4: 215 edificabili senza E00170 e 130 da riusare a capacità > 0, tutti R1. Le colonne sono:
- id, classe, zona, fascia, variante;
- 9 colonne di c\* (3 regioni × q05/q50/q95), suolo gratuito, T = 60, uguali al §3.0; un solo valore per variante (I3);
- `canone_omi_P`, `canone_omi_E`, `ripiego_P`.

Non ci sono colonne binarie né colonne di regime o di gap. Corrisponde a quanto chiesto. L'unico scarto: la congiunta parla di **un** canone OMI, il file ne dà due e non dice quale sia la primaria (D4).

## 8. Difetti

### Gravi (G)
Nessuno.

### Difetti da correggere (D)
- **D1 — Lacuna sulle superfici, sottostimata e con il verso sbagliato.**
  - Prova: §5. Un fattore 0,85–1,18 sposta S_coop del nuovo (tarata, T\*) da 0,28 a 0,44–0,13. Il REPORT §6 afferma un verso ("sottostimato") che non segue dai file.
  - Correzione: nel §6 dire "verso indeterminato", riportare la tabella dei k e portare la scelta (a)/(b) del §5 a Dennis **prima di B0–B6**, come deviazione della congiunta.
- **D2 — Frasi §8.1 e §8.2 non sostenute dai numeri.**
  - Prova: §6.
  - Correzione: §8.1 nella forma G-3 con regione e quota ("cessione, c₀ = 90, T = 60: quota 0,021 nuovo / 0,21 recupero nella tarata, 0 / 0,009 nei bandi deserti"); §8.2 come "il regime aggiunge da −8 (VFe) a +26 (VF0) €/m²/anno in fascia D e fino a +175 in fascia B, contro +42 del passaggio di regione".
- **D3 — Il confronto "cooperativa contro mercato" su T\* è in parte per costruzione.**
  - Prova [V, codice Base P r. 196–197 e 336–337]: T\* è definito da `canone_mese` = media OMI NORMALE della zona di residenza × `mq` > budget. È la stessa statistica e la stessa superficie di S_dev con `canone_omi_P`: un nucleo di T\* è "sostenibile al mercato" solo se il lotto sta in una zona più economica della sua.
  - Prova numerica [V, calcolo mio]: S_dev P vale 0,460 sul bacino e 0,125 su T\*; S_coop, nuovo, tarata, vale 0,602 e 0,282. La selezione taglia S_dev più di S_coop.
  - È lo stesso tipo di tautologia di `06_riesame_spatial_milano_lab.md` §3.3c (l'indice che definisce il gruppo rientra nella misura).
  - Correzione: nel §4.4, "Confronto con il mercato", dirlo esplicitamente, riportare accanto i valori sul bacino (già in `sostenibilita_categorie.csv`, popolazione "bacino") e non leggere la differenza su T\* come vantaggio della cooperativa.
- **D4 — L'ingresso dei metodi non dice quale canone è primario.**
  - Prova: §7. DA-1 è una scelta provvisoria del coordinatore, non di Dennis, presa conoscendo il verso dell'effetto; il file ha due colonne con lo stesso rango.
  - Correzione: indicarlo nel README e in VERSIONE.md (oppure con una colonna `canone_omi_primario`) e farlo confermare da Dennis prima di B0–B6, insieme a DA-2 e DA-3.

### Minori (M)
- **M1** — §4.1: "massimo di P 34,0 contro 29,0". Nei 13 lotti con ripiego il massimo di E è 28,0; 29,0 è il massimo sull'intero bacino [V]. Correzione: "34,0 contro 28,0".
- **M2** — L'accettazione della deviazione A3-0 da parte del coordinatore non è registrata. Correzione: una voce nel registro (chi, quando, prima degli esiti) e, per completezza, l'hash del file intero letto (`dd43c631…`) in `esito_criteri.json`.
- **M3** — `run.py` r. 113–116: se un `merge` di A3-3(a) restasse vuoto, `max(s, nan)` passerebbe in silenzio. Oggi le righe sono 2.445 per VF, tutte accoppiate [V]. Correzione: `assert len(m) == len(Fa[Fa.VF == v])`.
- **M4** — §4.4, "Per regime del suolo": l'acquisto VFe (0,349) supera la cessione (0,295) solo perché il valore finale entra nel solo acquisto (m3 della Base E). La media è sui 298 lotti informativi, non sui 345. Correzione: una nota di una riga.
- **M5** — §4.4, intestazione "coop. nuovo / recupero": non dice che il regime è la cessione (suolo gratuito). Correzione: aggiungere "cessione".
- **M6** — L'hash di contenuto si calcola su file gzip. Su un'altra versione di zlib potrebbe cambiare senza che cambino i dati [I]. Correzione: in futuro calcolare l'hash sui CSV decompressi.
- **M7** — Fuori da A3, sulla Base E [V, algebra]: in `vra()` il ramo `margine="costo"` è algebricamente identico al ramo "ricavo", perché $1+\pi/(1-\pi)=1/(1-\pi)$. Non è usato da nessuna parte, quindi non tocca A3. Correzione: annotarlo per la prossima versione della Base E, non qui.

## 9. Cosa non ho verificato
- Che nessun codice di A3 sia stato eseguito prima del commit `02443ee`: git non lo dice [L].
- I valori dei parametri della Base E, la taratura K1 e le fonti di π_R, η e τ: sono di una base congelata già revisionata.
- La definizione della superficie nelle quotazioni OMI (commerciale o altro) [L]: non l'ho verificata su una fonte; serve per chiudere D1.
- La riproducibilità su un'altra macchina o un altro ambiente: ho rieseguito sullo stesso sistema (pandas 3.0.5, numpy 2.5.3, geopandas 1.2.0).
- Il numero 0,785 della revisione della congiunta, sulla popolazione o su T\* (il REPORT dice "concorda" [I]).
- Il ticket #23 su GitHub (non aperto) e le schede del `secondo_cervello` diverse dalla 06.
