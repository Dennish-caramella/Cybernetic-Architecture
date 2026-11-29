# Istanza di esempio — PROVVISORIA, seme FINTO

Solo per sviluppare e testare i metodi e il valutatore. **Non è un'istanza del confronto** e i suoi esiti non valgono nulla.
- Seme dei generatori e del flusso [3]: **12345 (finto, dichiarato)**, non il seme segreto S. Flussi pubblici [0]–[6]: quelli veri (20261128).
- Ingressi PROVVISORI: t̄ da `_cache/A2_accessibilita/out/tbar_base.npy` (SHA-256 12760e73…, file del 29/11) e `lotti_ordine.csv`, `criterio3_servizi_piedi.csv`, `nuclei_ordine.csv.gz` di A2 come in `INGRESSI` di `prepara.py` (A2 in riesecuzione, non accettata); criterio 3 calcolato dal `t_medio` di A2 (A1 non lo consegna ancora). A3, A1 (criteri 2 e 4), Base L v7 e Base P v4 base sono quelli definitivi.
- `PROVVISORIO_G2_base/`: 3 repliche (r = 0, 1, 2) della cella principale G2 base, 40 lotti × 8.000 nuclei.
- `PROVVISORIO_G2_K3`, `_K10`, `_m1_0`, `_m0`, `_mL`, `_spintaA0.3`, `_spintaB1.0`: r = 0, stessi componenti di G2 base e altro `par` (test di D1 e D6).
- `PROVVISORIO_piccole/` (L = 5, N = 30, q = 1) e `PROVVISORIO_piccole_q/` (L = 5, N = 60, Q = 20, con riserve): 20 repliche ciascuna e `da_atteso.npz` (liste e accettazione differita di riferimento, ordini `riservati_prima` e `aperti_prima`) per il test del §4.5 p.4.
- I veri finti non sono qui: li genera il coordinatore fuori dal repo (`PREP_VERI=<cartella> python3 -I prepara.py esempio`) e comunica la cartella. Formato: `INTERFACCIA.md`.
