"""A1 multicriterio, SECONDO TEMPO (ticket #21). Consegne di A2 accettate da Dennis con limiti dichiarati (DECISIONI 1/12).
Criteri 2, 3, 4 dei lotti (C1), superficie dei NIL, SMAA completa sui criteri 0-4 per categoria con sensibilità (C2).
Regole: esecuzioni/00_preregistrazione.txt (SHA-256 68e47177…a459) e esecuzioni/01_deviazione.txt (d702cb55…6eee).
Uso: python3 -I run.py [--semi-extra] [--prova] [--solo-c1]   (--semi-extra: solo R3; --prova: M = 5.000, nulla di conservato; --solo-c1: riscrive solo C1 e i suoi hash)."""
import hashlib, json, os, sys
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"): os.environ.setdefault(_v, "1")   # un processo, un filo
import numpy as np, pandas as pd, geopandas as gpd
from scipy.stats import spearmanr, gamma

QUI = os.path.dirname(os.path.abspath(__file__)); ESP = os.path.join(QUI, "..")
TAB = os.path.join(QUI, "tabelle"); CACHE = os.path.join(ESP, "_cache", "A1_multicriterio")
A2T, A2O = os.path.join(ESP, "A2_accessibilita", "tabelle"), os.path.join(ESP, "_cache", "A2_accessibilita", "out")
PROVA = "--prova" in sys.argv
SEME_A1, M, K, M_CONF = 2121, (5_000 if PROVA else 100_000), 10, 20_000              # [H] prereg §4
STATO = "A2 accettata con limiti dichiarati (DECISIONI 1/12, D1-D2): esito condizionato a quei limiti"
H_DS964 = "780dfb9b3d18b11fd905e53c7faf634c2fdde76d057362da47e41505b66ccd4d"
H_A2 = {"criterio3_servizi_piedi.csv": "29c96ba0c7f7d2e4000b1e83d48c41a91a82e907bc386288f731daa6293d7970",          # deviazione §1
        "lotti_ordine.csv": "122d83816c4d783670a5e941fa39a78312c2c9757b9e4d5a6955bb6a8bde5c66",
        "accesso_fermate.csv": "1ef0dd52e252b269baf44aa1515d22a784c59684b58ceeb00e4b3b9cd8b61ce0"}
H_TBAR = {"base": "89f558793c6c3cdecf7b2d01e8c5a124636241ca5b1a8ab4a2d195eb85fd75fb",
          "S8_residenza": "33ad6a86fd3b8bce7dae9110d74ac29c6b02e29079efd3011a5603bda24504ef"}
URL_DS964 = ("https://dati.comune.milano.it/dataset/e8e765fc-d882-40b8-95d8-16ff3d39eb7c/resource/"
             "9c4e0776-56fc-4f3d-8a90-f4992a3be426/download/ds964_nil_wm.geojson")
CAT = ["famiglie con figli minorenni", "anziani soli", "giovani soli e nuovi arrivati", "studenti fuori sede",
       "giovani coppie", "nessuna categoria", "tutti"]
ALFA0 = {"famiglie con figli minorenni": 2, "anziani soli": 2}                        # forma G1 della Base P [V]
sha = lambda p: hashlib.sha256(open(p, "rb").read()).hexdigest()
sha_arr = lambda a: hashlib.sha256(np.ascontiguousarray(a).tobytes()).hexdigest()


def ds964():
    p = os.path.join(CACHE, "ds964", "ds964_nil_wm.geojson")
    if not os.path.exists(p):
        import urllib.request; os.makedirs(os.path.dirname(p), exist_ok=True); urllib.request.urlretrieve(URL_DS964, p)
    if sha(p) != H_DS964:                       # regola F3: si usa la copia della Base P
        p = os.path.join(ESP, "_cache", "P_popolazione", "raw", "ds964_nil.geojson")
    assert sha(p) == H_DS964; return p


def a2():
    """Consegne di A2 (deviazione §1): hash dei file, lotti con t_medio, t_medio senza medico, oltre_1200s, colonna di tbar."""
    for f, h in H_A2.items(): assert sha(os.path.join(A2T, f)) == h, f
    c3 = pd.read_csv(os.path.join(A2T, "criterio3_servizi_piedi.csv"))
    c3["t_medio_c3m"] = c3[["t_nido", "t_infanzia", "t_primaria", "t_sec1"]].mean(1)  # variante C3m [H], deviazione §4
    lo = pd.read_csv(os.path.join(A2T, "lotti_ordine.csv"))[["colonna", "id"]]
    af = pd.read_csv(os.path.join(A2T, "accesso_fermate.csv"))[["id", "oltre_1200s"]]
    return c3.merge(lo, on="id").merge(af, on="id")


def tbar(nome, r):
    t = np.load(os.path.join(A2O, f"tbar_{nome}.npy"))
    assert t.shape == (343108, 433) and sha_arr(t) == H_TBAR[nome] and np.isfinite(t).all(), nome
    o = pd.read_csv(os.path.join(A2O, "nuclei_ordine.csv.gz"), usecols=["categoria"])
    assert (o.categoria.values == r.categoria.values).all(); return t


def lotti():
    g = gpd.read_file(os.path.join(ESP, "L_lotti_v7", "lotti_v7.gpkg"), layer="lotti")
    g = g[g.classe != "area di attivazione"].reset_index(drop=True)
    g = g.merge(a2()[["id", "t_medio", "t_medio_c3m", "colonna", "oltre_1200s"]], on="id", how="left"); assert len(g) == 433
    ed, ri, gfu = g.classe == "lotto edificabile", g.classe == "lotto da riusare", g.classe.str.startswith("edificabile per")
    base = (ed & (g.id != "E00170")) | (ri & (g.cap_recupero > 0))
    g["recupero"] = ri.values                                                         # c* "R1 recupero"; GFU = nuovo [H]
    B = {"principale": base, "F1_con_E00170": base | (g.id == "E00170"), "F2_con_riuso_cap0": base | (ri & (g.cap_recupero == 0)),
         "F3_senza_AdP": base & (g.gruppo_ambito != "ADP"), "F4_senza_riuso": base & ~ri, "F5_con_GFU": base | gfu,
         "F6_senza_E00205": base & (g.id != "E00205"), "F7_senza_mal_serviti": base & ~g.oltre_1200s.fillna(False).astype(bool)}
    B = {k: np.asarray(v) for k, v in B.items()}
    assert sorted(g.colonna[B["principale"]]) == list(range(345))                    # colonne 0…344 = bacino di A1
    for m in B.values(): assert g[m][["t_medio", "colonna"]].notna().all().all()
    return g.reset_index(drop=True), B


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


def utilita(w, x0, x1n, x1r, rec, X):
    """u = Σ_j w_j x̃_j; w (c,5); x0 (c,n) o (1,n); x1n, x1r (c,); rec (n,); X (n,3) = criteri 2, 3, 4."""
    return w[:, :1] * x0 + w[:, 1:2] * np.where(rec[None], x1r[:, None], x1n[:, None]) + w[:, 2:] @ X.T


def smaa(X, rec, s_new, s_rec, x0f, alfa, rng, m=M, k=K, tie=True):
    """SMAA-2 a livello di nucleo: estrazione = (nucleo i uniforme, w ~ Dirichlet(alfa), permutazione per i pari merito).
    x0f(i) -> x̃_0 (len(i), n) o (1, n); alfa con 4 componenti = senza criterio 0 (V0, w_0 = 0). Restituisce b (n,k), pesi centrali (n,5)."""
    n = len(X); b = np.zeros((n, k)); wc = np.zeros((n, 5))
    for s0 in range(0, m, 5000):
        c = min(5000, m - s0); i = rng.integers(len(s_new), size=c); w = rng.dirichlet(alfa, c)
        if len(alfa) == 4: w = np.c_[np.zeros(c), w]
        U = utilita(w, x0f(i), s_new[i], s_rec[i], rec, X)
        o = np.lexsort((rng.random(U.shape) if tie else np.broadcast_to(np.arange(n), U.shape), -U), axis=-1)[:, :k]
        for r in range(k): b[:, r] += np.bincount(o[:, r], minlength=n)
        np.add.at(wc, o[:, 0], w)
    f = b[:, 0].copy()
    return b / m, np.divide(wc, f[:, None], out=np.full_like(wc, np.nan), where=f[:, None] > 0)


def confidenza(X, rec, s_new, s_rec, x0f, wc, rng):
    """p^c_ℓ = Pr_i[ℓ primo con w = w^c_ℓ], M_CONF nuclei; pari merito: quota 1/(n. lotti al massimo)."""
    i = rng.integers(len(s_new), size=M_CONF); x0 = x0f(i); pc = np.full(len(X), np.nan)
    x1m = np.where(rec[None], s_rec[i, None], s_new[i, None])
    for l in np.where(~np.isnan(wc[:, 0]))[0]:
        U = wc[l, 0] * x0 + wc[l, 1] * x1m + (X @ wc[l, 2:])[None]; mx = U.max(1); q = U[:, l] == mx
        pc[l] = (1 / (U[q] == mx[q, None]).sum(1)).sum() / M_CONF if q.any() else 0.0
    return pc


def profondita(X):
    """Numero di lotti che dominano strettamente ciascun lotto (Pareto)."""
    ge = (X[None] >= X[:, None]).all(-1); gt = (X[None] > X[:, None]).any(-1); return (ge & gt).sum(1)


def wilson(p, m=M, z=1.96):
    d = 1 + z * z / m; c = (p + z * z / (2 * m)) / d; h = z * np.sqrt(p * (1 - p) / m + z * z / (4 * m * m)) / d
    return np.clip(c - h, 0, 1), np.clip(c + h, 0, 1)


def varianti():
    """(nome, bacino, normalizzazione, densità come costo, colonna densità, appartenenza, regione, quantile, media, tbar, colonna c3).
    Prima quelle della prereg §5 (W1 compresa: nel primo tempo coincideva con la principale), poi in coda quelle della deviazione 01 (F7, C3m, S8, V0)."""
    d = dict(bac="principale", norm="pct", inv=False, dcol="densita", app="bacino", reg="tarata", q="cstar_q50", media=False,
             tb="base", c3="t_medio", w1=False)
    v = [("principale", {})] + [(f, dict(bac=f)) for f in ["F1_con_E00170", "F2_con_riuso_cap0", "F3_senza_AdP", "F4_senza_riuso",
                                                            "F5_con_GFU", "F6_senza_E00205"]]
    v += [("N1_minmax", dict(norm="minmax")), ("D1_densita_costo", dict(inv=True)), ("P1_con_arrivi", dict(dcol="densita_con_arrivi")),
          ("T1_target", dict(app="target")), ("C_cubo", dict(reg="cubo")), ("C_bandi_deserti", dict(reg="bandi")),
          ("C_tarata_q05", dict(q="cstar_q05")), ("C_tarata_q95", dict(q="cstar_q95")), ("V_media", dict(media=True)), ("W1_dirichlet1", dict(w1=True)),
          ("F7_senza_mal_serviti", dict(bac="F7_senza_mal_serviti")), ("C3m_servizi_senza_medico", dict(c3="t_medio_c3m")),
          ("S8_medico_residenza", dict(tb="S8_residenza")), ("V0_senza_criterio0", dict(tb=None))]
    return [(n, {**d, **o}) for n, o in v]


def criteri(g, B, nt):
    """C1 e versioni del percentile per bacino (DA-2). Criterio 3 invertito: percentile di −t_medio."""
    g = g.merge(nt[["nil_id", "densita", "densita_con_arrivi"]], on="nil_id", how="left")
    g["meno_t_medio"] = -g.t_medio; b = B["principale"]; righe = []
    for nome, m in B.items():
        for col, j in [("nil_indice_verde", 2), ("meno_t_medio", 3), ("densita", 4), ("densita_con_arrivi", "4_arrivi")]:
            righe.append(pd.DataFrame(dict(variante=nome, id=g.id[m], criterio=str(j), grezzo=g[col][m].abs() if j == 3 else g[col][m],
                                           x_fisso_345=pct(g[col][m], g[col][b]), x_ricalcolato=pct(g[col][m], g[col][m]))))
    pv = pd.concat(righe, ignore_index=True); pv.insert(0, "stato", STATO); return g, pv


def matrice(h, o):
    """Criteri 2, 3, 4 normalizzati sul bacino h della variante."""
    if o["norm"] == "pct": X = np.c_[pct(h.nil_indice_verde, h.nil_indice_verde), pct(-h[o["c3"]], -h[o["c3"]]), pct(h[o["dcol"]], h[o["dcol"]])]
    else:
        mm = lambda v: ((v - v.min()) / (v.max() - v.min())).values
        X = np.c_[mm(h.nil_indice_verde), mm(-h[o["c3"]]), mm(h[o["dcol"]])]
    if o["inv"]: X[:, 2] = 1 - X[:, 2]
    return X


def tab_c1(g, B):
    c1 = g[B["principale"]][["id", "classe", "nil_id", "nil_nome", "nil_indice_verde", "t_medio", "densita"]].copy()
    c1["x2_verde"] = pct(c1.nil_indice_verde, c1.nil_indice_verde); c1["x3_servizi"] = pct(-c1.t_medio, -c1.t_medio)
    c1["x4_densita"] = pct(c1.densita, c1.densita); c1 = c1.rename(columns=dict(t_medio="t_medio_servizi")); c1.insert(0, "stato", STATO)
    return c1


def scrivi_c1(c1, pv):
    """C1 a precisione piena (revisione D1: con 6 decimali 1/3 diventava 0.333333 e rompeva floor(3x) nel simulatore)."""
    c1.to_csv(os.path.join(TAB, "criteri_2_4.csv"), index=False, float_format="%.17g")
    pv.to_csv(os.path.join(TAB, "percentile_per_bacino.csv"), index=False, float_format="%.17g")


def gira(semi=(SEME_A1,), solo_principale=False):
    r = richiedenti(); g, B = lotti(); nt = nil_tab(); g, pv = criteri(g, B, nt); c1 = tab_c1(g, B)
    pool = {c: np.where((r.categoria == c).values | (c == "tutti"))[0] for c in CAT}
    VV = varianti()[:1] if solo_principale else varianti()
    ss = np.random.SeedSequence(semi[0]).spawn(len(VV) * len(CAT)); TB = {"base": tbar("base", r)}
    out, dom = [], []
    for vi, (nome, o) in enumerate(VV):
        m = B[o["bac"]]; h = g[m]; X = matrice(h, o); rec = h.recupero.values; col = h.colonna.astype(int).values
        if o["tb"] and o["tb"] not in TB: TB[o["tb"]] = tbar(o["tb"], r)
        t = TB.get(o["tb"]); sn, sr = x1(r, o["reg"], o["q"])
        for ci, c in enumerate(CAT):
            p = pool[c][r.target.values[pool[c]]] if o["app"] == "target" else pool[c]
            a, bb = sn[p], sr[p]
            x0f = (lambda i, p=p: 1 - np.minimum(1, t[p[i][:, None], col[None]] / 90)) if t is not None else (lambda i: np.zeros((1, len(col))))
            if o["media"]:
                x0m = sum(x0f(np.arange(s, min(s + 20000, len(p)))).sum(0) for s in range(0, len(p), 20000)) / len(p)
                a, bb = np.array([a.mean()]), np.array([bb.mean()]); x0f = lambda i, x=x0m: x[None]
            alfa = np.ones(4) if t is None else np.r_[1 if o["w1"] else ALFA0.get(c, 1), np.ones(4)]   # "tutti": (1,…,1) [I]
            rng = np.random.default_rng(ss[vi * len(CAT) + ci])
            b, wc = smaa(X, rec, a, bb, x0f, alfa, rng); pc = confidenza(X, rec, a, bb, x0f, wc, rng)
            d = pd.DataFrame(b, columns=[f"b{k + 1}" for k in range(K)]); d.insert(0, "id", h.id.values)
            d.insert(0, "categoria", c); d.insert(0, "variante", nome); d["a10"] = b.sum(1)
            d["b1_lo"], d["b1_hi"] = wilson(b[:, 0]); d["a10_lo"], d["a10_hi"] = wilson(d.a10.values)
            d[["wc0", "wc1", "wc2", "wc3", "wc4"]] = wc; d["p_conf"] = pc
            if o["media"]:
                Xm = np.c_[x0m, np.where(rec, bb[0], a[0]), X]; d["profondita"] = profondita(Xm)
                dom.append(dict(stato=STATO, categoria=c, non_dominati=int((d.profondita == 0).sum()), b1_positivo=int((d.b1 > 0).sum()),
                                profondita_ge_10=int((d.profondita >= K).sum()), a10_max_tra_essi=float(d.a10[d.profondita >= K].max())))
            out.append(d); print(nome, c, flush=True)
    return c1, nt, pv, pd.concat(out, ignore_index=True), pd.DataFrame(dom), g, B, r, pool, TB["base"]


def stabilita(S):
    p = S[S.variante == "principale"].set_index(["categoria", "id"]); righe = []
    for (v, c), d in S[S.variante != "principale"].groupby(["variante", "categoria"]):
        d = d.set_index("id"); q = p.loc[c].reindex(d.index).dropna(subset=["a10"]); d = d.loc[q.index]
        A, Bs = set(q.index[q.a10 >= .5]), set(d.index[d.a10 >= .5])
        righe.append(dict(variante=v, categoria=c, lotti_comuni=len(q), spearman_a10=spearmanr(q.a10, d.a10)[0],
                          jaccard_a10_ge_05=len(A & Bs) / len(A | Bs) if A | Bs else np.nan, max_abs_delta_a10=float((q.a10 - d.a10).abs().max()),
                          primo_principale=q.b1.idxmax(), primo_variante=d.b1.idxmax(), b1_max_principale=q.b1.max(), b1_max_variante=d.b1.max()))
    t = pd.DataFrame(righe); t["stesso_primo"] = t.primo_principale == t.primo_variante; t.insert(0, "stato", STATO); return t


def etichette(S, T):
    """Etichette pre-registrate: filtri F1-F6 e N1 (F7 escluso, deviazione §6)."""
    F = [f"F{k}" for k in range(1, 7)]; pr = S[S.variante == "principale"]; righe = []
    for c, d in pr.groupby("categoria"):
        alt = S[(S.categoria == c) & (S.variante.str[:2].isin(F) | (S.variante == "N1_minmax"))]
        mn = alt.groupby("id").a10.min().reindex(d.id).fillna(1).values
        lab = np.where((d.a10.values >= .5) & (mn >= .5), "robusto", np.where(d.a10.values >= .5, "a10>=0,5 ma non regge a filtri/normalizzazione",
                       np.where(d.a10.values >= .1, "dipende dai pesi", "raro")))
        righe.append(pd.DataFrame(dict(stato=STATO, categoria=c, id=d.id.values, a10=d.a10.values, a10_min_filtri_norm=mn, etichetta=lab)))
    E = pd.concat(righe); tf = T[T.variante.str[:2].isin(F)]
    C = tf.groupby("categoria").apply(lambda x: pd.Series(dict(
        spearman_min=x.spearman_a10.min(), jaccard_min=x.jaccard_a10_ge_05.min(),
        etichetta="robusta ai filtri" if (x.spearman_a10 >= .9).all() and (x.jaccard_a10_ge_05.fillna(0) >= .7).all() else "sensibile ai filtri",
        filtro_peggiore=x.loc[x.spearman_a10.idxmin(), "variante"])), include_groups=False).reset_index()
    C.insert(0, "stato", STATO); return E, C


def sobol(g, B, r, pool, S, t, nb=14, nboot=1000):
    """Indici di Sobol' (primo ordine Saltelli 2010, totale Jansen) per Y = 1[lotto nei primi 10]; fattori: G_0…G_4 ~ Gamma(α_cj, 1)
    e nucleo (uniforme). Pari merito per indice di lotto. Descrittivo."""
    h = g[B["principale"]]; o = varianti()[0][1]; X = matrice(h, o); rec = h.recupero.values; col = h.colonna.astype(int).values
    sn, sr = x1(r); N = 2 ** (10 if PROVA else nb); righe = []
    for ci, c in enumerate(CAT):
        pr = S[(S.variante == "principale") & (S.categoria == c)].reset_index(drop=True)
        sel = pr.index[pr.a10 >= .1][np.argsort(-pr.a10[pr.a10 >= .1].values)][:10]
        if not len(sel): continue
        rng = np.random.default_rng(np.random.SeedSequence([SEME_A1, 99, ci])); A, Bm = rng.random((N, 6)), rng.random((N, 6))
        p = pool[c]; a, bb = sn[p], sr[p]; a0 = ALFA0.get(c, 1)

        def f(Z):
            i = np.minimum((Z[:, 5] * len(a)).astype(int), len(a) - 1)
            G = np.c_[gamma.ppf(Z[:, 0], a0), gamma.ppf(Z[:, 1:5], 1)]; w = G / G.sum(1, keepdims=True)
            Y = np.zeros((len(Z), len(X)), bool)
            for s in range(0, len(Z), 4096):
                j = slice(s, s + 4096); U = utilita(w[j], 1 - np.minimum(1, t[p[i[j]][:, None], col[None]] / 90), a[i[j]], bb[i[j]], rec, X)
                o_ = np.lexsort((np.broadcast_to(np.arange(len(X)), U.shape), -U), axis=-1)[:, :K]; np.put_along_axis(Y[j], o_, True, 1)
            return Y[:, sel].astype(float)
        fA, fB = f(A), f(Bm); fAB = []
        for j in range(6): Z = A.copy(); Z[:, j] = Bm[:, j]; fAB.append(f(Z))

        def ind(ix):
            V = np.var(np.r_[fA[ix], fB[ix]], 0)
            with np.errstate(invalid="ignore", divide="ignore"):
                return (np.array([(fB[ix] * (fAB[j][ix] - fA[ix])).mean(0) / V for j in range(6)]),
                        np.array([((fA[ix] - fAB[j][ix]) ** 2).mean(0) / (2 * V) for j in range(6)]))
        S1, ST = ind(np.arange(N)); bs = [ind(rng.integers(N, size=N)) for _ in range(100 if PROVA else nboot)]
        b1, bt = np.array([x[0] for x in bs]), np.array([x[1] for x in bs])
        for j, fat in enumerate(["w0_ancore", "w1_sostenibilita", "w2_verde", "w3_servizi", "w4_densita", "nucleo"]):
            for k, l in enumerate(sel):
                righe.append(dict(stato=STATO, categoria=c, id=pr.id[l], a10=pr.a10[l], fattore=fat, S1=S1[j, k], S1_lo=np.nanpercentile(b1[:, j, k], 2.5),
                                  S1_hi=np.nanpercentile(b1[:, j, k], 97.5), ST=ST[j, k], ST_lo=np.nanpercentile(bt[:, j, k], 2.5),
                                  ST_hi=np.nanpercentile(bt[:, j, k], 97.5)))
        print("sobol", c, flush=True)
    return pd.DataFrame(righe)


def sovrapposizione(g, B, r, S, c1):
    """Deviazione §4 (a) e §6, controlli su A2: Spearman di A2, quota "solo cura" per categoria, x3 contro A2, lotti di F7."""
    e = json.load(open(os.path.join(A2T, "esito.json"))); o = pd.read_csv(os.path.join(A2O, "nuclei_ordine.csv.gz"))
    c3 = pd.read_csv(os.path.join(A2T, "criterio3_servizi_piedi.csv")).set_index("id").loc[c1.id]
    f7 = sorted(set(g.id[B["principale"]]) - set(g.id[B["F7_senza_mal_serviti"]]))
    pr = S[(S.variante == "principale") & S.id.isin(f7)][["categoria", "id", "b1", "a10"]]
    def cerca(d):
        for k, v in d.items():
            if k == "cura_vs_t_mmg_spearman_bacino": return v
            if isinstance(v, dict) and (x := cerca(v)) is not None: return x
    return dict(stato=STATO, spearman_cura_t_mmg_A2=cerca(e),
                quota_solo_cura=o.groupby("categoria").solo_cura.mean().to_dict() | {"tutti": float(o.solo_cura.mean())},
                quota_tutte_fuori_milano=o.groupby("categoria").tutte_fuori_milano.mean().to_dict(),
                max_scarto_x3_contro_A2=float((c1.x3_servizi.values - c3.x3_percentile.values).__abs__().max()),
                spearman_x3_t_medio=float(spearmanr(c1.x3_servizi, c1.t_medio_servizi)[0]),
                lotti_F7=f7, a10_b1_lotti_F7_principale=pr.to_dict("records"))


def figura(S):
    import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
    p = S[S.variante == "principale"].pivot(index="id", columns="categoria", values="a10")[CAT]
    p = p[p.max(1) >= .1].sort_values("tutti", ascending=False)
    fig, ax = plt.subplots(figsize=(8, max(3, .25 * len(p)))); im = ax.imshow(p.values, aspect="auto", cmap="viridis", vmin=0, vmax=1)
    ax.set_xticks(range(len(CAT)), CAT, rotation=40, ha="right", fontsize=7); ax.set_yticks(range(len(p)), p.index, fontsize=6)
    fig.colorbar(im, label="accettabilità nei primi 10 (a10)")
    ax.set_title("A1 secondo tempo (A2 accettata con limiti): SMAA {0..4}, a10 ≥ 0,1", fontsize=8)
    fig.tight_layout(); fig.savefig(os.path.join(QUI, "fig", "a10_per_categoria.png"), dpi=130)


if __name__ == "__main__":
    if PROVA: TAB = os.path.join(CACHE, "prova")
    os.makedirs(TAB, exist_ok=True)
    if "--solo-c1" in sys.argv:                                                        # revisione D1: rigenera solo C1
        g, B = lotti(); g, pv = criteri(g, B, nil_tab()); scrivi_c1(tab_c1(g, B), pv)
        h = json.load(open(os.path.join(TAB, "hash_uscite.json")))
        h.update({f: sha(os.path.join(TAB, f)) for f in ("criteri_2_4.csv", "percentile_per_bacino.csv")})
        json.dump(h, open(os.path.join(TAB, "hash_uscite.json"), "w"), indent=1); print(h); sys.exit()
    if "--semi-extra" in sys.argv:                                                     # R3
        R = {s: gira((s,), True)[3] for s in (SEME_A1 + 1, SEME_A1 + 2)}
        R[SEME_A1] = pd.read_csv(os.path.join(TAB, "smaa.csv.gz")).query("variante == 'principale'")
        d = {"stato": STATO}
        for s1, s2 in [(SEME_A1, SEME_A1 + 1), (SEME_A1, SEME_A1 + 2), (SEME_A1 + 1, SEME_A1 + 2)]:
            x, y = R[s1].set_index(["categoria", "id"]), R[s2].set_index(["categoria", "id"]).reindex(R[s1].set_index(["categoria", "id"]).index)
            d[f"{s1}-{s2}"] = dict(max_abs_delta_a10=float((x.a10 - y.a10).abs().max()), max_abs_delta_b1=float((x.b1 - y.b1).abs().max()))
        d["soglia"] = 0.011; d["passa"] = all(v["max_abs_delta_a10"] <= .011 and v["max_abs_delta_b1"] <= .011 for k, v in d.items() if "-" in k)
        json.dump(d, open(os.path.join(TAB, "R3_semi.json"), "w"), indent=1); print(d); sys.exit()
    c1, nt, pv, S, dom, g, B, r, pool, t = gira()
    scrivi_c1(c1, pv)
    nt.to_csv(os.path.join(TAB, "nil.csv"), index=False, float_format="%.6f")
    S.insert(0, "stato", "A2 con limiti dichiarati")
    S.to_csv(os.path.join(TAB, "smaa.csv.gz"), index=False, float_format="%.6f", compression=dict(method="gzip", mtime=0))
    S = S.drop(columns="stato")
    dom.to_csv(os.path.join(TAB, "dominanza_V_media.csv"), index=False)
    T = stabilita(S); T.to_csv(os.path.join(TAB, "stabilita.csv"), index=False, float_format="%.4f")
    E, C = etichette(S, T); E.to_csv(os.path.join(TAB, "etichette_lotti.csv"), index=False, float_format="%.4f")
    C.to_csv(os.path.join(TAB, "etichette_categorie.csv"), index=False, float_format="%.4f")
    json.dump(sovrapposizione(g, B, r, S, c1), open(os.path.join(TAB, "sovrapposizione_A2.json"), "w"), indent=1, default=float)
    sobol(g, B, r, pool, S, t).to_csv(os.path.join(TAB, "sobol.csv"), index=False, float_format="%.4f")
    if not PROVA: figura(S)
    fl = ["criteri_2_4.csv", "nil.csv", "percentile_per_bacino.csv", "smaa.csv.gz", "dominanza_V_media.csv", "stabilita.csv",
          "etichette_lotti.csv", "etichette_categorie.csv", "sovrapposizione_A2.json", "sobol.csv"]
    json.dump({"stato": STATO} | {f: sha(os.path.join(TAB, f)) for f in fl}, open(os.path.join(TAB, "hash_uscite.json"), "w"), indent=1)
