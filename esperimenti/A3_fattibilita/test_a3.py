"""Test A3: su dati fittizi sempre; con --reali anche gli invarianti I1–I3, I6–I8 sulle tabelle scritte da run.py."""
import sys
sys.dont_write_bytecode = True
import numpy as np, pandas as pd
import run

ok = True
def chk(nome, c):
    global ok; ok &= bool(c); print(("OK  " if c else "NO  ") + nome)

# fittizi: quote() e ordine dei regimi al punto centrale della Base E
x = np.array([100., 200., 300., 400.])
chk("quote: soglie 50/200/500", np.allclose(run.quote(x, [50, 200, 500]), [1, .75, 0]))
chk("quote pesata", run.quote(x, [50, 500], np.array([3., 1.])) == (0.75, 0.5))
t = run.be.central(); Lm = np.array(500.)
c = [run.be.cstar(t, L, 60) for L in (0.0, 0.5 * Lm, 0.8 * Lm, (1 + t["tau"]) * Lm)]
chk("ordine ces ≤ ds0,5 ≤ ds0,8 ≤ acq (centrale)", all(a <= b for a, b in zip(c, c[1:])))
chk("c* ces scende con T (centrale)", run.be.cstar(t, 0.0, 30) > run.be.cstar(t, 0.0, 60) > run.be.cstar(t, 0.0, 90))

if "--reali" in sys.argv:
    d = run.H / "tabelle"
    I, O, C = pd.read_csv(d / "A3_ingresso_metodi.csv"), pd.read_csv(d / "canone_omi_lotti.csv"), pd.read_csv(d / "cstar_lotti_regimi.csv.gz")
    S = pd.read_csv(d / "sostenibilita_categorie.csv")
    chk("I1 383 lotti, id unici, 345 nel bacino (215 + 130)", len(O) == 383 and O.id.is_unique and O.nel_bacino.sum() == 345
        and (O[O.nel_bacino].classe == "lotto edificabile").sum() == 215 and len(I) == 345)
    chk("I1 E00170 fuori dal bacino", not O.set_index("id").nel_bacino["E00170"])
    chk("I2 q05 ≤ q50 ≤ q95", ((C.q05 <= C.q50) & (C.q50 <= C.q95)).all())
    ces = C[C.regime == "ces"]
    chk("I3 c* ces uguale per variante, T, regione (tutti i lotti e FAR)", (ces.groupby(["variante", "T", "regione"])[["q05", "q50", "q95"]].nunique() == 1).all().all())
    chk("I6 canoni > 0, nessun mancante, ripiego in 13 lotti", (O[["canone_omi_P", "canone_omi_E"]] > 0).all().all() and O.ripiego_P.sum() == 13)
    chk("I7 nessuna colonna di fattibilità", not any("fattib" in c for t_ in (I, O, C, S) for c in t_.columns))
    chk("I8 quote in [0,1]", S[["quota_pesata", "quota_non_pesata"]].stack().between(0, 1).all())
    p = S[S.regione != "-"].pivot_table(index=["popolazione", "gruppo", "regione", "regime", "lotti"], columns="quantile", values="quota_pesata")
    chk("I8 quote non crescenti q05→q95", ((p.q05 >= p.q50) & (p.q50 >= p.q95)).all())
sys.exit(0 if ok else 1)
