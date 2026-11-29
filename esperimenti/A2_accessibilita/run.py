"""A2 accessibilità (ticket #22). Pre-registrazione: esecuzioni/00_preregistrazione.txt (12d848f); deviazione 01: esecuzioni/01_deviazione.txt (ddba084).
Uso: python run.py  (rifà tutto dalla cache; verifica gli SHA-256; scrive tabelle/ e _cache/A2_accessibilita/out/).
"""
import os, sys, json, hashlib, zipfile, datetime as dt
import numpy as np, pandas as pd, geopandas as gpd, shapely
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
    lotti = l.sort_values(["in_bacino", "id"], ascending=[False, True]).reset_index(drop=True)[["id", "classe", "in_bacino", "geometry"]]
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



# ------------------------------------------------------------------ deviazione 01: rete pedonale, aggancio, accesso (§1-§5)
HW = {"footway", "pedestrian", "path", "steps", "living_street", "residential", "service", "unclassified", "road", "track", "cycleway",
      "bridleway", "corridor", "platform", "tertiary", "tertiary_link", "secondary", "secondary_link", "primary", "primary_link"}


def grafo():
    """§1: grafo pedonale dal ritaglio OSM; componente connessa principale."""
    import osmium
    from pyproj import Transformer
    from scipy.sparse import csr_matrix
    from scipy.sparse.csgraph import connected_components
    ids, lon, lat, e = {}, [], [], []
    for w in osmium.FileProcessor(osm(), osmium.osm.NODE | osmium.osm.WAY).with_locations():
        if not w.is_way(): continue
        t = w.tags
        if not (t.get("highway") in HW or t.get("railway") == "platform" or t.get("public_transport") == "platform"): continue
        if t.get("foot") in ("no", "private"): continue
        if t.get("access") in ("no", "private") and t.get("foot") not in ("yes", "designated", "permissive"): continue
        prev = None
        for n in w.nodes:
            if not n.location.valid(): prev = None; continue
            j = ids.get(n.ref)
            if j is None: j = ids[n.ref] = len(lon); lon.append(n.location.lon); lat.append(n.location.lat)
            if prev is not None and prev != j: e.append((prev, j))
            prev = j
    x, y = Transformer.from_crs(4326, CRS, always_xy=True).transform(np.array(lon), np.array(lat))
    e = np.unique(np.sort(np.array(e), 1), axis=0); w = np.hypot(x[e[:, 0]] - x[e[:, 1]], y[e[:, 0]] - y[e[:, 1]])
    G = csr_matrix((w, (e[:, 0], e[:, 1])), shape=(len(x), len(x)))
    nc, lab = connected_components(G, directed=False); main = lab == np.bincount(lab).argmax()
    em = e[main[e[:, 0]]]
    seg = shapely.linestrings(np.stack([np.c_[x[em[:, 0]], y[em[:, 0]]], np.c_[x[em[:, 1]], y[em[:, 1]]]], 1))
    return dict(x=x, y=y, e=e, w=w, G=G, em=em, seg=seg, tree=shapely.STRtree(seg), n_comp=int(nc), quota_main=float(main.mean()),
                sha=hashlib.sha256(np.ascontiguousarray(e).tobytes() + np.ascontiguousarray(np.r_[x, y]).tobytes()).hexdigest())


def _vicino(g, geoms):
    i, d = g["tree"].query_nearest(geoms, return_distance=True, all_matches=False)
    o = np.argsort(i[0]); assert (i[0][o] == np.arange(len(geoms))).all()
    return i[1][o], d[o]


def aggancia_punti(g, x, y):
    """§2: punto più vicino sulla componente principale. Restituisce nx, ny, distanza (m), indice del segmento."""
    P = shapely.points(x, y); s, d = _vicino(g, P)
    N = shapely.get_point(shapely.shortest_line(P, g["seg"][s]), 1)
    return shapely.get_x(N), shapely.get_y(N), d, s


def accesso_lotti(g, poly):
    """§3: P* sul bordo del lotto più vicino alla componente principale; N* sulla rete. Se la rete tocca il lotto: punto di rete nel lotto più vicino al representative_point."""
    poly = np.asarray(poly); s, d = _vicino(g, poly); L = shapely.shortest_line(poly, g["seg"][s])
    P, N = shapely.get_point(L, 0), shapely.get_point(L, 1)
    rep = shapely.point_on_surface(poly)
    pi, si = g["tree"].query(poly, predicate="intersects")
    if len(pi):
        q = shapely.intersection(g["seg"][si], poly[pi]); Lq = shapely.shortest_line(rep[pi], q); dq = shapely.length(Lq)
        df = pd.DataFrame(dict(p=pi, s=si, d=dq)).reset_index().sort_values(["p", "d"]).drop_duplicates("p")
        Nq = shapely.get_point(Lq[df["index"].values], 1); N[df.p.values] = Nq; P[df.p.values] = Nq; s[df.p.values] = df.s.values
    return shapely.get_x(P), shapely.get_y(P), shapely.get_x(N), shapely.get_y(N), shapely.distance(P, N), s


def r5_split(nx, ny):
    """§2: punto agganciato da R5 (modo WALK) e residuo in metri; NaN se R5 non aggancia."""
    g = gpd.GeoSeries(gpd.points_from_xy(nx, ny), crs=CRS)
    q = rete().snap_to_network(g.to_crs(4326)).to_crs(CRS)
    vuoto = q.is_empty.values; rx = np.where(vuoto, nx, shapely.get_x(q.values)); ry = np.where(vuoto, ny, shapely.get_y(q.values))
    res = np.where(vuoto, np.nan, np.hypot(rx - nx, ry - ny))
    return rx, ry, res


def porta(df, a):
    """Tabella dei punti di calcolo (rx, ry) con aggancio totale a (m), per ttm()."""
    return pd.DataFrame(dict(x=df.rx.values, y=df.ry.values, a=a))


def pp(M, O, Dd, vel=VEL):
    """§4 D2: tempo porta a porta = tempo R5 + (aggancio origine + aggancio destinazione) / v."""
    return M + ((O.a.values[:, None] + Dd.a.values[None, :]) / (vel * 1000 / 60)).astype(np.float32)


def fermate_servite():
    """§5: fermate ATM e Trenord con almeno una partenza tra 07:00:00 e 09:00:00 del 17/11/2026."""
    out = []
    for f in ["gtfs_atm_ds929.zip", "gtfs_trenord.zip"]:
        z = zipfile.ZipFile(os.path.join(RAW, f))
        cd = pd.read_csv(z.open("calendar_dates.txt"), dtype=str)
        sv = set(cd.service_id[(cd.date == GIORNO.strftime("%Y%m%d")) & (cd.exception_type == "1")])
        tr = pd.read_csv(z.open("trips.txt"), dtype=str, usecols=["trip_id", "service_id"]); tid = set(tr.trip_id[tr.service_id.isin(sv)])
        st = pd.read_csv(z.open("stop_times.txt"), dtype=str, usecols=["trip_id", "departure_time", "stop_id"]); st = st[st.trip_id.isin(tid)]
        h = st.departure_time.str.split(":", expand=True).astype(int); sec = h[0] * 3600 + h[1] * 60 + h[2]
        ok = set(st.stop_id[(sec >= ORA * 3600) & (sec <= (ORA + 2) * 3600)]); del st
        s = pd.read_csv(z.open("stops.txt"), dtype={"stop_id": str}); s = s[s.stop_id.isin(ok)]
        p = gpd.GeoSeries(gpd.points_from_xy(s.stop_lon, s.stop_lat), crs=4326).to_crs(CRS); out.append(pd.DataFrame(dict(x=p.x.values, y=p.y.values)))
    return pd.concat(out, ignore_index=True)


def accesso_secondi(g, sx, sy, lsx, lsy, lseg, la):
    """§5: secondi a piedi dal lotto alla fermata servita più vicina, sul grafo del §1 (Dijkstra da una sorgente fittizia)."""
    from scipy.sparse import csr_matrix
    from scipy.sparse.csgraph import dijkstra
    n = len(g["x"]); fx, fy, fa, fs = aggancia_punti(g, sx, sy); em = g["em"]
    r, c, w = [], [], []
    for k in (0, 1):  # dalla sorgente agli estremi del segmento di ogni fermata
        v = em[fs, k]; r.append(np.full(len(v), n)); c.append(v); w.append(fa + np.hypot(fx - g["x"][v], fy - g["y"][v]))
    e = g["e"]; R = np.r_[e[:, 0], e[:, 1], np.concatenate(r)]; C = np.r_[e[:, 1], e[:, 0], np.concatenate(c)]; Wt = np.r_[g["w"], g["w"], np.concatenate(w)]
    dist = dijkstra(csr_matrix((Wt + 1e-9, (R, C)), shape=(n + 1, n + 1)), directed=True, indices=n)
    best = np.full(len(la), np.inf)
    for k in (0, 1):
        v = em[lseg, k]; best = np.minimum(best, dist[v] + np.hypot(lsx - g["x"][v], lsy - g["y"][v]))
    return (best + la) / (VEL / 3.6)


def ttm(O, Dd, giorno=GIORNO, ora=ORA, vel=VEL, piedi=False, perc=(10, 50, 90)):
    """Matrici R5 (len(O) x len(Dd)) in minuti sui punti già agganciati (deviazione §2), NaN = non raggiungibile entro 150 min."""
    import r5py
    k = dict(transport_modes=[r5py.TransportMode.WALK], max_time_walking=dt.timedelta(minutes=150), percentiles=[50]) if piedi else \
        dict(transport_modes=[r5py.TransportMode.TRANSIT, r5py.TransportMode.WALK], max_time_walking=dt.timedelta(minutes=20), percentiles=list(perc))
    m = r5py.TravelTimeMatrix(rete(), origins=wgs(O, np.arange(len(O))), destinations=wgs(Dd, np.arange(len(Dd)) + 10**7),
                              departure=dt.datetime.combine(giorno, dt.time(ora)), departure_time_window=dt.timedelta(hours=2),
                              speed_walking=vel, max_time=dt.timedelta(minutes=150), snap_to_network=False, **k)
    out = {}
    for c in [c for c in m.columns if c.startswith("travel_time")]:
        M = np.full((len(O), len(Dd)), np.nan, np.float32); M[m.from_id.values, m.to_id.values - 10**7] = m[c].values; out[c] = M  # id distinti: r5py mette 0 se from_id == to_id
    return out[next(iter(out))] if piedi else [out[f"travel_time_p{p}"] for p in perc]


# ------------------------------------------------------------------ criterio 0
def tbar(Tb, a, N, D, lotti, dest, k=30, stz="tempo", scuola="tempo", cura="lotto", na=NA):
    """t̄_i(ℓ): righe = ordine di richiedenti_base, colonne = ordine di lotti. Tb = tempo consegnato min(T, W) porta a porta.
    cura="lotto": MMG più vicino al lotto in tempo (DECISIONI 29/11 punto 8, base); "residenza": MMG della Base P (variante S8).
    na: valore dei non raggiungibili; None = esclusi dalla media (S10)."""
    T = Tb if na is None else np.where(np.isnan(Tb), na, Tb)
    L = len(lotti); xl, yl = lotti.px.values[:, None], lotti.py.values[:, None]
    def idx(t): return D.loc[D.tipo == t, "k"].unique()
    def vicino(t): return np.nanmin(T[:, idx(t)], 1)  # più vicina in tempo (H)
    def aria(t):  # più vicina in linea d'aria (S6, S7)
        j = idx(t); d = np.hypot(dest.x.values[j][None, :] - xl, dest.y.values[j][None, :] - yl); return T[np.arange(L), j[d.argmin(1)]]
    st = (vicino if stz == "tempo" else aria)("stazione") + k
    sc = {v: (vicino if scuola == "tempo" else aria)(v) for v in LIV}
    mm = vicino("mmg")
    out = np.empty((N, L), np.float32); nuc = a.nuc.values
    fuori = a.fuori_milano.values; tipo = a.tipo.values
    dirm = ~fuori & np.isin(tipo, ["lavoro", "universita", "cura"]); kd = a.k.values[dirm].astype(int)
    lev = {v: (tipo == "scuola_" + v) & ~fuori for v in LIV}; cm = tipo == "cura"
    for l in range(L):
        v = np.empty(len(a), np.float32); v[dirm] = T[l, kd]
        for z, m in lev.items(): v[m] = sc[z][l]
        v[fuori] = st[l]
        if cura == "lotto": v[cm] = mm[l]  # anche le 13 ancore di cura fuori Milano (deviazione §6)
        ok = ~np.isnan(v)
        out[:, l] = np.bincount(nuc[ok], v[ok], N) / np.bincount(nuc[ok], minlength=N)
    return out


def sintesi(tb, ric, tutte_fuori):
    rows = []
    for c, g in ric.groupby("categoria"):
        m = np.zeros(len(ric), bool); m[g.index] = True; m &= ~tutte_fuori
        x = tb[m]; q = (np.nanpercentile if np.isnan(x).any() else np.percentile)(x, [25, 50, 75], axis=0)
        rows.append(pd.DataFrame(dict(categoria=c, lotto=np.arange(tb.shape[1]), n=m.sum(), q25=q[0], q50=q[1], q75=q[2])))
    return pd.concat(rows, ignore_index=True)


def confronta(base, var, bacino):
    r = []
    for c in base.categoria.unique():
        b = base[(base.categoria == c) & bacino[base.lotto]].q50.values; v = var[(var.categoria == c) & bacino[var.lotto]].q50.values
        r.append(dict(categoria=c, spearman=spearmanr(b, v).statistic, delta_mediano_min=float(np.median(v - b))))
    return r


def spearman_righe(A, B):
    """Spearman per riga (nucleo) tra due matrici nuclei x lotti."""
    ra, rb = rankdata(A, axis=1), rankdata(B, axis=1); ra -= ra.mean(1, keepdims=True); rb -= rb.mean(1, keepdims=True)
    with np.errstate(invalid="ignore", divide="ignore"):
        return (ra * rb).sum(1) / np.sqrt((ra ** 2).sum(1) * (rb ** 2).sum(1))


def sha_zip_contenuto(p):
    with zipfile.ZipFile(p) as z:
        h = hashlib.sha256()
        for n in sorted(z.namelist()): h.update(n.encode()); h.update(z.read(n))
    return h.hexdigest()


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
    E["nuclei_tutte_fuori_con_cura"] = int(a[a.tipo == "cura"].nuc.isin(np.flatnonzero(tutte_fuori)).sum())
    serv = fermate_servite(); E["fermate_servite"] = len(serv); log("dati", E)
    # §1-§3: rete pedonale, componente principale, punti di accesso e agganci
    g = grafo(); E.update(grafo_nodi=len(g["x"]), grafo_archi=len(g["e"]), grafo_componenti=g["n_comp"], grafo_quota_principale=g["quota_main"], sha_grafo=g["sha"])
    px, py, nx, ny, a0, ls = accesso_lotti(g, lotti.geometry.values)
    lotti = lotti.drop(columns="geometry").assign(px=px, py=py, nx=nx, ny=ny, a_rete=a0)
    dnx, dny, da0, _ = aggancia_punti(g, dest.x.values, dest.y.values)
    rx, ry, res = r5_split(nx, ny); lotti = lotti.assign(rx=rx, ry=ry, residuo_r5=res, a=a0 + np.nan_to_num(res))
    drx, dry, dres = r5_split(dnx, dny); dest = dest.assign(nx=dnx, ny=dny, a_rete=da0, rx=drx, ry=dry, residuo_r5=dres, a=da0 + np.nan_to_num(dres))
    allres = np.r_[res, dres]
    E.update(residuo_r5_q=np.nanpercentile(allres, [50, 90, 99, 100]).round(2).tolist(), residuo_r5_oltre_5m=int((allres > 5).sum()),
             residuo_r5_non_agganciati=int(np.isnan(allres).sum()), lotti_rete_nel_lotto=int((a0 == 0).sum()),
             aggancio_lotti_q=np.percentile(a0, [50, 90, 100]).round(1).tolist(), aggancio_dest_q=np.percentile(da0, [50, 90, 100]).round(1).tolist())
    log("agganci", {k: E[k] for k in ["residuo_r5_q", "residuo_r5_oltre_5m", "lotti_rete_nel_lotto"]})
    Lo, Do = porta(lotti, lotti.a.values), porta(dest, dest.a.values)
    # matrici R5 (grezze) e tempi consegnati porta a porta (§4)
    W = ttm(Lo, Do, piedi=True); W36 = ttm(Lo, Do, piedi=True, vel=3.6)
    P10, P50, P90 = ttm(Lo, Do)
    R = {"base": P50, "S3_p10": P10, "S3_p90": P90}
    for s, kw in SCEN.items():
        if s != "base": R[s] = ttm(Lo, Do, **kw)[1]
    log("matrici T1 fatte"); np.savez_compressed(os.path.join(OUT, "T1.npz"), W=W, W36=W36, a_lotti=Lo.a.values, a_dest=Do.a.values, **R)
    Wd, W36d = pp(W, Lo, Do), pp(W36, Lo, Do, 3.6)
    TB = {s: np.fmin(pp(M, Lo, Do, 3.6 if s == "S4_v36" else VEL), W36d if s == "S4_v36" else Wd) for s, M in R.items()}
    Tb = TB["base"]
    # invarianti I1, I2, D5
    usati = np.unique(np.r_[a.k.dropna().astype(int), D.k[D.tipo != "ancora"]])
    nr = np.isnan(Tb[bac][:, usati])
    E["I1_quota_non_raggiungibili"] = float(nr.mean()); E["I1_coppie_non_raggiungibili"] = int(nr.sum())
    li, kj = np.where(nr); kk = usati[kj]; tip = D.drop_duplicates("k").set_index("k").tipo
    pd.DataFrame(dict(lotto=lotti.id.values[bac][li], k=kk, tipo=tip.reindex(kk).values, x=dest.x.values[kk], y=dest.y.values[kk])) \
        .to_csv(os.path.join(TAB, "I1_coppie_non_raggiungibili.csv"), index=False)
    E["I1_per_lotto_oltre_10pc"] = {i: round(float(q), 3) for i, q in zip(lotti.id.values[bac], nr.mean(1)) if q > 0.1}
    E["D5_destinazioni_mai_raggiunte"] = int(np.isnan(Tb).all(0).sum())
    eu = np.hypot(dest.x.values[None, :] - lotti.px.values[:, None], dest.y.values[None, :] - lotti.py.values[:, None])
    ok = ~np.isnan(Wd); E["I2_violazioni_piedi"] = int((Wd[ok] < eu[ok] / (VEL / 3.6 * 60) - 1).sum())
    E["I2_violazioni_piedi_bacino"] = int((Wd[bac][ok[bac]] < eu[bac][ok[bac]] / (VEL / 3.6 * 60) - 1).sum())
    ok2 = ~np.isnan(P50) & ~np.isnan(W); E["I2_multimodale_oltre_piedi_R5"] = int((P50[ok2] > W[ok2] + 1).sum())
    # criterio 0: base (MMG vicino al lotto) e variante obbligatoria S8 (MMG della Base P)
    tb = tbar(Tb, a, N, D, lotti, dest); np.save(os.path.join(OUT, "tbar_base.npy"), tb)
    E["I5_tbar_finito"] = bool(np.isfinite(tb).all()); E["sha_tbar_base"] = sha_arr(tb); log("tbar base fatto")
    t8 = tbar(Tb, a, N, D, lotti, dest, cura="residenza"); np.save(os.path.join(OUT, "tbar_S8_residenza.npy"), t8); E["sha_tbar_S8_residenza"] = sha_arr(t8)
    base = sintesi(tb, ric, tutte_fuori); unc = {"base": base}; sens = []
    var = {"S3_p10": dict(T=TB["S3_p10"]), "S3_p90": dict(T=TB["S3_p90"])}
    for s in SCEN:
        if s != "base": var[s] = dict(T=TB[s])
    var.update({"S5_k20": dict(k=20), "S5_k45": dict(k=45), "S6_stazione_aria": dict(stz="aria"), "S7_scuola_aria": dict(scuola="aria"),
                "S8_mmg_residenza": dict(t=t8), "S10_na120": dict(na=120.0), "S10_na180": dict(na=180.0), "S10_na_escluso": dict(na=None)})
    for s, kw in var.items():
        t = kw.pop("t") if "t" in kw else tbar(kw.pop("T", Tb), a, N, D, lotti, dest, **kw)
        unc[s] = sintesi(t, ric, tutte_fuori); sens += [dict(variante=s, **r) for r in confronta(base, unc[s], bac)]; del t; log("variante", s)
    # M4: Spearman per nucleo per S8
    rng = np.random.default_rng(SEME); m4 = {}
    solo_cura = a.groupby("nuc").tipo.agg(lambda x: set(x) == {"cura"}).reindex(range(N), fill_value=False).values
    gruppi = {c: np.flatnonzero((ric.categoria == c).values & ~tutte_fuori) for c in ric.categoria.unique()}; gruppi["solo cura"] = np.flatnonzero(solo_cura)
    for c, ix in gruppi.items():
        ix = np.sort(rng.choice(ix, min(1000, len(ix)), replace=False)); r_ = spearman_righe(tb[ix][:, bac], t8[ix][:, bac])
        m4[c] = np.nanpercentile(r_, [10, 50, 90]).round(3).tolist()
    E["M4_S8_spearman_per_nucleo_p10_p50_p90"] = m4; E["nuclei_solo_cura"] = int(solo_cura.sum()); del t8
    # criterio 3 (a piedi, porta a porta) e S9
    def servizi(M): return pd.DataFrame({v: np.nanmin(np.where(np.isnan(M), NA, M)[:, D.k[D.tipo == v].unique()], 1) for v in SERVIZI})
    s3, s36 = servizi(Wd), servizi(W36d)
    t3 = pd.concat([lotti[["id", "classe", "in_bacino"]], s3.add_prefix("t_")], axis=1); t3["t_medio"] = s3.mean(axis=1).values; t3["t_medio_v36"] = s36.mean(axis=1).values
    def perc(v): r = np.full(L, np.nan); r[bac] = (rankdata(-v[bac]) - 1) / (bac.sum() - 1); return r
    t3["x3_percentile"] = perc(t3.t_medio.values)
    sens = pd.DataFrame(sens + [dict(variante="S9_servizi_v36", categoria="tutte", spearman=spearmanr(t3.x3_percentile[bac], perc(t3.t_medio_v36.values)[bac]).statistic,
                                     delta_mediano_min=float(np.median((t3.t_medio_v36 - t3.t_medio)[bac])))])
    mmg_lotto = np.nanmin(Tb[:, D.k[D.tipo == "mmg"].unique()], 1)
    E["cura_vs_t_mmg_spearman_bacino"] = float(spearmanr(mmg_lotto[bac], t3.t_mmg.values[bac]).statistic)
    E["cura_vs_t_mmg_diff_mediana_min"] = float(np.median(mmg_lotto[bac] - t3.t_mmg.values[bac]))
    # §5 D1: accesso in secondi alle fermate servite
    acc = accesso_secondi(g, serv.x.values, serv.y.values, lotti.nx.values, lotti.ny.values, ls, lotti.a_rete.values)
    inutile = np.mean(np.isnan(P50) | (P50 >= W), 1)
    pd.DataFrame(dict(id=lotti.id, in_bacino=bac, accesso_s=acc.round(0), oltre_1200s=acc > 1200, quota_tpl_inutile=inutile.round(3))) \
        .to_csv(os.path.join(TAB, "accesso_fermate.csv"), index=False)
    E["D1_lotti_bacino_oltre_1200s"] = lotti.id[bac & (acc > 1200)].tolist()
    E["D1_quota_tpl_inutile_mediana"] = {"oltre_1200s": float(np.median(inutile[acc > 1200])) if (acc > 1200).any() else None, "altri": float(np.median(inutile[acc <= 1200]))}
    # A-V3
    js = D.k[D.tipo.isin(SERVIZI)].unique(); e2 = eu[:, js]; w2 = Wd[:, js]; m2 = (e2 <= 2000) & (e2 > 100) & ~np.isnan(w2)
    rap = (w2[m2] * VEL / 3.6 * 60) / e2[m2]; E["AV3_quota_rapporto_1_2"] = float(((rap >= 1) & (rap <= 2)).mean()); E["AV3_rapporto_mediano"] = float(np.median(rap))
    # A-V1 (stesso campione dell'esecuzione 2; residenza agganciata come le destinazioni)
    log("A-V1"); rif, nrif = istat(); rng = np.random.default_rng(SEME)
    cand = a[(a.tipo == "lavoro") & ~a.fuori_milano].merge(ric[["x", "y"]].rename(columns=dict(x="rx", y="ry")), left_on="nuc", right_index=True)
    cand = cand[cand.rx.notna()]; cam = cand.iloc[rng.choice(len(cand), 5000, replace=False)].reset_index(drop=True)
    onx, ony, oa0, _ = aggancia_punti(g, cam.rx.values, cam.ry.values); orx, ory, ores = r5_split(onx, ony)
    org = pd.DataFrame(dict(x=orx, y=ory, a=oa0 + np.nan_to_num(ores)))
    kk = np.unique(cam.k.astype(int)); dd = Do.iloc[kk].reset_index(drop=True)
    pos = pd.Series(np.arange(len(kk)), index=kk).reindex(cam.k.astype(int)).values
    Tv = ttm(org, dd)[1]; Wv = ttm(org, dd, piedi=True); tv = np.fmin(pp(Tv, org, dd), pp(Wv, org, dd))[np.arange(len(org)), pos]
    E["AV1_non_raggiungibili"] = int(np.isnan(tv).sum()); tv = np.where(np.isnan(tv), NA, tv)
    mod = classi(tv); E["AV1_istat"] = rif.round(4).tolist(); E["AV1_istat_individui"] = round(nrif); E["AV1_modello"] = mod.round(4).tolist()
    E["AV1_max_diff_pp"] = float(np.abs(mod - rif).max() * 100)
    med = lambda q: int(np.searchsorted(np.cumsum(q), 0.5))
    E["AV1_classe_mediana"] = [med(rif) + 1, med(mod) + 1]; E["AV1_passa_soglia"] = bool(E["AV1_max_diff_pp"] <= 10 and med(rif) == med(mod))
    E["AV1_mediana_min_modello"] = float(np.median(tv))
    # A-V2: tempi del modello per le 30 coppie cieche, SOLO in cache, mai stampati (deviazione §8)
    cc = pd.read_csv(os.path.join(OUT, "AV2_corrispondenza_cieca.csv"))
    assert (lotti.id.values[cc.i.values] == cc.lotto.values).all()
    cc.assign(t_modello=Tb[cc.i.values, cc.k.values])[["id_cieco", "t_modello"]].to_csv(os.path.join(OUT, "AV2_tempi_modello_esec4.csv"), index=False)
    # consegne
    lotti.drop(columns=["nx", "ny", "rx", "ry"]).rename(columns=dict(px="x", py="y")).round(2).to_csv(os.path.join(TAB, "lotti_ordine.csv"), index_label="colonna")
    lotti.round(2).to_csv(os.path.join(TAB, "agganci_lotti.csv"), index=False); dest.round(2).to_csv(os.path.join(OUT, "agganci_destinazioni.csv"), index=False)
    ric[["id", "categoria"]].assign(tutte_fuori_milano=tutte_fuori, solo_cura=solo_cura).to_csv(os.path.join(OUT, "nuclei_ordine.csv.gz"), index_label="riga")
    t3.round(3).to_csv(os.path.join(TAB, "criterio3_servizi_piedi.csv"), index=False)
    T4 = base.merge(lotti[["id"]], left_on="lotto", right_index=True)
    for s in ["S3_p10", "S3_p90", "S2_mercoledi", "S2_sabato", "S1_ora10", "S8_mmg_residenza"]:
        T4[f"q50_{s}"] = unc[s].q50.values
    T4.drop(columns="lotto").round(2).to_csv(os.path.join(TAB, "T4_categoria_lotto.csv"), index=False)
    rows = []
    for c, gg in ric[tutte_fuori].groupby("categoria"):
        q = np.percentile(tb[gg.index], [25, 50, 75], axis=0); rows.append(pd.DataFrame(dict(id=lotti.id, categoria=c, n=len(gg), q25=q[0], q50=q[1], q75=q[2])))
    pd.concat(rows).round(2).to_csv(os.path.join(TAB, "T4_tutte_ancore_fuori_milano.csv"), index=False)
    sens["robusto"] = sens.spearman >= 0.90; sens.round(4).to_csv(os.path.join(TAB, "sensibilita.csv"), index=False)
    E["sensibilita_non_robuste"] = sens.loc[~sens.robusto, ["variante", "categoria"]].values.tolist()
    E["stazioni"] = sorted(staz.stop_name.tolist())
    E["sha_osm_ritaglio"] = sha(osm()); E["sha_gtfs_atm_ricostruito_contenuto"] = sha_zip_contenuto(os.path.join(OUT, "gtfs_atm_senza_calendar.zip"))
    for f in ["T4_categoria_lotto.csv", "criterio3_servizi_piedi.csv", "sensibilita.csv", "lotti_ordine.csv", "T4_tutte_ancore_fuori_milano.csv",
              "agganci_lotti.csv", "accesso_fermate.csv", "I1_coppie_non_raggiungibili.csv"]:
        E["sha_" + f] = sha(os.path.join(TAB, f))
    E["sha_agganci_destinazioni"] = sha(os.path.join(OUT, "agganci_destinazioni.csv")); E["sha_T1_base"] = sha_arr(Tb)
    json.dump(E, open(os.path.join(TAB, "esito.json"), "w"), indent=1, ensure_ascii=False)
    print(json.dumps({k: v for k, v in E.items() if k != "stazioni"}, indent=1, ensure_ascii=False))


if __name__ == "__main__":
    main()
