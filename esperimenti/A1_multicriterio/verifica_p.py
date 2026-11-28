"""I1/I5: rigenera la popolazione base della Base P v4 (codice congelato, seme 20261122), ne controlla l'hash di contenuto
e confronta i nuclei residenti per NIL con la cache usata da run.py. Non scrive nulla nella Base P."""
import importlib.util, json, os, sys
import numpy as np, pandas as pd
QUI = os.path.dirname(os.path.abspath(__file__)); PV4 = os.path.join(QUI, "..", "P_popolazione_v4")
sys.path.insert(0, PV4)
spec = importlib.util.spec_from_file_location("p_v4", os.path.join(PV4, "run.py")); P = importlib.util.module_from_spec(spec); spec.loader.exec_module(P)
t, anc, D, rep, _ = P.genera(P.SEME, False, **P.SCENARI["base"]); t["tip"] = t.tip.astype(int)
h = P.hash_contenuto(t[[c for c in P.COL if c in t.columns]], anc)
cache = pd.read_csv(os.path.join(QUI, "..", "_cache", "P_popolazione_v4", "out", "nuclei_base_20261122.csv.gz"), usecols=["origine", "nil"])
conta = lambda d: d[d.origine == "residente"].nil.round().astype(int).value_counts().sort_index()
a, b = conta(t), conta(cache)
out = dict(hash_contenuto=h, atteso="61373daf2922511d50d78c91e378b9ba61890cd440ea519461d25c42c539d11f",
           hash_ok=h == "61373daf2922511d50d78c91e378b9ba61890cd440ea519461d25c42c539d11f",
           residenti_rigenerati=int(a.sum()), residenti_cache=int(b.sum()), per_nil_uguali=bool(a.equals(b)))
json.dump(out, open(os.path.join(QUI, "tabelle", "verifica_p.json"), "w"), indent=1); print(out)
