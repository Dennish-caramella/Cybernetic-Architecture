# B1, graduatoria — report di sviluppo (istanze d'esempio, seme finto)

Testo preparato dall'agente del metodo (`market-design-matching`) e scritto nel file dal coordinatore. Nessuna istanza vera, nessun sigillo vero. Marche [V] [S] [I] [H] [L].

## 1. Ipotesi e soglia
B1 è la graduatoria ISBAR del §5.1 su liste del simulatore. Criteri di accettazione: test del §4.5 p.2–3 superati e tempo della campagna sotto le 72 h (§5.4).

## 2. Dati e fonti
Congiunta (§5.1, DD-4 (a), §3.6, §5.4–§5.5) [V]; ISBAR dalla nota 05 tramite la congiunta [S]. Istanza PROVVISORIA, seme finto 12345, veri finti senza valore di verità [V, LEGGIMI].

## 3. Metodo
$s_i=\frac{16000-\mathrm{ISEE}_i}{16000}\cdot4+2+10\,(\mathbb 1_{\text{anziano solo}}+\mathbb 1_{\text{minori}>0}+\mathbb 1_{\text{tip}\in\{3,4\}})$, con ISEE = 16.000 per gli studenti (DD-4 (a)). Dittatura seriale in ordine $(-s_i,\ \text{lotteria}_i)$ sulle liste di `nuclei_sim.lista`. Nessuna riserva; nessun seme interno. Letture H-B1-1…12 in `esecuzioni/00_preregistrazione.txt`; la più rilevante è H-B1-1, "anziano solo" = categoria `cat == 2` della Base P (l'alternativa letterale `dim == 1` ed età ≥ 65 cambia 26 nuclei su 8.000 in r000, persone sole `tip = 6` [L]).

## 4. Risultati
- Test superati su 23 istanze (20 piccole + 3 G2): punteggio su casi a mano, capacità, stabilità rispetto alla graduatoria (ordine di riferimento scritto a parte), riserve assenti, determinismo byte per byte, 120 controlli delle deviazioni; prova a mutazione: con ordine invertito o sola lotteria il test fallisce 23/23 [V].
- Tempi (mediane, 3 repliche 40 × 8.000): 0,146 s per replica, 0,036 s per deviazione; campagna (13.000 + 4.000 esecuzioni) ≈ 0,57 h, massimo ≈ 1,0 h [V misura, I stima].
- Nessuna metrica di qualità guardata.

## 5. Esito
Passa per lo sviluppo. Letture [H] accettate dal coordinatore (registro, 29/11).

## 6. Limiti
- "Anziano solo" dipende da H-B1-1 ([L] su `tip 6`).
- Tempi su 3 repliche finte, macchina condivisa; avvio di Python e scrittura del sigillo non misurati [L].
- ISBAR non riletta sulla nota 05 [S].
- Non verificati: istanze vere, ISEE mancante a un non studente.

## 7. Revisione indipendente
(vuota: la revisione dei metodi la fa il confronto, §5.2 p.6 b)

## 8. Cosa passa alla prova successiva
Comando di esecuzione a parti e passo `sigilla` (esiti in `esperimenti/_cache/sigilli/B1_graduatoria/`, nel repo `sigillo/SIGILLO.txt` e `tempi.csv`); per il confronto, SHA-256 per replica sui soli `lotto` e `tipo_posto`.
