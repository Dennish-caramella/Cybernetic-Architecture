"""Fase `metriche` del valutatore con rinomina in lettura (deviazione del 8/12: il disco non basta per una copia rinominata).
La esegue il coordinatore, dopo la chiusura di tutti i sigilli. Uso:
  python3 -I metriche_cieche.py <chiave.json fuori dal repo> <cartella SIGILLO anonimi, fuori dal repo>
1. Elenca i blocchi sigillati in esperimenti/_cache/sigilli/B*/ (cartelle con SIGILLO.txt ed esito o spinta).
2. Crea (o rilegge) la chiave {codice: variante} con codici casuali; ne stampa solo lo SHA-256.
3. Scrive per ogni blocco una copia del SIGILLO.txt con le varianti sostituite dai codici.
4. Esegue valuta.fase_metriche (codice congelato, non modificato) leggendo i file originali: ogni tabella letta con una colonna
   `variante` passa per la stessa sostituzione; spinta.csv.gz riceve il codice di B6. Le uscite contengono solo codici."""
import hashlib, json, os, secrets, sys
import pandas as pd

QUI = os.path.dirname(os.path.abspath(__file__)); SIG = os.path.join(QUI, "..", "_cache", "sigilli")
chiave_f, sig_anon = sys.argv[1], sys.argv[2]
blocchi = sorted(r for r, _, f in os.walk(SIG) if "SIGILLO.txt" in f and ("esito_sigillato.csv.gz" in f or "spinta.csv.gz" in f)
                 and "_interrotti" not in r and os.environ.get("METRICHE_SOLO", "") in r)  # METRICHE_SOLO: solo per le prove
nomi = {x.split()[2] for b in blocchi for x in open(os.path.join(b, "SIGILLO.txt")) if x.startswith("replica ")} | {"B6"}
chiave = json.load(open(chiave_f)) if os.path.exists(chiave_f) else {}
for v in sorted(nomi - set(chiave.values())):
    c = "M" + secrets.token_hex(3)
    while c in chiave: c = "M" + secrets.token_hex(3)
    chiave[c] = v
json.dump(chiave, open(chiave_f, "w"), indent=1); inv = {v: k for k, v in chiave.items()}
print("blocchi:", len(blocchi), "codici:", len(chiave), "SHA-256 della chiave:", hashlib.sha256(open(chiave_f, "rb").read()).hexdigest(), flush=True)
os.makedirs(sig_anon, exist_ok=True); arg = []
for i, b in enumerate(blocchi):
    s = os.path.join(sig_anon, f"{i:05d}.txt")
    with open(s, "w") as f:
        for x in open(os.path.join(b, "SIGILLO.txt")):
            p = x.split()
            f.write(" ".join(p[:2] + [inv[p[2]]] + p[3:]) + "\n" if p and p[0] == "replica" else x)
    arg.append(f"{b}::{s}")
sys.path.insert(0, QUI); import valuta
_rc = pd.read_csv
def letto(*a, **k):
    if str(a[0]).endswith("b4_registro.csv.gz") and not k.get("chunksize"):  # valuta usa solo nunique(nucleo) per
        # (cella, variante, replica, evento): leggere quelle colonne senza duplicati dà lo stesso risultato con poca memoria
        k = dict(k, usecols=["cella", "variante", "replica", "evento", "nucleo"], dtype={"cella": "category", "variante": "category", "evento": "category", "replica": "int32", "nucleo": "int32"})
        r = _rc(*a, **k).drop_duplicates()
    elif str(a[0]).endswith("deviazioni.csv.gz") and not k.get("chunksize"):  # i file con la sola intestazione
        r = _rc(*a, **k)                                                        # si leggono con colonne intere (dev. 9/12)
        for c in ("replica", "nucleo", "lotto"):
            if c in r.columns: r[c] = r[c].astype("int64")
    else:
        r = _rc(*a, **k)
    def m(df): return df.assign(variante=df.variante.map(lambda v: inv.get(v, v))) if "variante" in df.columns else df
    return (m(x) for x in r) if k.get("chunksize") else m(r)
valuta.pd.read_csv = letto
os.environ["CONFRONTO_SPINTA_VARIANTE"] = inv["B6"]
valuta.fase_metriche(arg)
print("metriche scritte in", valuta.OUT(), flush=True)
