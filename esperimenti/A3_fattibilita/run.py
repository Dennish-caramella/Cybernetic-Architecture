"""A3 (ticket #23): applica la Base E v2 congelata ai lotti della Base L v7. Pre-registrazione: esecuzioni/00_preregistrazione.txt
(SHA-256 bd403613…, commit 02443ee). Il motore della Base E si importa senza modificarlo; nessuna estrazione casuale nuova."""
import sys
sys.dont_write_bytecode = True                         # non scrivere __pycache__ nella cartella congelata della Base E
import hashlib, importlib.util, json, pathlib, subprocess
import numpy as np, pandas as pd

H = pathlib.Path(__file__).resolve().parent; X = H.parent; E = X / "E_economia_v2"
SHA = {E / "run.py": "45cccede184e79c4bd83cf196ee26361ad085d63472ceb5bad47d2198d6d25fe",
       E / "esito_criteri.json": "689ea5523965fb101a77f7756dbf5a4e544fb1625378005fa99686b41d716424",
       E / "tabelle/c_star_per_regione.csv": "0c44a0f4241cea068aab124d3eb84625560ef23a55ab3a8d84a176913e457d15",
       E / "tabelle/delta_L_lotti.csv.gz": "97a129ceab96c8536bdfffcab7b36010a29cb2c0974aa12496ab01bdabc7f883",
       E / "tabelle/lotti_omi.csv": "135d2fef9ab634b11473d89e0401dd54ac650751fb70c03a15255d24d2d46102",
       X / "P_popolazione_v4/tabelle/richiedenti_base.csv.gz": "5afda2b76720202d87db321f38c00f238978557fd12792cc53472f74a5cbd04e",
       X / "prereg/00_preregistrazione_congiunta.md": "5940e7cd5ab16b0c6cac511b2cbdd4d0caa906698ce92bfe1d90ae6cde30a48a",
       H / "esecuzioni/00_preregistrazione.txt": "bd4036137f90339412d8d45f8d9d61774403699afc6347ae12e6788f85b28dfe"}
REG = [("tarata", "cal"), ("cubo", "cubo"), ("bandi deserti", "rov")]
CSV_REG = {"tarata": "tarata (Theta*_cal)", "cubo": "cubo (Theta*)", "bandi deserti": "bandi deserti (Theta_rov*)"}
QS = [.05, .5, .95]; QN = ["q05", "q50", "q95"]
TOL = dict(cstar_csv=0.006, cstar=0.0006, euro=0.51, quota=0.00006)     # A3-H9
OUT = ["A3_ingresso_metodi.csv", "canone_omi_lotti.csv", "cstar_lotti_regimi.csv.gz", "quote_dL_lotti.csv.gz",
       "sostenibilita_categorie.csv", "sostenibilita_studenti.csv", "sensibilita_cstar.csv"]

CONGELATO = {X / "prereg/00_preregistrazione_congiunta.md": 77323}   # byte del file al congelamento (4e58900); in coda le Deviazioni §9.2
sha = lambda p: hashlib.sha256(pathlib.Path(p).read_bytes()[:CONGELATO.get(p)]).hexdigest()
spec = importlib.util.spec_from_file_location("base_e", E / "run.py"); be = importlib.util.module_from_spec(spec); spec.loader.exec_module(be)


def omi_P():
    """Media (Loc_min+Loc_max)/2 NORMALE come la Base P; ripiego media OTTIMO [A3-H5]."""
    l = pd.read_csv(be.CACHE / "loc.csv", sep=";", decimal=",", encoding="utf-8-sig").query("Descr_Tipologia == 'Abitazioni civili'")
    m = l.assign(mid=(l.Loc_min + l.Loc_max) / 2).pivot_table(index="Zona", columns="Stato", values="mid")
    return m["NORMALE"], m["OTTIMO"]


def quote(x, soglie, w=None):
    """Quota di x ≥ soglia, per ogni soglia (x = 12·budget/mq, €/m²/anno sostenibili); media pesata con w se dato."""
    xs = np.sort(x); s = 1 - np.searchsorted(xs, np.asarray(soglie, float), side="left") / len(xs)
    return s if w is None else (float(np.average(s, weights=w)), float(s.mean()))


def calcola():
    for p, h in SHA.items():
        assert sha(p) == h, f"A3-0: hash diverso {p}"
    be.check_inputs()
    res = {"A3-0": True}
    th = be.sample(be.NMC); zt, Z = be.omi(); L = be.lotti(Z)
    prezzi = {z: (zt.p_lo[z], zt.p_mid[z], zt.p_hi[z]) for z in zt.index}; canoni = zt.canone.to_dict()
    tar, masks = be.taratura(th, prezzi, canoni)
    ec = json.load(open(E / "esito_criteri.json"))
    k = ["n_Theta_star", "n_Theta_star_cal", "n_Theta_rov_star"]
    res["A3-2"] = dict(passa=all(tar[x] == ec[x] for x in k), **{x: tar[x] for x in k})
    # A3-1
    cr = be.cstar_regioni(th, masks); cf = pd.read_csv(E / "tabelle/c_star_per_regione.csv")
    d = (cr[["cstar_q05", "cstar_q50", "cstar_q95"]] - cf[["cstar_q05", "cstar_q50", "cstar_q95"]]).abs().to_numpy().max()
    res["A3-1"] = dict(passa=bool(d <= TOL["cstar_csv"] and (cr.n_punti == cf.n_punti).all()), scarto_max=float(d))
    L = L[~L.classe.str.startswith("edificabile per destinazione")].copy()
    # A3-3 (b, c, e parte di a): il motore congelato rifà delta_L_lotti sugli stessi lotti
    D = be.compute(th, masks, L, prezzi, canoni)
    D = D.round({c: (0 if c.startswith(("dL", "VRA", "Lstar", "Lmkt", "SL")) else 4) for c in D.columns if D[c].dtype.kind == "f"})
    F = pd.read_csv(E / "tabelle/delta_L_lotti.csv.gz", dtype={"VF": str}, low_memory=False)
    key = ["id", "variante", "FAR", "T", "c0", "regime", "VF"]
    M = F.merge(D, on=key, how="outer", suffixes=("_f", "_r"), indicator=True)
    a33 = {"righe_f": len(F), "righe_r": len(D), "solo_un_lato": int((M._merge != "both").sum())}
    for pref, tol in [("cstar", "cstar"), ("quota", "quota"), ("dL", "euro"), ("VRA", "euro"), ("Lstar", "euro"), ("Lmkt", "euro")]:
        cols = [c[:-2] for c in M.columns if c.startswith(pref) and c.endswith("_f")]
        s = max(float(np.nanmax(np.abs(M[c + "_f"] - M[c + "_r"]).fillna(0))) for c in cols)
        nan_diff = int(sum((M[c + "_f"].isna() != M[c + "_r"].isna()).sum() for c in cols))
        a33[pref] = dict(scarto_max=s, nan_discordi=nan_diff, passa=bool(s <= TOL[tol] and nan_diff == 0))
    a33["passa"] = bool(a33["solo_un_lato"] == 0 and all(v["passa"] for v in a33.values() if isinstance(v, dict)))
    res["A3-3"] = a33
    # OMI (A3-4)
    nP, oP = omi_P()
    O = pd.DataFrame({"id": L.index, "classe": L.classe.values, "zona": L.zona.values, "fascia": L.fascia.values})
    O["canone_omi_P"] = O.zona.map(nP); O["ripiego_P"] = O.canone_omi_P.isna(); O.loc[O.ripiego_P, "canone_omi_P"] = O.zona.map(oP)
    O["canone_omi_E"] = O.zona.map(canoni)
    lo = pd.read_csv(E / "tabelle/lotti_omi.csv").set_index("id").loc[O.id]
    res["A3-4"] = dict(passa=bool((lo.zona.values == O.zona.values).all() and (lo.fascia.values == O.fascia.values).all()
                                  and (lo.canone.values == O.canone_omi_E.values).all()), ripiego_P=int(O.ripiego_P.sum()))
    # c* per lotto, regime, regione (3.2) con invarianti puntuali I4, I5
    rows, i4, i5, cbar = [], True, True, {}
    for lid, r in L.iterrows():
        lo_, mid, hi = prezzi[r.zona]; p = be.price(th, lo_, mid, hi)
        for var, f in be.varianti(r):
            if var == "R2":
                continue                                                  # A3-H3
            SL, rec, dem = be.lot_terms(r, f); s_ers = 0.4 if SL >= 10000 else 0.0
            Lm = np.maximum(be.vra(th, p, s_ers, rec, dem), 0); La = (1 + th["tau"]) * Lm
            info = {reg: bool(r.fascia in "BCD" and np.median(Lm[masks[m]]) > 0) for reg, m in REG}   # A3-H6
            prev = None
            for T in be.TT:
                cs = dict(ces=be.cstar(th, 0.0, T, rec=rec), ds_a0=be.cstar(th, r.area_m2 / SL, T, rec=rec),
                          ds_a05=be.cstar(th, 0.5 * Lm, T, rec=rec), ds_a08=be.cstar(th, 0.8 * Lm, T, rec=rec),
                          **{f"acq_VF{v}": be.cstar(th, La, T, vf=v, L_acq=La, rec=rec) for v in be.VF})
                i4 &= bool(np.all(cs["ces"] <= cs["ds_a0"]) and np.all(cs["ces"] <= cs["ds_a05"] + 1e-9)
                           and np.all(cs["ds_a05"] <= cs["ds_a08"] + 1e-9) and np.all(cs["ds_a08"] <= cs["acq_VF0"] + 1e-9))
                if prev is not None:
                    i5 &= bool(np.all((cs["ces"] < prev)[masks["cubo"]]))   # Θ* ha r ≥ 0,005
                prev = cs["ces"]
                for g, c in cs.items():
                    for reg, m in REG:
                        rows.append(dict(id=lid, classe=r.classe, variante=("nuovo" if var == "nuovo" else "R1 recupero"),
                                         FAR=(np.nan if f == "R1" else f), fascia=r.fascia, T=T, regione=reg, regime=g,
                                         informativo=(info[reg] if g.startswith("acq") else True),
                                         **dict(zip(QN, np.quantile(c[masks[m]], QS)))))
    C = pd.DataFrame(rows).round(4)
    res["I4"], res["I5"] = i4, i5
    # A3-3 (a) sul prodotto: c* tarata di acq e ces contro delta_L_lotti
    t = C[(C.regione == "tarata")]
    Fa = F[(F.c0 == 90) & (F.regime == "acq") & F.variante.isin(["nuovo", "R1"])].assign(
        variante=lambda x: x.variante.map({"nuovo": "nuovo", "R1": "R1 recupero"}))
    s = 0.0
    for v in be.VF:
        m = Fa[Fa.VF == v].merge(t[t.regime == f"acq_VF{v}"], on=["id", "variante", "FAR", "T"])
        m0 = Fa[Fa.VF == v].merge(t[t.regime == "ces"], on=["id", "variante", "FAR", "T"])
        s = max(s, *(float((m[f"cstar_Lmkt_{q}"] - m[q]).abs().max()) for q in QN), *(float((m0[f"cstar_L0_{q}"] - m0[q]).abs().max()) for q in QN))
    res["A3-3"]["a_prodotto"] = dict(scarto_max=s, passa=bool(s <= TOL["cstar"]))
    res["A3-3"]["passa"] = bool(res["A3-3"]["passa"] and s <= TOL["cstar"])
    # bacino (A3-H1) e ingresso dei metodi: valori COPIATI da c_star_per_regione.csv
    O["nel_bacino"] = [(c == "lotto edificabile" and i != "E00170") or (c == "lotto da riusare" and L.cap_recupero[i] > 0) for i, c in zip(O.id, O.classe)]
    O["peso_capacita"] = [L.cap_far1[i] if c == "lotto edificabile" else L.cap_recupero[i] for i, c in zip(O.id, O.classe)]
    I = O[O.nel_bacino].copy(); I["variante"] = np.where(I.classe == "lotto edificabile", "nuovo", "R1 recupero")
    c60 = cf[cf["T"] == 60]
    for reg, lab in CSV_REG.items():
        for q in QN:
            v = c60[c60.regione == lab].set_index("variante")[f"cstar_{q}"]
            I[f"cstar_{reg.replace(' ', '_')}_{q}"] = I.variante.map(v)
    I = I.drop(columns=["nel_bacino", "peso_capacita"]); I.insert(len(I.columns), "T", 60)
    # estratto quote e ΔL (FAR 1 e R1)
    Q = F[((F.variante == "nuovo") & (F.FAR == 1)) | (F.variante == "R1")][key + ["fascia", "quota_cal", "quota_cubo", "quota_rov", "dL_q05", "dL_q50", "dL_q95"]]
    # tabella per categoria (3.6)
    P = pd.read_csv(X / "P_popolazione_v4/tabelle/richiedenti_base.csv.gz", low_memory=False)
    st = P.origine == "studente"; P["mq_c"] = np.where(st, 45.0, P.mq); P["x"] = 12 * P.budget / P.mq_c
    P["Tstar"] = np.where(st, P.idoneo_dsu == True, P.canone_mese > P.budget)
    res["T_star"] = dict(non_studenti=int((P.Tstar & ~st).sum()), studenti=int((P.Tstar & st).sum()))
    B = O[O.nel_bacino].set_index("id"); prim = C[(C["T"] == 60) & ((C.FAR == 1) | C.FAR.isna()) & C.id.isin(B.index)]
    soglie = {}
    for (reg, g), d_ in prim.groupby(["regione", "regime"]):
        d_ = d_.set_index("id").loc[B.index]
        for q in QN:
            soglie[(reg, g, q)] = (d_[q].to_numpy(), d_.informativo.to_numpy(), d_.variante.to_numpy())
    for cn in ["canone_omi_P", "canone_omi_E"]:
        soglie[("-", "dev_" + cn[-1], "-")] = (12 * B[cn].to_numpy(), np.ones(len(B), bool), np.where(B.classe == "lotto edificabile", "nuovo", "R1 recupero"))
    w = B.peso_capacita.to_numpy()
    nst = P[~st]; isee = nst.isee
    gruppi = {**{c: nst.categoria == c for c in nst.categoria.unique()}, "banda C (ISEE 10-16k)": (isee > 10000) & (isee <= 16000), "tutti i non studenti": pd.Series(True, index=nst.index)}
    rows = []
    for pop, base in [("bacino", nst.Tstar == nst.Tstar), ("T*", nst.Tstar)]:
        for gn, gm in gruppi.items():
            x = nst.x[gm & base].to_numpy()
            for (reg, g, q), (s_, inf, var) in soglie.items():
                for cl, cm in [("tutti", var == var), ("nuovo", var == "nuovo"), ("R1 recupero", var == "R1 recupero")]:
                    m = cm & inf
                    if not m.any():
                        continue
                    qp, qn = quote(x, s_[m], w[m])
                    rows.append(dict(popolazione=pop, gruppo=gn, n=len(x), regione=reg, regime=g, quantile=q, lotti=cl,
                                     n_lotti_media=int(m.sum()), quota_pesata=qp, quota_non_pesata=qn))
    SC = pd.DataFrame(rows).round(4)
    sp = P[st]; rows = []
    for gn, gm in [("idonei DSU", sp.idoneo_dsu == True), ("non idonei", sp.idoneo_dsu == False)]:
        x = sp.x[gm].to_numpy()
        for (reg, g, q), (s_, inf, var) in soglie.items():
            if g in ("ces", "dev_P", "dev_E"):
                for cl in ["nuovo", "R1 recupero"]:
                    m = var == cl
                    qp, qn = quote(x, s_[m], w[m])
                    rows.append(dict(gruppo=gn, n=len(x), regione=reg, regime=g, quantile=q, lotti=cl, quota_pesata=qp, quota_non_pesata=qn))
    SS = pd.DataFrame(rows).round(4)
    # sensibilità (3.7): c* q50 con suolo gratuito per terzili dei parametri su Θ*_cal, T = 60
    m = masks["cal"]; rows = []
    for var, rec in [("nuovo", False), ("R1 recupero", True)]:
        c = be.cstar(th, 0.0, 60, rec=rec)[m]
        for pn in ["c_new", "rho", "i_D", "i_E", "D", "delta", "eta"]:
            if pn == "rho" and not rec:
                continue
            v = th[pn][m]; e = np.quantile(v, [1 / 3, 2 / 3]); t3 = np.digitize(v, e)
            rows.append(dict(variante=var, parametro=pn, **{f"terzile_{k + 1}_q50": float(np.median(c[t3 == k])) for k in range(3)}))
    SE = pd.DataFrame(rows).round(2)
    return res, [I, O, C, Q, SC, SS, SE]


def scrivi(tabs, d):
    d.mkdir(parents=True, exist_ok=True); h = hashlib.sha256()
    for n, t in zip(OUT, tabs):
        t.to_csv(d / n, index=False, compression={"method": "gzip", "mtime": 0} if n.endswith(".gz") else None)
        h.update((d / n).read_bytes())
    return h.hexdigest()


if __name__ == "__main__":
    res, tabs = calcola()
    h1 = scrivi(tabs, H / "tabelle")
    if "--una" not in sys.argv:
        _, tabs2 = calcola(); h2 = scrivi(tabs2, X / "_cache" / "A3_fattibilita" / "ripetizione")
        res["A3-6"] = dict(hash_1=h1, hash_2=h2, passa=h1 == h2)
    res["hash_contenuto"] = h1
    t = subprocess.run([sys.executable, str(H / "test_a3.py"), "--reali"], capture_output=True, text=True, cwd=H)
    res["A3-5_test"] = dict(passa=t.returncode == 0, uscita=t.stdout.strip().splitlines()[-12:], errore=t.stderr.strip()[-800:])
    res["E5_base_E"] = "errore di taratura non misurato"
    json.dump(res, open(H / "esito_criteri.json", "w"), indent=1, default=float, ensure_ascii=False)
    print("hash_contenuto", h1, json.dumps({k: (v.get("passa") if isinstance(v, dict) else v) for k, v in res.items()}, default=str))
