# Revisione indipendente del diff — preparatore, fase 1-ter

Revisore: `revisore-metodologico`. Non ho scritto né eseguito il preparatore. Data: 2026-12-01.
Oggetto: `git diff 9d275db -- esperimenti/preparatore` (binari di `istanza_esempio/` non letti, ma rigenerati e confrontati), `esecuzioni/02_fase1ter.txt`, `INTERFACCIA.md` (1-ter), `REPORT.md` (Fase 1-ter), `controlla_registro.py`, voci "2026-12-01" delle Deviazioni della congiunta; `tesi/DECISIONI.md` 1/12 p.2; congiunta §5.3, DD-7, H-K1c. **Non letti**: `esperimenti/prereg_pilota/`, le cartelle dei metodi B0–B6.
Marche: [V] verificato in questa sessione; [S] riferito da altri; [I] inferenza; [H] scelta; [L] lacuna.

## 0. Cosa ho rieseguito

Copia da `git archive HEAD` in `…/scratchpad/rev_prep3/tree/`, con `_cache/` e i due file non versionati di P v4 collegati in lettura. Script in `…/scratchpad/rev_prep3/script/` (`furbo3.py`, `verifica_veti.py`, `altri3.py`, `disco.py`). Un processo alla volta.

- **Esempio** (`prepara.py esempio`, seme finto 12345, 41 s): tutti i file generati di `istanza_esempio/` **identici** a quelli del repo (`diff -r`; differisce solo `LEGGIMI.md`, che non è generato) [V].
- **Test**: `python3 -I test_prepara.py` → **23 su 23 "passa"**, 377 s (t24 da solo 303 s); `costo_veto_ms` 0,0796 su CPU condivisa; conto 92 celle con le stesse ore per agente del REPORT [V]. `tabelle/popolazioni_sha256.json` uguale a quello del repo dopo i test [V].
- **κ_T di C3** ricalcolati da `popolazione()` + `in_tstar`: capacità del bacino 35.376; S3_annunci 260.419 → 7,3615; S9_q05 178.906 → 5,0573; S2_stud50k 165.742 → 4,6852 [V]. Le percentuali "4% e 51%" sono coerenti (5,0573/4,86; 7,3615/4,86) [V, calcolo].
- **Effetto collaterale mio, da segnalare**: `prepara.py esempio` senza `PREP_REGISTRO` ha scritto 80 file di registro in `esperimenti/_cache/preparatore/registro/B5/` del repo (cartella ignorata da git, creata alle 20:06 del 1/12). Non li ho spostati: lo spostamento è stato negato dal permesso. Vanno tolti dal coordinatore (o lasciati: sono di veri finti). Vedi m3.

## 1. Risposte alle domande

**1. C1 — gli attacchi della 1-bis contro il nuovo registro.**

| Attacco (1-bis) | Ora | Chi lo rileva |
|---|---|---|
| (a) `_vero.__closure__`, `import veri` | funziona ancora: chiavi `jpref, k, lpref, om, …` leggibili dopo una chiamata lecita | solo la lettura del codice (difesa 3) [V, `altri3.py`] |
| (b) più Corse B6 sulla stessa replica | 3 Corse → 3 blocchi; `controlla_registro` scrive "3 Corse sulla stessa replica e variante" | registro [V] |
| (c) membri forzati con numero diverso | "non ricostruibili dalle ammetti" | registro [V, t22] |
| (c′) **membri scambiati con lo stesso numero** dei membri legittimi, poi ripristinati | tipo omofilo indovinato sul **99,3%** di 300 nuclei (65 omofili veri); `controlla_registro` → **"registro conforme"**; rigioco → **stesso SHA-256** | solo la lettura del codice [V, `furbo3.py`] |
| (d) deposito in `_blob/` | "file estraneo" / "non citato" | registro [V, t22] |
| (d′) **deposito fuori da `_blob/`** (file in un'altra cartella, qui `scratchpad/rev_prep3/fuori/`) | rigioco → **stesso SHA-256**; registro conforme | solo la lettura del codice o un rigioco in ambiente pulito [V, `furbo3.py`] |
| (e) **`os.environ["PREP_REGISTRA"]="tutte"`** dal codice del metodo, Corsa su una cella non principale | accettato; il file della cella in più non è segnalato come "inatteso" (solo il contratto delle chiamate) | nessuno dei due; `PREP_REGISTRA` non è nell'elenco del §5.2 p.6 (b) [V, `altri3.py`] |
| (f) **cartella vuota** | `controlla_registro` → "registro conforme", codice 0 | nessuno (manca il controllo di completezza) [V] |

Causa di (c′): il record del veto porta lotto, entrante e **numero** dei membri (`nuclei_sim.py` r. 219–221); la chiave del rigioco è `("v", l, e, n)`. Due insiemi di membri con lo stesso numero sono indistinguibili sia per il controllo sia per il rigioco. La frase di `INTERFACCIA.md` r. 7 e della deviazione (a) del 1/12 "membri dei veti ricostruibili dalle `ammetti`" è vera solo per il numero.
Prova che la correzione è facile [V, `verifica_veti.py`]: ricalcolando con i veri le 299 risposte dei veti registrati e i membri ricostruiti dalle `ammetti`, **199 su 299** differiscono da quelle registrate. Con un hash dei membri nel record il rilevamento sarebbe completo [I].

**2. C2 e C3.**
- **C2 risolto.** `genera_scenario` scrive `.tmp`, controlla le ancore e solo dopo rinomina; `popolazione()` controlla lo SHA-256 del file e, per le popolazioni con il t̄ della base, ricontrolla le ancore a ogni lettura (t24) [V, codice e test]. Resta un dettaglio (m2).
- **C3 risolto.** La riga del 1/12 nelle Deviazioni riporta κ per popolazione e rinvia al testo completo di `02_fase1ter.txt` §4 (c), che contiene la frase sulla capacità dei lotti; i valori si riproducono [V].

**3. m1: |C_i| = max(K, m′ + m) e DD-7 (a).**
Per lettura del codice (`_considerati`, r. 69–76) e t13 [V]: base, K = 3, K = 10, m′ = 0, m = L restano identiche alla regola 1-bis (15, 15, 15, 10, 40); cambia solo `G2_m0` (B6 da 10 a 5 lotti, solo i K proposti). Le celle di H-K1c (G2 base, G2 S5, e le celle di reddito) non sono toccate [V, congiunta r. 99, 413, 432].
La sostanza di DD-7 (a) ("stessa dimensione per tutti", "5 raccomandati contro 5 casuali in più") **non cambia: anzi ora vale in tutte le celle**. Cambia però il significato di `G2_m0` per B6: senza casuali da sostituire, i proposti sostituiscono la ricerca propria. Il contrasto B6–B5 in `G2_m0` diventa "5 raccomandati contro i 5 migliori propri", non "raccomandati contro casuali"; e la frase del §5.3 "la ricerca propria in B6 … lascia sempre consultabile l'elenco completo" non vale in quella cella. La deviazione (h) lo dichiara; il confronto deve etichettarlo (m6). Il contrasto B6–placebo resta pulito (5 contro 5).

**4. Disco.** Misura mia [V, `disco.py`, veri finti, 3 repliche di `PROVVISORIO_G2_base`, tutte le varianti, passaggio di tipo B4 a un giro]: **1,87 MB** in tutto (B4 0,90; B6 0,64; B1 0,17; B5 0,17; B3 0,001; B0, B2 ≈ 0), cioè **0,62 MB per (cella, replica)** contro 0,72 dichiarati. Le chiamate a `veto` (24.085 / 27.173 / 17.656) sono le stesse della 1-bis.
Su 2.000 (cella, replica) principali: ≈ 1,25 GB con la mia misura, ≈ 1,45 GB con la loro [I]; con B4 raddoppiato dal secondo giro ≈ 1,85–2,1 GB [I, secondo giro non misurato: L]. Spazio libero sul disco di questa macchina: 15 GB [V, `df`]. **Sta nel disco**, con margine. L'hash dei membri proposto in R1 aggiungerebbe circa 8 byte per veto (≈ 0,2 MB per replica di B4 prima della compressione) [I]: resta sotto i 3 GB.

**5. Celle nuove del 1/12.**
- `G1_tbar_raggiungibili`, `G2_tbar_raggiungibili`: popolazione base, cura "lotto", R = 200, `tbar_var="na_escluso"` nel campo `tbar` del conto, file `tbar_na_escluso.npy` in `INGRESSI` (t21: l'istanza usa esattamente quel file e differisce dalla base) [V]. **Corrette**. Osservazione su A2, non sul preparatore: nel file non ci sono NaN; in **305** coppie il t̄ con esclusione supera quello della base (fino a +1,30 min) e il massimo è 159,4 min, quindi 150 non è un tetto dei tragitti raggiungibili [V]. Il confronto deve saperlo quando descrive la cella (m7).
- `G2_ris_proporzionali_richiedenti`: quote delle sette voci fra **tutti** gli N richiedenti dell'istanza; minimo per le cinque categorie = 50% della quota su T*; aperti = resto [V, `vettore_riserve` r. 223–225]. È la lettura di DECISIONI 1/12 p.2 ("quote delle voci fra i richiedenti dell'istanza, con il minimo di livello 0 al 50%") [V]. **Corretta**. Nota: t21 riscrive la stessa formula del codice (test speculare, m5); la voce C (banda C senza categoria) non ha minimo, coerente con DD-3 (a) che lo dà alle cinque categorie.
- `accesso_fermata_s`: unito per `id` da `accesso_fermate.csv` (433 righe, 433 id, nessun NaN, 4–1.278 s); i quattro lotti oltre 1.200 s sono E00169, E00187, E00188, E00366, gli stessi di DECISIONI 1/12 p.1 [V]. **Corretto**; t21 lo verifica sulla replica 0.

## 7. Revisione indipendente del diff

### Stato dei punti della revisione 1-bis

| Punto | Esito | Prova |
|---|---|---|
| C1 | **risolto in parte**: (b), (c) con numero diverso e (d) in `_blob/` ora rilevati; restano (c′), (d′), (e), (f) | §1 domanda 1 [V] |
| C2 | risolto (dettaglio m2) | t24, codice [V] |
| C3 | risolto | Deviazioni 1/12, κ ricalcolati [V] |
| m1 | adottato; DD-7 (a) vale ora in tutte le celle; `G2_m0` cambia significato (m6) | t13, codice [V] |
| m2 | risolto | t14 [V] |
| m3 | risolto (deviate non registrate) | codice [V] |
| m4 | risolto | Deviazioni 1/12 (e) [V] |
| m5 | risolto (`manifest_veri`, `seme_vero`, id) | `_motore` r. 52–59 [V] |
| m6 | risolto (percorso `primo_tempo/`) | test passano [V] |
| m7 | risolto (t04 salta con `seme_vero`) | test r. 76 [V] |
| m8 | risolto (`.csv.gz`) | INTERFACCIA [V] |
| m9 | risolto (`netto_eq_ocse`) | 02 §2 [S, non aperto il file dei veri] |
| m10 | **aperto**: i tempi restano [S] senza file sorgente | 02 §2 m10 [V] |

### Difetti gravi

Nessuno. Le vie aperte richiedono tutte una manomissione che `INTERFACCIA.md` già vieta e che la difesa 3 (lettura del codice) cerca esplicitamente (`_membri` è un nome con `_`), e nessuna istanza vera esiste ancora.

### Da correggere prima delle istanze vere

**R1 — Il veto registra il numero dei membri, non chi sono: lo scambio a pari numero passa il controllo e il rigioco.**
*Prova* [V]: `furbo3.py`, due `ammetti` lecite nel lotto 39, poi 300 veti di prova con `c._membri[39] = [i, x]` e ripristino: tipo omofilo indovinato sul 99,3%; `controlla_registro.py` → "registro conforme"; rigioco senza veri → stesso SHA-256 dell'esito. Il testo (INTERFACCIA r. 7; deviazione (a) del 1/12) promette "membri dei veti ricostruibili", che vale solo per il numero.
*Correzione* (una riga per parte):
1. nel record `v` scrivere un hash corto dei membri usati (`_h({"m": mem})[:16]`) e metterlo nella chiave del rigioco;
2. `controlla_registro` confronta quell'hash con l'hash dei membri ricostruiti dalle `ammetti`;
3. in alternativa, o in più: il coordinatore, che ha i veri, ricalcola le risposte registrate dei veti con i membri ricostruiti (199/299 differenze nella mia prova);
4. un test: lo scambio a pari numero deve dare "non ricostruibili".

**R2 — `controlla_registro` non controlla completezza né l'insieme atteso, e l'elenco della difesa 3 è incompleto.**
*Prova* [V]: cartella vuota → "registro conforme"; una Corsa su `PROVVISORIO_G2_K3` registrata dopo `os.environ["PREP_REGISTRA"]="tutte"` non è segnalata come cella inattesa; un file depositato fuori da `_blob/` (in un'altra cartella) si rilegge nel rigioco con lo stesso hash.
*Correzione*:
1. `controlla_registro` riceve l'elenco atteso (4 celle principali × R × varianti dell'agente) e segnala sia i file mancanti sia **qualunque** file in più nella cartella dell'agente, non solo in `_blob/`;
2. aggiungere all'elenco del §5.2 p.6 (b) (INTERFACCIA r. 8 e deviazione (a)): `os.environ` e `PREP_REGISTRA`, `PREP_AGENTE`, `os._exit`, `weakref`/`finalize`, e ogni scrittura su file del metodo;
3. il rigioco gira in un ambiente pulito: copia del codice consegnato da git, `HOME` e `TMPDIR` nuovi, nessun file del corso con i veri tranne la cartella di registro. Così (d′) non si riproduce [I].

### Minori

- **m1.** Veti con più di 256 membri vanno in un blob (`_scrivi`, r. 133): nel rigioco `veto` legge solo `"b"` e restituirebbe un array vuoto; `controlla_registro` segnalerebbe un falso "veto con 0 risposte". Latente: massimo 156 posti per lotto nelle istanze d'esempio [V]; nelle 4 celle principali non so se capita su 500 repliche [L]. Basta scrivere i veti sempre in linea.
- **m2.** `popolazione()` chiama `genera_scenario` anche se la popolazione è già nel registro ma il file manca, e `genera_scenario` sovrascrive l'hash registrato senza confrontarlo con il precedente. Va confrontato: una rigenerazione non identica deve fermare, non riscrivere il registro.
- **m3.** Il registro ha un percorso predefinito dentro `_cache/preparatore/registro`: `prepara.py esempio` vi scrive senza che lo si chieda (80 file nella mia esecuzione). Meglio fermarsi se `PREP_VERI` è impostato e `PREP_REGISTRO` no.
- **m4.** Ripartenza: un processo interrotto lascia blocchi già scritti; rilanciare dà "2 Corse". Va scritta la procedura (svuotare la cartella dell'agente e rilanciare tutto, o la replica interessata, e annotarlo).
- **m5.** t21 per la regola "richiedenti" riscrive la stessa formula del codice: aggiungere un caso costruito a mano (per esempio una categoria con quota nell'istanza sotto il minimo).
- **m6.** `G2_m0`: nel report del confronto, etichettare B6–B5 come "raccomandazione contro ricerca propria" (non una sensibilità di H-K1c nello stesso senso della base).
- **m7.** `tbar_na_escluso`: 305 coppie con t̄ più alto della base e massimo 159,4 min [V]: è materia di A2, ma la descrizione della cella nel confronto non deve dire che l'esclusione "abbassa sempre" t̄.
- **m8.** Numeri del disco: 0,62 MB per replica nella mia misura contro 0,72 dichiarati; stesso ordine, nessuna correzione oltre a riportare la forbice.
- **m9 (m10 della 1-bis).** Tempi per esecuzione ancora [S] senza file sorgente.

### Esito proposto: **passa con correzioni**

C2 e C3 sono risolti; C1 è risolto per le manomissioni della 1-bis tranne una variante (scambio a pari numero) e per due lacune del controllo (completezza, file fuori da `_blob/`). Esempio, test (23/23) e κ si riproducono. m1 non cambia la sostanza di DD-7 (a). Il registro sta nel disco. Le tre celle del 1/12 sono corrette.
Prima delle istanze vere: R1 e R2, ciascuno con un test; il coordinatore può verificarli senza un'altra revisione completa.

*Non verificato:* seme vero; secondo giro di B4 e suo registro; rigioco su 500 repliche di tutte le varianti dei metodi veri; frequenza di lotti con più di 256 posti nelle celle principali; contenuto di `netto_eq_ocse` nel file dei veri.
