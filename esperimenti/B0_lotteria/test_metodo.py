"""Test di B0 (congiunta §4.5 p.2-3; §5.1 B0). Uso: python3 -I test_metodo.py  (istanze di esempio; PREP_VERI non serve)."""
import os, subprocess, sys, tempfile
import numpy as np, pandas as pd
from scipy.stats import chisquare

QUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, QUI)
import metodo
CASI = [("PROVVISORIO_G2_base", r) for r in range(3)] + [(c, r) for c in ("PROVVISORIO_piccole", "PROVVISORIO_piccole_q") for r in range(20)]


def test_invarianti():  # capacità mai superata, piena se N >= Q, primi min(N,Q) della lotteria ammessi, tipo coerente, nessuna riserva
    for c, r in CASI:
        ist = metodo.nuclei_sim.istanza(c, r); q, lot = ist["q"], ist["lotteria"]; N, L = len(lot), len(q)
        x = metodo.b0(q, lot, r); n = (x >= 0).sum()
        assert x.shape == (N,) and x.min() >= -1 and x.max() < L
        occ = np.bincount(x[x >= 0], minlength=L); assert (occ <= q).all(), (c, r)
        assert n == min(N, q.sum()), (c, r)
        assert set(np.flatnonzero(x >= 0)) == set(np.argsort(lot)[:n]), (c, r)


def test_uniforme_sui_lotti():  # il primo nucleo: uniforme sui lotti con posti, non sui posti
    q = np.array([1, 50, 0, 3]); prime = np.array([metodo.b0(q, np.arange(5), r)[0] for r in range(3000)])
    f = np.bincount(prime, minlength=4); assert f[2] == 0
    assert chisquare(f[[0, 1, 3]]).pvalue > 1e-3, f
    assert len({tuple(metodo.b0(q, np.arange(54), r)) for r in range(20)}) > 1  # il seme dipende da r


def test_main_determinismo_e_sigillo():  # §4.5 p.3; una riga per nucleo; hash per replica; niente doppioni; senza PREP_VERI
    env = {k: v for k, v in os.environ.items() if k != "PREP_VERI"}
    with tempfile.TemporaryDirectory() as a, tempfile.TemporaryDirectory() as b:
        for d in (a, b, a):  # a due volte: le repliche già sigillate si saltano
            subprocess.run([sys.executable, "-I", os.path.join(QUI, "metodo.py"), "PROVVISORIO_piccole", "0", "20", d], check=True, env=env)
        rep = lambda d: [x for x in open(os.path.join(d, "SIGILLO.txt"))]
        assert rep(a) == rep(b) and len(rep(a)) == 20
        e = pd.read_csv(os.path.join(a, "esito_sigillato.csv.gz"))
        assert len(e) == 20 * 30 and not e.duplicated(["cella", "replica", "variante", "nucleo"]).any()
        assert ((e.lotto >= 0) == (e.tipo_posto == 2)).all() and set(e.tipo_posto) <= {2, -1}
        for x in rep(a):
            _, c, v, r, h = x.split(); g = e[e.replica == int(r)].sort_values("nucleo")
            assert metodo.sha(g.lotto.to_numpy(), g.tipo_posto.to_numpy()) == h
        assert len(pd.read_csv(os.path.join(a, "tempi.csv"))) == 20


if __name__ == "__main__":
    for k, f in list(globals().items()):
        if k.startswith("test_"): f(); print("ok", k)
