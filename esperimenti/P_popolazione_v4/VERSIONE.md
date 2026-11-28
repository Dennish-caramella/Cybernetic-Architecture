# Base P v4 — struttura congelata il 2026-11-28 (decisione di Dennis), reddito NON VALIDATO

Ticket #18. Esito della prova: **cambia** (P4c e P4e falliscono, mediana netta 28.302 € contro 33.188–55.313 e 30.182–50.304). Revisione indipendente: cambia, confermato. Il congelamento **non è un "passa" misurato**: è una decisione di Dennis, registrata in `tesi/DECISIONI.md` (28/11) come deviazione dalla pre-registrazione.

**Cosa è congelato (validato):** scheletro dei nuclei, minori, titolo di godimento, ancore, generatori di preferenze; P1, P2, P3, P5 passano; P4a e P4b (Spearman ≈ 0,999). 881.980 nuclei, 343.108 richiedenti.
**Cosa NON è validato:** il reddito per nucleo (modello (b), s = 0,5 [H-R]; c2 e c3 lacune). Difetto: nuclei con 2+ componenti al 60–74% del Nord-ovest (P4f), persone sole al 113%; revisione G1: il totale è già pari al MEF, il problema è la composizione dei nuclei [I].

**Hash di contenuto della popolazione di base**: `61373daf2922511d50d78c91e378b9ba61890cd440ea519461d25c42c539d11f` (seme 20261122). Popolazione completa in `esperimenti/_cache/P_popolazione_v4/out/` (non versionata).

**Due popolazioni**: base e variante S5 (giovani coppie = riferimento, 4.854 nuclei, ×3,66 rispetto alla base).

**Obbligatorio a valle** (ogni risultato che dipende dal reddito o dalla fascia grigia):
- fascia grigia sempre in due definizioni: OMI (34.656) e annunci (117.608);
- forbice S10 (s = 0 e s = 1: fascia grigia OMI 29.112–36.155) e S9;
- reddito dichiarato "non validato"; non leggere le mediane di reddito come stima di Milano.
- Ricordare il target: non chi guadagna molto, ma la fetta maggioritaria in base a necessità e dati.

**File e SHA-256**
- a44573bb417b15e05d03ffa31924aae046b21c714ac332b9dc67f10cdbe58386  run.py
- 3ad9ea13e97c181f6a2116fe612bf4aae1fbc79cc5fc15e9c3c7986e45a1e889  valida_p4.py
- 946d836344fdaccd30d8e35f109490c35adbb772876159811eefa29247adc0c8  test_popolazione.py
- 87392129a7b7394106ce0558e17787d41e32320ffae60b4741e85912a6038723  esecuzioni/00_preregistrazione.txt
- 4b3cd92bd7892bdc67a74ae2b39e27b4b7faa2d282697e6e68ab16df5e7e2790  tabelle/P4_esito.json
- 9a2443b93886d06da0e60bdad4eb89b5f4af08d497d7def89c88692a28b74b57  tabelle/P6_sensibilita.csv
- 5afda2b76720202d87db321f38c00f238978557fd12792cc53472f74a5cbd04e  tabelle/richiedenti_base.csv.gz
- 19251613b8fb9bf59a76dd2e4380bf2f03d8e19d66ad122af3fcb0063fb8f16f  tabelle/categorie_base.csv

**Da fare prima di usare il reddito per conclusioni**: validazione sul target (distribuzione del reddito nella fascia di interesse, per tipo di nucleo), con criterio pre-registrato prima di guardare i dati e fonte cieca nuova.
