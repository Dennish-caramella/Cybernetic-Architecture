"""A2 accessibilità (ticket #22). Pre-registrazione: esecuzioni/00_preregistrazione.txt (commit 12d848f).
Uso: python run.py  (rifà tutto dalla cache; verifica gli SHA-256; scrive tabelle/ e _cache/A2_accessibilita/out/).
"""
import os, sys, json, hashlib, zipfile, datetime as dt
import numpy as np, pandas as pd, geopandas as gpd
from scipy.stats import rankdata, spearmanr

if not any(x.startswith("--max-memory") for x in sys.argv): sys.argv += ["--max-memory", "4G"]  # prima di importare r5py (registro)
QUI = os.path.dirname(os.path.abspath(__file__))
ESP = os.path.join(QUI, "..")
CACHE = os.path.join(ESP, "_cache", "A2_accessibilita"); RAW = os.path.join(CACHE, "raw"); OUT = os.path.join(CACHE, "out")
PRAW = os.path.join(ESP, "_cache", "P_popolazione", "raw")
PTAB = os.path.join(ESP, "P_popolazione_v4", "tabelle")
TAB = os.path.join(QUI, "tabelle")
CRS, SEME = 32632, 20261128
HASH = {  # pre-registrazione §1
    os.path.join(RAW, "gtfs_atm_ds929.zip"): "c35982cc7a71a5f97fb87c818eaf42df4c41031a1947122dbfba2529b537ddaf",
    os.path.join(RAW, "gtfs_trenord.zip"): "b4296f145b42ccb35c26085470ff4b3fd5dffe533251c0aab312312a73820ad6",
    os.path.join(RAW, "osm_lombardia.osm.pbf"): "856f4b0da51e29f3df38d7dfe1ff0b12666c5f3436b698069ce66f8feb36d453",
    os.path.join(RAW, "istat_matrici_pendolarismo_2011.zip"): "36ab2a95a23c75f48019274d06506887e996c2833c9ac5e994f6ced175ad3586",
    os.path.join(ESP, "L_lotti_v7", "lotti_v7.gpkg"): "5d464a3c9b3ac195c8f6a3146cff1a5619445a71250c2a9d9f11ab53768d22ac",
    os.path.join(PTAB, "richiedenti_base.csv.gz"): "5afda2b76720202d87db321f38c00f238978557fd12792cc53472f74a5cbd04e",
}
for n, h in [("ds47_nidi.geojson", "2f78d6d466c882735a57ee3ec1981d85c59a82d7f9ba853aaba918f88337d0de"), ("ds3014_infanzia.geojson", "e9b7a92ea60986823dbd0a99eb461fef7051ea2121165f5157f9352ba2da0545"),
             ("ds3015_primarie.geojson", "07170ee9e190d4b3d1aed14f7a78f356d148a1e2c3f475f32e9cb4afa6cc629d"), ("ds3016_sec1.geojson", "d48aae6db6b9de16d68b9a38f9ee0dc9d444706b686b325801db1a37bf6949c4"),
             ("ds78_sec2.geojson", "900c05109b6302e1100cf0c20adc3e07896ee378c0c02234bb0b1cfe7860889c"), ("ds234_mmg.geojson", "dae3554353e20873f35a4aadd71c4ec7dd571d10e846324052676c4dc6b893d7"),
             ("ds2841_confine.geojson", "7417f88f3e584b690e4d3a0426e42fced44a5846175967b19444ca267a0f3ec1")]:
    HASH[os.path.join(PRAW, n)] = h
GIORNO, ORA, VEL = dt.date(2026, 11, 17), 7, 4.5  # H1-H4
SCEN = {"base": {}, "S1_ora10": dict(ora=10), "S2_mercoledi": dict(giorno=dt.date(2026, 11, 18)),
        "S2_sabato": dict(giorno=dt.date(2026, 11, 21)), "S4_v36": dict(vel=3.6)}
LIV = ["nido", "infanzia", "primaria", "sec1", "sec2"]
SERVIZI = ["nido", "infanzia", "primaria", "sec1", "mmg"]  # criterio 3
NA = 150.0  # H5: non raggiungibile entro 150 min -> 150 nel calcolo di t̄ (registro)


def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""): h.update(b)
    return h.hexdigest()


def log(*x): print(dt.datetime.now(dt.UTC).strftime("%H:%M:%SZ"), *x, flush=True)


def sha_arr(a): return hashlib.sha256(np.ascontiguousarray(a).tobytes()).hexdigest()


# ------------------------------------------------------------------ dati
def dati():
    for p, h in HASH.items():
        if sha(p) != h: sys.exit(f"ARRESTO: hash diverso per {p}")
    r = lambda n: gpd.read_file(os.path.join(PRAW, n)).to_crs(CRS)
    conf = r("ds2841_confine.geojson").geometry.union_all()
    l = gpd.read_file(os.path.join(ESP, "L_lotti_v7", "lotti_v7.gpkg"), layer="lotti")
    l = l[l.classe.isin(["lotto edificabile", "lotto da riusare", "edificabile per destinazione, non verificato"])].copy()
    l["in_bacino"] = ((l.classe == "lotto edificabile") & (l.id != "E00170")) | ((l.classe == "lotto da riusare") & (l.cap_recupero > 0))
    l = l.sort_values(["in_bacino", "id"], ascending=[False, True]).reset_index(drop=True)
    p = l.geometry.representative_point(); l["x"], l["y"] = p.x.round(1), p.y.round(1)  # H6
    lotti = l[["id", "classe", "in_bacino", "x", "y"]]
    # destinazioni: servizi (stessi filtri della Base P), stazioni Trenord nel confine, punti ancora dentro Milano
    def pts(n, f=None):
        g = r(n); g = g[f(g)] if f is not None else g; g = g[~g.geometry.is_empty & g.geometry.notna()]
        return pd.DataFrame(dict(x=g.geometry.x.round(1), y=g.geometry.y.round(1)))
    D = [pts("ds47_nidi.geojson", lambda g: g.CODANNOSCOLASTICO.astype(str) == "1819").assign(tipo="nido"),
         pts("ds3014_infanzia.geojson").assign(tipo="infanzia"), pts("ds3015_primarie.geojson").assign(tipo="primaria"),
         pts("ds3016_sec1.geojson").assign(tipo="sec1"), pts("ds78_sec2.geojson").assign(tipo="sec2"),
         pts("ds234_mmg.geojson", lambda g: g.attivo.astype(str) == "1").assign(tipo="mmg")]
    s = pd.read_csv(zipfile.ZipFile(os.path.join(RAW, "gtfs_trenord.zip")).open("stops.txt"))
    s = gpd.GeoDataFrame(s, geometry=gpd.points_from_xy(s.stop_lon, s.stop_lat), crs=4326).to_crs(CRS); s = s[s.within(conf)]
    D.append(pd.DataFrame(dict(x=s.geometry.x.round(1), y=s.geometry.y.round(1), tipo="stazione", nome=s.stop_name.values)))
    a = pd.read_csv(os.path.join(PTAB, "ancore_richiedenti_base.csv.gz"))
    D.append(a.loc[~a.fuori_milano & a.tipo.isin(["lavoro", "universita", "cura"]), ["x", "y"]].assign(tipo="ancora"))
    D = pd.concat(D, ignore_index=True)
    dest = D.drop_duplicates(["x", "y"])[["x", "y"]].reset_index(drop=True); dest["k"] = np.arange(len(dest))
    D = D.merge(dest, on=["x", "y"])
    ric = pd.read_csv(os.path.join(PTAB, "richiedenti_base.csv.gz"), usecols=["id", "origine", "categoria", "x", "y"])
    a = a.merge(dest, on=["x", "y"], how="left")
    a["nuc"] = pd.Series(np.arange(len(ric)), index=ric.id).reindex(a.id).values
    return lotti, dest, D, a, ric, s


def wgs(df, ids):
    g = gpd.GeoDataFrame({"id": ids}, geometry=gpd.points_from_xy(df.x, df.y), crs=CRS)
    return g.to_crs(4326)


def osm():
    """H7: ritaglio a confine di Milano + 5 km (riquadro): vie con almeno un nodo dentro, più i nodi a cui rimandano."""
    import osmium
    out = os.path.join(OUT, "osm_milano_5km.osm.pbf")
    if os.path.exists(out): return out
    src = os.path.join(RAW, "osm_lombardia.osm.pbf")
    b = gpd.read_file(os.path.join(PRAW, "ds2841_confine.geojson")).to_crs(CRS).buffer(5000).to_crs(4326).total_bounds
    dentro = lambda n: b[0] <= n.lon <= b[2] and b[1] <= n.lat <= b[3]
    with osmium.BackReferenceWriter(out, ref_src=src, overwrite=True) as w:
        for o in osmium.FileProcessor(src, osmium.osm.NODE | osmium.osm.WAY).with_locations():
            if o.is_way() and any(k in o.tags for k in ("highway", "railway", "public_transport")) \
                    and any(n.location.valid() and dentro(n.location) for n in o.nodes): w.add_way(o)
    return out


_NET = []
def rete():
    import r5py
    if not _NET:  # calendar.txt di ATM ha solo l'intestazione e R5 lo rifiuta: copia senza quel file (registro)
        atm = os.path.join(OUT, "gtfs_atm_senza_calendar.zip")
        if not os.path.exists(atm):
            with zipfile.ZipFile(os.path.join(RAW, "gtfs_atm_ds929.zip")) as zi, zipfile.ZipFile(atm, "w", zipfile.ZIP_DEFLATED) as zo:
                for n in zi.namelist():
                    if n != "calendar.txt": zo.writestr(n, zi.read(n))
        _NET.append(r5py.TransportNetwork(osm(), [atm, os.path.join(RAW, "gtfs_trenord.zip")]))
    return _NET[0]


def ttm(O, Dd, giorno=GIORNO, ora=ORA, vel=VEL, piedi=False, perc=(10, 50, 90)):
    """Matrici (len(O) x len(Dd)) in minuti, NaN = non raggiungibile entro 150 min."""
    import r5py
    k = dict(transport_modes=[r5py.TransportMode.WALK], max_time_walking=dt.timedelta(minutes=150), percentiles=[50]) if piedi else \
        dict(transport_modes=[r5py.TransportMode.TRANSIT, r5py.TransportMode.WALK], max_time_walking=dt.timedelta(minutes=20), percentiles=list(perc))
    m = r5py.TravelTimeMatrix(rete(), origins=wgs(O, np.arange(len(O))), destinations=wgs(Dd, np.arange(len(Dd)) + 10**7),
                              departure=dt.datetime.combine(giorno, dt.time(ora)), departure_time_window=dt.timedelta(hours=2),
                              speed_walking=vel, max_time=dt.timedelta(minutes=150), snap_to_network=True, **k)
    out = {}
    for c in [c for c in m.columns if c.startswith("travel_time")]:
        M = np.full((len(O), len(Dd)), np.nan, np.float32); M[m.from_id.values, m.to_id.values - 10**7] = m[c].values; out[c] = M  # id distinti: r5py mette 0 se from_id == to_id
    return out[next(iter(out))] if piedi else [out[f"travel_time_p{p}"] for p in perc]


# ------------------------------------------------------------------ criterio 0
def tbar(T, W, a, N, D, lotti, dest, k=30, stz="tempo", scuola="tempo", cura="base"):
    """t̄_i(ℓ) per nucleo (righe = ordine di richiedenti_base) e lotto (colonne = ordine di lotti). T: multimodale, W: a piedi."""
    T = np.fmin(T, W)  # §2 T1: minimo tra solo cammino e trasporto pubblico
    T = np.where(np.isnan(T), NA, T)
    L = len(lotti); xl, yl = lotti.x.values[:, None], lotti.y.values[:, None]
    def idx(t): return D.loc[D.tipo == t, "k"].unique()
    def vicino(t): return T[:, idx(t)].min(1)  # più vicina in tempo (H)
    def aria(t):  # più vicina in linea d'aria (sensibilità S6, S7)
        j = idx(t); d = np.hypot(dest.x.values[j][None, :] - xl, dest.y.values[j][None, :] - yl); return T[np.arange(L), j[d.argmin(1)]]
    st = (vicino if stz == "tempo" else aria)("stazione") + k
    sc = {v: (vicino if scuola == "tempo" else aria)(v) for v in LIV}
    mm = vicino("mmg")
    out = np.empty((N, L), np.float32); cnt = np.bincount(a.nuc.values, minlength=N)
    fuori = a.fuori_milano.values; tipo = a.tipo.values; k_ = a.k.values
    dirm = ~fuori & np.isin(tipo, ["lavoro", "universita", "cura"]); kd = k_[dirm].astype(int)
    lev = {v: (tipo == "scuola_" + v) & ~fuori for v in LIV}; cm = (tipo == "cura") & ~fuori
    for l in range(L):
        v = np.empty(len(a), np.float32); v[dirm] = T[l, kd]
        for z, m in lev.items(): v[m] = sc[z][l]
        if cura == "lotto": v[cm] = mm[l]
        v[fuori] = st[l]
        out[:, l] = np.bincount(a.nuc.values, v, N) / cnt
    return out


def sintesi(tb, ric, tutte_fuori, bacino):
    rows = []
    for c, g in ric.groupby("categoria"):
        m = np.zeros(len(ric), bool); m[g.index] = True; m &= ~tutte_fuori
        q = np.percentile(tb[m], [25, 50, 75], axis=0)
        rows.append(pd.DataFrame(dict(categoria=c, lotto=np.arange(tb.shape[1]), n=m.sum(), q25=q[0], q50=q[1], q75=q[2])))
    return pd.concat(rows, ignore_index=True)


def confronta(base, var, bacino):
    r = []
    for c in base.categoria.unique():
        b = base[(base.categoria == c) & bacino[base.lotto]].q50.values; v = var[(var.categoria == c) & bacino[var.lotto]].q50.values
        r.append(dict(categoria=c, spearman=spearmanr(b, v).statistic, delta_mediano_min=float(np.median(v - b))))
    return r


# ------------------------------------------------------------------ validazione A-V1
def istat():
    z = zipfile.ZipFile(os.path.join(RAW, "istat_matrici_pendolarismo_2011.zip")); c = np.zeros(4)
    for b in z.open("MATRICE PENDOLARISMO 2011/matrix_pendo2011_10112014.txt"):
        s = b.decode("latin1").split()
        if s[0] == "L" and s[1] == "1" and s[2] == "015" and s[3] == "146" and s[5] == "2" and s[6] == "1" \
                and s[10] in ("01", "02", "03", "04", "12") and s[11] in ("2", "3"):
            c[int(s[12]) - 1] += float(s[13])
    return c / c.sum(), c.sum()


def classi(t): return np.array([(t <= 15).mean(), ((t > 15) & (t <= 30)).mean(), ((t > 30) & (t <= 60)).mean(), (t > 60).mean()])


def main():
    os.makedirs(OUT, exist_ok=True); os.makedirs(TAB, exist_ok=True)
    lotti, dest, D, a, ric, staz = dati(); N, L = len(ric), len(lotti); bac = lotti.in_bacino.values
    E = {"n_lotti": L, "n_bacino": int(bac.sum()), "n_destinazioni": len(dest), "n_nuclei": N, "n_stazioni": int((D.tipo == "stazione").sum())}
    tutte_fuori = a.groupby("nuc").fuori_milano.all().reindex(range(N)).values
    E["nuclei_tutte_fuori"] = int(tutte_fuori.sum()); E["ancore_cura_fuori"] = int((a.fuori_milano & (a.tipo == "cura")).sum())
    # matrici lotto -> destinazioni
    log("dati", E); W = ttm(lotti, dest, piedi=True); W36 = ttm(lotti, dest, piedi=True, vel=3.6)
    P10, P50, P90 = ttm(lotti, dest)
    R = {"base": P50, "S3_p10": P10, "S3_p90": P90}
    for s, kw in SCEN.items():
        if s != "base": R[s] = ttm(lotti, dest, **kw)[1]
    log("matrici T1 fatte"); np.savez_compressed(os.path.join(OUT, "T1.npz"), W=W, W36=W36, **R)
    # invarianti I1, I2
    eu = np.hypot(dest.x.values[None, :] - lotti.x.values[:, None], dest.y.values[None, :] - lotti.y.values[:, None])
    Tb = np.fmin(P50, W)
    usati = np.unique(np.r_[a.k.dropna().astype(int), D.k[D.tipo != "ancora"]])
    E["I1_quota_non_raggiungibili"] = float(np.isnan(Tb[bac][:, usati]).mean())
    E["I1_coppie_non_raggiungibili"] = int(np.isnan(Tb[bac][:, usati]).sum())
    ok = ~np.isnan(W)
    E["I2_violazioni_piedi"] = int((W[ok] < eu[ok] / (VEL / 3.6 * 60) - 1).sum())
    ok2 = ~np.isnan(P50) & ok
    E["I2_multimodale_oltre_piedi_R5"] = int((P50[ok2] > W[ok2] + 1).sum())  # informativo: prima del minimo esplicito
    # criterio 0
    tb = tbar(P50, W, a, N, D, lotti, dest)
    np.save(os.path.join(OUT, "tbar_base.npy"), tb)
    E["I5_tbar_finito"] = bool(np.isfinite(tb).all())
    E["sha_tbar_base"] = sha_arr(tb)
    # I3, I4 (controlli sul calcolo)
    Tn = np.where(np.isnan(Tb), NA, Tb); st = Tn[:, D.k[D.tipo == "stazione"].unique()]
    E["I3_stazione_scelta_tra_24"] = bool(st.shape[1] == E["n_stazioni"])
    sc = a.tipo.str.startswith("scuola")
    E["I4_ancore_scuola_per_minore"] = int(sc.sum())
    base = sintesi(tb, ric, tutte_fuori, bac)
    unc = {"base": base}
    var = {"S3_p10": dict(T=P10), "S3_p90": dict(T=P90)}
    for s in SCEN:
        if s != "base": var[s] = dict(T=R[s], W=W36 if s == "S4_v36" else W)
    var.update({"S5_k20": dict(k=20), "S5_k45": dict(k=45), "S6_stazione_aria": dict(stz="aria"),
                "S7_scuola_aria": dict(scuola="aria"), "S8_mmg_lotto": dict(cura="lotto")})
    sens = []; log("tbar base fatto")
    for s, kw in var.items():
        t = tbar(kw.pop("T", P50), kw.pop("W", W), a, N, D, lotti, dest, **kw)
        unc[s] = sintesi(t, ric, tutte_fuori, bac); del t; log("variante", s)
        sens += [dict(variante=s, **r) for r in confronta(base, unc[s], bac)]
    sens = pd.DataFrame(sens)
    # criterio 3 e S9
    def servizi(M):
        Mn = np.where(np.isnan(M), NA, M); return pd.DataFrame({v: Mn[:, D.k[D.tipo == v].unique()].min(1) for v in SERVIZI})
    s3 = servizi(W); s36 = servizi(W36)
    t3 = pd.concat([lotti, s3.add_prefix("t_")], axis=1); t3["t_medio"] = s3.mean(1).values; t3["t_medio_v36"] = s36.mean(1).values
    def perc(v): r = np.full(L, np.nan); r[bac] = (rankdata(-v[bac]) - 1) / (bac.sum() - 1); return r
    t3["x3_percentile"] = perc(t3.t_medio.values)
    # diagnostica (non pre-registrata): cammino fino alla fermata ATM o Trenord più vicina; > 20 min = nessun accesso al trasporto (H5)
    fer = []
    for f in ["gtfs_atm_ds929.zip", "gtfs_trenord.zip"]:
        q = pd.read_csv(zipfile.ZipFile(os.path.join(RAW, f)).open("stops.txt")); g = gpd.GeoSeries(gpd.points_from_xy(q.stop_lon, q.stop_lat), crs=4326).to_crs(CRS)
        fer.append(pd.DataFrame(dict(x=g.x, y=g.y)))
    t3["t_fermata_piedi"] = np.nanmin(np.where(np.isnan(F := ttm(lotti, pd.concat(fer, ignore_index=True), piedi=True)), NA, F), 1)
    E["lotti_bacino_senza_fermata_20min"] = t3.id[bac & (t3.t_fermata_piedi > 20)].tolist()
    sens = pd.concat([sens, pd.DataFrame([dict(variante="S9_servizi_v36", categoria="tutte", spearman=spearmanr(t3.x3_percentile[bac], perc(t3.t_medio_v36.values)[bac]).statistic,
                                               delta_mediano_min=float(np.median((t3.t_medio_v36 - t3.t_medio)[bac])))])], ignore_index=True)
    # A-V3: rapporto rete/linea d'aria (servizi entro 2 km)
    js = D.k[D.tipo.isin(SERVIZI)].unique(); e2 = eu[:, js]; w2 = W[:, js]; m2 = (e2 <= 2000) & (e2 > 100) & ~np.isnan(w2)
    rap = (w2[m2] * VEL / 3.6 * 60) / e2[m2]; E["AV3_quota_rapporto_1_2"] = float(((rap >= 1) & (rap <= 2)).mean()); E["AV3_rapporto_mediano"] = float(np.median(rap))
    # A-V1
    log("A-V1"); rif, nrif = istat(); rng = np.random.default_rng(SEME)
    cand = a[(a.tipo == "lavoro") & ~a.fuori_milano].merge(ric[["x", "y"]].rename(columns=dict(x="rx", y="ry")), left_on="nuc", right_index=True)
    cand = cand[cand.rx.notna()]; cam = cand.iloc[rng.choice(len(cand), 5000, replace=False)].reset_index(drop=True)
    org = pd.DataFrame(dict(x=cam.rx.values, y=cam.ry.values)); dd = dest.iloc[np.unique(cam.k.astype(int))].reset_index(drop=True)
    pos = pd.Series(np.arange(len(dd)), index=dd.k).reindex(cam.k.astype(int)).values
    Tv = ttm(org, dd)[1]; Wv = ttm(org, dd, piedi=True); tv = np.fmin(Tv, Wv)[np.arange(len(org)), pos]; tv = np.where(np.isnan(tv), NA, tv)
    mod = classi(tv); E["AV1_istat"] = rif.round(4).tolist(); E["AV1_istat_individui"] = round(nrif); E["AV1_modello"] = mod.round(4).tolist()
    E["AV1_max_diff_pp"] = float(np.abs(mod - rif).max() * 100)
    med = lambda q: int(np.searchsorted(np.cumsum(q), 0.5))
    E["AV1_classe_mediana"] = [med(rif) + 1, med(mod) + 1]
    E["AV1_passa"] = bool(E["AV1_max_diff_pp"] <= 10 and med(rif) == med(mod))
    E["AV1_mediana_min_modello"] = float(np.median(tv)); E["AV1_non_raggiungibili"] = int(np.isnan(Tv[np.arange(len(org)), pos]).sum())
    # A-V2: campione di 30 coppie per un controllo umano (senza i tempi del modello)
    tl = Tb[bac][:, :]; lb = lotti[bac].reset_index(drop=True); ka = np.unique(a.k[a.tipo == "lavoro"].dropna().astype(int))
    cc = [(i, j) for i in range(len(lb)) for j in ka[rng.choice(len(ka), 3, replace=False)]]
    cc = pd.DataFrame(cc, columns=["i", "k"]); cc["t"] = tl[cc.i, cc.k]; cc = cc.dropna()
    camp = pd.concat([cc[f(cc.t)].sample(10, random_state=SEME) for f in (lambda t: t < 20, lambda t: (t >= 20) & (t <= 45), lambda t: t > 45)])
    v2 = gpd.GeoDataFrame(dict(lotto=lb.id.values[camp.i]), geometry=gpd.points_from_xy(lb.x.values[camp.i], lb.y.values[camp.i]), crs=CRS).to_crs(4326)
    v2d = gpd.GeoSeries(gpd.points_from_xy(dest.x.values[camp.k], dest.y.values[camp.k]), crs=CRS).to_crs(4326)
    pd.DataFrame(dict(coppia=range(1, 31), lotto=v2.lotto, lat_da=v2.geometry.y.round(6), lon_da=v2.geometry.x.round(6), lat_a=v2d.y.round(6).values,
                      lon_a=v2d.x.round(6).values, partenza="2026-11-17 08:00")).to_csv(os.path.join(TAB, "AV2_campione_senza_tempi.csv"), index=False)
    camp.assign(coppia=range(1, 31)).to_csv(os.path.join(OUT, "AV2_tempi_modello.csv"), index=False)
    # consegne
    lotti.to_csv(os.path.join(TAB, "lotti_ordine.csv"), index_label="colonna")
    ric[["id", "categoria"]].assign(tutte_fuori_milano=tutte_fuori).to_csv(os.path.join(OUT, "nuclei_ordine.csv.gz"), index_label="riga")
    t3.round(3).to_csv(os.path.join(TAB, "criterio3_servizi_piedi.csv"), index=False)
    T4 = base.merge(lotti[["id"]], left_on="lotto", right_index=True)
    for s in ["S3_p10", "S3_p90", "S2_mercoledi", "S2_sabato", "S1_ora10"]:
        T4[f"q50_{s}"] = unc[s].q50.values
    T4.drop(columns="lotto").round(2).to_csv(os.path.join(TAB, "T4_categoria_lotto.csv"), index=False)
    fm = tutte_fuori; rows = []
    for c, g in ric[fm].groupby("categoria"):
        q = np.percentile(tb[g.index], [25, 50, 75], axis=0); rows.append(pd.DataFrame(dict(id=lotti.id, categoria=c, n=len(g), q25=q[0], q50=q[1], q75=q[2])))
    pd.concat(rows).round(2).to_csv(os.path.join(TAB, "T4_tutte_ancore_fuori_milano.csv"), index=False)
    sens["robusto"] = sens.spearman >= 0.90; sens.round(4).to_csv(os.path.join(TAB, "sensibilita.csv"), index=False)
    E["sensibilita_tutte_robuste"] = bool(sens.robusto.all())
    E["stazioni"] = sorted(staz.stop_name.tolist())
    for f in ["T4_categoria_lotto.csv", "criterio3_servizi_piedi.csv", "sensibilita.csv", "lotti_ordine.csv", "T4_tutte_ancore_fuori_milano.csv"]:
        E["sha_" + f] = sha(os.path.join(TAB, f))
    E["sha_T1_base"] = sha_arr(Tb)
    json.dump(E, open(os.path.join(TAB, "esito.json"), "w"), indent=1, ensure_ascii=False)
    print(json.dumps({k: v for k, v in E.items() if k != "stazioni"}, indent=1, ensure_ascii=False))


if __name__ == "__main__":
    main()
