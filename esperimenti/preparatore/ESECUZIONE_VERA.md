# Esecuzione vera del preparatore — la lancia il coordinatore

Il seme segreto S non passa da nessun agente: questi comandi li esegue solo il coordinatore, in una shell sua. Riferimenti: congiunta §5.2 p.1–2, §5.4, §5.5; `INTERFACCIA.md`; `esecuzioni/00_preregistrazione.txt` … `03_fase1quater.txt`. Le stime sono [I], fatte con il seme finto su questa macchina (4 CPU, 15 GB di RAM, disco libero ≈ 15 GB al 7/12).

## 0. Prima di cominciare (controlli, nessun segreto)
1. Ingressi finali: A1 secondo tempo **accettato** (oggi è in revisione) e A2 accettata. In testa a `prepara.py` gli SHA-256 di `INGRESSI` devono essere quelli finali. Ogni cambiamento dopo il commit della congiunta va registrato nelle Deviazioni, con data.
2. Codice congelato: commit pulito di `esperimenti/preparatore/` e SHA-256 di `prepara.py`, `nuclei_sim.py`, `veri.py`, `controlla_registro.py` riportati nel registro di laboratorio.
3. Test con i veri **finti** (il seme vero non serve e non va usato):
   ```bash
   cd esperimenti/preparatore
   export PREP_VERI=$(mktemp -d) PREP_REGISTRO=$(mktemp -d)
   python3 -I prepara.py esempio && python3 -I test_prepara.py   # atteso: 26 su 26, ≈ 6 min
   unset PREP_VERI PREP_REGISTRO
   ```
   Esempio e test vanno fatti **prima** di creare i veri veri e in un'altra cartella: dopo, nessun comando di prova deve puntare a `$PREP_VERI` vero.
4. Popolazioni di scenario già in cache (`esperimenti/_cache/preparatore/popolazioni/`, hash in `tabelle/popolazioni_sha256.json`). Se mancano si rigenerano da sole: ≈ 3 min e 1,5 GB ciascuna.
5. Spazio libero ≥ 10 GB (`df -h /`) e RAM libera ≥ 3 GB. Nessun altro processo pesante in corso.

## 1. Cartelle (fuori dal repo)
```bash
export PREP_VERI=/root/prep_privato/veri          # verità: mai dentro il repo, mai comunicata agli agenti
export PREP_ISTANZE=/home/user/cybernetic-architecture/esperimenti/_cache/preparatore/istanze   # pubbliche, ignorate da git
mkdir -p "$PREP_VERI" "$PREP_ISTANZE"; chmod 700 /root/prep_privato
```

## 2. File dei veri (unico passo con S)
```bash
cd /home/user/cybernetic-architecture/esperimenti/preparatore
read -rs PREP_SEME; export PREP_SEME              # S digitato, non nella cronologia né in un file
python3 -I prepara.py veri                         # tutte le celle; si ferma se SHA-256(str(S)) ≠ hash del §5.5
unset PREP_SEME; history -c 2>/dev/null || true
```
- Tempo ≈ 5–10 min: `generatori()` sui richiedenti delle 9 popolazioni, 17 file di parametri, `stati.json` per 500 repliche. Disco ≈ 0,7 GB. Picco di RAM ≈ 1,5–2 GB.
- **Controlli subito dopo:**
  - l'ultima riga stampata ha `"seme_vero": true`;
  - `python3 -c "import json; print(json.load(open('$PREP_VERI/MANIFEST.json'))['seme_vero'])"` dà `True`;
  - `sha256sum $PREP_VERI/MANIFEST.json`: questa riga va **subito** in `esecuzioni/registro.txt` e nel giornale, prima di ogni uso (§5.2 p.2). Il MANIFEST contiene gli hash di tutti i file dei veri.
- Da qui in poi **S non serve più** fino alla rivelazione dopo i sigilli.

## 3. Istanze pubbliche (senza S)
```bash
python3 -I prepara.py istanze                      # tutte le 92 celle; un solo processo (i componenti si scrivono per hash)
python3 -I prepara.py verifica --hash              # atteso: "istanze conformi: 92 celle, … componenti"
```
- Tempo ≈ 5–6 h: circa 7.000 repliche distinte (popolazione × generatore × r) a ≈ 1,7 s ciascuna, per le soglie del veto, più circa 22.000 repliche-cella a ≈ 0,3 s.
- Disco ≈ 5 GB [I]:
  - `casuali` ≈ 0,7 GB;
  - `tbar` ≈ 1,9 GB;
  - `segnali` ≈ 1,8 GB;
  - `nuclei` ≈ 0,7 GB;
  - manifest ≈ 0,1 GB.
- RAM ≈ 1–2 GB: una popolazione per volta, t̄ in mmap.
- In caso di interruzione si rilancia lo stesso comando: i componenti sono deterministici e i manifest si riscrivono identici. Per riprendere da un gruppo si passano le celle restanti: `prepara.py istanze cella1,cella2,…`.
- **Controlli dopo il passo:**
  1. `verifica --hash` senza problemi: R manifest per cella, stessi veri (`manifest_veri`, `seme_vero`), componenti presenti e integri.
  2. Elenco degli hash dei manifest nel repo (piccolo, ≈ 3 MB):
     `find $PREP_ISTANZE -name 'r*.json' | sort | xargs sha256sum > tabelle/istanze_manifest_sha256.txt`
  3. Q, κ e parità a campione: `python3 -c "import json; m=json.load(open('$PREP_ISTANZE/G2_base/r000.json')); print(m['par']['Q'], m['par']['kappa'], m['par']['parita_B6'], m['par']['spareggio_B6'])"`. Attesi: Q ≈ 820–840, κ = 4,8566.
  4. Distribuzione dei q_ℓ per cella: va riportata (§5.4); si ricava dai componenti `lotti_cap`.

## 4. Conto delle esecuzioni dagli hash
```bash
python3 -I prepara.py conto                        # con PREP_ISTANZE impostata: colonna fonte = "hash" dove esistono i manifest r000
```
- Pochi secondi.
- **Controllo:** in `conto_esecuzioni.csv` la colonna `fonte` deve valere `hash` per tutte le celle non principali che hanno una cella di riferimento. Le differenze di `cambia_input` rispetto alla stima per campi (versione del 1/12 nel repo) vanno elencate nel registro prima di avviare i metodi.
- Si pubblicano `conto_esecuzioni.csv` e `conto_per_agente.csv` (§5.4).

## 5. Dopo: corse dei metodi (promemoria, fuori dal preparatore)
- Per ogni agente:
  - si svuota `$PREP_REGISTRO/<agente>` (cartella fuori dal repo, una per agente);
  - si lancia con `PREP_VERI`, `PREP_ISTANZE`, `PREP_REGISTRO` e `PREP_AGENTE=<agente>` impostate **prima** del processo;
  - finita la corsa: `sha256sum` di tutti i file del registro, registrato subito; poi `python3 -I controlla_registro.py $PREP_REGISTRO/<agente>`, atteso "registro conforme".
- Registro atteso ≈ 1,3–2,1 GB per tutti gli agenti sulle 4 celle principali [I].
- Ripartenza: INTERFACCIA §2.5.
- Riesecuzione pulita (§5.2 p.6 a): `rigioco_pulito.sh`, senza `PREP_VERI`.
- I test del preparatore **non** si rieseguono sui veri veri: usano le istanze di esempio con i veri finti (t04 si salterebbe; il controllo `manifest_veri` del simulatore fermerebbe l'uso misto).

## 6. Riepilogo di tempi e disco [I]

| Passo | Tempo | Disco | Segreto |
|---|---|---|---|
| 0. test con veri finti | ≈ 6 min | trascurabile | no |
| 2. veri | 5–10 min | ≈ 0,7 GB (fuori dal repo) | **S**, solo qui |
| 3. istanze e verifica | ≈ 5–6 h | ≈ 5 GB (`_cache`, ignorata) | no |
| 4. conto | secondi | trascurabile | no |
| 5. registro dei metodi | — | ≈ 1,3–2,1 GB | no |
