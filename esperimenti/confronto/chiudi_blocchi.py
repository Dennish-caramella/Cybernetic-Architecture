"""Chiusura dei blocchi di un metodo i cui SIGILLO.txt per blocco sono incompleti (B0: mancano le righe dei file;
B1: il sigillo per blocco non c'è). Uso: python3 -I chiudi_blocchi.py <cartella del metodo in _cache/sigilli>
Per ogni cartella che contiene esito_sigillato.csv.gz scrive SIGILLO.txt: SHA-256 di ogni file presente (tranne SIGILLO e
_log), poi `replica <cella> <variante> <r> <sha256>` con sha256(lotto <i4 + tipo_posto <i1) sui nuclei in ordine (INTERFACCIA §3).
Un SIGILLO.txt già presente si conserva come SIGILLO_metodo.txt; le righe di replica devono coincidere (altrimenti si ferma)."""
import hashlib, os, sys
import numpy as np, pandas as pd

for radice, _, file in os.walk(sys.argv[1]):
    if "esito_sigillato.csv.gz" not in file:
        continue
    e = pd.read_csv(os.path.join(radice, "esito_sigillato.csv.gz"), dtype={"variante": str}).sort_values(["cella", "variante", "replica", "nucleo"], kind="stable")
    rep = [f"replica {c} {v} {r} {hashlib.sha256(np.asarray(g.lotto, '<i4').tobytes() + np.asarray(g.tipo_posto, '<i1').tobytes()).hexdigest()}"
           for (c, v, r), g in e.groupby(["cella", "variante", "replica"], sort=True)]
    sig = os.path.join(radice, "SIGILLO.txt")
    if os.path.exists(sig):
        vecchie = sorted(x.strip() for x in open(sig) if x.startswith("replica "))
        if vecchie and vecchie != sorted(rep):
            sys.exit(f"righe di replica diverse in {sig}")
        os.replace(sig, os.path.join(radice, "SIGILLO_metodo.txt"))
    righe = [f"{hashlib.sha256(open(os.path.join(radice, f), 'rb').read()).hexdigest()}  {f}" for f in sorted(file)
             if f not in ("SIGILLO.txt", "SIGILLO_metodo.txt", "_log.txt") and not f.startswith(".")]
    open(sig, "w").write("\n".join(righe + rep) + "\n")
print("chiusi i blocchi in", sys.argv[1])
