"""Test di B3 (congiunta §4.5 punti 2 e 3; regole del §5.1). Uso: python3 -I test_metodo.py con PREP_ISTANZE e la cartella dei veri finti nell'ambiente (INTERFACCIA §5); registro di prova in una cartella temporanea"""
import os, subprocess, sys, tempfile
import numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import metodo as m
ns = m.ns


def a_mano(riserve, aperti_prima=False):
    """2 lotti, 5 nuclei. Gruppo A = {0,1,2} (vicinanza: preferisce il lotto 0), gruppo B = {3,4} (verde: preferisce il lotto 1).
    Lotto 0: 1 posto categoria 1 + 1 aperto; lotto 1: 1 posto riserva C + 1 aperto. Nucleo 2 di categoria 1, nucleo 4 in banda C."""
    w = np.zeros((5, 5)); w[:3, 0] = 1; w[3:, 2] = 1
    X = np.zeros((5, 2, 5)); X[:, :, 0] = [1, 0]; X[:, :, 2] = [0, 1]
    R = np.array([[0, 1, 0, 0, 0, 0, 1], [0, 0, 0, 0, 0, 1, 1]])
    cat = np.array([5, 5, 1, 5, 5]); banda = np.array([2, 2, 2, 2, 1]); lott = np.array([0, 2, 3, 1, 4])
    return m.assegna(w, X, R.sum(1), R, cat, banda, lott, np.random.default_rng(0), riserve, aperti_prima)


def test_a_mano():
    # B3-R: A sceglie il lotto 0 (0 aperto, 1 residuo, 2 sulla propria riserva); B il lotto 1 (3 aperto, 4 residuo);
    # residui: 1 non ha posti ammissibili (riserva C chiusa durante il passaggio), 4 prende la riserva C; secondo giro: nulla di libero.
    for ap in (False, True):
        l, t = a_mano(True, ap)
        assert l.tolist() == [0, -1, 0, 1, 1] and t.tolist() == [2, -1, 0, 2, 1], (ap, l, t)
    # B3-0: tutti i posti aperti; A riempie il lotto 0 con 0 e 1, B il lotto 1 con 3 e 4; 2 resta escluso.
    l, t = a_mano(False)
    assert l.tolist() == [0, 0, -1, 1, 1] and t.tolist() == [2, 2, -1, 2, 2], (l, t)


def test_secondo_giro():
    """Senza nucleo in banda C il posto C del lotto 1 resta vuoto nel passaggio e va, nel secondo giro, al primo escluso in lotteria (1), come aperto."""
    w = np.zeros((5, 5)); w[:3, 0] = 1; w[3:, 2] = 1
    X = np.zeros((5, 2, 5)); X[:, :, 0] = [1, 0]; X[:, :, 2] = [0, 1]
    R = np.array([[0, 1, 0, 0, 0, 0, 1], [0, 0, 0, 0, 0, 1, 1]])
    l, t = m.assegna(w, X, R.sum(1), R, np.array([5, 5, 1, 5, 5]), np.full(5, 2), np.array([0, 2, 3, 1, 4]), np.random.default_rng(0))
    assert l.tolist() == [0, 1, 0, 1, -1] and t.tolist() == [2, 2, 0, 2, -1], (l, t)


def proprieta(ist, v, l, t):
    """§4.5 p.2: capacità; posti riservati solo agli aventi diritto (o liberati nel secondo giro, tipo 2); nessun posto libero con esclusi."""
    q, R, cat, banda = ist["q"], ist["R"], ist["cat"], ist["banda"]; L, N = len(q), len(cat)
    n = np.bincount(l[l >= 0], minlength=L)
    assert (n <= q).all() and l.min() >= -1 and l.max() < L
    assert ((l < 0) == (t < 0)).all()
    assert n.sum() == min(N, q.sum())  # ci si ferma solo a capacità piena o a nuclei finiti
    if v == "B3-0": assert set(t[l >= 0].tolist()) <= {2}; return
    for c in range(5): assert (np.bincount(l[(t == 0) & (cat == c)], minlength=L) <= R[:, c]).all()
    assert (cat[t == 0] < 5).all() and (banda[t == 1] == 1).all()
    assert (np.bincount(l[t == 1], minlength=L) <= R[:, 5]).all()


def test_proprieta():
    for cella, rr in (("PROVVISORIO_piccole", range(20)), ("PROVVISORIO_piccole_q", range(20)), ("PROVVISORIO_G2_base", range(3))):
        for r in rr:
            ist = ns.istanza(cella, r); X = ns.criteri(ist)[0]; w = m.proietta(ist["w"])
            for v, k in m.K.items():
                for ap in (False, True):
                    rng = np.random.default_rng(np.random.SeedSequence([20261128, r, k]))
                    l, t = m.assegna(w, X, ist["q"], ist["R"], ist["cat"], ist["banda"], ist["lotteria"], rng, v == "B3-R", ap)
                    proprieta(ist, v, l, t)


def sigillo(cella, r1, out, env, *opz):
    subprocess.run([sys.executable, "-I", m.__file__, cella, "0", str(r1), out, *opz], check=True, env=env)
    return [x for x in open(os.path.join(out, "SIGILLO.txt")).read().splitlines() if "tempi" not in x]


def test_riproducibile():
    """§4.5 p.3: stesso seme, stessi file (hash identici) in due esecuzioni da riga di comando."""
    d = tempfile.mkdtemp(); a, b = (sigillo("PROVVISORIO_piccole_q", 19, os.path.join(d, k), os.environ) for k in "ab")
    assert a == b and len([x for x in a if x.startswith("replica")]) == 40


def test_rigioco():
    """§5.2 p.6 a: corsa con i veri finti dell'ambiente (registro in una cartella temporanea), poi riesecuzione in un processo separato
    con --rigioco e ambiente pulito (delle variabili PREP_* restano solo istanze e registro): esiti con hash identici; deviazioni con
    righe solo nella prima corsa, solo intestazione nel rigioco. Circa 2 minuti."""
    d = tempfile.mkdtemp(); env = dict(os.environ, PREP_REGISTRO=os.path.join(d, "registro"))
    a = sigillo("PROVVISORIO_G2_base", 0, os.path.join(d, "vivo"), env)
    pulito = {k: v for k, v in env.items() if not k.startswith("PREP_") or k in ("PREP_ISTANZE", "PREP_REGISTRO")}
    b = sigillo("PROVVISORIO_G2_base", 0, os.path.join(d, "rigioco"), pulito, "--rigioco")
    nd = [len(pd.read_csv(os.path.join(d, k, "deviazioni.csv.gz"))) for k in ("vivo", "rigioco")]
    assert nd == [40, 0], nd
    assert [x for x in a if "deviazioni" not in x] == [x for x in b if "deviazioni" not in x]


def test_proietta():
    w = m.proietta([[0.2, 0.2, 0.2, 0.2, 0.2], [-1, 1, 1, 0, 0], [-1, 0, 0, 0, 0]])
    assert np.allclose(w, [[0.2] * 5, [0, 0.5, 0.5, 0, 0], [0.2] * 5])


if __name__ == "__main__":
    for f in [test_a_mano, test_secondo_giro, test_proietta, test_proprieta, test_riproducibile, test_rigioco]:
        f(); print("ok", f.__name__)
