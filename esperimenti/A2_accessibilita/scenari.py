"""A2, aggiunta a registro (non è una deviazione): t̄ per le popolazioni di scenario della Base P v4, con le stesse regole della base
(deviazione 01; cura = MMG più vicino al lotto). Uso: python scenari.py  (dopo run.py; legge T1.npz e gli agganci in cache).
Le popolazioni si rigenerano con P_popolazione_v4/run.py congelato (genera(), senza scrivere nulla nella Base P)."""
import os, sys, json, importlib.util
import numpy as np, pandas as pd
import run

CONSEGNA = ["S9_q05", "S9_q09", "S2_stud50k", "S2_stud90k"]
CONTROLLO = ["base", "S5_conviventi", "S10_s0", "S10_s1", "S3_annunci"]  # ancore uguali alla base?


def base_p():
    p = os.path.join(run.ESP, "P_popolazione_v4", "run.py")
    if run.sha(p) != "a44573bb417b15e05d03ffa31924aae046b21c714ac332b9dc67f10cdbe58386": sys.exit("ARRESTO: P_popolazione_v4/run.py non è quello congelato")
    s = importlib.util.spec_from_file_location("base_p_v4", p); m = importlib.util.module_from_spec(s); s.loader.exec_module(m); return m


def popolazione(P, sc):
    t, anc, *_ = P.genera(P.SEME, False, **P.SCENARI[sc]); ric = t[t.richiedente].reset_index(drop=True)
    anc = anc[anc.id.isin(ric.id)].reset_index(drop=True)
    for c in ("x", "y"): anc[c] = [float(f"{v:.1f}") for v in anc[c].values]  # come il file versionato della base (float_format %.1f)
    return ric[["id", "origine", "categoria", "x", "y"]], anc


def chiave(anc): return anc.sort_values(["id", "tipo", "x", "y"])[["id", "tipo", "x", "y", "fuori_milano"]].reset_index(drop=True)


def main():
    P = base_p(); E = {}
    lotti, dest, D, a0, ric0, _ = run.dati()
    rif = chiave(pd.read_csv(os.path.join(run.PTAB, "ancore_richiedenti_base.csv.gz")))
    for sc in CONTROLLO:
        ric, anc = popolazione(P, sc); k = chiave(anc)
        E[f"controllo_{sc}"] = dict(n_richiedenti=len(ric), stessi_id=bool(set(ric.id) == set(ric0.id)),
                                    ancore_uguali=bool(len(k) == len(rif) and k.equals(rif)), n_ancore=len(k))
        run.log(sc, E[f"controllo_{sc}"]); del ric, anc
    # popolazioni da consegnare
    pops = {sc: popolazione(P, sc) for sc in CONSEGNA}; del P
    nuovi = pd.concat([anc.loc[~anc.fuori_milano & anc.tipo.isin(["lavoro", "universita", "cura"]), ["x", "y"]] for _, anc in pops.values()]).drop_duplicates()
    nuovi = nuovi.merge(dest[["x", "y"]], how="left", indicator=True); nuovi = nuovi[nuovi._merge == "left_only"][["x", "y"]].reset_index(drop=True)
    E["punti_nuovi"] = len(nuovi); run.log("punti ancora nuovi", len(nuovi))
    # tempi consegnati della base (stessa formula di run.py) più i punti nuovi, agganciati con la stessa regola
    Z = np.load(os.path.join(run.OUT, "T1.npz")); ag = pd.read_csv(os.path.join(run.TAB, "agganci_lotti.csv"))
    Lo = run.porta(ag, Z["a_lotti"])
    Tb = np.fmin(Z["base"], Z["W"]) + ((Z["a_lotti"][:, None] + Z["a_dest"][None, :]) / 75.0).astype(np.float32)
    if len(nuovi):
        g = run.grafo(); nx, ny, na0, _ = run.aggancia_punti(g, nuovi.x.values, nuovi.y.values); rx, ry, res = run.r5_split(nx, ny); del g
        Dn = pd.DataFrame(dict(x=rx, y=ry, a=na0 + np.nan_to_num(res)))
        Tn = np.fmin(run.pp(run.ttm(Lo, Dn)[1], Lo, Dn), run.pp(run.ttm(Lo, Dn, piedi=True), Lo, Dn))
        nuovi = nuovi.assign(k=np.arange(len(nuovi)) + len(dest)); dest = pd.concat([dest, nuovi], ignore_index=True)
        D = pd.concat([D, nuovi.assign(tipo="ancora")], ignore_index=True); Tb = np.hstack([Tb, Tn])
        E["punti_nuovi_non_raggiungibili_quota"] = float(np.isnan(Tn[lotti.in_bacino.values]).mean())
    for sc, (ric, anc) in pops.items():
        anc = anc.merge(dest[["x", "y", "k"]], on=["x", "y"], how="left")
        anc["nuc"] = pd.Series(np.arange(len(ric)), index=ric.id).reindex(anc.id).values
        assert anc.k[~anc.fuori_milano & anc.tipo.isin(["lavoro", "universita", "cura"])].notna().all()
        tb = run.tbar(Tb, anc, len(ric), D, lotti.assign(px=ag.px.values, py=ag.py.values), dest)
        np.save(os.path.join(run.OUT, f"tbar_{sc}.npy"), tb)
        tf = anc.groupby("nuc").fuori_milano.all().reindex(range(len(ric))).values
        ric[["id", "categoria"]].assign(tutte_fuori_milano=tf).to_csv(os.path.join(run.OUT, f"nuclei_ordine_{sc}.csv.gz"), index_label="riga")
        E[sc] = dict(n_richiedenti=len(ric), n_ancore=len(anc), tbar_finito=bool(np.isfinite(tb).all()), sha_tbar=run.sha_arr(tb),
                     nuclei_tutte_fuori=int(tf.sum()), sha_nuclei_ordine=run.sha(os.path.join(run.OUT, f"nuclei_ordine_{sc}.csv.gz")))
        run.log(sc, E[sc]); del tb
    json.dump(E, open(os.path.join(run.TAB, "esito_scenari.json"), "w"), indent=1, ensure_ascii=False)


if __name__ == "__main__":
    main()
