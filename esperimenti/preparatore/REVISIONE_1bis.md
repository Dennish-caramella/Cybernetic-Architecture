# Revisione indipendente del diff — preparatore, fase 1-bis

Revisore: `revisore-metodologico`. Non ho scritto né eseguito il preparatore. Data: 2026-11-29.
Oggetto: solo il diff `git diff 25a4e4a -- esperimenti/preparatore` (binari di `istanza_esempio/` esclusi dalla lettura, ma rigenerati e confrontati) e la voce "2026-11-29, preparatore, dopo la sua revisione" nelle Deviazioni della congiunta.
Letti: `REVISIONE.md` (D1–D8, M1–M12), `esecuzioni/01_fase1bis.txt`, `esecuzioni/registro.txt`, `INTERFACCIA.md` (1-bis), `REPORT.md` (Fase 1-bis), diff di `nuclei_sim.py`, `prepara.py`, `test_prepara.py`, `veri.py`; congiunta §2.4, §2.5, §3.0, §3.6, §5.1–§5.6, Deviazioni; `tesi/DECISIONI.md` 29/11 p.3; `P_popolazione_v4/run.py` (solo `SCALA_ISEE`). **Non letti**: `esperimenti/prereg_pilota/`, le cartelle dei metodi B0–B6.
Marche: [V] verificato in questa sessione; [S] riferito da altri, non verificabile qui; [I] inferenza; [H] scelta; [L] lacuna.

## 0. Cosa ho rieseguito

Copia da `git archive HEAD` nello scratchpad (`…/scratchpad/rev_prep2/tree/`), con i soli ingressi non versionati copiati o collegati in lettura; nessun file del repo sovrascritto. Script miei in `…/scratchpad/rev_prep2/script/` (`attacchi.py`, `metodo_furbo.py`, `passaggio_b4.py`).

- **Esempio** (`prepara.py esempio`, seme finto 12345): `istanza_esempio/` rigenerata **identica** a quella del repo (`diff -r`, tutti i file, compresi `_comp/` e i due `da_atteso.npz`), 54 s [V].
- **Test**: `python3 -I test_prepara.py` → **21 su 21 "passa"**, 43 s; `costo_veto_ms` 0,0284 [V].
- **Conto**: `conto_esecuzioni.csv` e `conto_per_agente.csv` riprodotti **byte per byte**; 90 celle, 28.800 repliche-cella [V].
- **Ingressi**: gli SHA-256 di `INGRESSI` coincidono con i file correnti, tranne un percorso che oggi non esiste più (m6) [V].
- **Popolazioni di scenario** (dalla cache del preparatore): S5 ha ancore identiche alla base (449.956 righe); S9_q05 no (442.101); S5 e S9_q05 hanno le stesse 343.108 righe, con id e ordine della base; `nuclei_ordine_S9_q05` di A2 è allineato e `tbar_S9_q05.npy` ha forma (343.108, 433) [V].
- **Passaggio di tipo B4** (mio, non è B4): 24.085 / 27.173 / 17.656 chiamate a `veto` sulle repliche 0–2, **uguali** a quelle dichiarate; 1,4–2,2 s per replica tra stato, lista, veti e registro, su CPU condivisa; registro 0,97–1,49 MB per corsa [V].
- **Attacchi al simulatore** (veri finti): vedi §1, domanda 1.

## 1. Risposte alle domande

**1. D2 — informazione sui veri oltre il contratto; rigioco.**

Le vie che passavano per l'API pubblica sono chiuse [V, t08, t09, t14 e prove mie]:
- `segnale_deviato` e `devia` solo per i nuclei di `dev`;
- i veti si chiedono solo sui membri registrati da `ammetti`;
- una sola `lista` e una sola `risposte` per giro **dentro una Corsa**;
- γ e δ non sono più argomenti;
- per il placebo e per B6-U le proposte sono controllate.

Il rigioco **è eseguibile** e **rileva un uso ingenuo**. t15 lo prova in un sottoprocesso senza `PREP_VERI`: stesse uscite, chiamata non registrata rifiutata, `veri` non importato [V]. Leggere i veri (con `import veri` o dalla chiusura `_vero`) senza conservarli fa fallire il rigioco: senza veri lo stato è vuoto.

Restano però quattro canali, tutti nel processo del metodo, che ha `PREP_VERI` nell'ambiente [V, `attacchi.py`, `metodo_furbo.py`]:
- (a) `nuclei_sim._vero.__closure__[0].cell_contents`, dopo una chiamata lecita, contiene `z`, `uh`, `om`, `jpref`, `lpref`, `u`, `us`. Anche `import veri` funziona.
- (b) **Più Corse sulla stessa (cella, r, variante).** Ogni nuova Corsa riapre il registro in scrittura: con 3 Corse B6 e 3 `risposte(1, ·)` diverse, il registro finale ha **1 riga**. Il sondaggio ripetuto del flusso (c) passa per l'API pubblica e non lascia traccia.
- (c) **Membri forzati.** Con `c._membri[l] = [i, x]` si compongono gruppi di prova sul veto: il tipo omofilo vero viene indovinato sul **100%** di 300 nuclei. Il **rigioco riproduce lo stesso hash**, perché la manomissione è deterministica e `ammetti` non è registrata.
- (d) **Deposito nel registro.** Un file scritto in `$PREP_REGISTRO/_blob/` durante la corsa con i veri si rilegge nel rigioco: **stesso hash** nelle due modalità [V].

Valutazione.
- (a), (c) e (d) richiedono azioni che `INTERFACCIA.md` già vieta (nomi con `_`, `__closure__`, `veri`). Le trova il controllo del codice del §5.2 p.6 (b), non il rigioco.
- (b) usa solo l'API pubblica. È rilevata dal rigioco solo se non si combina con (d).
- La frase di `INTERFACCIA.md` "un metodo che usasse la verità per vie diverse dall'API … non si riprodurrebbe" è quindi **falsa** per (c) e (d). La deviazione (a) della congiunta fa capire che "PREP_VERI impostato solo nel comando del coordinatore" protegga, ma il codice del metodo gira **nello stesso processo** e lo vede.
- Non è un difetto fatale: il §5.2 p.7 dichiara la separazione procedurale. Ma le correzioni costano poco e vanno fatte prima delle istanze vere (C1).

**2. D1 — |C_i| fra B5 e B6.**

`_considerati` applica max(0, m − K) a B6, B6-placebo e B6-U, che passano tutti dalla stessa funzione. t13 verifica, sulla replica 0 e con le proposte del placebo, |C_i| uguale per tutti i nuclei:
- base: 15 = 15;
- K = 3: 15 = 15;
- K = 10: 15 = 15;
- m′ = 0: 10 = 10;
- m = L: 40 = 40;
- `G2_m0`: B5 5, B6 10 [V].

Per lettura del codice la regola vale anche nelle altre celle, perché |C_i| dipende solo da (m′, m, K) [I].

L'eccezione `G2_m0` è **accettabile**, ma non è "inevitabile" come scrive `01_fase1bis.txt`. La regola $|C^{B6}_i|=\max(K,\ m'+m)$ (i K proposti, poi i migliori per $\hat u$ fino a $m'+m$) darebbe 5 = 5, togliendo però a B6 la ricerca propria in quella cella. È una scelta fra due letture, ed è una cella di sensibilità (R = 200) che non tocca H-K1c. Il contrasto B6–placebo resta pulito: entrambi hanno 10 lotti (m1).

**3. Deviazioni (a)–(g).** Sono letture fedeli, con tre precisazioni:
- **(a)** Lettura fedele del §5.2 p.6 (a): rende eseguibile ciò che il testo chiedeva e non lo indebolisce, perché il §5.2 p.7 ammetteva già "rileva solo se l'esito cambia". Il testo però promette una protezione che non c'è: vedi la domanda 1 e C1.
- **(b)** Fedele a DD-7 (a).
- **(c)** **Incompleta nella congiunta.** `01_fase1bis.txt` (c) dice che nelle celle di popolazione e DD-1 la capacità resta quella dei lotti e κ_T segue T\*. La riga della congiunta dice solo "κ_T calcolato (base 4,8566 invece di 4,86)". Per S5 non cambia nulla (T\* = 171.806 come la base) [V]. Per S9_q05 sì: T\* = 178.906, κ = 5,057 invece di 4,857, Q circa il 4% più basso in una cella di reddito a R = 500 [V, calcolo]. Per DD-1 la lettura coincide con la tabella del §2.4 (6,02; 4,36). M1 è dichiarato solo a metà (C3).
- **(d)** Omofili, $z=\mathrm{std}(0{,}3U-P)$. Fedele. Il "si riduce a U" del §3.0 ignorava i termini in α e λ, che lo stesso §3.0 impone a tutti i tipi di G2. La lettura scelta conserva la forma dell'utilità vera con s costante. Cambia il comportamento degli omofili rispetto a std(U − P), allo stesso modo per tutti i metodi. M2 è risolto.
- **(e)** Parità per istanza, dal conteggio del giro 1. È la lettura letterale di "lo spareggio per quell'istanza" (DECISIONI 29/11 p.3) e M3 è risolto. Però "l'unica decidibile prima della corsa" è esagerato: una regola "lotteria dal giro in cui B6 supera l'1%" si decide durante la corsa senza circolarità. DECISIONI dice anche "il preparatore **e B6** contano". Dato che i conteggi di B6 nei giri 2–3 diventano solo descrittivi, la congiunta dovrebbe dire che è una scelta (m4).
- **(f)** Fedele. t18 mostra che hash e campi decidono allo stesso modo su 7 celle × 11 varianti [V].
- **(g)** Fedele a D5 della congiunta (t20) [V].

Nessuna cambia la sostanza di un'ipotesi primaria.

**4. Conto e tempi.**
- Il conto si riproduce [V].
- I secondi per esecuzione di B0, B1, B2, B3, B5 e B6 sono **[S]**: misure degli agenti riferite dal coordinatore, senza un file sorgente citato nella cartella del preparatore. Non li ho verificati e non ho aperto le cartelle dei metodi [L].
- B2: 16.400 × 9 s = 41,0 h. Il budget di 72 h scatta sopra **15,8 s** di mediana per esecuzione (margine 1,76×). Credibile se i 9 s vengono dalla prova dei tempi del §5.4 (3 repliche di G2 base). Le celle con Q più grande (κ = 2, FAR 2) non sono misurate [I].
- B4: le chiamate a `veto` si riproducono esattamente. Il mio passaggio costa però 1,4–2,2 s per replica contro gli 1,25 s messi in `T_REP`. Con 2,2 s B4 sale a circa 39 h [I], ancora sotto 72 h (soglia: 6,26 s per esecuzione). Il passaggio occupa solo 374–393 posti su 820–837: secondo giro e B4-R aggiungeranno chiamate non misurate [L]. La stima regge con margine, ma resta [I] finché non si misura B4 vero.
- Registro: "≈ 5 GB per B4" conta solo le 4.000 corse delle celle principali. Anche le 12.000 corse deviate di B4 sono in `G2_base` e quindi registrate: circa 16.000 × 1,3 MB ≈ 21 GB [I] (m3).

**5. Popolazioni di scenario.**
- Rigenerate correttamente: la base per la strada di `genera()` è identica al file congelato (t19, contenuto decompresso) [V]; S5 ha le ancore della base; S9_q05 no, e il codice si ferma se manca `tbar_S9_q05` nell'elenco degli ingressi [V].
- Un difetto nuovo nel diff: C2.
- S10, S3 e S2 non sono mai stati generati (lo dichiara il REPORT) [L].

---

## 7. Revisione indipendente del diff

### Stato dei punti della revisione precedente

| Punto | Esito | Prova |
|---|---|---|
| D1 | risolto (eccezione `G2_m0` accettabile, da riformulare: m1) | t13 [V] |
| D2 | risolto in parte: API chiusa, rigioco eseguibile; restano canali nel processo e un registro manomettibile (C1) | t07–t09, t14, t15; `attacchi.py`, `metodo_furbo.py` [V] |
| D3 | risolto: proiezione una volta per replica; 0,03–0,06 ms per chiamata | t16, `passaggio_b4.py` [V] |
| D4 | aperto, rinviato a Dennis (corretto: è una scelta di valore). La cella `G2_ris_votate` è ancora nel conto | `01_fase1bis.txt` §4 [V] |
| D5 | risolto (un percorso di A1 nel frattempo è cambiato: m6) | t17; hash ricalcolati [V] |
| D6 | risolto | t18; conto riprodotto [V] |
| D7 | risolto per base, S5 e S9_q05; nuovo difetto nella cache (C2) | t19; controllo mio [V] |
| D8 | risolto | t10 (tipi 0 e 1 presenti) [V] |
| M1 | dichiarato a metà nella congiunta (C3) | testo [V] |
| M2, M3 | dichiarati (d), (e) | testo [V] |
| M6, M7 | corretti | t20 [V] |
| M8 | corretto in `istanze`; il simulatore non lo controlla (m5) | codice [V] |
| M9 | dichiarato "si salta", ma t04 non salta (m7) | codice [V] |
| M10 | aperto: `G3_veri_astratti.csv` è ancora in `_cache/P_popolazione_v4/out/` | `ls` [V] |

### Difetti gravi

Nessuno nel diff.

### Da correggere prima delle istanze vere

**C1 — Il registro non basta a rilevare un uso deliberato dei veri, e il testo dice il contrario.**

*Prova* (domanda 1) [V]:
- (b): tre Corse B6 sulla stessa replica lasciano una riga di registro;
- (c): membri forzati via `_membri`, tipo omofilo indovinato al 100% su 300 nuclei, e il rigioco dà lo stesso SHA-256;
- (d): un deposito in `_blob/` dà lo stesso SHA-256 nel rigioco;
- `ammetti` non è registrata, quindi i membri di un veto non si ricostruiscono dal registro.

*Correzione* (piccola, senza processo separato):
1. Aprire il file di registro in modo esclusivo, oppure in aggiunta con una riga d'intestazione per ogni Corsa, così che più Corse sulla stessa (cella, r, variante) restino visibili.
2. Registrare `ammetti` e scrivere nel registro la lista dei membri di ogni `veto`, non solo il suo hash.
3. Un controllo del registro, da consegnare al confronto, che verifichi:
   - solo le varianti dell'agente;
   - righe e ordine conformi al contratto del §2.2 (anche "risposte1 → risposte2 → lista", oggi non imposto: m2);
   - i membri di ogni veto ricostruibili dalle `ammetti` precedenti;
   - ogni blob citato da una riga e con nome uguale all'hash del contenuto, nessun altro file.
4. Un registro per agente (`PREP_REGISTRO` distinto). Oggi un agente può aprire una Corsa di un'altra variante e sovrascriverne il registro.
5. Correggere `INTERFACCIA.md` (r. 5) e la deviazione (a): il codice del metodo vede `PREP_VERI`; le difese sono il rigioco (usi ingenui), il controllo del registro e il §5.2 p.6 (b) (usi deliberati). Aggiungere al p.6 (b) l'elenco delle cose da cercare: `_`-attributi di `nuclei_sim` e di `Corsa`, `__closure__`, `veri`, `PREP_VERI`, scritture sotto `PREP_REGISTRO`.

**C2 — La cache delle popolazioni di scenario può saltare il controllo delle ancore.**

*Prova* [V, `prepara.py`, `genera_scenario` e `popolazione`]:
- `genera_scenario` scrive `richiedenti_<pop>.csv.gz` **prima** di confrontare le ancore con la base;
- se il confronto fallisce, `sys.exit` lascia il file su disco;
- alla chiamata successiva `popolazione()` lo trova e non rigenera, quindi non ricontrolla;
- per le popolazioni in `TBAR_BASE` usa allora `tbar_base.npy`. Gli assert di forma e di id passano, perché le righe e gli id sono quelli della base [I, come in S9_q05].

Inoltre i file della cache non sono sotto `INGRESSI`.

*Correzione.*
- Scrivere in un file temporaneo e rinominarlo solo dopo il controllo.
- Registrare lo SHA-256 di ogni popolazione generata (in `INGRESSI` o nel manifest) e controllarlo alla lettura.

**C3 — La deviazione (c) nella congiunta non dichiara M1.**

*Prova* [V]:
- `01_fase1bis.txt` (c) contiene la frase sulle celle di popolazione; la riga della congiunta no.
- Effetto calcolato su S9_q05: κ 5,057 invece di 4,857.

*Correzione.* Una riga nelle Deviazioni con il testo completo della (c) di `01_fase1bis.txt`.

### Minori

- **m1 (D1).** In `01_fase1bis.txt` e nel REPORT, sostituire "eccezione inevitabile" con "scelta". Nel report del confronto, segnare il contrasto B6–B5 in `G2_m0` come confuso dalla dimensione di $C_i$ (10 contro 5). In alternativa, adottare $|C^{B6}_i|=\max(K,m'+m)$.
- **m2.** L'ordine del contratto B6 (`risposte1` → `risposte2` → `lista`) non è imposto: `lista(K)` si può chiamare prima dei giri, e una sola volta. Le proposte non sono controllate contro i lotti ripetuti nella stessa riga. Vanno imposti, o almeno controllati dal registro (C1.3).
- **m3.** Registro di B4 circa 21 GB invece di 5 GB, perché registra anche le corse deviate di `G2_base` [I]. Le deviazioni non sono nel rigioco del §5.2 p.6 (a): si possono escludere dal registro obbligatorio, oppure si dichiara lo spazio. Nelle celle non principali (spinte, reddito) non c'è registro, quindi né rigioco né traccia di più Corse. È coerente con il §5.2 p.6 (a), ma va scritto come limite.
- **m4 (e).** Togliere "l'unica decidibile prima della corsa" e dire che la scelta rende descrittivi i conteggi di B6 nei giri 2–3, che DECISIONI p.3 nomina.
- **m5 (M8).** `nuclei_sim` non controlla né `seme_vero` né che i veri corrispondano all'istanza (`V["id"][riga] == nucleo_id`). Con un `PREP_VERI` sbagliato il simulatore risponde in silenzio. Basta un assert in `_motore`.
- **m6 (D5).** `A1_multicriterio/tabelle/percentile_per_bacino.csv` non c'è più in HEAD né nel working tree: lo stesso file, con lo stesso SHA-256 (5c08b082…), sta in `tabelle/primo_tempo/` [V]. Oggi `prepara.py` e i test si fermano nel repo. È un arresto sicuro, ma "21/21" vale solo al commit 2604c71. Da sistemare con l'elenco definitivo degli ingressi (A1 secondo tempo).
- **m7 (M9).** t04 non salta sulle istanze vere: con i veri veri fallisce. Va aggiunto il salto (per esempio se `seme_vero`).
- **m8.** `INTERFACCIA.md` §3 dice ancora `.parquet` e "[L] pyarrow non è installato". Il formato `.csv.gz` è già deciso (Deviazioni 29/11): va allineato.
- **m9.** `netto_eq` con la scala ISEE della Base P (dimensione ≥ 5 → 2,85) [H, accettato dal coordinatore]. La scala cambia i ranghi di $E(\mu)$: conviene riportare $E$ anche con la scala OCSE modificata, come sensibilità descrittiva.
- **m10.** I tempi per esecuzione [S] vanno citati con il file sorgente (agente, data, repliche, mediana o media), come chiede la regola del §5.4.

### Esito proposto: **passa con correzioni**

I tre difetti gravi della fase 1 sono risolti (D1, D3) o ridotti a un rischio procedurale dichiarato (D2). L'esempio, i test e il conto si riproducono byte per byte. Le deviazioni (a)–(g) sono letture fedeli: nessuna cambia la sostanza di un'ipotesi primaria.

Prima di costruire istanze vere servono:
- C1 (registro manomettibile e testo che promette troppo);
- C2 (cache che salta un controllo);
- C3 (deviazione incompleta).

Sono piccole correzioni di codice e di testo, verificabili dal coordinatore con un test ciascuna. Non serve un'altra revisione completa.

Restano bloccanti, a prescindere da questa revisione:
- D4 (Dennis);
- A1 secondo tempo e A2 accettati;
- `tbar` e `nuclei_ordine` di S9 e S2 in `INGRESSI`;
- `G3_veri_astratti.csv` fuori dal repo.

*Non verificato:*
- seme vero;
- S10, S3 e S2 per la strada di `genera()`;
- tempi reali di B2, B4 e B6 sui metodi veri;
- il comportamento del rigioco su 20 repliche × tutte le varianti.
