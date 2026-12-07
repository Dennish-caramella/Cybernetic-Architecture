"""SECONDO TEMPO (A2 accettata con limiti dichiarati, DECISIONI 1/12). Invarianti I1–I10 e riproducibilità R1–R3 della pre-registrazione (§6). Uso: python3 -I test_a1.py (dopo run.py)."""
import json, os, sys
import numpy as np, pandas as pd, geopandas as gpd
from scipy.stats import spearmanr
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import run as R

E, T, ok = R.ESP, R.TAB, {}
rd = lambda f: pd.read_csv(os.path.join(T, f))
# I1 hash delle basi (VERSIONE.md), ds964, popolazione (verifica_p.py)
H = {"L_lotti_v7/lotti_v7.gpkg": "5d464a3c9b3ac195c8f6a3146cff1a5619445a71250c2a9d9f11ab53768d22ac",
     "E_economia_v2/tabelle/c_star_per_regione.csv": "0c44a0f4241cea068aab124d3eb84625560ef23a55ab3a8d84a176913e457d15",
     "P_popolazione_v4/run.py": "a44573bb417b15e05d03ffa31924aae046b21c714ac332b9dc67f10cdbe58386",
     "P_popolazione_v4/tabelle/richiedenti_base.csv.gz": "5afda2b76720202d87db321f38c00f238978557fd12792cc53472f74a5cbd04e",
     "P_popolazione_v4/tabelle/categorie_base.csv": "19251613b8fb9bf59a76dd2e4380bf2f03d8e19d66ad122af3fcb0063fb8f16f"}
ok["I1"] = all(R.sha(os.path.join(E, f)) == h for f, h in H.items()) and R.sha(R.ds964()) == R.H_DS964 \
    and json.load(open(os.path.join(T, "verifica_p.json")))["hash_ok"]
r = R.richiedenti(); tb = R.tbar("base", r); R.tbar("S8_residenza", r); R.a2()   # deviazione §1: si ferma (assert) se un controllo fallisce
ok["I1"] = ok["I1"] and float(tb.min()) >= 0
# I2 bacino
g, B = R.lotti(); b = g[B["principale"]]; ed = b.classe == "lotto edificabile"
ok["I2"] = (len(b), ed.sum(), (~ed).sum()) == (345, 215, 130) and [int(b[ed][c].sum()) for c in ("cap_far05", "cap_far1", "cap_far2")] == [16186, 32478, 65071] \
    and int(b.cap_recupero.sum()) == 2898 and "E00170" not in set(b.id) and "E00205" in set(b.id)
# I3 NIL di ogni lotto
c1, nt = rd("criteri_2_4.csv"), rd("nil.csv"); m = c1.merge(nt, on="nil_id", how="left")
ok["I3"] = len(c1) == 345 and m.area_m2.gt(0).all() and c1.nil_indice_verde.notna().all() and c1.densita.ge(0).all()
zero = sorted(set(m.nil_id[m.residenti_y == 0])) if "residenti_y" in m else sorted(set(m.nil_id[m.residenti == 0]))
# I4 superfici
n = gpd.read_file(R.ds964()).to_crs(32632); conf = gpd.read_file(os.path.join(E, "_cache", "P_popolazione", "raw", "ds2841_confine.geojson")).to_crs(32632)
d_attr = float(((nt.area_m2 - nt.shape_area).abs() / nt.shape_area).max()); s = n.area.sum()
d_union, d_conf = abs(s - n.union_all().area) / s, abs(s - conf.union_all().area) / conf.union_all().area
ok["I4"] = d_attr <= .01 and d_union <= .001 and d_conf <= .01
# I5 residenti
ok["I5"] = int(nt.residenti.sum()) == 780935
# I6 percentile
def prop(x, v, segno=1):
    return x.between(0, 1).all() and abs(x.mean() - .5) < 1e-12 and (x.groupby(v).nunique() == 1).all() and abs(spearmanr(x, v)[0] - segno) < 1e-9
pv = rd("percentile_per_bacino.csv")
ok["I6"] = prop(c1.x2_verde, c1.nil_indice_verde) and prop(c1.x4_densita, c1.densita) and prop(c1.x3_servizi, c1.t_medio_servizi, -1) and \
    all(abs(d.x_ricalcolato.mean() - .5) < 1e-12 for _, d in pv.groupby(["variante", "criterio"])) and \
    all(abs(spearmanr(d.x_ricalcolato, d.grezzo)[0] + 1) < 1e-9 for _, d in pv[pv.criterio == "3"].groupby("variante"))
# tolleranza 1e-12 come in prereg §6 (C1 a precisione piena dopo la revisione D1)
p3 = pv[(pv.variante == "F3_senza_AdP") & (pv.id == "E00347") & (pv.criterio.astype(str) == "3")].x_ricalcolato
ok["I6"] = ok["I6"] and len(p3) == 1 and p3.iloc[0] == 1 / 3                       # revisione D1: 104/312 esatto
# I7 categorie e T*
q = r.categoria.value_counts(normalize=True) * 100
att = {"nessuna categoria": 40.9, "giovani soli e nuovi arrivati": 17.7, "studenti fuori sede": 17.2, "anziani soli": 12.1,
       "famiglie con figli minorenni": 11.7, "giovani coppie": 0.39}
ok["I7"] = len(r) == 343108 and all(abs(q[c] - v) <= .05 for c, v in att.items()) and int(r.target.sum()) == 171806
# I8 SMAA su casi a mano e invarianti
z = np.zeros(1); x0 = lambda n: (lambda i: np.zeros((1, n)))
b8a, _ = R.smaa(np.array([[1., 0, 0], [0, 1, 0]]), np.zeros(2, bool), z, z, x0(2), np.ones(5), np.random.default_rng(1), k=2)
b8b, _ = R.smaa(np.array([[1., 1, 1], [.5, .5, .5], [.2, .2, .2]]), np.zeros(3, bool), z, z, x0(3), np.ones(5), np.random.default_rng(2), k=2)
S = pd.read_csv(os.path.join(T, "smaa.csv.gz")); bc = [f"b{k}" for k in range(1, 11)]
Vm = S[S.variante == "V_media"]; wc = S[["wc0", "wc1", "wc2", "wc3", "wc4"]].dropna()
ok["I8"] = abs(b8a[0, 0] - .5) <= .005 and abs(b8a[1, 0] - .5) <= .005 and b8b[0, 0] == 1 and (Vm.a10[Vm.profondita >= 10] == 0).all() \
    and np.allclose(S.groupby(["variante", "categoria"])[bc].sum(), 1, atol=1e-9) and np.allclose(wc.sum(1), 1, atol=1e-5) and (wc >= 0).all().all()
# I9 campionatore: forme G1 complete (5 criteri) e marginale usata (3 criteri)
rng = np.random.default_rng(9)
ok["I9"] = all(np.abs(rng.dirichlet(a, R.M).mean(0) - np.array(a) / sum(a)).max() <= .005 for a in ([2, 1, 1, 1, 1], [1] * 5, [1] * 3))
# I10 x1 e x0 in [0,1] (x0 = 1 − min(1, t̄/90) con t̄ ≥ 0, verificato in I1); niente mancanti nelle tabelle consegnate
xs = [R.x1(r, reg, qq) for reg in ("tarata", "cubo", "bandi") for qq in ("cstar_q05", "cstar_q50", "cstar_q95")]
ok["I10"] = all(((v >= 0) & (v <= 1)).all() for x in xs for v in x) and c1.notna().all().all() \
    and nt.notna().all().all() and S[bc + ["a10"]].notna().all().all()
# R1 R2 R3
h1, h2 = (json.load(open(os.path.join(R.QUI, "esecuzioni", f"hash_uscite_corsa{i}.json"))) for i in (1, 2))
hc = json.load(open(os.path.join(R.QUI, "esecuzioni", "hash_c1_precisione_piena.json")))
ok["R1"] = h1["nil.csv"] == h2["nil.csv"] and all(R.sha(os.path.join(T, f)) == hc[f] for f in ("criteri_2_4.csv", "percentile_per_bacino.csv"))
ok["R2"] = h1 == h2   # corse SMAA complete (C1 di quelle corse a 6 decimali; C1 attuale in hash_c1_precisione_piena.json)
ok["R3"] = json.load(open(os.path.join(T, "R3_semi.json")))["passa"]
info = dict(stato=R.STATO, I4=dict(max_scarto_shape_area=d_attr, scarto_unione=d_union, scarto_confine=d_conf, somma_nil_km2=s / 1e6),
            I3_nil_bacino_con_0_residenti=zero, I8=dict(b1_caso_a=b8a[:, 0].tolist(), b1_caso_b=b8b[:, 0].tolist()))
ok = {k: bool(v) for k, v in ok.items()}; json.dump(dict(esito=ok, info=info), open(os.path.join(T, "test_esito.json"), "w"), indent=1, default=float)
print(json.dumps(dict(esito=ok, info=info), indent=1, default=float)); sys.exit(0 if all(ok.values()) else 1)
