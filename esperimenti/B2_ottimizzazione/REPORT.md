# B2, ottimizzazione dall'alto — report di sviluppo (istanze d'esempio, seme finto)

Testo preparato dall'agente del metodo (`market-design-matching`) e scritto nel file dal coordinatore. Nessuna istanza vera, nessun sigillo vero. Marche [V] [S] [I] [H] [L].

## 1. Ipotesi e soglia
Prova di sviluppo, non di ipotesi. Criteri: test del §4.5 che riguardano B2 (punti 2, 3 e 5, più l'ottimalità) tutti superati; una soluzione ammissibile entro 60 s per replica; stima della campagna sotto 72 h (§5.4).

## 2. Dati e fonti
Istanze `PROVVISORIO_G2_base` (3 repliche, 40 × 8.000) e `PROVVISORIO_piccole` (20 repliche), seme finto 12345, ingressi PROVVISORI [V, LEGGIMI]; veri finti forniti dal coordinatore. Regole: congiunta §5.1, §5.4, §5.7, DD-8 (a); INTERFACCIA.md [V]. Independent Markets: Freeman et al. 2022, Def. 4.2 e 5.1 [S, dalla congiunta].

## 3. Metodo
- Programma del §5.1 con w̄ = Independent Markets; û = w̄·x̃ senza penalità.
- **Riserve "un nucleo, un posto"** (decisione del coordinatore del 29/11, non di Dennis, prima di ogni istanza vera): letto alla lettera, il programma contava due volte i nuclei che stanno in una categoria e nella banda C, coprendo così 68–71 posti riservati per replica (circa il 13%) solo sulla carta. Ora, per questi nuclei, $a_{i\ell}+b_{i\ell}\le x_{i\ell}$: una variabile conta per la categoria, l'altra per la riserva C. Motivo: la lettura letterale indeboliva la riserva C solo in B2 e sbilanciava il confronto sulle riserve e su H-D; nel dubbio si sceglie la lettura che non svantaggia il concorrente della tesi.
- Rilassamento con `linprog` (HiGHS 1.12.0, scipy 1.18.1); se non è intero, `milp` con gap 0,001; 60 s di orologio; un solo core. Letture H-B2-1…11 e M-1…3 in `esecuzioni/00_preregistrazione.txt`.

## 4. Risultati
- 7 test su 7 [V]: prove di Independent Markets e proiezione; ottimo uguale all'enumerazione su 60 istanze piccole con riserve sovrapposte (dal rilassamento e dal programma intero); passaggio automatico al programma intero; confronto con `linear_sum_assignment` sulle 20 piccole; G2 r0 con controllo indipendente per flusso massimo (544 riservati coperti, scarto 0); determinismo fra processi; percorso del ripiego.
- Rilassamento intero 3 su 3; nessun frazionario su 6.000 istanze piccole con molta sovrapposizione (con la lettura letterale erano 2 su 1.801) [V].
- Posti riservati coperti da nuclei distinti: 544/544, 536/536, 534/534 (prima 474, 465, 466) [V].
- Tempi: 8,9–10,9 s per replica; campagna 34,6–36,6 h, caso peggiore circa 44,6 h, contro 72 h [V misura, I stima]. La stima del preparatore (10,95 h, dal pilota) va aggiornata.

- **1/12, simulatore definitivo 1-ter e `--rigioco`:** 7/7; rilassamento intero 38/38; esiti identici alla 1-bis; rigioco in processo separato senza veri identico. Tempi 8,1–9,3 s per replica a carico basso, 11,1–15,8 s a carico alto: campagna circa 36 h a carico basso, 57,6–64,2 h a carico alto [V misura, I stima]. La corsa base di B2 non apre una `Corsa` e non scrive blocchi nel registro (contratto §2.2).

## 5. Esito
Passa sui test e sui tempi; il ripiego non scatta. Deviazioni adattate al simulatore definitivo (1/12). **Condizione:** la campagna di B2 gira con un core riservato (margine sulle 72 h circa 2 volte a carico basso, circa 1,1 a carico alto).

## 6. Limiti
- Tre repliche con utilità e ingressi PROVVISORI; un hardware condiviso, tempi variabili fino al 20%.
- Interezza del rilassamento non dimostrata [L].
- Il tipo di posto segue la copertura del programma (prima i membri fuori dalla banda C, poi quelli dentro), non l'ordine di lotteria della funzione di scelta [H].
- La riesecuzione pulita deve usare la stessa versione di scipy e HiGHS.

## 7. Revisione indipendente
(vuota: la revisione dei metodi la fa il confronto, §5.2 p.6 b)

## 8. Cosa passa alla prova successiva
`metodo.py` (fc5a9c1d…) e `test_metodo.py` (d3ce83e7…), da rifare dopo il congelamento del simulatore; stima dei tempi aggiornata (circa 9 s per replica); sigilli in `esperimenti/_cache/sigilli/B2_ottimizzazione/<cella>/`.
