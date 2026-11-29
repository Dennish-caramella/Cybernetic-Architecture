# B0, lotteria — report di sviluppo (istanze d'esempio, seme finto)

Testo preparato dall'agente del metodo (`market-design-matching`) e scritto nel file dal coordinatore. Nessuna istanza vera, nessun sigillo vero. Marche [V] [I] [H] [L].

## 1. Ipotesi e soglia
B0 è il riferimento di base (§5.1 B0, T7) e non ha una soglia propria. Criteri di accettazione: i test del §4.5 p.2–3 passano e la stima dei tempi sta entro 72 ore (§5.4).

## 2. Dati e fonti
Istanze PROVVISORIO_G2_base (r0–2) e PROVVISORIO_piccole (r0–19), con seme finto 12345 e flussi pubblici veri [V, LEGGIMI]. Dell'istanza si usano solo `q` e `lotteria` [V, INTERFACCIA §1.2]. Senza valore di verità.

## 3. Metodo
Si scorrono i nuclei con $\pi$ = argsort(lotteria). Per ogni nucleo $F=\{\ell: q_\ell-n_\ell>0\}$; se $F=\emptyset$ ci si ferma, altrimenti $\mu(\pi_t)=F_{(U)}$ con $U\sim\mathcal U\{0,\dots,|F|-1\}$ da `SeedSequence([20261128, r, 0])`. Letture H-B0-1…10 in `esecuzioni/00_preregistrazione.txt`: estrazione uniforme sui **lotti** liberi, non sui posti (lettura letterale del §5.1; i lotti piccoli si riempiono prima [I]); partecipano tutti gli N nuclei; nessuna riserva; deviazioni non applicabili.

## 4. Risultati
- 3 test su 3 passano: invarianti (capacità, ammessi = primi min(N, Q) della lotteria), uniformità sui lotti liberi (chi², 3.000 semi), comando completo senza PREP_VERI deterministico e senza doppioni al rilancio [V].
- Tempi: 0,030–0,043 s per replica (mediana ≈ 0,038 s); 9.600 esecuzioni ≈ 6,4 minuti contro 72 ore [V misura, I stima].
- Hash per replica stabili dopo il riavvio della macchina (r0 `fff9b5e7…`, r1 `52d181b6…`, r2 `c40b6de0…`) [V].

## 5. Esito
Passa per lo sviluppo. Letture [H] accettate dal coordinatore (registro, 29/11).

## 6. Limiti
- Ingressi provvisori e seme finto.
- H-B0-1 confrontata dal coordinatore con `tesi/CONFRONTO_APPROCCI_ALLOCAZIONE.md` (riga B0: "lotteria unica, riferimento minimo"): compatibile, ma la tabella non specifica lotti contro posti [I].
- Esito completo circa 213 MB [I]: fuori da git per decisione del coordinatore (registro).
- Se il processo cade fra scrittura dell'esito e riga di SIGILLO, il rilancio crea righe doppie: si cancella la cartella e si rifà (pochi minuti).

## 7. Revisione indipendente
(vuota: la revisione dei metodi la fa il confronto, §5.2 p.6 b)

## 8. Cosa passa alla prova successiva
Dopo il commit della pre-registrazione: `metodo.py` sulle 9.600 esecuzioni del conto con PREP_ISTANZE vera, uscita in `esperimenti/_cache/sigilli/B0_lotteria/`; chiusura con `sha256sum`; nel repo vanno `SIGILLO.txt` e `tempi.csv`.
