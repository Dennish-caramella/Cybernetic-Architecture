# A4 — Revisione indipendente: governance, diritto, etica (ticket #24)

Revisore: `revisore-governance-etica`, che **non ha eseguito** la prova. Data: 2026-11-28 (dopo le 23:30Z).
Contributo alla §7 del `REPORT.md`, accanto alla revisione del `revisore-metodologico`.
Marche: [V] verificato in questa sessione (file aperto o testo letto, con URL e data); [S] fonte secondaria, oppure testo normativo letto su un sito non ufficiale; [I] inferenza; [H] ipotesi o parametro scelto; [L] lacuna, da verificare (per le norme: con un giurista). Termini: `CONTEXT.md`.

**Letti in sessione [V]:** `esperimenti/PROTOCOLLO_LABORATORIO.md`; `CONTEXT.md`; `esperimenti/A4_raccomandazione/` (`README.md`, `REPORT.md`, `a4.py`, `esecuzioni/00_preregistrazione.txt`, `esecuzioni/registro.txt`, `tabelle/A4_esito.json`; di `run.py` solo le righe trovate con grep su `categoria`, `tipo2`, `strat2` e `ragione`); `esperimenti/prereg/00_preregistrazione_congiunta.md` (§1, §3.0, §3.7–3.9, §3.12, §5.1–5.3, §5.7, §6–§10, Deviazioni); `tesi/CONFRONTO_APPROCCI_ALLOCAZIONE.md` (tutto); `tesi/DECISIONI.md` (10/11 e voci del 28/11); nota `09_critica_potere_governance.md` (§1 D1–D4 e D8, §2.1–2.3).
**Non letti:** `esperimenti/prereg_pilota/` e il seme S, per regola. Il ticket #24 su GitHub non l'ho aperto: uso la domanda riportata nella pre-registrazione di A4.

**Testi normativi.** EUR-Lex ha risposto con una verifica anti-bot (HTTP 202, `x-amzn-waf-action: challenge`, 28/11/2026) e non l'ho aggirata. Ho letto il testo **inglese** su due siti non ufficiali che lo riproducono, quindi le citazioni qui sotto sono [S]:
- GDPR: https://gdpr-info.eu/art-22-gdpr/ e https://gdpr-info.eu/art-4-gdpr/ (28/11/2026);
- AI Act: https://artificialintelligenceact.eu/ (Allegato III, considerando 58, artt. 2, 5, 6, 50, 86; 28/11/2026). Il sito mostra un testo consolidato: l'art. 2 contiene rinvii a un "Article 4a" che il testo originale del 2024 non aveva, quindi forse include le modifiche del Digital Omnibus [I]. Numerazione e date vanno controllate sulla GU.

Non ho letto il testo dei seguenti, che restano [L]: GDPR artt. 9, 13, 15, 35, 89; L. 132/2025; Carta dei diritti fondamentali UE art. 21; direttiva 2000/43/CE. L'unico sistema di raccomandazione esaminato è `a4.py`: il codice di B6 non esiste ancora.

---

## Esito proposto: **passa con correzioni** (solo verso B6 in simulazione) · **ferma** per qualsiasi uso con persone

- **Verso B6 (simulazione).** Non trovo difetti gravi che invalidino i 19 test. Sono test di coerenza interna, e su questo sono solidi [V, `A4_esito.json`]. A4 rispetta due vincoli della costituzione minima:
  - nessun nucleo abitativo riceve un punteggio di priorità: `proponi` usa solo i pesi del nucleo, i criteri e le penalità, mai dati di altri nuclei né la categoria [V, `a4.py`];
  - il feedback tocca solo i pesi personali, cioè il livello Preferenze [V, `aggiorna`; CONFRONTO §2 punto 4].
- **Le correzioni D1–D3 vanno fatte prima che parta B6.** Le altre si possono fare durante B6 o nel confronto.
- **Verso persone (F2) o un ente.** Ferma. A4 non è pronto: mancano misure dell'effetto della spiegazione, garanzie sui diritti del nucleo e una qualificazione giuridica (vedi "Raccomandazioni per F2"). "Passa" vale solo per le proprietà interne, non per la legittimità della proposta.

---

## Difetti gravi (G)
Nessuno per il passaggio a B6 in simulazione.

Due punti diventerebbero gravi per qualsiasi uso con persone: D4 (proposte decise dallo spareggio o sotto la risoluzione del voto) e D7 (la persuasione della spiegazione non si misura). Li segnalo come **condizioni bloccanti per F2**.

## Difetti (D)

**D1. Un parametro del livello Preferenze è fissato dal progettista, e non da Dennis (α̂ = λ̂ = 1).**
- Il peso degli sforamenti di tempo e di costo è una preferenza del nucleo: quanto tollera un'ora in più o 100 € in più.
- A4 lo fissa uguale per tutti [V, pre-registrazione §2.2]. È un'interpretazione del coordinatore, "non di Dennis", vincolante per B6 [V, `DECISIONI.md` 28/11; congiunta, Deviazioni].
- Nella costituzione minima della nota 09 le Preferenze appartengono solo al nucleo ("nessun altro") [V, nota 09 §2.1].
- Non è un dettaglio tecnico. Decide quanto pesa nella proposta l'essere fuori budget, e quindi tocca soprattutto la fascia grigia [I].
- Sui lotti sintetici le penalità valgono 0, quindi l'effetto **non è stato misurato** [V, REPORT §6].
- *Correzione:* Dennis ratifica i cinque dettagli prima di B6, e in particolare α̂ = λ̂ = 1 e lo spareggio. Nel REPORT α̂ e λ̂ si scrivono come "regola del sistema [H]", non come pesi del nucleo.

**D2. Lo spareggio all'indice più basso: chi ordina l'elenco sceglie il lotto in caso di parità.**
- Sui sintetici le parità esatte sono 0 [V, JSON `parita_esatte_gap0`].
- Sui lotti reali i criteri 2 (verde) e 4 (densità) sono ranghi percentili **del NIL** [V, congiunta §3.0]. Lotti dello stesso NIL hanno quindi lo stesso x̃₂ e x̃₄, e le parità diventano plausibili [I].
- Con lo spareggio deterministico, chi ordina i lotti nell'istanza (il preparatore) decide in modo sistematico, sempre a favore degli stessi lotti [I].
- *Correzione:* in B6 contare le parità esatte e quasi esatte (|Δû| < 1e-6) sull'istanza reale. Se non sono trascurabili, si decide con Dennis tra due vie: spareggio con lotteria pubblica (seme dichiarato), oppure mostrare tutti i lotti in parità.

**D3. La quota del 35% di proposte fragili è letta come un fatto, ma dipende dal certificato, che è conservativo.**
- Il certificato garantisce l'invarianza **solo** per ‖Δw‖₁ < gap. È una condizione sufficiente, non necessaria [V, pre-registrazione §2.4 c].
- Gap < 0,01 vuol dire che la garanzia copre meno di 0,5 punti su 100, cioè meno della risoluzione del voto a 100 punti [I, calcolo: 1 punto spostato = 0,02 in ℓ₁].
- Il teach-back lungo le direzioni e_j dà invece una mediana di 9,1 punti [V, REPORT §4]. La sensibilità vera sta tra i due valori e non è nota: il teach-back esplora solo 5 direzioni [I].
- *Correzione:* nel REPORT scrivere "35% con garanzia inferiore a mezzo punto", non "proposte fragili". Calcolare anche il raggio esatto sul simplesso, almeno come analisi esplorativa: per ogni coppia (p, e), 2·d₀ / (max_j D_j − min_j D_j) con D = x_p − x_e [I, da far controllare al revisore metodologico].

**D4. Le proposte fragili hanno obblighi di trasparenza verso il nucleo (condizione bloccante per F2).**
- Per un nucleo con gap quasi nullo, il K-esimo lotto proposto e il (K+1)-esimo escluso sono equivalenti entro l'errore del suo stesso voto. La scelta tra i due la fa il modello, non il nucleo [I].
- Presentare "i 5 migliori" senza dirlo è un'affermazione di precisione falsa. È la forma più semplice di potere d'agenda nascosto (nota 09, D1) [I].
- Base normativa da verificare [L]:
  - GDPR art. 13, par. 2, lett. f, e art. 15, par. 1, lett. h ("informazioni significative sulla logica utilizzata", testo non letto);
  - se il sistema rientra nell'Allegato III, AI Act art. 86, par. 1. Il diritto vi è formulato come "clear and meaningful explanations of the role of the AI system in the decision-making procedure" [S, testo inglese letto]. Riguarda però solo le decisioni del *deployer* basate su un sistema ad alto rischio.
- *Correzione per F2:* per ogni proposta mostrare:
  - (a) i lotti "quasi proposti" che stanno entro una soglia dal K-esimo;
  - (b) il certificato in parole ("basta spostare meno di mezzo punto per cambiare il quinto lotto");
  - (c) l'elenco completo, sempre consultabile.

**D5. I nuclei polarizzati stanno sotto il caso (g = −0,120 [−0,122; −0,118]): un tipo di preferenza è servito peggio che dal caso.**
- I polarizzati hanno un punto ideale sulla densità [V, congiunta §3.0: −|x̃₄ − x_s|]. Il modello lineare di A4 non li può rappresentare per costruzione [V, REPORT §6].
- Per loro la raccomandazione fa danno rispetto a nessuna raccomandazione: il placebo casuale darebbe g ≈ 0 [I].
- **Il rifiuto totale non viene ascoltato.** Se il nucleo rifiuta tutte le proposte, `aggiorna` non aggiorna nulla (`m = accettati & ~accettati` vuoto) [V, `a4.py`; pre-registrazione I5c]. Proprio chi è servito peggio non può correggere il sistema rifiutando [I].
- Non so se il tipo "polarizzato" è correlato a una categoria o all'età nella Base P [L: non ho letto il generatore]. Se lo fosse, sarebbe un trattamento iniquo per gruppo e non solo per tipo.
- *Correzione:*
  - nel confronto riportare r̄ e I_exc di B6 per tipo di G2 **e** per categoria (esplorativo);
  - per F2, prevedere un canale per preferenze non monotone (punto ideale, "né troppo né poco") oppure un'uscita verso un insieme casuale ed esplorativo quando il nucleo rifiuta tutto.

**D6. Non c'è nessuna analisi per categoria né per fascia ISEE: la non discriminazione non è verificata.**
- `run.py` legge `categoria` solo per chiamare `generatori()` [V, grep]. Il JSON non contiene g, gap, Jaccard o teach-back per categoria [V].
- Sui sintetici i criteri sono uguali per tutti, quindi le differenze per categoria possono venire solo dai segnali. È un limite da dichiarare, non un risultato nullo [I].
- Sui lotti reali entrano due canali:
  - x̃₁ e p_costo dipendono dal budget, quindi la raccomandazione orienta per reddito;
  - per gli studenti tbar usa solo l'ancora universitaria [V, congiunta §6, A2].

  Orientare per reddito è voluto (sostenibilità), ma può produrre segregazione [I]. Lo misurano E e S_cr del confronto, non A4.
- *Correzione:*
  - nel REPORT §6, una riga: "non discriminazione per categoria e reddito non misurata in A4 [L]";
  - nel confronto, qualità e composizione delle proposte per categoria e per banda ISEE (esplorativo, dopo il congelamento).

**D7. La spiegazione è fedele al modello, ma le prove non misurano se persuade (condizione bloccante per F2).** Si vedano i punti 1 e 7 qui sotto. Il simulatore di B6 decide su û = z + ε, senza mai vedere la spiegazione [V, congiunta §5.3]. In F1 l'effetto persuasivo della spiegazione vale **zero per costruzione** [I].
- *Correzione:* nel REPORT §5 sostituire "spiegazione fedele per costruzione" con "fedele al modello di A4, compresa la sua mis-specificazione; nessuna misura della persuasione in F1".

**D8. Il feedback sostituisce in silenzio i pesi dichiarati con pesi inferiti.**
- Con risposte molto rumorose (β = 1) le proposte peggiorano: G1 +0,0056; S01 +0,0007. Su G1 i pesi derivano: ‖w − W1‖₁ va da 0 a 0,007 dopo 20 giri [V, REPORT §4].
- L'aggiornamento è automatico: K⁽²⁾ e K⁽³⁾ usano pesi che il nucleo non ha mai dichiarato né ratificato.
- La nota 09 chiede il controfattuale e una ratifica attiva, "mai silenzio-assenso" [V, nota 09 D4 (iii)].
- Inferire le preferenze dal comportamento rientra nella definizione di profilazione: "evaluate certain personal aspects… personal preferences, interests… location or movements" [S, GDPR art. 4, punto 4, testo inglese].
- *Correzione:*
  - in B6, ricostruire la traiettoria di w per giro dalla riesecuzione deterministica, per misurare la deriva (M2 della nota 09). Così non si cambia il formato del sigillo;
  - per F2: pesi dichiarati e pesi correnti mostrati affiancati, ritorno ai pesi dichiarati con un clic, ratifica esplicita.

**D9. Teach-back e voto collettivo usano gli stessi pesi: gli incentivi si accoppiano.**
- I pesi dichiarati servono sia alla raccomandazione personale sia alle regole di livello 1: Independent Markets sui segnali, riserve votate [V, congiunta §5.7].
- Il teach-back insegna al nucleo come spostare i pesi per far entrare un lotto [V, pre-registrazione §2.4 d]. Un nucleo che lo usa in modo strumentale altera anche il proprio voto collettivo.
- Independent Markets è a prova di manipolazione come regola isolata [V nella congiunta, da Freeman et al.]. Nel meccanismo congiunto non lo è necessariamente [I].
- *Correzione per F2:* tenere separati la scheda di voto sulle regole (livello 1) e i pesi della raccomandazione (livello 2). In alternativa, dichiarare l'accoppiamento come limite.

## Minori (M)

- **M1. Spiegazione centrata sui vantaggi.**
  - La "ragione principale" è il criterio con il vantaggio maggiore sul lotto medio [V, `a4.py`]: si mostrano i punti forti, non i punti deboli.
  - Il riferimento ("lotto medio dell'istanza") dipende dall'insieme dei lotti in agenda. Aggiungere lotti irrilevanti cambia la spiegazione anche se non cambia la proposta (C2 verifica solo l'insieme) [I].
  - *Correzione:* per ogni proposto, mostrare anche il criterio peggiore; dichiarare il riferimento.
- **M2. Il termine "teach-back".** In A4 vuol dire "che cosa cambierebbe la proposta". Nell'uso corrente e in F2 vuol dire che il nucleo riformula la spiegazione [V, pre-registrazione §2.4 d]. *Correzione:* chiamare il calcolo di A4 "controfattuale" e riservare "teach-back" alla misura con persone.
- **M3. Parametri politici non elencati.** K = 5, α̂, λ̂, il passo 0,1, lo spareggio, il riferimento della spiegazione e la soglia di "fragile" sono iperparametri politici nel senso della nota 09 (M3, "model card") [V, nota 09 §2.2–2.3]. *Correzione:* una tabella "parametri politici di A4" nel REPORT §8, con autore e stato (Dennis / coordinatore).
- **M4. "Passa" e legittimità.** Il REPORT dice "Esito: passa" in testa [V]. *Correzione:* aggiungere "(proprietà interne su lotti sintetici; legittimità e influenza non valutate)".
- **M5. Esiti visti prima dell'esecuzione completa e agente interrotto.** Sono dichiarati [V, registro righe 3 e 5]. Non tocca la governance, ma il REPORT dovrebbe dire chi ha deciso di non rilanciare l'esecuzione (registro, riga 5: l'agente stesso).

---

## Le sette domande

**(1) Potere d'agenda e decisore nascosto.**
Chi decide che cosa viene proposto [V nei file indicati]:
- il nucleo, attraverso i pesi;
- il progettista, attraverso il catalogo dei 5 criteri, la loro normalizzazione per NIL, α̂ = λ̂ = 1, K, lo spareggio e il bacino dei lotti (fuori da A4);
- il coordinatore, che ha fissato cinque dettagli "non di Dennis".

Nella costituzione minima, catalogo e K sono Regole (livello 1), mentre α e λ sono Preferenze (livello 2) messe al livello sbagliato (D1).

La spiegazione è **fedele** (S1 errore ≤ 5,6e-16; S2 100%; S3 0 violazioni [V]) e quindi rende *ispezionabile* il modello. Rende contestabile solo una cosa: i propri pesi. Il controfattuale dice come cambiare il proprio voto, non come contestare K, α̂, il catalogo o il bacino. Più in generale, la contestabilità è confinata al livello Preferenze [I].

Il rischio di persuasione è reale e non misurato. Tre elementi lo aumentano [I]:
- la spiegazione è fedele a un modello mis-specificato (polarizzati; α̂, λ̂);
- è unilaterale (solo vantaggi, M1);
- ha un'aria di precisione (certificato, punti su 100).

Rendere "meglio spiegabile" una proposta sbagliata la rende più persuasiva, non più giusta (CONFRONTO §3, rischio 1 [V]).

Profilo AI Act, come ipotesi di lavoro da far verificare a un giurista [L]:
- L'Allegato III, punto 5(a) riguarda i sistemi "intended to be used by public authorities or on behalf of public authorities to evaluate the eligibility of natural persons for essential public assistance benefits and services… as well as to grant, reduce, revoke, or reclaim such benefits" [S]. Il considerando 58 nomina esplicitamente la "housing assistance" [S].
- A4 da solo non valuta l'idoneità: ordina lotti per il nucleo [I]. Però B6 nel suo insieme (A4 + accettazione differita con riserve) assegna gli alloggi. Se lo usa un ente pubblico per un'assistenza abitativa, il perimetro va valutato sul sistema intero, non su A4 [I, L].
- **Punto da portare al giurista.** L'art. 6, par. 3 esclude dall'alto rischio un sistema dell'Allegato III che non pone rischi significativi, "including by not materially influencing the outcome of decision making" [S]. Lo stesso articolo aggiunge: "an AI system referred to in Annex III shall always be considered to be high-risk where the AI system performs profiling of natural persons" [S].
- A4 aggiorna i pesi dal comportamento (D8), il che rientra con buona probabilità nella profilazione dell'art. 4, punto 4 del GDPR [S per il testo; I per l'applicazione]. Se il sistema rientra nel 5(a), la deroga dell'art. 6, par. 3 non si potrebbe usare [I, L].
- Ne segue che le misure d'influenza di H-K4 (I_exc, a_sys − a_plac) non sono solo scientifiche: sono prove su "materially influencing" [I].
- La qualificazione dell'esenzione per la ricerca (art. 2, par. 6: "specifically developed and put into service for the sole purpose of scientific research and development" [S]) copre la simulazione. Non copre un uso con un ente [I, coerente con nota 09 D8].

**(2) Il 35% di proposte fragili.** Si veda D3 per la lettura corretta del numero e D4 per gli obblighi. Riassumendo:
- il numero misura una garanzia conservativa, non la fragilità effettiva;
- verso il nucleo vale comunque l'obbligo etico di dire quando la quinta proposta è "a pari merito" con altre;
- le basi normative (GDPR artt. 13 e 15; AI Act art. 86) sono da verificare [L, S per l'art. 86].

**(3) Polarizzati e limiti del modello lineare.** Si veda D5. Il rischio di esclusione è concreto. In B6 è attenuato dalla ricerca propria del nucleo (m′ = 5 migliori per autovalutazione più m = 5 casuali [V, congiunta §5.3]), ma solo se il nucleo non segue la proposta. Persuasione (D7) e modello sbagliato (D5) si sommano proprio sui nuclei serviti peggio [I].

Tre attenuanti, da non sopravvalutare [V]:
- G2 è un generatore avversario scelto apposta;
- la quota di polarizzati nella popolazione vera è ignota [L];
- I_exc e il confronto per tipo diranno quanto pesa in B6.

**(4) Il feedback può peggiorare le proposte.** Si veda D8. L'effetto osservato è piccolo, al massimo +0,0056 di r̄ su G1 con β = 1 [V]. Il punto di governance non è la sua entità, ma tre fatti:
- il sistema sostituisce un'espressione di volontà (i pesi dichiarati) con una stima ricavata da risposte rumorose, senza ratifica;
- non ascolta il rifiuto totale (D5);
- è potenzialmente manipolabile (CONFRONTO §3, rischio 4 [V]), e A4 non lo testa.

**(5) α̂ = λ̂ = 1 senza segnale.** Si veda D1. Aggiungo l'aspetto di equità [I]:
- la penalità di costo è relativa, (c − B)/B, quindi per un budget basso pochi euro di sforamento pesano molto. Nel complesso è coerente con la sostenibilità;
- con λ̂ uguale per tutti, i nuclei più sensibili al costo (λ vero alto) ricevono proposte più spesso fuori budget di quanto vorrebbero;
- non è misurato: sui sintetici le penalità sono 0 [V].

In F2, α e λ vanno chiesti al nucleo (per esempio "quanto tolleri: +15 min / +10% di canone") oppure mostrati come regola modificabile.

**(6) F2 e garanzie prima di qualsiasi uso reale.** Si veda la sezione seguente.

**(7) H-K4a e il placebo di B6 bastano a intercettare la persuasione? No.**
- **Che cosa valida H-K4a.** Valida lo stimatore γ̃ su una spinta **iniettata** nel simulatore, di forma A (γ) e B (δ) [V, congiunta §1.4, §5.3]. È la prova che la metrica rileva un effetto noto di "seguire la proposta". Non è una misura della persuasione della spiegazione, che in F1 non esiste (D7).
- **Limiti dichiarati** [V, congiunta §9.1, §10]:
  - solo il 5–7% dei nuclei è informativo (Ω);
  - la stima è distorta verso il basso di 0,02–0,04 a γ = 0,3;
  - la forma B non è stata pilotata;
  - vale solo per G2 base;
  - la regola di Ω è stata scelta dopo il pilota.
- **I_exc non è calcolabile con persone.** Ω e ℓ⋆ richiedono l'**utilità vera** e l'ottenibilità [V, §3.9]. In F2 l'utilità vera non c'è. La congiunta dice che "la metrica va validata nella forma in cui si userà" [V, §3.9], ma la forma per F2 non è definita [I].
- **Il placebo in F2.** B6-placebo usa K lotti casuali [V, §5.1]. Con persone un placebo casuale è riconoscibile come peggiore, quindi a_sys − a_plac mescola qualità e persuasione [I]. Il placebo che isola la persuasione ha una **spiegazione della stessa forma**. Questo pone un problema di inganno: serve consenso informato con debriefing e il parere di un comitato etico [L].
- **La persuasione sposta anche le preferenze.** Non agisce solo sull'accettazione: serve una misura pre/post dei pesi (M2 della nota 09). H-K4 misura solo l'accettazione [I].

---

## Raccomandazioni per F2 (prima di qualsiasi uso con persone)

**Misure** (da pre-registrare, con soglie di blocco nella Carta):
1. **Preferenze prima dell'esposizione.** Pesi, α e λ dichiarati e un ordinamento cieco di un campione di lotti, **prima** di vedere le proposte. È il sostituto dell'utilità vera per Ω e ℓ⋆ e rende I_exc calcolabile [H].
2. **Quattro bracci tra soggetti (o controbilanciati con insiemi di lotti diversi):**
   - (a) nessuna raccomandazione (B5);
   - (b) raccomandazione senza spiegazione;
   - (c) raccomandazione con spiegazione;
   - (d) placebo con spiegazione della stessa forma.

   (c) − (b) isola l'effetto della spiegazione; (c) − (d) isola la qualità. Il disegno "B6 contro B5 entro soggetto, circa 87 persone" [V, CONFRONTO §4.4] non separa le due cose, e l'esposizione al primo braccio contamina il secondo [I].
3. **Deriva delle preferenze:** M2 (spostamento dei pesi verso la proposta) e quota di scelte fuori da K.
4. **Comprensione:** teach-back vero (il nucleo riformula; codifica cieca) e calibrazione della fiducia (il nucleo prevede che cosa cambierebbe la proposta, e si confronta con il controfattuale).
5. **Strati:** tutte le misure per categoria, banda ISEE e competenza digitale (M6 della nota 09). A parte i nuclei con preferenze non monotone.
6. **Potere dei parametri:** quota di proposte che cambiano per K ∈ {3; 5; 10}, α̂ e λ̂ ∈ {0,5; 1; 2} e spareggio, confrontata con la quota che cambia quando il nucleo sposta 5 punti (M3 della nota 09) [H]. Si può calcolare già nel confronto, in simulazione.

**Garanzie** (Carta, livello 0; prima del primo partecipante):
- **Etica e protezione dei dati:**
  - parere del comitato etico e consenso informato (con debriefing se c'è il placebo con spiegazione);
  - DPIA (GDPR art. 35 [L]).
  - Ancore come "cura" e la scuola dei figli possono rivelare dati sanitari e dati di minori (GDPR art. 9 [L]); minimizzare, per esempio con il tempo invece dell'indirizzo.
- **Diritti del nucleo nell'interfaccia:**
  - elenco completo sempre consultabile;
  - pesi dichiarati e correnti affiancati, con ritorno ai pesi dichiarati;
  - ratifica esplicita di ogni aggiornamento;
  - lotti quasi proposti e punti deboli mostrati;
  - α e λ chiesti o modificabili;
  - dichiarazione che si interagisce con un sistema di IA (AI Act art. 50, par. 1 [S], da qualificare: il sistema non conversa).
- **Contestabilità oltre il livello Preferenze:** un canale per contestare K, il catalogo e il bacino (livello 1), con risposta motivata e registro.
- **Qualificazione giuridica scritta prima di un partner pubblico:** Allegato III 5(a), art. 6, par. 3–4 (documentazione) e clausola sulla profilazione [S]; art. 86 [S]; GDPR art. 22 [S]. Il nucleo sceglie; l'assegnazione finale è automatica (accettazione differita), quindi va valutato se l'esito "similarly significantly affects" il nucleo e quali eccezioni del par. 2 si applicano [I, L]. Va valutata anche la L. 132/2025 art. 14, sul controllo umano nella PA [S via nota 09; L].
- **Registro e riproducibilità (M9):** versione di `a4.py`, parametri politici, seme, pesi per giro.

---

## Che cosa non ho verificato
- Non ho rieseguito `run.py` né i test: i numeri sono quelli del JSON e del REPORT [V come lettura, non come riproduzione].
- Testi normativi: solo versioni inglesi su siti non ufficiali [S]. Non ho letto: GDPR artt. 9, 13, 15, 35, 89; L. 132/2025; Carta UE art. 21; direttiva 2000/43/CE; giurisprudenza (CGUE, Consiglio di Stato) [L].
- Il collegamento tra tipi di G2 (polarizzati) e categoria o età nella Base P [L].
- La qualificazione "profilazione" dell'aggiornamento dei pesi e il perimetro dell'Allegato III per B6 sono letture mie [I], da far verificare a un giurista.
- Il raggio esatto della stabilità (D3) è una formula proposta, non calcolata.
- Il ticket #24 su GitHub e il codice di B6 (non ancora scritto).
