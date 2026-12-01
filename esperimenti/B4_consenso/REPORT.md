# B4, consenso all'ingresso (B4-R, B4-0) — report di sviluppo (istanze d'esempio, seme finto)

Testo preparato dall'agente del metodo (`market-design-matching`) e scritto nel file dal coordinatore. Nessuna istanza vera, nessun sigillo vero. Marche [V] [S] [I] [H] [L].

## 1. Ipotesi e soglia
Fase di sviluppo, nessuna ipotesi di merito. Criteri: i test del §4.5 pp.2–3 che riguardano B4 passano e la stima della campagna resta entro 72 h (§5.4).

## 2. Dati e fonti
Istanze `istanza_esempio/` con seme finto 12345 e ingressi provvisori [V, LEGGIMI]; veri finti fuori dal repo; congiunta §5.1–§5.7 e Deviazioni [V]; INTERFACCIA 1-bis (commit 2604c71) [V].

## 3. Metodo
Un solo passaggio in ordine di lotteria: il nucleo i entra in ℓ se c'è un posto ammissibile e $\neg\bigvee_{j\in M_\ell}\mathrm{veto}_j(i)$, con il veto deciso dal simulatore (`Corsa.veto`, poi `ammetti`). In B4-R segue un secondo giro sui posti riservati rimasti vuoti, resi aperti. Il registro raccoglie i veti e le deviazioni individualmente stabili; le deviazioni del §3.6 (raddoppia, tronca3, scambia12) sono esecuzioni complete con `devia`. Letture H-B4-1…10 in `esecuzioni/00_preregistrazione.txt`.

## 4. Risultati
- 122/122 esecuzioni di prova superano i controlli [V]: capacità; tipo 0 solo alla propria categoria e tipo 1 solo alla banda C, entro R; lotto nella lista; ogni `ammetti` dopo un veto senza obiezioni; righe di veto e di deviazione stabile coerenti; deviazioni coerenti e riproducibili; `SIGILLO.txt` identico in due esecuzioni.
- Tempi (mediane, CPU condivise con carico 6–8): B4-R 2,85 s per esecuzione e 2,23 s per deviazione; B4-0 2,08 s e 1,46 s; 35–78 mila chiamate a `veto` per replica. Campagna circa **29 h** su 72 (conto del preparatore 28,6 h); con il simulatore precedente sarebbe stata circa 250 h [V misura, I stima].
- Nessuna metrica di qualità osservata.

## 5. Esito
Passa in sviluppo, condizionato allo spazio su disco: il registro delle chiamate del simulatore stimato circa 23 GB contro circa 16 GB liberi; il preparatore lo sta compattando (fase 1-ter). Decisioni del coordinatore sul registro di B4 nel registro della prova.

## 6. Limiti
- Tempi su CPU condivise e utilità finte.
- Asimmetria del secondo giro: in B4-R un veto omofilo caduto nel frattempo dà una seconda occasione, in B4-0 no (H-B4-3).
- Ordine d'ingresso del secondo giro verificato solo attraverso la catena `veto`→`ammetti`; ramo `aperti_prima` provato forzando `par['ordine']`.
- Unione dei sigilli parziali: passo del coordinatore, da scrivere.

## 7. Revisione indipendente
(vuota: la revisione dei metodi la fa il confronto, §5.2 p.6 b)

## 8. Cosa passa alla prova successiva
`metodo.py` e `test_metodo.py`; campagna con `PREP_VERI` impostato dal coordinatore, uscite in `_cache/sigilli/B4_consenso/`, `SIGILLO.txt` e `tempi.csv` nel repo.
