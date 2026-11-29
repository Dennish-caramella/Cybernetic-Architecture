"""Invarianti A2 (pre-registrazione §4 A-I; deviazione 01 §2-§7) ricalcolati dalle matrici, non da esito.json. Uso: python test_a2.py"""
import os, json, numpy as np, pandas as pd, geopandas as gpd, shapely
import run

E = json.load(open(os.path.join(run.TAB, "esito.json")))
lotti, dest, D, a, ric, _ = run.dati()
Z = np.load(os.path.join(run.OUT, "T1.npz"))
AG = (Z["a_lotti"][:, None] + Z["a_dest"][None, :]) / 75.0  # §4: aggancio a 4,5 km/h
Wd = Z["W"] + AG; Td = np.fmin(Z["base"] + AG, Wd)
bac = lotti.in_bacino.values
TB = np.load(os.path.join(run.OUT, "tbar_base.npy"), mmap_mode="r")
LO = pd.read_csv(os.path.join(run.TAB, "lotti_ordine.csv"))
K = lambda t: D.k[D.tipo == t].unique()


def test_conteggi():  # I5
    assert (len(ric), E["nuclei_tutte_fuori"], bac.sum(), len(K("stazione"))) == (343108, 30067, 345, 24)
    assert np.isfinite(TB).all()


def test_raggiungibili():  # I1 (lista completa consegnata)
    usati = np.unique(np.r_[a.k.dropna().astype(int), D.k[D.tipo != "ancora"]])
    nr = np.isnan(Td[bac][:, usati]); lista = pd.read_csv(os.path.join(run.TAB, "I1_coppie_non_raggiungibili.csv"))
    assert len(lista) == nr.sum()
    assert nr.mean() <= 0.005


def test_fisica():  # I2a con la tolleranza pre-registrata di 1 min; I2b per costruzione
    eu = np.hypot(dest.x.values[None, :] - LO.x.values[:, None], dest.y.values[None, :] - LO.y.values[:, None])
    ok = ~np.isnan(Wd); assert ((Wd[ok] < eu[ok] / 75.0 - 1).sum()) == 0


def test_accesso_lotti():  # deviazione §3: P* sul bordo o dentro il lotto
    g = gpd.read_file(os.path.join(run.ESP, "L_lotti_v7", "lotti_v7.gpkg"), layer="lotti").set_index("id").geometry.reindex(LO.id)
    assert (shapely.distance(shapely.points(LO.x, LO.y), g.values) <= 0.01).all()


def test_tbar_ricalcolato():  # I3, I4, regola della cura e D2 su 2.000 nuclei + tutti i nuclei solo-cura e tutti-fuori senza cura
    T = np.where(np.isnan(Td), run.NA, Td)
    st = T[:, K("stazione")].min(1) + 30; mm = T[:, K("mmg")].min(1); sc = {v: T[:, K(v)].min(1) for v in run.LIV}
    g = a.groupby("nuc")
    tipi = g.tipo.agg(set); fuori = g.fuori_milano.all()
    sel = set(np.random.default_rng(run.SEME).choice(len(ric), 2000, replace=False)) | set(tipi.index[tipi.apply(lambda s: s == {"cura"})]) \
        | set(fuori.index[fuori & ~tipi.apply(lambda s: "cura" in s)])
    for i, r in a[a.nuc.isin(sel)].groupby("nuc"):
        v = []
        for _, x in r.iterrows():
            if x.tipo == "cura": v.append(mm)
            elif x.fuori_milano: v.append(st)
            elif x.tipo.startswith("scuola_"): v.append(sc[x.tipo[7:]])
            else: v.append(T[:, int(x.k)])
        assert np.allclose(TB[i], np.mean(v, 0), atol=1e-3), i


def test_criterio3_porta_a_porta():  # D2 sul criterio 3
    t3 = pd.read_csv(os.path.join(run.TAB, "criterio3_servizi_piedi.csv"))
    assert np.allclose(t3.t_mmg, np.where(np.isnan(Wd), run.NA, Wd)[:, K("mmg")].min(1), atol=2e-3)


if __name__ == "__main__":
    for n, f in list(globals().items()):
        if n.startswith("test_"):
            try: f(); print("PASSA", n)
            except AssertionError as e: print("NON PASSA", n, e)
