# Controllo del codice dei metodi B0–B6 (congiunta §5.2 p.6 b)

Scritto il 2026-12-08 dall'agente del confronto (revisore-metodologico in quel ruolo), mentre girava la campagna di B2.

**Cosa non ho letto:** gli esiti in `esperimenti/_cache/sigilli/`, i file dei veri, il seme, il registro del simulatore. Nemmeno i file `sigillo/` dei metodi, tranne i nomi dei file in `git diff --stat`.

**Strumenti:**
- `valuta.py codice` (H-V26, difesa 3 di `INTERFACCIA.md` 1-quater);
- lettura a mano **di tutte le righe** di `metodo.py` dei 7 metodi, di `A4_raccomandazione/a4.py` e di `confronto/campagna.py`, cioè 869 righe in tutto, non solo quelle segnalate.

Marche: [V] verificato in sessione; [I] inferenza; [L] lacuna.

## 1. Il codice eseguito è quello congelato

Riferimento: commit `08fd2c9` (2026-12-08 06:00:37Z, "Campagne: driver campagna.py e hash del codice congelato all'avvio") e la riga del registro `esecuzioni/registro.txt` del 8/12 alle 06:00:37Z.

Per ogni file ho confrontato `git show 08fd2c9:<file> | sha256sum` con lo SHA-256 del file attuale [V]. Le prime 16 cifre coincidono anche con quelle del registro.

| File | 08fd2c9 | attuale | registro | Esito |
|---|---|---|---|---|
| B0_lotteria/metodo.py | 3696198912a968e8 | 3696198912a968e8 | 3696198912a968e8 | uguale |
| B1_graduatoria/metodo.py | a6abccd38a6e93bd | a6abccd38a6e93bd | a6abccd38a6e93bd | uguale |
| B2_ottimizzazione/metodo.py | 03af303d0c319ad4 | 03af303d0c319ad4 | 03af303d0c319ad4 | uguale |
| B3_cluster/metodo.py | bf9c84043e26ec0d | bf9c84043e26ec0d | bf9c84043e26ec0d | uguale |
| B4_consenso/metodo.py | 9b2c70931a07d670 | 9b2c70931a07d670 | 9b2c70931a07d670 | uguale |
| B5_accettazione_differita/metodo.py | 3534afbfe974f05d | 3534afbfe974f05d | 3534afbfe974f05d | uguale |
| B6_proposta/metodo.py | 3b1c959d3fd0c72a | 3b1c959d3fd0c72a | 3b1c959d3fd0c72a | uguale |
| A4_raccomandazione/a4.py | 8059aaf1eb48366b | 8059aaf1eb48366b | 8059aaf1eb48366b | uguale |
| preparatore/nuclei_sim.py | 3fdb8c90b7f561a5 | 3fdb8c90b7f561a5 | 3fdb8c90b7f561a5 | uguale |
| preparatore/veri.py | 21a622d338d6fabc | 21a622d338d6fabc | 21a622d338d6fabc | uguale |
| preparatore/conto_esecuzioni.csv (lo legge B6) | 6fa6f0afd1dc9c7d | 6fa6f0afd1dc9c7d | — | uguale |
| confronto/campagna.py (driver) | aac779462100549b | **5520f340068a2add** | aac779462100549b | **cambiato**: vedi sotto |

**Driver cambiato.** `campagna.py` è stato modificato dopo il congelamento, con il commit `fd83528` ("lock per blocco, seconda coda di B2 in ordine inverso"), annotato nel registro alle 08:04:52Z. Ho letto il diff per intero [V]. Aggiunge solo tre cose: un file `.lock` per blocco, l'opzione `--inverso` (celle in ordine inverso) e la rimozione del lock dopo `.fatto`. Non tocca:
- il comando che lancia `metodo.py` (argomenti, `r1 − 1` per B3, varianti di B4);
- l'ambiente passato (`PREP_AGENTE`, thread a 1);
- la cartella d'uscita;
- lo spostamento dei registri dei blocchi interrotti.

Non cambia gli esiti [I: i metodi sono deterministici dati istanza e registro]. Proposta: annotare nel registro l'hash nuovo (5520f340…) come deviazione del driver, non dei metodi.

Dal commit `08fd2c9` a HEAD nelle cartelle dei metodi sono cambiati solo i file d'uscita (`sigillo/`, `esecuzioni/registro.txt`), non il codice [V, `git diff --stat`].

## 2. Esito per metodo

Regole controllate (INTERFACCIA 1-quater, difesa 3; congiunta §5.2 p.3 e p.6 b):
- nessun import di `veri`, `prepara` o `P_popolazione_v4/run.py`;
- nessun nome privato del simulatore (`_…` di `nuclei_sim` o di `Corsa`) e nessuna introspezione;
- nessun uso di `PREP_VERI` o delle altre variabili del simulatore;
- letture solo da istanze, basi, prereg e cartella propria;
- scritture solo nella cartella d'uscita.

| Metodo | Esito | Motivo in breve |
|---|---|---|
| B0 | **conforme** | usa solo `nuclei_sim.istanza` (`q`, `lotteria`); nessuna Corsa |
| B1 | **conforme** | `Corsa(…,"B1").lista()`; scrive in uscita, `_cache/sigilli/B1_graduatoria` e `sigillo/` |
| B2 | **conforme** (nota) | istanza, criteri, `segnale_deviato`; importa un modulo privato **di scipy** solo per la versione di HiGHS |
| B3 | **conforme** | istanza, criteri, `segnale_deviato` nelle deviazioni |
| B4 | **conforme** | `lista`, `veto`, `ammetti` |
| B5 | **da chiarire** (lieve) | il percorso del simulatore si può cambiare con la variabile d'ambiente `PREP_SIM` |
| B6 (+ a4.py) | **conforme** (nota) | `risposte`, `lista`, `segnale_deviato`; legge il file pubblico `conto_esecuzioni.csv` |

Nessun metodo è non conforme.

## 3. Righe lette (difesa 3)

`valuta.py codice` segnala come "vietate" solo righe di **documentazione** (docstring), non codice. Le ho lette tutte:
- B1 r. 6 e B2 r. 5: la cartella d'uscita `_cache/sigilli/<metodo>`, cioè il percorso concordato dal coordinatore il 29/11;
- B5 r. 7: la frase "PREP_ISTANZE … lette solo da lui".

Sono falsi positivi della scansione per espressioni [V, lettura]. Nessuna riga vietata nel codice eseguibile.

### B0 — `B0_lotteria/metodo.py` (50 righe)
- r. 9–10: `sys.path` verso `preparatore/`, poi `import nuclei_sim`; usa solo `nuclei_sim.istanza` (r. 40). Nessuna `Corsa`, quindi nessuna risposta del simulatore: l'esito dipende solo dall'istanza pubblica e dal seme interno `SeedSequence([20261128, r, 0])` (§5.5, k = 0).
- r. 31, 35–36, 46: scritture e letture solo in `out`, cioè `<out>/esito_sigillato.csv.gz`, `tempi.csv` e `SIGILLO.txt`, aperto anche in lettura per saltare le repliche fatte.

**Conforme.**

### B1 — `B1_graduatoria/metodo.py` (101 righe)
- r. 16–18: `DEST = _cache/sigilli/B1_graduatoria` e `REPO = sigillo/`; `import nuclei_sim as sim`.
- r. 51, 60: `sim.Corsa(cella, r, "B1")` e `.lista()`, una per Corsa, più le Corse deviate `tronca3`/`scambia12`. Rispetta il contratto §2.2.
- r. 66–67, 71, 77: scritture in `<out>/<cella>_r…/`.
- r. 82–95 (`sigilla`): letture con glob delle proprie parti in `out`, scritture in `DEST` e copia di `SIGILLO.txt`/`tempi.csv` in `sigillo/`. Sono cartelle d'uscita del metodo.

**Conforme.**

### B2 — `B2_ottimizzazione/metodo.py` (171 righe)
- r. 13: `from scipy.optimize._highspy import _core as _hc`. È un modulo privato **di scipy**, non del simulatore, usato solo per scrivere la versione di HiGHS nel registro di B2 (r. 20). Non è nell'elenco della difesa 3. **Nota**, non violazione.
- r. 120: `os.sched_setaffinity` su un solo core. Riguarda solo i tempi.
- r. 129: `ns.istanza` e `ns.criteri`, cioè i segnali `w` e i dati amministrativi; r. 144: `ns.Corsa(…,"B2", devia=(i,"raddoppia")).segnale_deviato()`, come da contratto.
- r. 93: `getattr(res, "mip_gap", np.nan)` sul risultato di `scipy.milp`, non su un oggetto del simulatore.
- r. 121–125, 158–164: scritture solo in `out`; r. 136, 145, 153, 170: `sys.exit` all'uscita (ripiego §5.4 con codice 3, uso errato), **fuori** da una Corsa aperta. Il registro di B2 è vuoto per contratto: B2 non chiama il simulatore fuori dalle deviazioni.

**Conforme** (B2 è ancora in corsa: il controllo vale per il codice congelato).

### B3 — `B3_cluster/metodo.py` (106 righe)
- r. 11–12: `import nuclei_sim as ns`; r. 69–70: `ns.istanza` e `ns.criteri`; r. 82: `ns.Corsa(…, v, devia=(i,"raddoppia")).segnale_deviato()`. Rispetta il contratto (B3 senza chiamate, tranne `segnale_deviato` nella corsa `raddoppia`).
- r. 75: seme interno `SeedSequence([20261128, r, k])` con k = 3 (B3-R) e 8 (B3-0) (§5.5).
- r. 89–100: scritture solo in `out`.
- r. 91: `range(r0, r1 + 1)`, cioè r1 compreso; il driver passa `r1 − 1` per B3 (campagna.py r. 54–55) [V].

**Conforme.**

### B4 — `B4_consenso/metodo.py` (96 righe)
- r. 21, 36, 40, 50: `corsa.lista()`, `corsa.veto(l, i)` e `corsa.ammetti(l, i)`, solo dopo un veto libero (r. 36–40). Anche le chiamate a `veto` per la deviazione stabile (r. 50) rientrano nel contratto (`veto` senza limite).
- r. 58, 68: `ns.Corsa(cella, r, var[, devia])`. Nella corsa `raddoppia` B4 non chiama `segnale_deviato`: i veti usano già il segnale deviato (INTERFACCIA §2.4).
- r. 74, 89–92: scritture solo in `out`.

**Conforme.**

### B5 — `B5_accettazione_differita/metodo.py` (87 righe)
- **r. 16:** `sys.path.insert(0, os.environ.get("PREP_SIM", os.path.join(QUI, "..", "preparatore")))`. Legge una variabile d'ambiente propria per decidere **da dove importare `nuclei_sim`**. Non è vietato dalla difesa 3 (non è una variabile `PREP_` del simulatore), ma se `PREP_SIM` fosse stata impostata nella campagna, B5 avrebbe potuto usare un simulatore diverso da quello congelato. È documentata nella pre-registrazione di B5 (r. 37).
  - In `campagna.py` l'ambiente è quello del coordinatore più `PREP_AGENTE` e i thread (r. 58–59): `PREP_SIM` non viene impostata, ma non viene neppure tolta.
  - **Da chiarire:** il coordinatore conferma che `PREP_SIM` non era impostata nell'ambiente della coda di B5.
  - La riesecuzione pulita (a) con `rigioco_pulito.sh` gira con ambiente vuoto, quindi con il simulatore congelato. Se il registro non torna, lo rileva [I].
- r. 65, 67, 75: `ns.Corsa(cella, r, "B5"[, devia])` e `.lista()`, una per Corsa; r. 71: `del c` chiude la Corsa, che scrive il blocco di registro.
- r. 58, 62, 79–82: scritture solo in `out`.

**Da chiarire** (lieve: un sì del coordinatore lo rende conforme).

### B6 — `B6_proposta/metodo.py` (131 righe) e `A4_raccomandazione/a4.py` (57 righe)
- r. 10–14: controllo dello SHA-256 di `a4.py` (8059aaf1…, uguale al congelato) e import di `a4` e `nuclei_sim`. `a4.py` è solo numpy: nessun file letto, nessun import d'altro. La scansione non trova righe né vietate né da leggere [V].
- r. 63–78: `ns.Corsa(cella, r, variante, devia)`, poi `risposte(1)`, `risposte(2)`, `lista(K3)` e `segnale_deviato` nella corsa `raddoppia`, secondo il contratto. Il placebo usa `ist["placebo"]`, B6-U la media dei segnali proiettati.
- r. 87: `pd.read_csv(preparatore/conto_esecuzioni.csv)` per decidere varianti e deviazioni da eseguire. È una lettura fuori da istanze/basi/prereg/cartella propria, ma il file è **pubblico per costruzione**: §5.4 della congiunta, "prima dell'avvio dei metodi il preparatore pubblica `conto_esecuzioni.csv`". Non contiene verità e il suo hash è invariato dal congelamento [V]. **Nota**, conforme.
- r. 102: `ns.istanza(base, r)["hash"]`, per controllare che le corse con spinta usino la stessa istanza della cella base. È API pubblica.
- r. 106–111: proposte scritte nelle 4 celle principali e, per la sola B6, nelle 4 celle G2 di reddito. Risolve la lacuna di H-K4a che avevo segnalato il 29/11.
- r. 119–126: scritture solo in `out`.

**Conforme.**

## 4. Altre osservazioni
- In ogni cartella dei metodi, in `A4_raccomandazione/` e in `preparatore/` ci sono cartelle `__pycache__` (ignorate da git), lasciate dai test. Python le usa solo se l'hash/mtime della sorgente torna, e `metodo.py` lanciato come script non usa la cache. Non le considero un rischio; la riesecuzione pulita (`rigioco_pulito.sh`) estrae dal commit e non le vede [I].
- Le cartelle `preparatore/` e `A4_raccomandazione/` stanno nel `sys.path` di tutti i metodi e contengono `veri.py`, `prepara.py` e `run.py`. Nessun metodo li importa [V, scansione e lettura].
- **Limiti di questo controllo** [I]:
  - una scansione per espressioni più la lettura a mano non esclude usi offuscati in moduli di terze parti;
  - non dice nulla sui file dei veri presenti nell'ambiente, perché il codice gira nello stesso processo del simulatore (INTERFACCIA 1-quater);
  - per gli usi ingenui della verità conta la riesecuzione pulita (a), che si fa dopo.

## 5. Esito
- Sei metodi conformi su sette; B5 da chiarire (`PREP_SIM`).
- Il driver `campagna.py` è cambiato dopo il congelamento, ma senza effetto sugli esiti.
- Non scatta la regola d'arresto §8 p.6: nessuna violazione trovata.
- Restano da fare, quando il coordinatore li passa: la riesecuzione pulita (a), con `valuta.py repliche` e `valuta.py pulito` sulle 20 repliche per cella principale, e le metriche (c) sui codici anonimi.
