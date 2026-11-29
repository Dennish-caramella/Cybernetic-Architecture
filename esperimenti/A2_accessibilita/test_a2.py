"""Invarianti A2 (pre-registrazione §4 A-I) sugli output di run.py. Uso: python test_a2.py"""
import os, json, numpy as np, pandas as pd
import run

E = json.load(open(os.path.join(run.TAB, "esito.json")))


def _carica():
    lotti, dest, D, a, ric, s = run.dati()
    Z = np.load(os.path.join(run.OUT, "T1.npz")); T = np.fmin(Z["base"], Z["W"]); T = np.where(np.isnan(T), run.NA, T)
    tb = np.load(os.path.join(run.OUT, "tbar_base.npy"), mmap_mode="r")
    return lotti, D, a, T, tb


def test_conteggi():  # I5
    assert (E["n_nuclei"], E["nuclei_tutte_fuori"], E["n_bacino"], E["n_stazioni"]) == (343108, 30067, 345, 24)
    assert E["I5_tbar_finito"]


def test_raggiungibili():  # I1
    assert E["I1_quota_non_raggiungibili"] <= 0.005


def test_fisica():  # I2 (la seconda metà vale per costruzione: min(multimodale, piedi))
    assert E["I2_violazioni_piedi"] == 0


def test_fuori_milano_e_scuola():  # I3, I4 sui nuclei con un solo tipo di ancora
    lotti, D, a, T, tb = _carica()
    st = T[:, D.k[D.tipo == "stazione"].unique()].min(1)
    g = a.groupby("nuc")
    fuori = g.fuori_milano.all(); i = fuori[fuori].index[:200]
    assert np.allclose(tb[i], st[None, :] + 30, atol=1e-4)
    for v in run.LIV:
        solo = g.tipo.agg(lambda t: set(t) == {"scuola_" + v}); i = solo[solo].index[:50]
        if len(i): assert np.allclose(tb[i], T[:, D.k[D.tipo == v].unique()].min(1)[None, :], atol=1e-4)


if __name__ == "__main__":
    for n, f in list(globals().items()):
        if n.startswith("test_"):
            try: f(); print("PASSA", n)
            except AssertionError: print("NON PASSA", n)
