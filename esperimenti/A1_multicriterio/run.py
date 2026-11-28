"""A1 multicriterio, primo tempo (ticket #21): criteri 2 e 4 dei lotti, superficie dei NIL, SMAA parziale sui criteri
{1, 2, 4} per categoria con sensibilità. Regole: esecuzioni/00_preregistrazione.txt (SHA-256 68e47177…a459).
Uso: python3 -I run.py [--semi-extra]   (--semi-extra: solo R3, analisi principale con SEME_A1+1 e +2)."""
import hashlib, json, os, sys
import numpy as np, pandas as pd, geopandas as gpd
from scipy.stats import spearmanr

QUI = os.path.dirname(os.path.abspath(__file__)); ESP = os.path.join(QUI, "..")
TAB = os.path.join(QUI, "tabelle"); CACHE = os.path.join(ESP, "_cache", "A1_multicriterio")
SEME_A1, M, K, M_CONF = 2121, 100_000, 10, 20_000                                    # [H] prereg §4
H_DS964 = "780dfb9b3d18b11fd905e53c7faf634c2fdde76d057362da47e41505b66ccd4d"
URL_DS964 = ("https://dati.comune.milano.it/dataset/e8e765fc-d882-40b8-95d8-16ff3d39eb7c/resource/"
             "9c4e0776-56fc-4f3d-8a90-f4992a3be426/download/ds964_nil_wm.geojson")
CAT = ["famiglie con figli minorenni", "anziani soli", "giovani soli e nuovi arrivati", "studenti fuori sede",
       "giovani coppie", "nessuna categoria", "tutti"]
sha = lambda p: hashlib.sha256(open(p, "rb").read()).hexdigest()


def ds964():
    p = os.path.join(CACHE, "ds964", "ds964_nil_wm.geojson")
    if not os.path.exists(p):
        import urllib.request; os.makedirs(os.path.dirname(p), exist_ok=True); urllib.request.urlretrieve(URL_DS964, p)
    if sha(p) != H_DS964:                       # regola F3: si usa la copia della Base P
        p = os.path.join(ESP, "_cache", "P_popolazione", "raw", "ds964_nil.geojson")
    assert sha(p) == H_DS964; return p


def lotti():
    g = gpd.read_file(os.path.join(ESP, "L_lotti_v7", "lotti_v7.gpkg"), layer="lotti")
    g = g[g.classe != "area di attivazione"].copy()
    ed, ri, gfu = g.classe == "lotto edificabile", g.classe == "lotto da riusare", g.classe.str.startswith("edificabile per")
    base = (ed & (g.id != "E00170")) | (ri & (g.cap_recupero > 0))
    g["recupero"] = ri.values                                                         # c* "R1 recupero"; GFU = nuovo [H]
    B = {"principale": base, "F1_con_E00170": base | (g.id == "E00170"), "F2_con_riuso_cap0": base | (ri & (g.cap_recupero == 0)),
         "F3_senza_AdP": base & (g.gruppo_ambito != "ADP"), "F4_senza_riuso": base & ~ri, "F5_con_GFU": base | gfu,
         "F6_senza_E00205": base & (g.id != "E00205")}
    return g.reset_index(drop=True), {k: v.values for k, v in B.items()}


def nil_tab():
    n = gpd.read_file(ds964()).to_crs(32632)
    p = pd.read_csv(os.path.join(ESP, "_cache", "P_popolazione_v4", "out", "nuclei_base_20261122.csv.gz"), usecols=["origine", "nil"])
    p = p[p.nil.notna()]; p["nil"] = p.nil.round().astype(int)
    c = lambda o: n.ID_NIL.map(p[p.origine == o].nil.value_counts()).fillna(0).astype(int)
    t = pd.DataFrame(dict(nil_id=n.ID_NIL.astype(int), nil_nome=n.NIL, area_m2=n.area.round(1), shape_area=n.Shape_Area.round(1),
                          residenti=c("residente"), nuovi_arrivi=c("nuovo arrivo")))
    t["densita"] = t.residenti / (t.area_m2 / 1e6); t["densita_con_arrivi"] = (t.residenti + t.nuovi_arrivi) / (t.area_m2 / 1e6)
    return t.sort_values("nil_id").reset_index(drop=True)


def pct(v, ref):
    """Rango percentile rispetto a ref (prereg §3): (#{<v} + (#{=v} − 1)/2)/(n − 1), in [0,1]; per v in ref = (r̄−1)/(n−1)."""
    ref = np.sort(np.asarray(ref, float)); v = np.asarray(v, float)
    lo, hi = np.searchsorted(ref, v, "left"), np.searchsorted(ref, v, "right")
    return np.clip((lo + (hi - lo - 1) / 2) / (len(ref) - 1), 0, 1)


def richiedenti():
    r = pd.read_csv(os.path.join(ESP, "P_popolazione_v4", "tabelle", "richiedenti_base.csv.gz"), low_memory=False,
                    usecols=["origine", "categoria", "mq", "budget", "canone_mese", "idoneo_dsu"])
    s = r.origine == "studente"; r["mq"] = r.mq.where(~s, 45.0)                       # DD-2 (a)
    r["target"] = ((~s) & (r.canone_mese > r.budget)) | (s & (r.idoneo_dsu.astype(str) == "True"))  # DD-1 (b)
    return r


def x1(r, regione="tarata", q="cstar_q50"):
    c = pd.read_csv(os.path.join(ESP, "E_economia_v2", "tabelle", "c_star_per_regione.csv"))
    c = c[(c["T"] == 60) & c.regione.str.startswith(regione)].set_index("variante")[q]
    f = lambda cs: np.clip((r.budget.values - cs * r.mq.values / 12) / r.budget.values, 0, 1)
    return f(c["nuovo"]), f(c["R1 recupero"])


def smaa(X2, X4, rec, s_new, s_rec, rng, m=M, k=K, tie=True):
    """SMAA-2 a livello di nucleo su {1,2,4}: estrazione = (nucleo uniforme, w ~ Dirichlet(1,1,1)). Restituisce b (n,k),
    pesi centrali (n,3), conteggi da primo. tie=True: pari merito rotti a caso; False: per indice di lotto."""
    n = len(X2); b = np.zeros((n, k)); wc = np.zeros((n, 3)); kp = tenuti(X2, X4, rec, s_new, s_rec, k); X2, X4, rec = X2[kp], X4[kp], rec[kp]
    for s0 in range(0, m, 5000):
        c = min(5000, m - s0); i = rng.integers(len(s_new), size=c); w = rng.dirichlet(np.ones(3), c)
        U = w[:, :1] * np.where(rec[None], s_rec[i, None], s_new[i, None]) + w[:, 1:2] * X2[None] + w[:, 2:] * X4[None]
        o = kp[np.lexsort((rng.random(U.shape) if tie else np.broadcast_to(np.arange(len(kp)), U.shape), -U), axis=-1)[:, :k]]
        for r in range(k): b[:, r] += np.bincount(o[:, r], minlength=n)
        np.add.at(wc, o[:, 0], w)
    f = b[:, 0].copy()
    return b / m, np.divide(wc, f[:, None], out=np.full_like(wc, np.nan), where=f[:, None] > 0), f


def tenuti(X2, X4, rec, s_new, s_rec, k=K):
    """Lotti che possono stare nei primi k. Escluso chi ha >= k lotti che lo superano per ogni w > 0 e ogni nucleo: x2 e x4 non
    peggiori, classe non peggiore (s_rec >= s_new per ogni nucleo, controllato), e x2 o x4 strettamente migliore. Esatto."""
    assert (s_rec >= s_new).all()
    d = ((X2[None] >= X2[:, None]) & (X4[None] >= X4[:, None]) & (rec[None] >= rec[:, None]) & ((X2[None] > X2[:, None]) | (X4[None] > X4[:, None]))).sum(1)
    return np.where(d < k)[0]


def confidenza(X2, X4, rec, s_new, s_rec, wc, rng):
    kp = tenuti(X2, X4, rec, s_new, s_rec); i = rng.integers(len(s_new), size=M_CONF); pc = np.full(len(X2), np.nan)
    x1m = np.where(rec[kp][None], s_rec[i, None], s_new[i, None])
    for l in np.where(~np.isnan(wc[:, 0]))[0]:                                       # pari merito: quota 1/(n. lotti al massimo)
        U = wc[l, 0] * x1m + wc[l, 1] * X2[kp][None] + wc[l, 2] * X4[kp][None]; mx = U.max(1, keepdims=True); j = np.searchsorted(kp, l)
        pc[l] = ((U[:, j] == mx[:, 0]) / (U == mx).sum(1)).mean()
    return pc


def profondita(X):
    """Numero di lotti che dominano strettamente ciascun lotto (Pareto)."""
    ge = (X[None] >= X[:, None]).all(-1); gt = (X[None] > X[:, None]).any(-1); return (ge & gt).sum(1)


def wilson(p, m=M, z=1.96):
    d = 1 + z * z / m; c = (p + z * z / (2 * m)) / d; h = z * np.sqrt(p * (1 - p) / m + z * z / (4 * m * m)) / d
    return np.clip(c - h, 0, 1), np.clip(c + h, 0, 1)


def varianti():
    """(nome, bacino, normalizzazione, densità come costo, colonna densità, appartenenza, regione, quantile, media)."""
    v = [("principale", "principale", "pct", False, "densita", "bacino", "tarata", "cstar_q50", False)]
    v += [(f, f, "pct", False, "densita", "bacino", "tarata", "cstar_q50", False) for f in
          ["F1_con_E00170", "F2_con_riuso_cap0", "F3_senza_AdP", "F4_senza_riuso", "F5_con_GFU", "F6_senza_E00205"]]
    v += [("N1_minmax", "principale", "minmax", False, "densita", "bacino", "tarata", "cstar_q50", False),
          ("D1_densita_costo", "principale", "pct", True, "densita", "bacino", "tarata", "cstar_q50", False),
          ("P1_con_arrivi", "principale", "pct", False, "densita_con_arrivi", "bacino", "tarata", "cstar_q50", False),
          ("T1_target", "principale", "pct", False, "densita", "target", "tarata", "cstar_q50", False),
          ("C_cubo", "principale", "pct", False, "densita", "bacino", "cubo", "cstar_q50", False),
          ("C_bandi_deserti", "principale", "pct", False, "densita", "bacino", "bandi", "cstar_q50", False),
          ("C_tarata_q05", "principale", "pct", False, "densita", "bacino", "tarata", "cstar_q05", False),
          ("C_tarata_q95", "principale", "pct", False, "densita", "bacino", "tarata", "cstar_q95", False),
          ("V_media", "principale", "pct", False, "densita", "bacino", "tarata", "cstar_q50", True)]
    return v


def criteri(g, B, nt):
    """C1 e versioni del percentile per bacino (DA-2)."""
    g = g.merge(nt[["nil_id", "densita", "densita_con_arrivi"]], on="nil_id", how="left")
    b = B["principale"]; righe = []
    for nome, m in B.items():
        for col, j in [("nil_indice_verde", 2), ("densita", 4), ("densita_con_arrivi", "4_arrivi")]:
            righe.append(pd.DataFrame(dict(variante=nome, id=g.id[m], criterio=str(j), grezzo=g[col][m],
                                           x_fisso_345=pct(g[col][m], g[col][b]), x_ricalcolato=pct(g[col][m], g[col][m]))))
    return g, pd.concat(righe, ignore_index=True)


def gira(semi=(SEME_A1,), solo_principale=False):
    g, B = lotti(); nt = nil_tab(); g, pv = criteri(g, B, nt); r = richiedenti()
    c1 = g[B["principale"]][["id", "classe", "nil_id", "nil_nome", "nil_indice_verde", "densita"]].copy()
    c1["x2_verde"] = pct(c1.nil_indice_verde, c1.nil_indice_verde); c1["x4_densita"] = pct(c1.densita, c1.densita)
    c1["x3_servizi"] = np.nan                                                          # [L] da A2 (DA-1 b, secondo tempo)
    pool = {c: np.where((r.categoria == c).values | (c == "tutti"))[0] for c in CAT}
    VV = varianti()[:1] if solo_principale else varianti()
    ss = np.random.SeedSequence(semi[0]).spawn(len(VV) * len(CAT))
    out, dom = [], []
    for vi, (nome, bac, norm, inv, dcol, app, reg, q, media) in enumerate(VV):
        m = B[bac]; h = g[m]
        if norm == "pct": X2, X4 = pct(h.nil_indice_verde, h.nil_indice_verde), pct(h[dcol], h[dcol])
        else: X2, X4 = [((h[c] - h[c].min()) / (h[c].max() - h[c].min())).values for c in ("nil_indice_verde", dcol)]
        if inv: X4 = 1 - X4
        rec = h.recupero.values; sn, sr = x1(r, reg, q)
        for ci, c in enumerate(CAT):
            p = pool[c][r.target.values[pool[c]]] if app == "target" else pool[c]
            a, bb = sn[p], sr[p]
            if media: a, bb = np.array([a.mean()]), np.array([bb.mean()])
            rng = np.random.default_rng(ss[vi * len(CAT) + ci])
            b, wc, _ = smaa(X2, X4, rec, a, bb, rng); pc = confidenza(X2, X4, rec, a, bb, wc, rng)
            d = pd.DataFrame(b, columns=[f"b{k + 1}" for k in range(K)]); d.insert(0, "id", h.id.values)
            d.insert(0, "categoria", c); d.insert(0, "variante", nome); d["a10"] = b.sum(1)
            d["b1_lo"], d["b1_hi"] = wilson(b[:, 0]); d["a10_lo"], d["a10_hi"] = wilson(d.a10.values)
            d[["wc1", "wc2", "wc4"]] = wc; d["p_conf"] = pc
            if media:
                X = np.c_[np.where(rec, bb[0], a[0]), X2, X4]; d["profondita"] = profondita(X)
                dom.append(dict(categoria=c, non_dominati=int((d.profondita == 0).sum()), b1_positivo=int((d.b1 > 0).sum()),
                                profondita_ge_10=int((d.profondita >= K).sum()), a10_max_tra_essi=float(d.a10[d.profondita >= K].max())))
            out.append(d); print(nome, c, flush=True)
    return c1, nt, pv, pd.concat(out, ignore_index=True), pd.DataFrame(dom), g, B, r, pool


def stabilita(S):
    p = S[S.variante == "principale"].set_index(["categoria", "id"]); righe = []
    for (v, c), d in S[S.variante != "principale"].groupby(["variante", "categoria"]):
        d = d.set_index("id"); q = p.loc[c].reindex(d.index).dropna(subset=["a10"]); d = d.loc[q.index]
        A, Bs = set(q.index[q.a10 >= .5]), set(d.index[d.a10 >= .5])
        righe.append(dict(variante=v, categoria=c, lotti_comuni=len(q), spearman_a10=spearmanr(q.a10, d.a10)[0],
                          jaccard_a10_ge_05=len(A & Bs) / len(A | Bs) if A | Bs else np.nan, max_abs_delta_a10=float((q.a10 - d.a10).abs().max()),
                          primo_principale=q.b1.idxmax(), primo_variante=d.b1.idxmax(), b1_max_principale=q.b1.max(), b1_max_variante=d.b1.max()))
    t = pd.DataFrame(righe); t["stesso_primo"] = t.primo_principale == t.primo_variante; return t


def etichette(S, T):
    F = [f"F{k}" for k in range(1, 7)]; pr = S[S.variante == "principale"]; righe = []
    for c, d in pr.groupby("categoria"):
        alt = S[(S.categoria == c) & (S.variante.str[:2].isin(F) | (S.variante == "N1_minmax"))]
        mn = alt.groupby("id").a10.min().reindex(d.id).fillna(1).values
        lab = np.where((d.a10.values >= .5) & (mn >= .5), "robusto", np.where(d.a10.values >= .5, "a10>=0,5 ma non regge a filtri/normalizzazione",
                       np.where(d.a10.values >= .1, "dipende dai pesi", "raro")))
        righe.append(pd.DataFrame(dict(categoria=c, id=d.id.values, a10=d.a10.values, a10_min_filtri_norm=mn, etichetta=lab)))
    E = pd.concat(righe); tf = T[T.variante.str[:2].isin(F)]
    C = tf.groupby("categoria").apply(lambda x: pd.Series(dict(
        spearman_min=x.spearman_a10.min(), jaccard_min=x.jaccard_a10_ge_05.min(),
        etichetta="robusta ai filtri" if (x.spearman_a10 >= .9).all() and (x.jaccard_a10_ge_05.fillna(0) >= .7).all() else "sensibile ai filtri",
        filtro_peggiore=x.loc[x.spearman_a10.idxmin(), "variante"])), include_groups=False).reset_index()
    return E, C


def sobol(g, B, r, pool, S, nb=14, nboot=1000):
    """Indici di Sobol' (primo ordine Saltelli 2010, totale Jansen) per Y = 1[lotto nei primi 10]; fattori: G_1, G_2, G_4 ~ Gamma(1)
    e nucleo (uniforme); pari merito per indice di lotto. Descrittivo."""
    h = g[B["principale"]]; X2, X4 = pct(h.nil_indice_verde, h.nil_indice_verde), pct(h.densita, h.densita); rec = h.recupero.values
    sn, sr = x1(r); N = 2 ** nb; righe = []
    for ci, c in enumerate(CAT):
        pr = S[(S.variante == "principale") & (S.categoria == c)].reset_index(drop=True)
        sel = pr.index[pr.a10 >= .1][np.argsort(-pr.a10[pr.a10 >= .1].values)][:10]
        if not len(sel): continue
        rng = np.random.default_rng(np.random.SeedSequence([SEME_A1, 99, ci])); A, Bm = rng.random((N, 4)), rng.random((N, 4))
        p = pool[c]; a, bb = sn[p], sr[p]; kp = tenuti(X2, X4, rec, a, bb)

        def f(Z):
            from scipy.stats import gamma
            G = gamma.ppf(Z[:, :3], 1); w = G / G.sum(1, keepdims=True); i = np.minimum((Z[:, 3] * len(a)).astype(int), len(a) - 1)
            U = w[:, :1] * np.where(rec[kp][None], bb[i, None], a[i, None]) + w[:, 1:2] * X2[kp][None] + w[:, 2:] * X4[kp][None]
            o = kp[np.lexsort((np.broadcast_to(np.arange(len(kp)), U.shape), -U), axis=-1)[:, :K]]
            Y = np.zeros((len(Z), len(X2)), bool); np.put_along_axis(Y, o, True, 1); return Y[:, sel].astype(float)
        fA, fB = f(A), f(Bm); fAB = []
        for j in range(4): Z = A.copy(); Z[:, j] = Bm[:, j]; fAB.append(f(Z))

        def ind(ix):
            V = np.var(np.r_[fA[ix], fB[ix]], 0)
            with np.errstate(invalid="ignore", divide="ignore"):
                return (np.array([(fB[ix] * (fAB[j][ix] - fA[ix])).mean(0) / V for j in range(4)]),
                        np.array([((fA[ix] - fAB[j][ix]) ** 2).mean(0) / (2 * V) for j in range(4)]))
        S1, ST = ind(np.arange(N)); bs = [ind(rng.integers(N, size=N)) for _ in range(nboot)]
        b1, bt = np.array([x[0] for x in bs]), np.array([x[1] for x in bs])
        for j, fat in enumerate(["w1_sostenibilita", "w2_verde", "w4_densita", "nucleo"]):
            for k, l in enumerate(sel):
                righe.append(dict(categoria=c, id=pr.id[l], a10=pr.a10[l], fattore=fat, S1=S1[j, k], S1_lo=np.nanpercentile(b1[:, j, k], 2.5),
                                  S1_hi=np.nanpercentile(b1[:, j, k], 97.5), ST=ST[j, k], ST_lo=np.nanpercentile(bt[:, j, k], 2.5),
                                  ST_hi=np.nanpercentile(bt[:, j, k], 97.5)))
        print("sobol", c, flush=True)
    return pd.DataFrame(righe)


def figura(S):
    import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
    p = S[S.variante == "principale"].pivot(index="id", columns="categoria", values="a10")[CAT]
    p = p[p.max(1) >= .1].sort_values("tutti", ascending=False)
    fig, ax = plt.subplots(figsize=(8, max(3, .25 * len(p)))); im = ax.imshow(p.values, aspect="auto", cmap="viridis", vmin=0, vmax=1)
    ax.set_xticks(range(len(CAT)), CAT, rotation=40, ha="right", fontsize=7); ax.set_yticks(range(len(p)), p.index, fontsize=6)
    fig.colorbar(im, label="accettabilità nei primi 10 (a10)"); ax.set_title("A1 primo tempo: SMAA parziale {1,2,4}, a10 ≥ 0,1", fontsize=9)
    fig.tight_layout(); fig.savefig(os.path.join(QUI, "fig", "a10_per_categoria.png"), dpi=130)


if __name__ == "__main__":
    os.makedirs(TAB, exist_ok=True)
    if "--semi-extra" in sys.argv:                                                     # R3
        R = {s: gira((s,), True)[3] for s in (SEME_A1 + 1, SEME_A1 + 2)}
        R[SEME_A1] = pd.read_csv(os.path.join(TAB, "smaa.csv.gz")).query("variante == 'principale'")
        d = {}
        for s1, s2 in [(SEME_A1, SEME_A1 + 1), (SEME_A1, SEME_A1 + 2), (SEME_A1 + 1, SEME_A1 + 2)]:
            x, y = R[s1].set_index(["categoria", "id"]), R[s2].set_index(["categoria", "id"]).reindex(R[s1].set_index(["categoria", "id"]).index)
            d[f"{s1}-{s2}"] = dict(max_abs_delta_a10=float((x.a10 - y.a10).abs().max()), max_abs_delta_b1=float((x.b1 - y.b1).abs().max()))
        d["soglia"] = 0.011; d["passa"] = all(v["max_abs_delta_a10"] <= .011 and v["max_abs_delta_b1"] <= .011 for k, v in d.items() if "-" in k)
        json.dump(d, open(os.path.join(TAB, "R3_semi.json"), "w"), indent=1); print(d); sys.exit()
    c1, nt, pv, S, dom, g, B, r, pool = gira()
    c1.to_csv(os.path.join(TAB, "criteri_2_4.csv"), index=False, float_format="%.6f")
    nt.to_csv(os.path.join(TAB, "nil.csv"), index=False, float_format="%.6f")
    pv.to_csv(os.path.join(TAB, "percentile_per_bacino.csv"), index=False, float_format="%.6f")
    S.to_csv(os.path.join(TAB, "smaa.csv.gz"), index=False, float_format="%.6f", compression=dict(method="gzip", mtime=0))
    dom.to_csv(os.path.join(TAB, "dominanza_V_media.csv"), index=False)
    T = stabilita(S); T.to_csv(os.path.join(TAB, "stabilita.csv"), index=False, float_format="%.4f")
    E, C = etichette(S, T); E.to_csv(os.path.join(TAB, "etichette_lotti.csv"), index=False, float_format="%.4f")
    C.to_csv(os.path.join(TAB, "etichette_categorie.csv"), index=False, float_format="%.4f")
    sobol(g, B, r, pool, S).to_csv(os.path.join(TAB, "sobol.csv"), index=False, float_format="%.4f")
    figura(S)
    fl = ["criteri_2_4.csv", "nil.csv", "percentile_per_bacino.csv", "smaa.csv.gz", "dominanza_V_media.csv", "stabilita.csv", "sobol.csv"]
    json.dump({f: sha(os.path.join(TAB, f)) for f in fl}, open(os.path.join(TAB, "hash_uscite.json"), "w"), indent=1)
