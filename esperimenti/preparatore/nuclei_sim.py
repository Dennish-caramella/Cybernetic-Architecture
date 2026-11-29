"""Simulatore dei nuclei abitativi per B0-B6 (congiunta §5.3, §5.1 B4/B6, §3.6, §5.5; INTERFACCIA.md). Non restituisce mai utilità:
solo istanza pubblica, liste, risposte accetto/rifiuto, veti e segnali deviati.
Istanze da $PREP_ISTANZE (default: istanza_esempio/ accanto a questo file); verità da $PREP_VERI (percorso non comunicato ai metodi).
API pubblica: istanza, criteri, lista, risposte, veti, segnale_deviato."""
import json, os
import numpy as np

QUI = os.path.dirname(os.path.abspath(__file__))
_S = {}  # stato della sola coppia (cella, r) corrente


def istanza(cella, r):
    """Istanza pubblica: dict di array (vedi INTERFACCIA.md §1) più 'par' (parametri della cella) e 'hash' (SHA-256 dei componenti)."""
    d = os.environ.get("PREP_ISTANZE", os.path.join(QUI, "istanza_esempio"))
    m = json.load(open(os.path.join(d, cella, f"r{r:03d}.json")))
    out = dict(par=m["par"], hash=m["componenti"])
    for h in m["componenti"].values():
        with np.load(os.path.join(d, "_comp", h + ".npz")) as z: out.update({k: z[k] for k in z.files})
    return out


def criteri(ist):
    """Dati pubblici -> X (N,L,5) criteri in [0,1], P (N,L,2) penalità (tempo, costo) con α = λ = 1, c (N,L) costo €/mese (§3.0)."""
    tb = np.asarray(ist["tbar"], float); B = np.asarray(ist["budget"], float)[:, None]
    c = np.asarray(ist["cstar"], float)[None, :] * np.asarray(ist["mq"], float)[:, None] / 12
    N, L = tb.shape; one = np.ones((N, 1))
    X = np.stack([1 - np.minimum(1, tb / 90), np.clip((B - c) / B, 0, 1)] + [one * np.asarray(ist[k], float)[None, :] for k in ("x2", "x3", "x4")], -1)
    return X, np.stack([np.maximum(0, tb - 45) / 45, np.maximum(0, c - B) / B], -1), c


def _std(u):  # standardizzazione sui lotti dell'istanza (ddof 0); varianza nulla -> 0 [H]
    s = u.std(1, keepdims=True); return np.where(s > 0, (u - u.mean(1, keepdims=True)) / np.where(s > 0, s, 1), 0.0)


def _stato(cella, r):
    if _S.get("chiave") == (cella, r): return _S
    import veri
    ist = istanza(cella, r); p = ist["par"]; N, L = ist["tbar"].shape
    _, gb, gc = veri.flussi(r)
    z = _std(veri.utilita(ist))  # utilità vera prima dell'esito (omofili: quota del bacino dell'istanza)
    uhat = z + p["sigma"] * gb.standard_normal((N, L))  # autovalutazione (§5.3), flusso [3](b)
    u1, u2, us = gc.random((N, p["K"])), gc.random((N, p["K"])), gc.random(N)  # flusso [3](c), ordine del §5.5
    V = veri.param(ist)
    _S.clear(); _S.update(chiave=(cella, r), ist=ist, z=z, uhat=uhat, u=(u1, u2), us=us,
                          omofilo=(V["tipo"][ist["riga"]] == 1) if "tipo" in V else np.zeros(N, bool),
                          jpref=V["W"][ist["riga"]].argmax(1), lpref=uhat.argmax(1))
    return _S


def lista(cella, r, proposte=None, gamma=0.0, delta=0.0, devia=None):
    """Liste inviate (N, kmax) di posizioni di lotto, -1 = vuoto. proposte (N,K): i K lotti proposti (B6, B6-placebo, B6-U); None per B1, B4, B5.
    gamma: spinta di forma A; delta: spinta di forma B. devia = (i, 'tronca3' | 'scambia12') cambia la sola lista del nucleo i."""
    s = _stato(cella, r); p = s["ist"]["par"]; uh = s["uhat"]; N, L = uh.shape; ii = np.arange(N)[:, None]
    M = np.zeros((N, L), bool)
    if proposte is not None: proposte = np.asarray(proposte); M[ii, proposte] = True
    if p["m1"]: M[ii, np.argsort(-np.where(M, -np.inf, uh), 1, kind="stable")[:, :p["m1"]]] = True  # m' migliori per û non già proposti
    pm = s["ist"]["perm4"].astype(int); add = ~np.take_along_axis(M, pm, 1); add &= np.cumsum(add, 1) <= p["m"]  # m casuali, flusso [4]
    np.put_along_axis(M, pm, np.take_along_axis(M, pm, 1) | add, 1)
    sc = uh
    if delta and proposte is not None: sc = uh.copy(); sc[ii, proposte] += delta
    k = min(p["kmax"], L); out = np.argsort(-np.where(M, sc, -np.inf), 1, kind="stable")[:, :k]
    out[np.arange(k)[None, :] >= M.sum(1)[:, None]] = -1
    if gamma and proposte is not None:
        ks = proposte[np.arange(N), uh[ii, proposte].argmax(1)]  # k*: il migliore dei proposti secondo û
        for i in np.flatnonzero(s["us"] < gamma):
            row = [x for x in out[i] if x != ks[i] and x >= 0]
            out[i] = np.r_[[ks[i]] + row, [-1] * k][:k] if ks[i] in out[i] else np.r_[[ks[i]] + row[:k - 1], [-1] * k][:k]
    if devia:
        i, d = devia
        if d == "tronca3": out[i, 3:] = -1
        elif d == "scambia12": out[i, :2] = out[i, [1, 0]]
        else: raise ValueError(d)
    return out


def risposte(cella, r, giro, proposte, devia=None):
    """Accetto (True) / rifiuto per ogni proposta (N,K), giro 1 o 2; P = σ(β(z − mediana dei z sui L lotti)) (§5.1 B6).
    devia = (i, 'rifiuta'): il nucleo i rifiuta tutto tranne il proprio lotto preferito (massimo di û su tutti i lotti) [H]."""
    s = _stato(cella, r); p = s["ist"]["par"]; z = s["z"]; proposte = np.asarray(proposte); N = len(z)
    assert proposte.shape == (N, p["K"]) and giro in (1, 2)
    pr = 1 / (1 + np.exp(-p["beta"] * (z[np.arange(N)[:, None], proposte] - np.median(z, 1)[:, None])))
    a = s["u"][giro - 1] < pr
    if devia:
        i, d = devia; assert d == "rifiuta"; a[i] = proposte[i] == s["lpref"][i]
    return a


def veti(cella, r, membri, entrante, segnali=None):
    """Veto di ciascun membro (array bool, stesso ordine di membri) sull'ingresso di `entrante` (B4, §5.1).
    Omofilo: vieta se l'entrante è di un'altra categoria e la quota della propria categoria, con l'ingresso, è < 0,5 [H].
    Altri: vietano se la distanza l1 tra segnali proiettati supera la soglia della cella (percentile par['veto']).
    segnali: matrice (N,5) che sostituisce quella dell'istanza (deviazione 'raddoppia'); la soglia resta quella dell'istanza [H]."""
    s = _stato(cella, r); ist = s["ist"]; membri = np.asarray(membri, int)
    if len(membri) == 0: return np.zeros(0, bool)
    w = np.asarray(ist["w"] if segnali is None else segnali, float); w = np.clip(w, 0, None); w = w / np.where(w.sum(1, keepdims=True) > 0, w.sum(1, keepdims=True), 1)
    d = np.abs(w[membri] - w[entrante]).sum(1) > ist["par"]["soglia_veto"][str(ist["par"]["veto"])]
    cm = ist["cat"][membri]; quota = (cm[:, None] == cm[None, :]).sum(1) / (len(membri) + 1)
    return np.where(s["omofilo"][membri], (cm != ist["cat"][entrante]) & (quota < 0.5), d)


def segnale_deviato(cella, r, i):
    """Deviazione 1 (§3.6): segnale proiettato del nucleo i con il peso del criterio preferito (massimo dei pesi veri) raddoppiato e rinormalizzato [H]."""
    s = _stato(cella, r); w = np.clip(np.asarray(s["ist"]["w"][i], float), 0, None)
    w = w / w.sum() if w.sum() > 0 else np.full(5, 0.2); w[s["jpref"][i]] *= 2
    return w / w.sum()
