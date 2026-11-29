"""Verità del confronto: SOLO per nuclei_sim.py e per il valutatore. Gli agenti dei metodi non importano questo file (controllo §5.2 p.6 b).
Legge $PREP_VERI (MANIFEST.json, stati.json, param_<pop>_<gen>.npz; formato in INTERFACCIA.md §4) e controlla gli SHA-256 del MANIFEST."""
import hashlib, json, os
import numpy as np
from nuclei_sim import criteri, _std

_C = {}


def _file(f):
    d = os.environ["PREP_VERI"]; p = os.path.join(d, f)
    if f not in _C:
        man = json.load(open(os.path.join(d, "MANIFEST.json")))
        assert hashlib.sha256(open(p, "rb").read()).hexdigest() == man[f], f"SHA-256 di {f} diverso dal MANIFEST"
        _C[f] = json.load(open(p)) if f.endswith(".json") else dict(np.load(p))
    return _C[f]


def flussi(r):
    """Tre generatori del flusso segreto [3] della replica r: (a) rumore di G2, (b) autovalutazione, (c) feedback e spinte.
    Stati PCG64 di default_rng(SeedSequence([S, r]).spawn(3)[j]), salvati dal preparatore: S non serve qui."""
    out = []
    for st in _file("stati.json")[str(r)]:
        g = np.random.Generator(np.random.PCG64()); g.bit_generator.state = st; out.append(g)
    return out


def param(ist):
    p = ist["par"]; return _file(f"param_{p['pop']}_{p['gen']}.npz")


def quota(ist, esito=None):
    """Quota della categoria di i: senza esito, quella del bacino dell'istanza (simulatore); con esito (N,) di posizioni di lotto (-1 escluso),
    s_i(l) = (n^{-i}_{c(i)l} + 1) / (n^{-i}_l + 1), per ogni lotto (§3.0, D8)."""
    cat = np.asarray(ist["cat"], int); N, L = ist["tbar"].shape
    if esito is None: return np.repeat((np.bincount(cat, minlength=6)[cat] / N)[:, None], L, 1)
    e = np.asarray(esito); n = np.zeros((6, L)); ok = e >= 0; np.add.at(n, (cat[ok], e[ok]), 1)
    me = (e[:, None] == np.arange(L)[None, :]).astype(float)
    return (n[cat] - me + 1) / (n.sum(0)[None, :] - me + 1)


def utilita(ist, esito=None):
    """Utilità vera (N,L) del §3.0. esito=None: forma prima dell'esito (simulatore); con esito: forma del valutatore (omofili con i aggiunto)."""
    X, P, _ = criteri(ist); V = param(ist); i = np.asarray(ist["riga"]); g = ist["par"]["gen"]; N, L = X.shape[:2]
    rum = flussi(ist["par"]["r"])[0].standard_normal((N, L))  # flusso [3](a), estratto per tutti, usato dai soli "rumore"
    U = (V["W"][i][:, None, :] * X).sum(-1)
    if g != "G2": return U - V["A"][i][:, None] * P[..., 0] - V["Lam"][i][:, None] * P[..., 1]
    t = V["tipo"][i]; u = U.copy()
    m = t == 0; xk = np.take_along_axis(X[m], np.repeat(V["kd"][i][m][:, None, None], L, 1), 2)[..., 0]; u[m] = 10 * np.floor(3 * xk) + X[m][..., 1]
    m = t == 1; u[m] = 0.3 * U[m] + 0.7 * quota(ist, esito)[m]
    m = t == 2; u[m] = -np.abs(X[m][..., 4] - V["xs"][i][m][:, None]) + 0.01 * X[m][..., 1]
    m = t == 3; u[m] = U[m] - 10 * (X[m][..., 0] < V["thr"][i][m][:, None])
    m = t == 4; u[m] = _std(U[m]) + rum[m]
    return u - P[..., 0] - P[..., 1]  # α = λ = 1 in G2 [H]
