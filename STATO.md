# STATO

Aggiornato 2026-12-22. Decisioni di impianto: `tesi/DECISIONI.md`. Storia: `giornale/`.

## Fase
**F0 Fondamenta** (nov–dic 2026), dopo la ripartenza del 09/11. Tesi magistrale con rigore da dottorato; laurea nei primi mesi del 2028. Calendario: `tesi/CALENDARIO.md`. Domanda di ricerca (bozza di base): `tesi/DOMANDA_DI_RICERCA.md`.

## Basi
- Scala urbana: Spatial Milano Lab, solo dati e mappa più lotti candidati, senza pannello Cooperativa.
- Scala edificio: Villaggio Verticale Milano, da affrontare in F3.
- I modelli di analisi del Lab non sono risultati: in attesa della mappa critica dei modelli.

## In corso (F0)
1. Riordino del repo: proposta in `tesi/GESTIONE_FILE.md`, **da approvare da Dennis** (niente spostato).
2. Accesso alle cartelle del PC (`TESI`, `PROVA PROGETTO`): ancora non offerte al cloud al 09/11 sera. Alternativa pronta: `tesi/PROMPT_INVENTARIO_PC.md` (inventario in sola lettura da una sessione Claude sul PC).
3. Letture nuove: Notion a3-aM estratto (`secondo_cervello/fonti/NOTION_A3AM_RIFERIMENTI.md`); Morel RC11 schedato (`secondo_cervello/ricerche/09_morel_rc11_la_defense_housing_prime.md`). Restano: PDF Box nuovi (Dovey, Habraken, Hertzberger, Hillier, Kipnis, Vidler), Friedman, Cybersyn, Jacobs, testi teorici di Morel.
4. Schede di caso studio dagli artifact di analisi (escluso Albero Conflitti).
5. Mappa critica dei modelli di analisi: prima versione in `secondo_cervello/modelli/MAPPA_MODELLI_ANALISI.md`; da decidere il nucleo di F1 (Parte 3); verificare i riferimenti [DV].
6. Domanda, sottodomande, ipotesi con soglie.
7. Revisione della letteratura (09/11): `secondo_cervello/ricerche/reports/Lotti ideali partecipazione e digital twin.md` (6 filoni, quasi tutto da abstract: vedi le tabelle finali di letture e verifiche).
8. Frontiere dei modelli e revisione critica (10/11 notte): `secondo_cervello/ricerche/reports/Frontiere modelli matching e scelta sociale.md` (7 filoni + 3 revisori: formulario, falle, ipotesi H1–H8, costituzione minima, MVP F1, indice prima parte).

## Laboratorio della scala urbana (11–14/11)
Mappa: issue #15 (Base L → banco, Base P, Base E, pre-registrazione → A1–A4, B0–B6, confronto, sintesi). Regole: `esperimenti/PROTOCOLLO_LABORATORIO.md`; agenti in `.claude/agents/`.
- **Base L v5** (#38, `esperimenti/L_lotti_v5/`): ambiti PGT 2030; 216 edificabili / 176 riuso / 309 attivazione; ~32.900 alloggi a FAR 1. C1–C4, C6, C8 e C5 passano (C5 di misura, 0,708; codificatori LLM probabilmente non indipendenti); **C9 non passa** (11/29). Revisione: **cambia**. **Ferma: decide Dennis** su C9 (documenti del Comune), validità dei codificatori LLM, GFU (Piazza d'Armi), riuso, altri AdP/PII.
- **Base L v6** (#39, `esperimenti/L_lotti_v6/`): 220 E / 160 R / 269 A + 52 tessuto consolidato; capacità a FAR 1 in una forbice 29.000–45.700. **C5 falso (0,686)**: le GFU come edificabili sono libere in foto solo 0,26. Revisione: cambia. Ferma: decide Dennis (GFU separate, regola cantiere, verifica dei 17 lotti GFU, v7).
- **Base L v7** (#40, `esperimenti/L_lotti_v7/`): **congelata il 22/11 per decisione di Dennis** (C5 inconcludente: controllo umano 0,737; non è un "passa" misurato). 216 E / 167 R / 268 A + 50 GFU in classe separata; capacità edificabili a FAR 1 in forbice 32.885–45.683. Limiti in `VERSIONE.md`. Prossimo: Base P (#18), Base E (#19).
- **Banco** (#17, `esperimenti/banco/`): rifatto sulla base del Lab (non OSM), con zoom; artifact privato https://claude.ai/artifact/3wjxMbZiHpkLvCsBMfHRAs (v6). Revisione: passa con correzioni; D1–D7 e minori applicate, test 152/152. Aperti: Google Fonts esterni; capacità `sample` della chat non dichiarata (decide Dennis).
- **Base E** (#19): **v2 congelata il 23/11** (`esperimenti/E_economia_v2/VERSIONE.md`; H1–H19 confermate da Dennis). Canone di pareggio con suolo gratuito a 60 anni 130 / 148 / 172 €/m²/anno, mai sotto il tetto di 90 del Piano Casa. Non usarla come vincolo per lotto in B0–B6.
- **Base P** (#18): v3 struttura validata (P4a, P4b ≈ 0,999), reddito no. **v4** (`esperimenti/P_popolazione_v4/`, modello del reddito (b)+(c), scelta provvisoria del coordinatore): P1–P3, P5 passano; **P4 fallisce** (mediana 28.302 € contro P4c 33.188 e P4e 30.182); nuclei con 2+ componenti al 60–74% del Nord-ovest. Esito cambia, confermato dalla revisione (G1: il totale dei redditi è già pari al MEF; il difetto è la composizione dei nuclei, non il numero di percettori). **Struttura congelata il 28/11 per decisione di Dennis, reddito NON validato** (`VERSIONE.md`; due popolazioni base e S5; due fasce grigie, S9, S10 obbligatori a valle). Prossimo: pre-registrazione congiunta #20. S5 riferimento per giovani coppie; fascia grigia sempre in due definizioni.
- **Pre-registrazione congiunta** (#20, `esperimenti/prereg/00_preregistrazione_congiunta.md`): **congelata il 28/11** (commit 4e58900, SHA-256 5940e7cd…), DD-1…DD-8 chiuse da Dennis; primaria B6 contro B2; 40 lotti × 8.000 nuclei; seme segreto S (hash nel §5.5, S conservato da Dennis). Pilota a utilità finte in `esperimenti/prereg_pilota/` (fuori portata degli agenti dei metodi). Analisi e confronto (8/12): A1 secondo tempo **passa con correzioni** (C1 a precisione piena; separazione fra categorie dovuta alla regola della cura); A2 accettata con limiti; A-V2 umana cieca ancora da fare. **Istanze vere costruite** (veri con S dal coordinatore, MANIFEST 5cf1f6b4… registrato prima dell'uso; 92 celle, 29.200 manifest verificati). **Confronto deciso il 9/12** (`esperimenti/confronto/REPORT.md`, revisione §7: accettato con riserve, correzioni applicate): H-K1a (B6 contro B2) passa per regola (p=0,0001) ma B2 è debole (serve ~70 nuclei di T\*); con gli esclusi Δ −0,045/−0,061, al bordo della soglia; intersezione appaiata ~9 nuclei, composizione non esclusa. H-K1c passa, vantaggio piccolo e condizionato; H-K4a passa, validità debole; H-K1b non interpretabile; H-K1d/H-K2/H-K3/H-D/H-S non passano. B6≈B6-U. Con gli esclusi il rango migliore è di B1 (descrittivo). Cieco debole (decisioni meccaniche). **Prova esplorativa E (12/12, scelta di Dennis)**: bozza `esperimenti/prereg/01_esplorativa_B2_forte.md` da congelare; codice in `esperimenti/E_B2_forte/`. **Bloccata sui dati**: il container nuovo ha perso Base P, A2, istanze e veri; servono dal PC i file di `E_B2_forte/FILE_DA_SCARICARE.md`. Poi: sintesi; A-V2 a mano (Dennis).
- v1–v4: prove documentate, non basi.

## Decisione del 10/11
Allocazione: raccomandazione spiegabile + accettazione differita con riserve + feedback personale, senza veto d'ingresso. Confronto critico e protocollo empirico (B0–B6): `tesi/CONFRONTO_APPROCCI_ALLOCAZIONE.md`.

## Dati Milano (10/11)
Audit dei dati online, mercato e accessibilità, pancia della gaussiana: `secondo_cervello/ricerche/milano_dati/` (01–03). Fasce di reddito e strumenti (05), famiglie, studenti e nuovi arrivi (06): quota famiglie in affitto 32,4% (censimento 2021). Bozza di accesso civico al Comune (non inviata, 7 punti): `milano_dati/04_bozza_richiesta_accesso_civico.md`. Scheda 11 (Sanchez, "belly of the bell curve") inaffidabile: frase non trovata; fonte citabile alternativa: DGR Lombardia XII/5248 del 3/11/2025 ("fascia grigia").

## Avvisi ancora aperti (dal 28/10)
- Pipeline Milano su dati reali (22/10): risultati sul PC, non ritrovati. Se non riemergono, si riparte dai dati del Lab riscaricati in cloud.
- Dati numerici non verificati nelle schede 08, 14, 20, 23; incoerenza scheda 13; residui PDF scheda 10; scheda 24 (De Carlo) da verificare sul libro; voci [S]/[L] del Report fondativo da verificare.
- Rete: dal cloud `dati.comune.milano.it` ha risposto 403 subito dopo lo sblocco; da ricontrollare.

## Didattica
- `didattica/`: lezioni per Dennis sul lavoro svolto (missione da confermare). Non sono fonti.

## Superato
- "Dottorato, un anno" (27/10): corretto il 09/11, è una magistrale con rigore PhD. `istruzioni_progetto_tesi.md` da aggiornare di conseguenza.
