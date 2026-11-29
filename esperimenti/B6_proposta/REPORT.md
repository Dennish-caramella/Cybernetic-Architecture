# B6, proposta della tesi (con B6-placebo, B6-U, spinte e varianti α̂) — report di sviluppo

Testo preparato dall'agente del metodo (`market-design-matching`) e scritto nel file dal coordinatore. Nessuna istanza vera, nessun sigillo vero. Marche [V] [S] [I] [H] [L].

## 1. Ipotesi e soglia
Fase di sviluppo, senza ipotesi sostantive. Soglie: i test del §4.5 della congiunta che riguardano B6 (punti 1–3), più appaiamento dei numeri casuali (§5.5), conteggio delle parità (Deviazioni 29/11 p.3) e `a4.py` invariato. Budget: 72 h per agente (§5.4).

## 2. Dati e fonti
Istanze `istanza_esempio/PROVVISORIO_G2_base` (3 repliche, 40 × 8.000) e `PROVVISORIO_piccole` (20 repliche, 5 × 30), seme finto 12345, ingressi PROVVISORI [V]. Veri finti letti solo dal simulatore. `a4.py` 8059aaf1… [V]. `conto_esecuzioni.csv` del preparatore [V].

## 3. Metodo
- Giri 1 e 2: $K^{(g)}=\texttt{proponi}(w,\tilde x,K,\hat\alpha P)$; risposte dal simulatore; $w\leftarrow\texttt{aggiorna}(w,\tilde x,K^{(g)},a,\text{passo})$.
- $K^{(3)}$ = proposta di A4 con i pesi dopo il giro 2; poi lista dal simulatore e accettazione differita con la funzione di scelta a riserve morbide, scritta da B6 (nessun file condiviso con B5).
- B6-placebo: K dal flusso [5]. B6-U: $\bar w$ = media dei segnali proiettati, senza aggiornamento (risposte chieste e registrate).
- Spinta γ e δ dalla cella; parità: lotteria pubblica se più dell'1% di N. Letture H-B1…H-B14 in `esecuzioni/00_preregistrazione.txt`.
- Modifiche del 29/11 (coordinatore, prima di ogni istanza vera; pre-registrazione §6): `proposte.csv.gz` solo nelle 4 celle principali (circa 2,5 GB invece di 14 GB); colonna `risposta` intera (1/0, −1 al giro 3), deviazione dal bool di INTERFACCIA §3.

## 4. Risultati
- Test: 10 su 10 [V] (hash di `a4.py`; criteri identici al simulatore; DA uguale al riferimento sulle 20 piccole; capacità, riserve e nessuna coppia bloccante sulle liste inviate; determinismo; placebo e B6-U; appaiamento fra B6, placebo e spinte; parità; deviazioni; formato d'uscita). Mutazioni rilevate (lotteria invertita, assegnato tolto, ordine delle riserve scambiato).
- Tempi mediani per corsa: B6 0,64 s, placebo 0,18 s, B6-U 0,41 s, deviazioni 0,19–0,50 s, spinta 0,38–0,65 s. Campagna circa **5,5 h** su 46.800 esecuzioni (circa 4 volte la stima del preparatore, che non contava simulatore e caricamento) [V misura, I stima].
- Parità al giro 1: 6–12 su 8.000, uguali al manifest; lotteria mai attivata nelle istanze d'esempio. Nessuna metrica di qualità calcolata.

## 5. Esito
Passa in sviluppo. **Da rifare i test** quando il preparatore avrà corretto il simulatore (revisione del preparatore, D1: con le proposte il simulatore aggiungeva 10 lotti casuali invece di 5, cioè 20 lotti considerati contro 15; D2: interfaccia ristretta e registro delle chiamate) e aggiunto istanze piccole con riserve (D8).

## 6. Limiti
- Ingressi provvisori, seme finto, un solo hardware.
- Riserve provate su una sola replica grande (le piccole non ne hanno).
- Sostituibilità della funzione di scelta non verificata sul testo [L]; stabilità solo empirica.
- `teach_back` non registrata (non ha colonne nel sigillo).
- `aggiorna` ignora le penalità: nelle varianti α il feedback impara allo stesso modo [I].
- §3.8 (accettazione contro placebo) si riporta solo nelle 4 celle principali (decisione del coordinatore).
- La pre-registrazione è entrata nel repo con un commit intermedio insieme al codice, comunque prima di ogni istanza vera.

## 7. Revisione indipendente
(vuota: la revisione dei metodi la fa il confronto, §5.2 p.6 b)

## 8. Cosa passa alla prova successiva
`metodo.py` (0623a11a…) e `test_metodo.py` (6e8f8ec5…); esecuzione sulle istanze vere, un processo per volta, uscite in `_cache/sigilli/B6_proposta/`, `SIGILLO.txt` e `tempi.csv` nel repo.
