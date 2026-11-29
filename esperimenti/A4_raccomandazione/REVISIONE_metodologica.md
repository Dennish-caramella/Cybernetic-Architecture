# A4: revisione metodologica indipendente (ticket #24)

Revisore: `revisore-metodologico`. Non ho eseguito la prova e non ne difendo i risultati. Revisione del 2026-11-28/29.
Marche: [V] verificato in questa sessione (file aperto, comando rieseguito); [I] inferenza; [H] ipotesi o parametro; [L] lacuna. Termini: `CONTEXT.md`.

**Letto** [V]: `esecuzioni/00_preregistrazione.txt`, `registro.txt`, `log/run.log`, `a4.py`, `run.py`, `README.md`, `tabelle/A4_esito.json`, `REPORT.md`; la congiunta (§1.4, §3.0, §3.8–3.9, §5.1–5.3, Deviazioni in coda); `P_popolazione_v4/run.py` (righe 1–30 e 482–520: `generatori()`); `tesi/DECISIONI.md` (28/11, A4); `tesi/CONFRONTO_APPROCCI_ALLOCAZIONE.md` (§2 e §3); nota 08 (solo D1–D11). Ho letto anche la cartella di debug dell'esecutore nello scratchpad (`a4smoke/`: `smoke.py`, `a4.py`, `tabelle/A4_esito.json`) per controllare la riga 3 del registro.
**Non letto** [V]: `esperimenti/prereg_pilota/`, `esperimenti/_cache/`. Il seme segreto S non l'ho cercato. Tutti i miei calcoli usano solo i 50 lotti sintetici del seme pubblico 20261122, oppure dati finti con semi miei (777, 4242, 5).

---

## Esito proposto: **ferma prima di B6: decide Dennis** (non serve ripetere A4)

- **Il codice passa.** La riesecuzione completa riproduce `A4_esito.json` bit a bit (tempi esclusi). La cronologia rispetta la pre-registrazione. I gruppi I, S e C sono corretti anche nei miei controlli indipendenti, compreso il ramo delle penalità con criteri diversi per nucleo.
- **Il gruppo V non dimostra quello che il REPORT dice (G1, grave).** Il confronto è con il caso (g = 0). Una raccomandazione **non personale** supera V1–V3: stessi pesi per tutti, cioè la media dei pesi dichiarati, praticamente uniforme. Con K = 5, sulla cella che decide H-K1c (G2) e su S03 fa **meglio di A4**. Dopo i due giri di feedback, A4 su G2 arriva appena al livello del controllo non personale senza feedback.
- **Regola di arresto** (PROTOCOLLO; prereg A4 §6): un difetto grave ferma B6 finché decide Dennis. Non chiedo di rifare A4, ma di correggere la lettura (§5 del REPORT) e di prendere una decisione sul controllo, prima che B6 parta.

---

## 1. Riproduzione

| Controllo | Esito |
|---|---|
| Esecuzione completa ripetuta (copia di `a4.py` e `run.py` nello scratchpad, solo il percorso di P4 reso assoluto; 2.627 s) | 19 test su 19 passano. `A4_esito.json` è **identico** a quello committato, campo per campo, salvo `secondi` (2.627 contro 2.631) e il tempo a 8.000 × 40 (0,222 contro 0,171 s). Gli hash dei quattro insiemi proposti coincidono [V]. |
| Riproducibilità fra due esecuzioni separate | Verificata: due processi distinti, a ~4 ore di distanza, stessa macchina e stesse versioni (Python 3.13.18, numpy 2.5.3, pandas 3.0.5) [V]. Su un'altra macchina o con altre versioni: non verificata [L]. Chiude il punto lasciato aperto dal REPORT §6 e la deviazione D4. |
| `A4_esito.json` committato | SHA-256 `e8e377d9…` = quello citato nel REPORT [V]. |
| Pre-registrazione | SHA-256 `5d7e658d…` = registro riga 1 = versione nel commit f2ad5bf [V]. |
| I5, a mano con un mio script | (0,23446192; 0,19138452 ×4); in blocco (0,3; 0,15; 0,15; 0,2; 0,2) [V]. |
| V, con uno script indipendente su tutti i 343.108 nuclei | g(K=5): S01 0,9721; S03 0,8707; dich2 0,4602; K = 3 e K = 10 uguali al JSON [V]. |
| Numeri del REPORT confrontati con JSON e log (S3, F, recupero, comprensibilità, teach-back, Jaccard, G2 per tipo) | Coincidono [V]. "2.631 s" (REPORT) e "1.934 s alla fine dei test F" (registro) sono entrambi corretti: sono due punti diversi dell'esecuzione [V]. |

## 2. Pre-registrazione e cronologia (punto 1)

Ricostruita da git, dai tempi dei file e dalla cartella di debug [V]:

| Ora (Z, 28/11) | Fatto |
|---|---|
| 19:51:39 | ultima modifica della pre-registrazione |
| 19:52:18 | commit f2ad5bf: pre-registrazione, Deviazioni della congiunta, DECISIONI |
| 19:53:43 | primo commit di `a4.py` (61f2503, dentro un commit di A1) |
| 19:54:37 | ultima modifica di `run.py` (poi identico in 12d848f e in HEAD) |
| 19:54:57 → 19:55:14 | debug (`a4smoke/smoke.py`): primi 3.000 nuclei, `a4.py` **identico** a 61f2503; 19/19 passano; esiti visti |
| 19:55:21 | correzione di `a4.py`: il diff 61f2503 → 12d848f tocca **solo** la riga `punti` (NaN → inf) |
| 19:55:24 | avvio dell'esecuzione completa |
| 19:56:32 | commit 12d848f di `run.py` e del `a4.py` corretto |
| 20:39:15 | `A4_esito.json` scritto |

Valutazione:
- **Prima di ogni esecuzione c'era il commit della pre-registrazione: sì** [V].
- **Il debug ha visto gli esiti: sì.** Ma soglie e test non cambiano dopo il debug, perché l'hash della pre-registrazione non cambia [V]. L'unica correzione riguarda `punti`, un campo che in `run.py` entra solo nei descrittivi, filtrati con `isfinite` [V, run.py r. 71 e 87]. Quindi il debug non ha potuto orientare nessun test [I].
- **Le regole sono applicate come scritte**, con quattro scostamenti piccoli:
  - I1 è fatto nello stesso processo, non con "due esecuzioni" (D4);
  - C2 toglie tutti i 50 lotti uno per volta, invece di un lotto estratto dal flusso [2]: è più severo, ma non è dichiarato (M4);
  - il codice dell'esecuzione completa è stato committato 68 s dopo l'avvio (M8);
  - S2 non controlla il lotto che esce (M3).

## 3. Correttezza di `a4.py` (punto 3)

Letto riga per riga [V]. Ho poi controllato le formule con un mio script su dati finti più vicini all'uso in B6: 2.000 nuclei × 40 lotti, criteri 0 e 1 diversi per nucleo, tempi tra 5 e 120 min, costi in due classi (nuovo e recupero), penalità non nulle (`criteri01`).
- **Utilità.** Coincide con la forma del §3.0, con α̂ = λ̂ = 1: errore massimo 8,9e-16 [V].
- **Proiezione e spareggio.** Corretti. `argsort` stabile su −û: a parità vince l'indice minore [V].
- **Teach-back.** La formula $t^*_j=\min_{A>B} d_0/(A-B)$ è corretta, perché $d(t)=d_0+t(B-A)$, con le penalità dentro $d_0$ e costanti in t [V, algebra]. I punti valgono $100\,t^*(1-w_j)$ [V]. Con le penalità, su 9.677 casi finiti:
  - in nessun caso l'insieme cambia prima di $t^*$;
  - in 16 casi non cambia dopo $t^*$, in 181 casi non entra il lotto dichiarato, in 274 casi esce un lotto diverso da quello dichiarato.

  **Tutti i 181 casi** in cui non entra il lotto dichiarato hanno j = 1 e $t^*=1$, con parità esatte al confine [V]. Con tutto il peso sulla sostenibilità, $x_1$ prende un solo valore per classe di costo e $p_{tempo}=0$ sotto i 45 min, quindi molti lotti sono pari e decide l'indice (M1). Con j = 1 ci sono anche 3 casi con $t^*=\infty$ in cui l'insieme cambia a t = 1. Per j = 0, 2, 3, 4 nessun errore sul lotto che entra [V]. Il conteggio dei 16 e dei 274 casi non l'ho scomposto per criterio [L]; presumo [I] che dipendano anch'essi dalle parità a t = 1.
- **Certificato.** Il teorema regge ($\Delta w\cdot(x_p-x_e)\le\lVert\Delta w\rVert_1$ con x in [0,1]). Anche con criteri per nucleo e penalità: 797 casi sotto il gap, 0 violazioni [V].
- **Aggiornamento in blocco.** Coincide con il §5.1 nel caso I5b [V]. Però `aggiorna` **non proietta** w in ingresso, a differenza di `proponi` e `teach_back`. Con un segnale grezzo negativo il risultato cambia: (0,4698; 0; 0,1868; 0,217; 0,1264) contro (0,4715; 0,0032; 0,1781; 0,2193; 0,1279) [V] (D3).
- **Casi limite.**
  - Con B = 0, $p_{costo}=\infty$.
  - Con $\bar t$ = NaN, û = NaN e il lotto sparisce in silenzio in fondo all'ordinamento [V] (M2).
  - Nella Base P il budget minimo è 0,01 €: è positivo, ma porta $p_{costo}$ fino a 4,87e4 [V].
- **Coerenza con B6.** Le cinque funzioni bastano per il §5.1: K(1) → risposte → `aggiorna` → K(2) → … → K(3). B6 deve:
  - costruire X (n, L, 5) e P (n, L, 2) con `criteri01` e con A1/A2/A3;
  - passare a `aggiorna` i pesi già proiettati (D3);
  - non chiedere a `teach_back` un insieme diverso dai primi K di `u`, perché la funzione ricalcola gli esclusi da `u` [V].

  Nessuna verità e nessuna lettura di file in `a4.py` [V].

## 4. Severità dei test (punto 4)

**Veri per costruzione: sono controlli di codice, non prove** [V salvo dove indicato].
- **C5**: $U1=W1\cdot X_l$ alla riga 487 di `generatori()`, quindi A4 con W1 dà i primi K veri per identità.
- **C3 e C4**: con utilità lineare e pesi non negativi seguono dall'algebra [I].
- **S1**: è un'identità contabile.
- **S3**: è il teorema del certificato. Lo 0 di violazioni dice che il codice rispetta il teorema, nient'altro.
- **F2**: la tolleranza è +0,02 di $\bar r_K$, circa 1 posizione su 50. L'osservato è +0,00003, quasi 700 volte più piccolo.

**Il test che ha davvero potere è S2**, e lo ha superato senza eccezioni sui sintetici. Sui sintetici però non ci sono parità, che sui lotti reali esisteranno (M1).

**Il gruppo V è troppo debole** (base di G1). Il riferimento è il caso (g = 0). Sui 50 lotti sintetici, che sono uguali per tutti i nuclei, alcuni lotti sono buoni per quasi tutti: la somma dei criteri dei primi cinque va da 3,56 a 4,61, contro una mediana di 2,53 [V]. Un controllo che ignora i segnali passa V1–V3 [V, mio script, tutti i nuclei]:

| g (K = 5) | A4 | Non personale (media dei pesi dichiarati ≈ 0,2 ciascuno) | A4 − non personale, appaiato [IC 95%] |
|---|---|---|---|
| G1 W1 | 1,000 | 0,931 | +0,069 [0,069; 0,070] |
| G3 S01 | 0,972 | 0,923 | +0,050 [0,049; 0,050] |
| G3 S03 | 0,871 | 0,923 | **−0,052** [−0,053; −0,051] |
| G2 dich2 | 0,460 | 0,531 | **−0,071** [−0,072; −0,070] |

Altri risultati sullo stesso controllo [V]:
- Con K = 3 e K = 10, S03 resta sotto il controllo (−0,046; −0,019). G2 è sotto con K = 3 (−0,007) e sopra con K = 10 (+0,038).
- G2 per tipo, A4 contro non personale:
  - lessicografici 0,657 / 0,792;
  - omofili 0,186 / 0,113;
  - polarizzati −0,120 / 0,071;
  - soglia 0,827 / 0,968;
  - rumore 0,749 / 0,709.
- Anche pesi casuali Dirichlet(1), indipendenti dal nucleo, danno g = 0,80 su G3.
- **Dopo il feedback**, dai `r_giri` del JSON: dich2 passa da 0,460 a 0,509 e poi a 0,5325, quindi solo dopo due giri raggiunge il non personale senza feedback (0,531). S03 passa da 0,871 a 0,903 e poi a 0,914, ancora sotto 0,923.

**La variabilità fra insiemi di lotti è molto più grande degli IC.** Cinque insiemi di 50 lotti uniformi (il primo è quello di A4, gli altri sono miei con seme 4242), solo G3, perché ha verità lineare [V]:
- g(S03) va da 0,784 a 0,871;
- il controllo non personale batte S03 in 4 insiemi su 5 (nel quinto 0,819 contro 0,822);
- S01 batte sempre il controllo.

Gli IC del REPORT hanno una semiampiezza di circa 0,0005 e non dicono niente di questa variabilità (D6).

## 5. Quanto pesano i limiti per H-K1c e H-K4a (punto 5)

| Limite | H-K1c (B6 contro B5; decide solo G2, base e S5) | H-K4a (validità di $I_{\mathrm{exc}}$; G2 base) |
|---|---|---|
| Un solo insieme di 50 lotti sintetici, criteri uguali per tutti | **Alto.** Nel confronto $x_0$ e $x_1$ dipendono dal nucleo (ancore, budget) e la personalizzazione passa anche dai criteri, quindi il risultato di G1 potrebbe ridursi o rovesciarsi [I]. Oggi non sappiamo se le proposte di A4 su G2 reali battono un controllo non personale [L]. | Medio [I]. La qualità delle proposte sposta $\hat\gamma(0)$, $\hat p_{\mathrm{ott}}$ e la dimensione di Ω, quindi la potenza; lo stimatore corretto è pensato per assorbirla. |
| α̂ = λ̂ = 1 | In G2 la verità usa proprio α = λ = 1 (§3.0) [V]: il ramo delle penalità di A4 è **esatto** nella cella che decide (D1). Nella Base P, a $c^*$ q50 tarata sul nuovo, il 39,8% dei non studenti ha c > B e il 12,3% ha $p_{costo}>1$ (penalità più grande dell'intero intervallo dei criteri pesati) [V, calcolo sulla Base P]. Per questi nuclei la proposta è guidata dalla penalità, un ramo mai esercitato da V e F [I]. | Basso [I]. |
| Polarizzati (≈ 20% di G2 [V]; g = −0,12) | Medio-basso [I]. In B6, $C_i$ ha 5 proposte al posto di 5 lotti casuali (§5.3). Per i polarizzati le proposte valgono meno del caso, ma il filtro dell'autovalutazione ($\sigma_{self}=0{,}3$) le scarta in parte. | Basso [I]. |
| Feedback che peggiora con β basso | Basso [I]. Si vede solo con S01 e W1 (+0,0007; +0,0056). Su G2 il feedback migliora anche con β = 1 (−0,022) [V, JSON], e H-K1c si decide a β = 5. | Basso [I]. |
| 35% di proposte fragili (gap < 0,01) | Basso per il rango [I]: il certificato è conservativo; Jaccard 0,96 con s = 0,01. | Basso per la misura [I]: le corse con γ e con γ = 0 usano gli stessi numeri casuali. **Alto per la governance**: K(1) e K(3) si sovrappongono solo per l'87% su dich2 [V], quindi il nucleo vede cambiare la proposta. |
| Controllo debole del gruppo V (G1) | **Alto.** Il CONFRONTO dice che "se B6 non batte B5 la raccomandazione si toglie" [V]. Sui sintetici, però, una proposta non personale farebbe meglio di A4 su G2. Se B6 batte B5, il confronto non saprà dire se il merito è della personalizzazione o del solo fatto di mostrare lotti buoni per tutti, perché il placebo è casuale (§3.8) [I]. | Basso. |

## 6. A4 avvantaggia B6 per costruzione? (punto 6)

**Fughe di informazione: nessuna** [V]. `a4.py` non vede verità né file, i test usano solo il seme pubblico e la cronologia è pulita. I vantaggi di costruzione sono tre, e solo il primo è dichiarato:
1. **G1.** Segnali = pesi veri, verità lineare, feedback logistico come il simulatore. Dichiarato nella congiunta (§1.4, H-K1c): G1 non decide.
2. **G3.** La verità è lineare negli stessi $\tilde x$ di A4; manca solo α, λ [V]. Le proposte sono buone quanto il rumore dei segnali lo permette, e nessuna mis-specificazione di forma è messa alla prova.
3. **G2: le penalità sono esatte** (D1). α̂ = λ̂ = 1 è stato scelto citando il valore del generatore di G2 (pre-registrazione A4 §2.2 [V]). B2 e B3 invece usano $\hat u=\bar w\cdot\tilde x$ senza penalità (§5.1 [V]). Una parte del vantaggio di B6 su B2 in G2 (H-K1a, primaria) può quindi venire dal canale delle penalità, non dalla scelta dei nuclei. L'entità non la conosco [L]; è probabilmente contenuta, perché le liste di B6 vengono dall'autovalutazione [I].

In senso opposto, G1 di questa revisione mostra che, sui sintetici, A4 **non** dà a B6 il vantaggio che ci si aspetterebbe dalla personalizzazione su G2.

## 7. Difetti

### Gravi
- **G1. Il gruppo V non ha un controllo non personale, e con quel controllo A4 perde su G2 e su S03.**
  - Prova: tabella del §4, appaiata su 343.108 nuclei e replicata su 5 insiemi di lotti per G3. Su G2, A4 sta a −0,071 [−0,072; −0,070] con K = 5. Dopo due giri di feedback arriva appena al controllo senza feedback.
  - Perché è grave: il REPORT §5 legge V come validità delle proposte ("la qualità segue quella del segnale") e B6 parte su questa base. È lo stesso errore di riferimento già visto in `06_riesame_spatial_milano_lab.md` §3.1: un risultato contro un riferimento troppo facile.
  - Correzione: aggiungere ad A4 il controllo non personale (K ∈ {3; 5; 10}, più insiemi di lotti), dichiarato **esplorativo e post hoc**; riscrivere il §5 del REPORT; Dennis decide, prima di B6 e come deviazione prima degli esiti, se aggiungere una variante descrittiva "B6 con proposte non personali" accanto al placebo.

### Da correggere prima di B6
- **D1. α̂ = λ̂ = 1 coincide con la verità di G2 e B2 non ha penalità.** Questo crea un canale di vantaggio per B6 in H-K1a.
  - Prova: §3.0, §5.1 e pre-registrazione A4 §2.2 [V].
  - Correzione: Dennis conferma α̂ = λ̂ = 1 sapendolo; il confronto riporta, come descrittivo, la qualità delle proposte di A4 con α̂ = λ̂ = 0.
- **D2. Il ramo delle penalità e i criteri per nucleo sono provati solo su 2 lotti a mano, eppure guideranno la proposta per circa il 12% dei non studenti** (39,8% con c > B, 12,3% con $p_{costo}>1$).
  - Prova: §5 [V].
  - Correzione: ripetere S1–S3 e C1–C4 su dati finti con X per nucleo e penalità (come nel §3 di questa revisione), riportati come esplorativi nel REPORT.
- **D3. `aggiorna` non proietta i segnali in ingresso.**
  - Prova: §3, esempio con S grezzo [V].
  - Correzione: `w = proietta(w)` in testa ad `aggiorna` (nessun esito di `run.py` cambia, perché passa già pesi proiettati), a registro; oppure una riga nel README per B6.
- **D4. I1 è stato eseguito nello stesso processo, non con "due esecuzioni"; la deviazione non è dichiarata.**
  - Prova: run.py r. 64 [V].
  - Correzione: annotarla nel REPORT. La riproduzione bit a bit del §1 di questa revisione chiude il test.
- **D5. Le cinque scelte [H] vincolanti per B6 le ha accettate il coordinatore, non Dennis.**
  - Prova: DECISIONI 28/11; registro riga 2 [V].
  - Correzione: conferma di Dennis insieme alla decisione su G1.
- **D6. Gli IC sono condizionati a un solo insieme di lotti e sono larghi circa 0,001, mentre g cambia di circa 0,09 fra insiemi.**
  - Prova: §4 [V].
  - Correzione: nel REPORT §4–6 riportare la variabilità fra insiemi di lotti per G1 e G3 e non presentare gli IC come incertezza su A4.

### Minori
- **M1. Teach-back con parità esatte a t* = 1**: il lotto dichiarato non entra per lo spareggio. Correzione: marcare "parità" quando $t^*=1$ o quando due coppie incrociano entro 1e-9.
- **M2. NaN in $\bar t$ o B = 0**: il lotto sparisce in silenzio o riceve −∞. Correzione: `assert np.isfinite(X).all() and np.isfinite(P).all()` in `proponi`.
- **M3. S2 non controlla il lotto che esce.** Correzione: aggiungere il confronto con `esce` (una riga).
- **M4. C2 è fatto su tutti i lotti anziché su uno estratto dal flusso [2].** Correzione: una nota nel REPORT.
- **M5. REPORT §6: "errore residuo ≈ 0,32 dovuto alla proiezione sul simplesso" non è dimostrato.** Correzione: togliere la causa o marcarla [H].
- **M6. C3, C4, C5, S1 e S3 sono veri per costruzione; la soglia di F2 è lasca di circa 700 volte.** Correzione: dirlo nel REPORT §5 (sono controlli di codice).
- **M7. Il codice dell'esecuzione completa è stato committato dopo l'avvio.** L'identità è verificata con diff e tempi dei file. Correzione: d'ora in poi committare il codice prima di avviare.
- **M8. Il tempo a 8.000 × 40 è misurato con P = 0.** Correzione: nessuna, è trascurabile.

## 8. Cosa non ho verificato
- Controllo non personale su G2 con **altri** insiemi di lotti: serve ricostruire `kd`, `xs` e `thr` [L]. La variabilità fra insiemi l'ho misurata solo su G1 e G3.
- Frequenza delle parità sulle istanze reali [L]. Sui segnali, le parità possibili solo per verde e densità condivisi nel NIL toccano lo 0,13% di dich2 e l'1,8% di S03 [V]: è un minimo, non una stima.
- Regola per gli studenti (DD-2), ingressi di A1/A2/A3 e codice di B6, che non esiste ancora.
- Riproducibilità su un'altra macchina o con altre versioni delle librerie.
- La comprensibilità con persone (F2) e la revisione di governance ed etica, che spetta al `revisore-governance-etica`.
- Se gli scostamenti di S2 con penalità per j ≠ 1, cioè i 16 casi "non cambia dopo" e i 274 "esce sbagliato", dipendono tutti dalle parità a t = 1. Il conteggio l'ho scomposto per criterio solo per il lotto che entra [L].

Script del revisore, fuori dal repo e non versionati, nello scratchpad della sessione: `rev_a4_metod/chk.py`, `chk2.py`, `severita.py`, `severita2.py`, `altri_lotti.py`, `zeri.py`. La riesecuzione completa è in `rip/`.
