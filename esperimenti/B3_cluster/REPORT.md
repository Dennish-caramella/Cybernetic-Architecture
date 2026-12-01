# B3, cluster per somiglianza (B3-R, B3-0) — report di sviluppo (istanze d'esempio, seme finto)

Testo preparato dall'agente del metodo (`market-design-matching`) e scritto nel file dal coordinatore. Nessuna istanza vera, nessun sigillo vero. Marche [V] [S] [I] [H] [L].

## 1. Ipotesi e soglia
B3 implementa il §5.1 (D12 a). Soglia: i test del §4.5 che lo riguardano (punti 2 e 3) passano tutti e il tempo stimato resta sotto 72 h.

## 2. Dati e fonti
Congiunta §3.0, §3.6, §4.5, §5.1–§5.7 e Deviazioni; INTERFACCIA.md e `nuclei_sim.py` solo come interfaccia; istanze PROVVISORIO con seme finto 12345 e veri finti; `conto_esecuzioni.csv` [V].

## 3. Metodo
- $u_{i\ell}=w_i\cdot\tilde x_{i\ell}$ con segnali proiettati sul simplesso (negativi a 0, rinormalizzati; riga nulla → pesi uguali), identica a `a4.proietta` [V, confronto del coordinatore].
- K-medie con $k=L$ (scipy `kmeans2`, k-means++, 100 iterazioni), seme `SeedSequence([20261128, r, k])`, k = 3 per B3-R e 8 per B3-0.
- I gruppi, in ordine di lotteria minima, scelgono $\arg\max_\ell \frac1{|g|}\sum_{i\in g}u_{i\ell}$ tra i lotti con un posto libero; i membri entrano in ordine di lotteria; poi i residui, poi il secondo giro sulle riserve vuote.
- Deviazione "raddoppia" su G2_base, r 0–99. Letture H-B3-1…10 in `esecuzioni/00_preregistrazione.txt`.

## 4. Risultati
- (1/12, interfaccia 1-bis) 6 test su 6 con il rigioco senza veri; tempi 9,1–27,0 h su 29.800 esecuzioni secondo il carico della macchina [V misura, I stima]. Prima: 5 test su 5 [V]: esito atteso su un caso a mano in entrambi gli ordini; secondo giro; proiezione; proprietà del §4.5 p.2 su 20 piccole e 3 G2 (capacità, idoneità dei posti di tipo 0 e 1, solo tipo 2 in B3-0, nessun posto libero con esclusi); riproducibilità byte per byte.
- Tempi (macchina carica, 4,8–7,6 su 4 CPU): mediana 1,86 s per esecuzione principale, 1,48 s per deviazione; campagna (28.000 esecuzioni) **14,1 h**, 18,1 h con i massimi, contro 72 h. La stima del preparatore (0,98 h) era circa 14 volte più bassa; l'85% del tempo va in `kmeans2` [V].

## 5. Esito
Passa in sviluppo. Letture [H] accettate dal coordinatore (registro, 29/11).

## 6. Limiti
- Esito dipendente da scipy 1.18.1: la riesecuzione pulita deve usare lo stesso ambiente.
- Il §4.5 p.2 sul secondo giro è verificato solo a mano (un posto riservato liberato e uno aperto non si distinguono sull'esito).
- Con k = L i gruppi hanno circa 200 membri contro circa 21 posti per lotto: gran parte dei posti va ai residui, per costruzione [I].
- Tempi su macchina carica; ingressi provvisori; celle G3, `aperti_prima` e `ris_*` non provate su istanze dedicate.

## 7. Revisione indipendente
(vuota: la revisione dei metodi la fa il confronto, §5.2 p.6 b)

## 8. Cosa passa alla prova successiva
`metodo.py` e i suoi hash al confronto per la riesecuzione pulita; esiti in `_cache/sigilli/B3_cluster/`, nel repo `SIGILLO.txt` e `tempi.csv`.
