# Confronto B0–B6: valutatore — report di sviluppo (esiti finti)

Testo preparato dall'agente del confronto (`revisore-metodologico` in quel ruolo) e scritto nel file dal coordinatore. Nessun esito vero, nessun seme S. Marche [V] [S] [I] [H] [L].

## 1. Ipotesi e soglia
Il valutatore restituisce i valori attesi su esiti finti costruiti a mano (congiunta §4.5 p.6). Soglia: tutti i controlli passano. Le soglie del confronto sono quelle del §4.2, non toccate.

## 2. Dati e fonti
Istanze d'esempio del preparatore (seme finto 12345, ingressi PROVVISORI); veri finti fuori dal repo; congiunta, INTERFACCIA.md e registro del preparatore [V]. Nessun esito vero, nessun seme S.

## 3. Metodo
- Due fasi: `metriche` sui soli codici anonimi; `decidi` dopo la chiave della rinomina.
- p bootstrap contro la soglia: $p=(1+\#\{b:\bar\Delta^*_b\in H_0\})/(B+1)$, con $B=10^4$ e seme 20261129; $p_H=\max_{k,z}p_{k,z}$; Holm a 0,025 sulle 7 secondarie.
- Letture [H] H-V1…H-V21 in `esecuzioni/00_preregistrazione.txt`.

## 4. Risultati
- 19/19 controlli passano [V]: funzioni di base contro versioni a forza bruta; metriche a mano; violazioni di capacità e riserve rilevate; sigilli finti da capo a fondo (cecità della fase 1, hash per replica, metodo casuale ≈ atteso, primaria che passa e che non passa con la chiave scambiata, secondarie, H-K4a, etichetta di reddito). Il test ha trovato un errore reale (minimo globale invece che del nucleo per gli esclusi in G), corretto.
- **Taglia e potenza della primaria** [V, simulazione, R = 500, Δ ~ N(μ; 0,2), 4 celle]: taglia per cella 0,025; a −0,05 − 0,125 sd potenza 0,816 per cella ma **0,430 sulle 4 celle insieme**; a −0,05 − 0,2 sd 0,988.
- Tempi stimati: metriche circa 4,4 h, decisione circa 1 min; disco circa 2,8 GB di cache [I].

## 5. Esito
Passa in sviluppo, con sei punti fermi decisi dal coordinatore il 29/11 (registro e Deviazioni della congiunta). Da rifare i test quando il simulatore è congelato (il valutatore usa la stessa funzione dell'insieme considerato), poi congelamento con hash.

## 6. Limiti
- G1 e G3 non collaudati (mancano veri finti); celle a R = 200 con riuso reale non provate; `b4_registro` non letto.
- Esposizione E con l'ISEE come proxy finché `netto_eq` non è nei veri.
- La potenza dichiarata nel §4.4 vale per cella, non per la primaria sulle 4 celle (sopra).
- Cecità parziale (§5.2 p.6).

## 7. Revisione indipendente
(vuota)

## 8. Cosa passa alla prova successiva
Valutatore congelato con hash dopo il simulatore. I percorsi dei veri si ricevono solo dopo la chiusura di tutti i sigilli.
Uso: `PREP_VERI=<veri> CONFRONTO_LAVORO=<cache fuori repo> python3 -I valuta.py metriche <dati>::<SIGILLO.txt> ...`; poi `python3 -I valuta.py decidi <chiave.json>`. Test: `PREP_VERI=<veri finti> python3 -I test_valuta.py <cartella>`.
