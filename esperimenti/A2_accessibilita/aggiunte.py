"""A2, aggiunta a registro dopo la decisione di Dennis del 1/12 (non è una deviazione): t̄ della base con le coppie non raggiungibili
escluse dalla media (150 solo se un nucleo non raggiunge nessuna ancora da quel lotto) e l'elenco dei lotti con accesso oltre 850 s.
Uso: python aggiunte.py  (dopo run.py)."""
import os, json, numpy as np, pandas as pd
import run

lotti, dest, D, a, ric, _ = run.dati()
Z = np.load(os.path.join(run.OUT, "T1.npz"))
Tb = np.fmin(Z["base"], Z["W"]) + ((Z["a_lotti"][:, None] + Z["a_dest"][None, :]) / 75.0).astype(np.float32)  # come run.py (deviazione §4)
ag = pd.read_csv(os.path.join(run.TAB, "agganci_lotti.csv"))
tb = run.tbar(Tb, a, len(ric), D, lotti.assign(px=ag.px.values, py=ag.py.values), dest, na=None)
tutte = np.isnan(tb); tb[tutte] = run.NA
np.save(os.path.join(run.OUT, "tbar_na_escluso.npy"), tb)
acc = pd.read_csv(os.path.join(run.TAB, "accesso_fermate.csv"))
acc.loc[acc.accesso_s > 850, ["id", "accesso_s", "oltre_1200s"]].rename(columns=dict(id="lotto", accesso_s="secondi", oltre_1200s="oltre_1200")) \
    .to_csv(os.path.join(run.TAB, "lotti_accesso_oltre_850s.csv"), index=False)
E = dict(sha_tbar_na_escluso=run.sha_arr(tb), coppie_nucleo_lotto_tutte_non_raggiungibili=int(tutte.sum()),
         nuclei_con_almeno_un_lotto_tutte_non_raggiungibili=int(tutte.any(1).sum()),
         di_cui_nel_bacino=int(tutte[:, :345].sum()), n_lotti_con_casi=int(tutte.any(0).sum()),
         lotti_con_piu_casi={i: int(n) for i, n in sorted(zip(lotti.id.values, tutte.sum(0)), key=lambda z: -z[1])[:10]},
         sha_lotti_accesso_oltre_850s=run.sha(os.path.join(run.TAB, "lotti_accesso_oltre_850s.csv")))
json.dump(E, open(os.path.join(run.TAB, "esito_aggiunte.json"), "w"), indent=1, ensure_ascii=False)
print(json.dumps(E, indent=1, ensure_ascii=False))
