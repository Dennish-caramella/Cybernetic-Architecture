# B5, accettazione differita con riserve — report di sviluppo (istanze d'esempio, seme finto)

Testo preparato dall'agente del metodo (`market-design-matching`) e scritto nel file dal coordinatore. Nessuna istanza vera, nessun sigillo vero. Marche [V] [S] [I] [H] [L].

## 1. Ipotesi e soglia
Nessuna ipotesi sostanziale in sviluppo. Soglie: i test d'implementazione del §4.5, punti 1–4 (se uno fallisce, ci si ferma). Budget 72 h per agente (§5.4) [H].

## 2. Dati e fonti
- Istanze PROVVISORIE di `istanza_esempio` (20 piccole L = 5, N = 30; 3 G2 base 40 × 8.000), seme finto 12345, veri finti [V].
- Regole: congiunta §3.0, §5.1, §5.7, Deviazioni; INTERFACCIA.md [V].
- Teoria dell'accettazione differita con riserve (Hatfield–Milgrom 2005; Kominers–Sönmez 2016) [L]: non riletta in sessione.

## 3. Metodo
Accettazione differita a turni simultanei, propongono i nuclei, sulle liste del simulatore. Ogni lotto ℓ tiene $\mathrm{Ch}_\ell(\text{tenuti}\cup\text{nuove})$: (1) $R_{\ell c}$ posti ai membri di c in ordine di lotteria; (2) $R_{\ell C}$ posti alla banda C non ancora ammessa; (3) i posti rimasti a tutti in ordine di lotteria. Variante `aperti_prima`: prima i posti aperti. Nessuna casualità interna. Deviazioni `tronca3` e `scambia12` su G2_base, repliche 0–99. Letture H-B5-1…10 in `esecuzioni/00_preregistrazione.txt`.

## 4. Risultati
- Test superati [V]: funzione di scelta su casi a mano; §4.5 p.4 (coincidenza con `da_atteso.npz` sulle 20 piccole); proprietà dell'esito su piccole e G2 in entrambi gli ordini (capacità, idoneità, riserve liberate solo senza idonei, punto fisso, razionalità individuale, nessuna coppia bloccante sulle preferenze dichiarate, indipendenza dall'ordine delle proposte); deviazioni senza guadagno; determinismo.
- Un controllo del test era scritto male (ordine `aperti_prima`): corretto il test, non il metodo.
- Tempi: mediana 0,237 s per replica, 0,087 s per deviazione; campagna (13.800 + 4.000) ≈ 1,0 h, massimo ≈ 1,6 h [V misura, I stima]. Nessuna metrica di qualità calcolata.

## 5. Esito
Passa in sviluppo, con una riserva: **il §4.5 p.4 non controlla le riserve**, perché nelle 20 istanze piccole ogni lotto ha 1 posto e 0 riservati [V]. Le riserve sono coperte dai casi a mano e dai controlli di proprietà sulle G2 (circa 540 riservati su circa 830 posti). **Chiuso il 29/11:** con le istanze `piccole_q` della fase 1-bis del preparatore (480 posti riservati occupati) il test coincide con l'atteso e rileva le funzioni di scelta sbagliate (senza riserve 20/20, riserva C prima delle categorie 3/20) [V]. Campagna ricalcolata circa 3,1 h.

## 6. Limiti
- Istanze piccole senza posti riservati (sopra).
- Teoria non riletta [L]; sostituibilità e strategy-proofness verificate solo empiricamente [I].
- Due letture di "stabilità" (J del §3.2 con l'ordine π_ℓ; funzione di scelta nei test) coincidono se un posto riservato a c dà precedenza ai membri di c, come dice il §3.0 [I]: da confermare nel confronto.
- Stessa funzione di scelta nel metodo e nel controllo di stabilità.
- Tempi su 3 repliche, un hardware, veri finti.

## 7. Revisione indipendente
(vuota: la revisione dei metodi la fa il confronto, §5.2 p.6 b)

## 8. Cosa passa alla prova successiva
Commit della pre-registrazione; istanze piccole con riserve dal preparatore e nuova esecuzione dei test; poi le 53 righe del conto sulle istanze vere, uscite in `_cache/sigilli/B5_accettazione_differita/`, `SIGILLO.txt` e `tempi.csv` nel repo (i SIGILLO di più blocchi li unisce il coordinatore).
