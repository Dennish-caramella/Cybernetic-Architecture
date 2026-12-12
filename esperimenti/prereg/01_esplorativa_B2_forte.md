# Pre-registrazione esplorativa E — B6 contro un'allocazione dall'alto mirata a T\* ("B2 forte")

**Stato: BOZZA del 12/12/2026, da congelare con Dennis.** Il congelamento avviene con il commit di questo file, che deve precedere ogni esecuzione dei bracci nuovi. Decisione di Dennis del 12/12: "procedi con la B".
Marche: [V] verificato, [S] secondaria, [I] inferenza, [H] parametro scelto, [L] lacuna. Tutte le soglie sono [H].

## 0. Perché esiste e cosa non è
- **Perché.** Nel confronto B0–B6 la primaria H-K1a passa (`confronto/risultati_decisi.md` §1) [V], ma contro un B2 che assegna solo 70–72 nuclei di T\* per replica, contro i 304–399 di B6. Contando gli esclusi, la differenza è −0,045 (G1) e −0,061 (G2) [V]. L'intersezione appaiata conta circa 9 nuclei per replica (revisione §7, C1) [V]. Quindi H-K1a non dice nulla contro un'allocazione dall'alto che miri a T\* [I].
- **Cosa non è.** Non è un rimedio alla primaria né una sua seconda prova. L'esito di H-K1a resta quello deciso il 9/12. E è una **prova esplorativa nuova**, dichiarata dopo aver visto i risultati del confronto: le sue soglie sono scelte con quella conoscenza e vanno lette così [L].

## 1. Domanda
Se l'allocazione dall'alto e quella con proposta e scelta servono **la stessa popolazione** (solo T\*), quale dà un rango medio vero migliore? E quanto pesa la scelta di chi è ammesso rispetto al meccanismo?

## 2. Bracci (disegno 2 × 2 più un braccio descrittivo)

| | ammessi: tutto il bacino | ammessi: solo T\* |
|---|---|---|
| **dall'alto** (programma del §5.1 della congiunta) | B2 (esiti sigillati) | **B2-T** |
| **proposta e scelta** | B6 (esiti sigillati) | **B6-T** |

- **B2-T.** È il programma di B2 della congiunta §5.1 senza modifiche (w̄ di Independent Markets, riserve morbide, un nucleo un posto, risolutore DD-8 (a), 60 s). Cambia solo l'ammissibilità: x_iℓ = 0 per i ∉ T\*. Si usa `in_T` dell'istanza, che è un dato amministrativo pubblico (INTERFACCIA §1.2) [V].
- **B6-T.** È B6 senza modifiche (proposte, feedback, aggiornamento dei pesi). Cambia solo l'ammissibilità: i nuclei fuori da T\* ricevono le proposte, ma non entrano nell'accettazione differita (lista vuota).
- **B2-TI (descrittivo, fuori dalle decisioni).** È B2-T con l'utilità individuale dichiarata, û_iℓ = proietta(w_i)·x̃_iℓ, invece di w̄ comune. Misura quanto vale l'informazione individuale data a un pianificatore centrale.
- Per B2 e B6 si riusano gli esiti sigillati, solo se le istanze ricostruite hanno gli stessi hash dei manifest (§5). Altrimenti si rieseguono sulle istanze nuove.

## 3. Celle e repliche
- **G2_base** decide; **G1_base** si riporta soltanto, perché su G1 B6 vince quasi per costruzione (congiunta §1.4, avvertenza di H-K1a) [V].
- S5 è esclusa: ha segnali identici alla base (revisione M2) [V].
- R = 500 nelle due celle, con i semi pubblici della congiunta §5.5 e il seme S già rivelato (`confronto/seme/S_rivelato.txt`).
- Casualità interna: B2-T e B2-TI non ne hanno; B6-T usa i flussi di B6 (k = 6), quindi resta appaiato con B6 [H].
- Non ci sono celle di reddito né di sensibilità. È un limite dichiarato: un esito su G2_base vale per G2_base [L].

## 4. Ipotesi e regola di decisione
Metrica principale: r̄ vero sugli assegnati di T\* (congiunta §3.1). Δ = r̄(primo) − r̄(secondo), appaiata per replica. Per il bootstrap valgono la regola e il seme del §4.1 della congiunta (B = 10.000, seme 20261129, p contro la soglia).

- **E1 — il meccanismo a parità di ammessi: B6-T contro B2-T su G2_base.**
  - **Migliore:** passa se H0: E[Δ] ≥ −0,05 è rifiutata a 0,025 unilaterale.
  - **Non peggiore:** passa se H0: E[Δ] ≥ +0,05 è rifiutata a 0,025 unilaterale.
  - **Lettura:** "B6-T migliore" se passa la prima condizione; "non peggiore" se passa solo la seconda; "peggiore o indeciso" se non passa nessuna delle due.
  - **Comparabilità:** la stessa formula del §1.4 della congiunta, con soglia −0,02, applicata in entrambe le direzioni. Se un braccio copre meno T\* oltre la soglia, l'esito è "non interpretabile".
- **E2 — la politica intera: B6 (bacino aperto) contro B2-T su G2_base, con il rango degli esclusi.** Si usa r̄ con gli esclusi (rango L+1, normalizzato su L; congiunta §3.1), che sconta da sé la diversa copertura di T\*.
  - **Migliore:** H0: E[Δ] ≥ 0 rifiutata a 0,025.
  - **Peggiore:** H0: E[Δ] ≤ 0 rifiutata a 0,025.
  - Altrimenti l'esito è "indistinguibile".
- **Molteplicità.** Holm sui due p di "migliore" di E1 ed E2, con α = 0,025. Le altre condizioni si leggono al livello del gradino.
- **Si riportano sempre, senza decidere:**
  - copertura di T\* di ogni braccio;
  - r̄ sull'intersezione appaiata e la sua dimensione;
  - J (§3.2), scrematura (§3.10), esclusione per categoria (§3.7);
  - B6-T contro B6 e B2-T contro B2, cioè l'effetto dell'ammissibilità a parità di meccanismo;
  - B2-TI contro B2-T, cioè l'effetto dell'informazione individuale.

**Previsioni [I], scritte prima di eseguire.**
- **E2:** è probabile che B2-T vinca o pareggi. Assegna tutta la capacità dentro T\* e il rango degli esclusi pesa quasi il 90% del risultato.
- **E1:** l'esito è incerto. B6 sfrutta i segnali individuali, mentre B2-T usa un w̄ comune. B2-TI indica quanto di questo vantaggio dipende dall'informazione e quanto dal meccanismo.

## 5. Ingressi ed esecuzione
- **Ingressi persi [V, 12/12].** Il 12/12 la sessione è passata a un container nuovo, e i dati non versionati sono andati persi: istanze, veri, esiti sigillati e cache di A2. Ricostruire le istanze con gli **stessi** hash richiede i file grezzi con hash fissi in `A2_accessibilita/run.py`: OSM Lombardia del 27/11, GTFS ATM ds929 e Trenord, dati del Comune. Il 12/12 OSM France offre solo l'estratto dell'11/12 e `dati.comune.milano.it` risponde 403 dal cloud [V].
- **Strada 1 (preferita).** Dennis recupera i file grezzi con gli hash giusti. Si ricostruisce allora A2 → istanze con `prepara.py`, controllando `istanze_manifest_sha256.txt` e il MANIFEST dei veri 5cf1f6b4…. B2 e B6 si rigiocano e vanno confrontati con i loro SIGILLO.
- **Strada 2.** Si usano ingressi nuovi, ognuno con il proprio hash. A2 si ricalcola con il codice accettato: è una deviazione dichiarata, e A2 non viene rivalidata. Tutti e cinque i bracci (B2, B6, B2-T, B6-T, B2-TI) si eseguono sulle istanze nuove. In questo caso E non è più appaiata con il confronto del 9/12 [L].
- **Cecità e sigillo:** come nella congiunta §5.2, con rinomina in lettura dei cinque bracci, valutatore e decisione meccanica.
- **Revisione indipendente:** la fa un agente che non ha scritto né i bracci né il valutatore.
- **Arresto:**
  - se B2-T non trova una soluzione ammissibile entro 60 s, si applica il ripiego del §5.4 della congiunta;
  - se un test d'implementazione dei bracci nuovi fallisce, ci si ferma.
