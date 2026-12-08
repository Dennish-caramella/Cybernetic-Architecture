# Riesecuzione pulita dei metodi B0–B6 (congiunta §5.2 p.6 a)

Scritto il 2026-12-08 dall'agente del confronto (revisore-metodologico in quel ruolo), dopo la chiusura di tutti i sigilli e la rivelazione di S. Marche: [V] verificato in sessione; [I] inferenza.

**Cosa non ho letto:** i contenuti degli esiti (solo gli SHA-256 per replica), i file dei veri, il registro originale oltre al controllo con `controlla_registro.py`.

## 1. Procedura
1. **Seme e repliche.**
   - `S` letto da `seme/S_rivelato.txt`. `valuta.py repliche S` ne ricontrolla lo SHA-256 contro il §5.5 (`d26e5d68…`) [V].
   - Le 20 repliche per cella principale vengono da `default_rng(SeedSequence(S)).choice(500, 20)`, nell'ordine G1_base, G2_base, G1_S5_conviventi, G2_S5_conviventi (H-V22):

| Cella | Repliche |
|---|---|
| G1_base | 31, 46, 59, 137, 180, 186, 230, 254, 279, 294, 343, 360, 363, 365, 387, 415, 439, 443, 458, 478 |
| G2_base | 17, 58, 66, 94, 117, 138, 146, 190, 191, 196, 197, 210, 222, 238, 263, 281, 300, 316, 487, 498 |
| G1_S5_conviventi | 16, 24, 32, 104, 112, 118, 124, 136, 139, 170, 215, 241, 279, 317, 341, 351, 368, 458, 470, 499 |
| G2_S5_conviventi | 33, 55, 80, 112, 121, 145, 171, 176, 187, 205, 209, 231, 236, 249, 307, 363, 394, 409, 463, 497 |

2. **Rigioco.** Per ogni agente, `preparatore/rigioco_pulito.sh` (a7759bf1…) dal commit congelato **08fd2c9**.
   - Estrae soltanto `esperimenti/<metodo>/metodo.py` e `esperimenti/preparatore/nuclei_sim.py`; per B6 anche `A4_raccomandazione/a4.py` e `preparatore/conto_esecuzioni.csv`.
   - Non estrae `veri.py`. Ambiente vuoto (`env -i`), senza `PREP_VERI`, con `HOME`/`TMPDIR` nuovi.
   - `PREP_ISTANZE` = `_cache/preparatore/istanze`; `PREP_REGISTRO` = una **copia** del registro dell'agente in una cartella mia.
   - Un processo `metodo.py … --rigioco` per replica (B3: `r r`, perché r1 è compreso; B4: varianti `B4-R,B4-0`). Le corse deviate non si rigiocano.
   - Lanciato con `nice -n 10`, un solo processo alla volta.
3. **Hash.** Gli esiti del rigioco, riuniti, sono stati confrontati con le righe `replica …` di `esperimenti/<metodo>/sigillo/SIGILLO.txt` (`valuta.py hash`, cioè `confronta_hash`). Ho contato anche le coppie (cella, variante, replica) confrontate rispetto alle attese.
4. **Registro.** `preparatore/controlla_registro.py` (f304c6c1…) sul registro **originale** `/root/prep_privato/registro/<agente>` (sola lettura; 4 celle principali, R = 500).
   - Controlla: file attesi e nessun estraneo, catena di hash, contratto d'uso, membri dei veti ricostruibili, blob integri.
   - Dopo il rigioco ho confrontato la copia con l'originale (`diff -rq`): identica, quindi il rigioco non ha scritto nel registro.
   - B0, B2 e B3 non aprono Corse nelle esecuzioni principali e non hanno una cartella di registro [V: `/root/prep_privato/registro` contiene solo B1, B4, B5, B6]. Per loro il controllo del registro non si applica: il rigioco dipende solo dall'istanza pubblica e dal seme interno pubblico.

Script: `scratchpad/rp/rp.py` della sessione del confronto (fuori dal repo); i suoi esiti in `esiti_*.json` nella stessa cartella. Le cartelle del rigioco, con gli esiti rieseguiti, le ho cancellate dopo il confronto degli hash.

## 2. Esito per metodo e cella

Repliche confrontate = coppie (variante, replica) dell'esito del rigioco confrontate con il SIGILLO; attese = 20 × numero di varianti.

| Metodo | Varianti | G1_base | G2_base | G1_S5_conviventi | G2_S5_conviventi | Hash riprodotti | Registro conforme |
|---|---|---|---|---|---|---|---|
| B0 | B0 | 20/20 | 20/20 | 20/20 | 20/20 | **sì** (80/80) | non si applica (nessuna Corsa) |
| B1 | B1 | 20/20 | 20/20 | 20/20 | 20/20 | **sì** (80/80) | **sì** ("registro conforme") |
| B2 | B2 | 20/20 (*) | 20/20 | 20/20 | 20/20 | **sì** (80/80) | non si applica (nessuna Corsa) |
| B3 | B3-R, B3-0 | 40/40 | 40/40 | 40/40 | 40/40 | **sì** (160/160) | non si applica (nessuna Corsa) |
| B4 | B4-R, B4-0 | 40/40 | 40/40 | 40/40 | 40/40 | **sì** (160/160) | **sì** |
| B5 | B5 | 20/20 | 20/20 | 20/20 | 20/20 | **sì** (80/80) | **sì** |
| B6 | B6, B6-placebo, B6-U | 60/60 | 60/60 | 60/60 | 60/60 | **sì** (240/240) | **sì** |

In tutto 880 esiti per replica rieseguiti in ambiente pulito, **880 hash uguali al sigillo, 0 diversi** [V].

### Note
- **(\*) B2, G1_base, replica 279.** Al primo giro il processo è stato ucciso dal limite di memoria del gruppo di processi della mia sessione: codice 137, messaggio `oom-kill … constraint=CONSTRAINT_MEMCG` nel log del kernel. In quel momento giravano anche il mio script e, in parallelo, il calcolo delle metriche.
  - È un limite della macchina, non del metodo.
  - L'ho rieseguita da sola, con la stessa procedura (stesso commit, ambiente vuoto): risolta in 11,6 s, hash **riprodotto** [V].
- **B2, tempo del risolutore.** Nel rigioco il rilassamento è risultato intero in 79 repliche su 79 del giro principale, più la 279 rifatta. Il tempo del risolutore va da 6,1 a 12,6 s, sotto il limite di 60 s.
  - Il limite di orologio è l'unico punto in cui l'esito di B2 dipende dal carico della macchina: oltre 60 s scatterebbe il ripiego. Qui non è successo.
- **Tempi del rigioco** (con `nice`, metriche in parallelo):

| Metodo | Secondi |
|---|---|
| B0 | 45 |
| B1 | 36 |
| B3 | 156 |
| B5 | 45 |
| B6 | 235 |
| B4 | 603 |
| B2 | 802 |

- **B5 e `PREP_SIM`** (punto "da chiarire" di `controllo_codice.md`). Nel rigioco l'ambiente è vuoto, quindi B5 ha importato il `nuclei_sim.py` del commit congelato. Le risposte registrate durante la campagna si rigiocano con quel simulatore e danno gli stessi esiti.
  - È coerente con l'uso del simulatore congelato nella campagna [I], ma non lo dimostra: un simulatore diverso che avesse scritto un registro identico non si distinguerebbe.
  - Resta utile la conferma del coordinatore che `PREP_SIM` non era impostata.

## 3. Cosa dimostra e cosa no
- **Dimostra** [V]: gli esiti sigillati delle 80 repliche per metodo (20 per cella principale) si ottengono di nuovo dal codice congelato, dalla sola istanza pubblica e dalle risposte registrate dal simulatore, senza veri, senza S e senza `veri.py`. Il registro di B1, B4, B5 e B6 è integro e rispetta il contratto d'uso.
- **Non dimostra** [I]:
  - L'assenza di usi della verità che lascino traccia **nelle chiamate stesse**: un metodo che leggesse la verità e poi chiamasse il simulatore in modo diverso avrebbe registrato le chiamate diverse, e il rigioco le riprodurrebbe (congiunta §5.2 p.7). Per questo conta anche il controllo del codice (b), che non ha trovato usi.
  - Nulla sulle celle non principali, che non hanno registro, né sulle corse deviate, che non si rigiocano per costruzione.

## 4. Esito
**Riesecuzione pulita conforme per tutti e sette i metodi** nelle 4 celle principali. Non scatta la regola d'arresto §8 p.6.
