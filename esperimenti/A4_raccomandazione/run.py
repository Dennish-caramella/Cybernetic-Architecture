"""Test di A4 (pre-registrazione esecuzioni/00_preregistrazione.txt, §3-§5). Uso: python3 run.py  ->  tabelle/A4_esito.json
Solo i 50 lotti sintetici della Base P v4 con il seme pubblico 20261122 (prereg congiunta §5.2 punto 8)."""
import hashlib, importlib.util, json, os, re, sys, time
import numpy as np, pandas as pd
QUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, QUI)
from a4 import proietta, criteri01, proponi, teach_back, aggiorna

SEME, K, L, CH = 20261122, 5, 50, 20000
P4 = os.path.join(QUI, "..", "P_popolazione_v4")
RICH, RICH_SHA = os.path.join(P4, "tabelle", "richiedenti_base.csv.gz"), "5afda2b76720202d87db321f38c00f238978557fd12792cc53472f74a5cbd04e"
ss = np.random.SeedSequence([SEME, 24]).spawn(3)  # [0] feedback, [1] perturbazioni, [2] permutazioni e scelte
ORACOLO = lambda k: (k - 1) / (2 * (L - 1))
sig = lambda z: 1 / (1 + np.exp(-z))
ES = {}


def ic(x):  # media e IC 95% normale sui nuclei
    m, s = float(np.mean(x)), float(np.std(x, ddof=1) / np.sqrt(len(x))); return [m, m - 1.96 * s, m + 1.96 * s]


def g_da_r(r, k):  # guadagno normalizzato: il verso si inverte, quindi gli estremi si scambiano
    m, lo, hi = ic(r); f = lambda v: (0.5 - v) / (0.5 - ORACOLO(k)); return [f(m), f(hi), f(lo)]


def rango(U): return np.argsort(np.argsort(-U, axis=1, kind="stable"), axis=1)  # 0 = migliore


def rK(R, lotti): return np.take_along_axis(R, lotti, 1).mean(1) / (L - 1)


def topk(u, k): return np.sort(np.argsort(-u, axis=1, kind="stable")[:, :k], 1)


def dati():
    assert hashlib.sha256(open(RICH, "rb").read()).hexdigest() == RICH_SHA
    t = pd.read_csv(RICH, usecols=["categoria"])
    sp = importlib.util.spec_from_file_location("p4", os.path.join(P4, "run.py")); p4 = importlib.util.module_from_spec(sp); sp.loader.exec_module(p4)
    G = p4.generatori(t, seme=SEME)  # una volta sull'intera tabella (§2.5 della congiunta)
    U3 = G["W3"] @ G["Xl"].T
    return G, {"W1": (G["W1"], G["U1"]), "dich2": (G["dich2"], G["U2"]), "S01": (G["S01"], U3), "S03": (G["S03"], U3)}


def test_I():
    o = {}
    a = proponi(np.full((1, 5), .2), np.array([[.5] * 5] * 3 + [[.1] * 5]), 2); b = proponi(np.full((1, 5), .2), np.array([[.5] * 5] * 3 + [[.1] * 5]), 10)
    o["I2"] = bool(a["lotti"].tolist() == [[0, 1]] and b["lotti"].tolist() == [[0, 1, 2, 3]])
    o["I3"] = bool(np.allclose(proietta([.3, -.1, .2, 0, 0]), [.6, 0, .4, 0, 0]) and np.allclose(proietta([-1, 0, -2, 0, 0]), .2))
    x0, x1, P = criteri01(np.array([[60., 30.]]), np.array([[1200., 800.]]), np.array([1000.]))
    X = np.zeros((1, 2, 5)); X[..., 0], X[..., 1] = x0, x1; p = proponi(np.array([[.5, .5, 0, 0, 0]]), X, 1, P)
    o["I4"] = bool(np.allclose(p["u"], [[-0.3666667, 0.4333333]], atol=1e-7) and np.allclose(P[0], [[1 / 3, .2], [0, 0]]) and p["lotti"].tolist() == [[1]])
    w = np.full((1, 5), .2); E = np.eye(5)
    a = aggiorna(w, np.array([E[0], np.zeros(5)]), np.array([[0, 1]]), np.array([[True, False]]))
    b = aggiorna(w, E[:3], np.array([[0, 1, 2]]), np.array([[True, False, False]]))
    c = [aggiorna(w, E[:3], np.array([[0, 1, 2]]), np.full((1, 3), v)) for v in (True, False)]
    o["I5"] = bool(np.allclose(a, [.23446192] + [.19138452] * 4, atol=1e-7) and np.allclose(b, [.3, .15, .15, .2, .2], atol=1e-7) and all(np.allclose(x, w) for x in c))
    src = open(os.path.join(QUI, "a4.py")).read()
    o["I6"] = bool(re.findall(r"^\s*(?:import|from)\s+(\S+)", src, re.M) == ["numpy"] and not re.search(r"\bopen\(|np\.load|read_csv|loadtxt|genfromtxt", src))
    return o


def per_segnale(nome, s, U, Xl, rng1, rng2):
    n = len(s); R = rango(U); w = proietta(s); o = {}
    p = proponi(w, Xl, K); lot = p["lotti"]; ES[f"hash_{nome}"] = hashlib.sha256(lot.tobytes()).hexdigest()
    o["I1"] = bool(np.array_equal(proponi(w, Xl, K)["lotti"], lot))
    o["S1_err"] = float(max(np.abs(p["contributi"].sum(-1) - np.take_along_axis(p["u"], lot, 1)).max(),
                            np.abs(p["vantaggio"].sum(-1) - (np.take_along_axis(p["u"], lot, 1) - p["u"].mean(1, keepdims=True))).max()))
    # S2 teach-back
    casi = ok = parita = 0; punti = []; ninf = 0
    for a in range(0, n, CH):
        sl = slice(a, a + CH); ww = w[sl]; uu = p["u"][sl]; tb = teach_back(ww, Xl, lot[sl], uu)
        ninf += int(np.isinf(tb["t"]).sum()); punti.append(tb["punti"][np.isfinite(tb["punti"])])
        base = np.sort(lot[sl], 1)
        for j in range(5):
            f = np.isfinite(tb["t"][:, j]); tj = tb["t"][f, j]; wf = ww[f]; ej = np.eye(5)[j]
            dopo = topk(((1 - tj - 1e-7)[:, None] * wf + (tj + 1e-7)[:, None] * ej) @ Xl.T, K)
            cambia = (dopo != base[f]).any(1) & (dopo == tb["entra"][f, j][:, None]).any(1)
            tm = np.maximum(tj - 1e-7, 0); prima = topk(((1 - tm)[:, None] * wf + tm[:, None] * ej) @ Xl.T, K)
            resta = (tj <= 1e-7) | (prima == base[f]).all(1)
            buono = cambia & resta; casi += int(f.sum()); ok += int(buono.sum())
            if (~buono).any():  # parità numerica: un'altra coppia incrocia entro 1e-7
                idx = np.flatnonzero(f)[~buono]
                for i in idx:
                    sj = ww[i] @ Xl.T; xj = Xl[:, j]; d0 = uu[i][lot[sl][i]][:, None] - uu[i][None, :]; Ad = sj[lot[sl][i]][:, None] - sj[None, :]; Bd = xj[lot[sl][i]][:, None] - xj[None, :]
                    fu = np.setdiff1d(np.arange(L), lot[sl][i]); tt = np.where(Ad > Bd, d0 / np.where(Ad > Bd, Ad - Bd, 1), np.inf)[:, fu].ravel()
                    parita += int(np.sum(np.abs(tt - tb["t"][i, j]) <= 1e-7) >= 2)
    o.update(S2_casi=casi, S2_quota=ok / casi, S2_non_validi=casi - ok, S2_non_validi_per_parita=parita, S2_passa=bool(ok / casi >= .999 and casi - ok == parita))
    punti = np.concatenate(punti)
    ES.setdefault("descrittivo", {})[f"teach_back_{nome}"] = dict(quota_criteri_senza_cambio=ninf / (5 * n), punti_q25_q50_q75=np.percentile(punti, [25, 50, 75]).tolist())
    # S3 certificato + Jaccard
    viol = 0; jac = {}
    for sd in (.01, .05, .1):
        w2 = proietta(w + sd * rng1.standard_normal(w.shape)); l2 = topk(w2 @ Xl.T, K); b = np.sort(lot, 1)
        dentro = np.abs(w2 - w).sum(1) < p["gap"]; uguale = (l2 == b).all(1)
        if sd < .1: viol += int((dentro & ~uguale).sum()); o[f"S3_casi_sotto_gap_s{sd}"] = int(dentro.sum())
        inter = (l2[:, :, None] == b[:, None, :]).any(2).sum(1); jac[sd] = float(np.mean(inter / (2 * K - inter)))
    o["S3_violazioni"] = viol; o["S3_passa"] = viol == 0
    ES["descrittivo"][f"stabilita_{nome}"] = dict(jaccard=jac, quota_gap_sotto_001=float(np.mean(p["gap"] < .01)), gap_mediano=float(np.median(p["gap"])))
    # comprensibilità (proxy): criteri che coprono >= 80% del vantaggio positivo
    V = np.clip(p["vantaggio"], 0, None); Vs = -np.sort(-V, -1); cum = Vs.cumsum(-1) / np.where(Vs.sum(-1, keepdims=True) > 0, Vs.sum(-1, keepdims=True), 1)
    ncrit = (cum < .8).sum(-1) + 1
    ES["descrittivo"][f"comprensibilita_{nome}"] = {str(k): float(np.mean(ncrit == k)) for k in range(1, 8)} | {"ragione_principale_quote": np.bincount(p["ragione"].ravel(), minlength=7).tolist()}
    # C1 permutazioni (5), C2 rimozione di ciascun lotto, C3 monotonia, C4 dominanza, C5 (solo W1)
    b = np.sort(lot, 1); c1 = c2 = c3 = c4 = 0; par = int((p["gap"] == 0).sum())
    for _ in range(5):
        pm = rng2.permutation(L); q = proponi(w, Xl[pm], K)["lotti"]; c1 += int((np.sort(pm[q], 1) != b).any(1).sum())
    for l in range(L):
        keep = np.delete(np.arange(L), l); q = np.sort(keep[proponi(w, Xl[keep], K)["lotti"]], 1); fu = ~(lot == l).any(1)
        c2 += int(((q != b).any(1) & fu).sum())
    for a in range(0, n, CH):
        sl = slice(a, a + CH); m = len(w[sl]); X = np.repeat(Xl[None], m, 0); pl = lot[sl][:, -1]
        j = np.array([rng2.choice(np.flatnonzero(x > 0)) for x in w[sl]]); X[np.arange(m), pl, j] = np.minimum(1, X[np.arange(m), pl, j] + .1)
        c3 += int((~(proponi(w[sl], X, K)["lotti"] == pl[:, None]).any(1)).sum())
        pos = w[sl] > 0; ge = (Xl[:, None, :] >= Xl[None, :, :]).all(-1)  # ge[e,p]
        gt = (Xl[:, None, :] > Xl[None, :, :])[None] & pos[:, None, None, :]
        dom = ge[None] & gt.any(-1)  # (m,e,p): e domina p in senso stretto per il nucleo
        inK = np.zeros((m, L), bool); inK[np.arange(m)[:, None], lot[sl]] = True
        c4 += int((dom & ~inK[:, :, None] & inK[:, None, :]).any((1, 2)).sum())
    o.update(C1_diversi=c1, C2_diversi=c2, C3_esce=c3, C4_dominati=c4, parita_esatte_gap0=par)
    if nome == "W1": o["C5_diversi"] = int((topk(U, K) != b).any(1).sum())
    # V: qualità al primo giro
    for k in (3, 5, 10):
        rr = rK(R, proponi(w, Xl, k)["lotti"]); o[f"V_r_K{k}"] = ic(rr); o[f"V_g_K{k}"] = g_da_r(rr, k)
        if k == K: ES.setdefault("_r", {})[nome] = rr
    return o


def feedback(s, U, Xl, k=K, passo=.1, beta=5., giri=2, verita=None):  # simulatore dei test (§3): risposte dalla regola del §5.1
    rng = np.random.default_rng(ss[0]); R = rango(U); Z = (U - U.mean(1, keepdims=True)) / U.std(1, keepdims=True)
    med = np.median(Z, 1, keepdims=True); w = proietta(s); r = [rK(R, proponi(w, Xl, k)["lotti"])]; dist = []
    for _ in range(giri):
        if verita is not None: dist.append([float(np.abs(w - verita).sum(1).mean()), float(np.mean((w * verita).sum(1) / np.linalg.norm(w, axis=1) / np.linalg.norm(verita, axis=1)))])
        lot = proponi(w, Xl, k)["lotti"]; acc = rng.random(lot.shape) < sig(beta * (np.take_along_axis(Z, lot, 1) - med))
        w = aggiorna(w, Xl, lot, acc, passo); r.append(rK(R, proponi(w, Xl, k)["lotti"]))
    if verita is not None: dist.append([float(np.abs(w - verita).sum(1).mean()), float(np.mean((w * verita).sum(1) / np.linalg.norm(w, axis=1) / np.linalg.norm(verita, axis=1)))])
    return r, dist


def main():
    t0 = time.time(); G, S = dati(); Xl = G["Xl"]; rng1, rng2 = (np.random.default_rng(x) for x in ss[1:])
    ES["n_nuclei"], ES["L"], ES["K"] = len(G["W1"]), L, K
    ES["I"] = test_I(); print("I", ES["I"], flush=True)
    for nome, (s, U) in S.items():
        ES[nome] = per_segnale(nome, s, U, Xl, rng1, rng2); print(nome, {k: v for k, v in ES[nome].items() if not k.startswith("V_r")}, round(time.time() - t0), flush=True)
    r = ES.pop("_r"); d = r["S01"] - r["S03"]; m, lo, hi = ic(d); f = 0.5 - ORACOLO(K)
    ES["V2_diff_g_S01_S03"] = [-m / f, -hi / f, -lo / f]
    # per tipo di G2 e strategici (solo riportato)
    ES["descrittivo"]["G2_g_per_tipo"] = {nm: g_da_r(r["dich2"][G["tipo2"] == i], K) for i, nm in enumerate(["lessicografici", "omofili", "polarizzati", "soglia", "rumore"])}
    ES["descrittivo"]["G2_g_strategici"] = {"strat": g_da_r(r["dich2"][G["strat2"]], K), "non_strat": g_da_r(r["dich2"][~G["strat2"]], K)}
    # F: feedback in due giri
    F = {}
    for nome, (s, U) in S.items():
        rr, dist = feedback(s, U, Xl, verita={"W1": G["W1"], "S01": G["W3"], "S03": G["W3"]}.get(nome))
        F[nome] = dict(r_giri=[ic(x)[0] for x in rr], delta_K3_K1=ic(rr[2] - rr[0]), sovrapposizione_media_K1_K3=None, distanza_l1_coseno_giri=dist)
        for k, ps, b in ((3, .1, 5.), (10, .1, 5.), (5, .02, 5.), (5, .5, 5.), (5, .1, 1.), (5, .1, 20.)):
            rr2, _ = feedback(s, U, Xl, k, ps, b); F[nome][f"delta_K{k}_passo{ps}_beta{b}"] = ic(rr2[2] - rr2[0])
        print("F", nome, F[nome]["delta_K3_K1"], round(time.time() - t0), flush=True)
    for nome in ("W1", "S01", "S03"):
        _, dist = feedback(S[nome][0], S[nome][1], Xl, giri=20, verita=G["W1"] if nome == "W1" else G["W3"]); F[nome]["curva_20_giri_l1_coseno"] = dist
    ES["F"] = F
    # sovrapposizione K(1) ∩ K(3): rifaccio i due giri tenendo gli insiemi
    for nome, (s, U) in S.items():
        rng = np.random.default_rng(ss[0]); Z = (U - U.mean(1, keepdims=True)) / U.std(1, keepdims=True); med = np.median(Z, 1, keepdims=True); w = proietta(s); K1 = proponi(w, Xl, K)["lotti"]
        for _ in range(2):
            lot = proponi(w, Xl, K)["lotti"]; w = aggiorna(w, Xl, lot, rng.random(lot.shape) < sig(5 * (np.take_along_axis(Z, lot, 1) - med)))
        K3 = proponi(w, Xl, K)["lotti"]; F[nome]["sovrapposizione_media_K1_K3"] = float((K3[:, :, None] == K1[:, None, :]).any(2).sum(1).mean() / K)
    # tempo a 8.000 x 40 su dati finti
    rg = np.random.default_rng(ss[2]); w = rg.dirichlet(np.ones(5), 8000); X = rg.random((8000, 40, 5)); P = np.zeros((8000, 40, 2)); a = time.time()
    p = proponi(w, X, K, P); teach_back(w, X, p["lotti"], p["u"], P); ES["descrittivo"]["secondi_8000x40_proponi_teach_back"] = round(time.time() - a, 3)
    # esito
    T = {k: ES["I"][k] for k in ("I2", "I3", "I4", "I5", "I6")}
    T["I1"] = all(ES[n]["I1"] for n in S)
    T["S1"] = all(ES[n]["S1_err"] <= 1e-9 for n in S); T["S2"] = all(ES[n]["S2_passa"] for n in S); T["S3"] = all(ES[n]["S3_passa"] for n in S)
    T["C1"] = all(ES[n]["C1_diversi"] == 0 for n in S); T["C2"] = all(ES[n]["C2_diversi"] == 0 for n in S)
    T["C3"] = all(ES[n]["C3_esce"] == 0 for n in S); T["C4"] = all(ES[n]["C4_dominati"] == 0 for n in S); T["C5"] = ES["W1"]["C5_diversi"] == 0
    T["V1"] = ES["S01"]["V_g_K5"][1] >= .5; T["V2"] = ES["S03"]["V_g_K5"][1] > 0 and ES["V2_diff_g_S01_S03"][1] > 0; T["V3"] = ES["dich2"]["V_g_K5"][1] > 0
    T["F1"] = F["S03"]["delta_K3_K1"][2] < 0; T["F2"] = F["W1"]["delta_K3_K1"][2] <= .02
    ES["test"] = {k: bool(v) for k, v in T.items()}; ES["A4_passa"] = all(T.values()); ES["secondi"] = round(time.time() - t0)
    os.makedirs(os.path.join(QUI, "tabelle"), exist_ok=True)
    json.dump(ES, open(os.path.join(QUI, "tabelle", "A4_esito.json"), "w"), indent=1, default=lambda x: x.tolist() if hasattr(x, "tolist") else str(x))
    print(json.dumps(ES["test"]), "A4_passa", ES["A4_passa"])


if __name__ == "__main__":
    main()
