"""Prova esplorativa E (prereg/01_esplorativa_B2_forte.md §2): bracci B2-T, B2-TI, B6-T. I file sigillati di B2 e B6 non si toccano: si importano.
Uso: python3 -I bracci.py <cella> <r0> <r1> <cartella_uscita> [B2-T,B2-TI,B6-T]
- B2-T:  programma di B2 (risolvi, w̄ Independent Markets) sui soli nuclei con in_T; gli altri esclusi (−1).
- B2-TI: come B2-T, con utilità individuale proietta(w_i)·x̃_iℓ al posto di w̄·x̃_iℓ (descrittivo).
- B6-T:  corsa B6 identica (proposte, risposte, pesi); poi accettazione differita con lista vuota per chi non è in T*.
Scrive esito_sigillato.csv.gz, tempi.csv, SIGILLO.txt (stesso formato dei metodi). B6-T apre una Corsa B6: serve un PREP_REGISTRO proprio."""
import hashlib, importlib.util, os, sys, time
import numpy as np, pandas as pd

ESP = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def carica(nome, f):
    s = importlib.util.spec_from_file_location(nome, os.path.join(ESP, f)); m = importlib.util.module_from_spec(s); s.loader.exec_module(m)
    return m


B2 = carica("b2", "B2_ottimizzazione/metodo.py"); ns = B2.ns


def b2_t(I, individuale=False):
    X, _, _ = ns.criteri(I); W = B2.proietta(I["w"]); T = np.flatnonzero(I["in_T"])
    U = (X[T] * W[T, None, :]).sum(2) if individuale else X[T] @ B2.pesi_comuni(W, I["par"]["pesi"])
    lt, reg = B2.risolvi(U, I["q"], I["R"], I["cat"][T], I["banda"][T])
    if lt is None: sys.exit(f"RIPIEGO §5.4: nessuna soluzione entro {B2.LIMITE} s")
    lot = np.full(len(X), -1); lot[T] = lt
    return lot, B2.tipi(lot, I["R"], I["cat"], I["banda"], I["lotteria"])


def b6_t(cella, r):
    B6 = sys.modules.get("b6") or carica("b6", "B6_proposta/metodo.py"); sys.modules["b6"] = B6
    e = B6.esegui(cella, r, "B6"); I = e["ist"]; li = e["liste"].copy(); li[~I["in_T"]] = -1
    return B6.da(li, I, I["par"]["ordine"] == "aperti_prima")


def main(cella, r0, r1, out, bracci):
    os.makedirs(out, exist_ok=True); es, tempi, righe = [], [], []
    for r in range(r0, r1):
        for b in bracci:
            t0 = time.perf_counter()
            lot, tipo = b6_t(cella, r) if b == "B6-T" else b2_t(ns.istanza(cella, r), b == "B2-TI")
            tempi.append(dict(cella=cella, replica=r, variante=b, secondi=time.perf_counter() - t0))
            righe.append(f"replica {cella} {b} {r} {B2.sha_replica(lot, tipo)}")
            es.append(pd.DataFrame(dict(cella=cella, replica=r, variante=b, nucleo=np.arange(len(lot)), lotto=lot, tipo_posto=tipo)))
        print(cella, r, flush=True)
    pd.concat(es).to_csv(os.path.join(out, "esito_sigillato.csv.gz"), index=False, compression=dict(method="gzip", mtime=0))
    pd.DataFrame(tempi).to_csv(os.path.join(out, "tempi.csv"), index=False)
    sig = [f"{hashlib.sha256(open(os.path.join(out, f), 'rb').read()).hexdigest()}  {f}" for f in ("esito_sigillato.csv.gz", "tempi.csv")]
    open(os.path.join(out, "SIGILLO.txt"), "w").write("\n".join(sig + righe) + "\n")


if __name__ == "__main__":
    a = sys.argv[1:]
    if len(a) not in (4, 5): sys.exit(__doc__)
    main(a[0], int(a[1]), int(a[2]), a[3], (a[4] if len(a) == 5 else "B2-T,B2-TI,B6-T").split(","))
