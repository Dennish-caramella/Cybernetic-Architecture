"""B0, lotteria (congiunta §5.1 B0; casualità interna §5.5, k = 0). Usa dell'istanza solo `q` e `lotteria` (INTERFACCIA §1.2); niente simulatore, niente veri.
Uso: python3 -I metodo.py <cella> <r0> <r1> <cartella_uscita>   -> repliche r0, ..., r1-1.
Scrive in coda in <cartella_uscita>: esito_sigillato.csv.gz, tempi.csv e le righe `replica <cella> B0 <r> <sha256>` di SIGILLO.txt
(formato .csv.gz: deviazione del 29/11). Le repliche già presenti in SIGILLO.txt si saltano. Le righe `<sha256>  <file>` si aggiungono
alla chiusura con `sha256sum`."""
import hashlib, os, sys, time
import numpy as np, pandas as pd

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "preparatore"))
import nuclei_sim  # solo nuclei_sim.istanza


def b0(q, lotteria, r):
    """Lotto (N,) di ogni nucleo, -1 = escluso. In ordine di lotteria (0 = priorità più alta), ogni nucleo riceve un lotto estratto
    in modo uniforme tra quelli con posti liberi (una chiamata rng.integers per nucleo, sui lotti liberi in ordine di posizione),
    finché c'è capacità. Nessuna riserva."""
    rng = np.random.default_rng(np.random.SeedSequence([20261128, int(r), 0]))
    lib = np.asarray(q, np.int64).copy(); lotto = np.full(len(lotteria), -1, np.int32)
    for i in np.argsort(lotteria, kind="stable"):
        aperti = np.flatnonzero(lib > 0)
        if not len(aperti): break
        l = aperti[rng.integers(len(aperti))]; lotto[i] = l; lib[l] -= 1
    return lotto


def sha(lotto, tipo):  # SHA-256 per replica (INTERFACCIA §3)
    return hashlib.sha256(np.asarray(lotto, "<i4").tobytes() + np.asarray(tipo, "<i1").tobytes()).hexdigest()


def _coda(path, df):
    df.to_csv(path, mode="a", header=not os.path.exists(path), index=False)


def main(cella, r0, r1, out):
    os.makedirs(out, exist_ok=True); sig = os.path.join(out, "SIGILLO.txt")
    fatte = {tuple(x.split()[1:4]) for x in open(sig) if x.startswith("replica ")} if os.path.exists(sig) else set()
    for r in range(r0, r1):
        if (cella, "B0", str(r)) in fatte: continue
        t = time.perf_counter()
        ist = nuclei_sim.istanza(cella, r); lotto = b0(ist["q"], ist["lotteria"], r)
        tipo = np.where(lotto >= 0, 2, -1).astype(np.int8)  # 2 = posto aperto, -1 = escluso
        s = time.perf_counter() - t
        _coda(os.path.join(out, "esito_sigillato.csv.gz"), pd.DataFrame(dict(
            cella=cella, replica=r, variante="B0", nucleo=np.arange(len(lotto)), lotto=lotto, tipo_posto=tipo)))
        _coda(os.path.join(out, "tempi.csv"), pd.DataFrame(dict(cella=[cella], replica=[r], variante=["B0"], secondi=[s])))
        with open(sig, "a") as f: f.write(f"replica {cella} B0 {r} {sha(lotto, tipo)}\n")


if __name__ == "__main__":
    c, a, b, o = sys.argv[1:5]; main(c, int(a), int(b), o)
