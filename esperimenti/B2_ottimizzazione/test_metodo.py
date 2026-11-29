"""Test di B2 (congiunta §4.5 p.2, p.3, p.5; ottimalità con controllo indipendente). python3 -I test_metodo.py
Servono PREP_ISTANZE (istanza_esempio) e PREP_VERI (veri finti) solo per il test di determinismo dello script con le deviazioni."""
import itertools, os, subprocess, sys, tempfile, unittest
import numpy as np
from scipy.optimize import linear_sum_assignment

QUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, QUI)
import metodo as B2  # noqa: E402
ns = B2.ns


def forza_bruta(U, q, R, cat, banda):
    """Ottimo per enumerazione di tutte le (L+1)^N assegnazioni, stessa lettura del programma (riserve morbide, capacità piena se N ≥ Q)."""
    N, L = U.shape; M = 10 * U.max(); best = -np.inf
    A = np.array(list(itertools.product(range(-1, L), repeat=N)))
    cnt = np.stack([(A == l).sum(1) for l in range(L)], 1)
    ok = (cnt == q).all(1) if N >= q.sum() else ((A >= 0).all(1) & (cnt <= q).all(1))
    A, cnt = A[ok], cnt[ok]
    val = np.where(A >= 0, U[np.arange(N), np.maximum(A, 0)], 0).sum(1)
    memb = [cat == g for g in range(5)] + [banda == 1]
    for g in range(6):
        for l in range(L):
            val -= M * np.maximum(0, R[l, g] - ((A == l) & memb[g]).sum(1))
    return val.max()


def valore(U, lot, R, cat, banda):
    M = 10 * U.max(); v = U[lot >= 0, lot[lot >= 0]].sum(); memb = [cat == g for g in range(5)] + [banda == 1]
    return v - M * sum(max(0, R[l, g] - ((lot == l) & memb[g]).sum()) for g in range(6) for l in range(R.shape[0]))


def controlla(t, lot, tipo, q, R, cat, banda):
    """§4.5 p.2: capacità mai superata (piena se N ≥ Q); tipo coerente: riserva di categoria solo ai membri, riserva C solo alla banda C,
    posti etichettati entro R; nessun nucleo su due lotti (un solo lotto per riga, per costruzione)."""
    N, L = len(lot), len(q); cnt = np.bincount(lot[lot >= 0], minlength=L)
    t.assertTrue((cnt <= q).all())
    if N >= q.sum(): t.assertTrue((cnt == q).all())
    t.assertTrue(((lot < 0) == (tipo < 0)).all())
    for l in range(L):
        for g in range(5): t.assertLessEqual(((lot == l) & (tipo == 0) & (cat == g)).sum(), R[l, g])
        t.assertLessEqual(((lot == l) & (tipo == 1)).sum(), R[l, 5])
    t.assertTrue((banda[tipo == 1] == 1).all()); t.assertTrue((cat[tipo == 0] < 5).all())


class TestIM(unittest.TestCase):  # §5.7, prove 1-3
    def test_prove(self):
        casi = [([[0, .5, .5, 0, 0], [1 / 3, 2 / 3, 0, 0, 0], [.9, 0, .1, 0, 0]], [1 / 3, 4 / 9, 2 / 9, 0, 0]),
                ([[.6, .1, .1, .1, .1], [.2] * 5, [0, 0, 0, 0, 1], [.4, .4, 0, .2, 0], [0, .5, .5, 0, 0]], [.2] * 5),
                ([[1, 0, 0, 0, 0]] * 3 + [[0, 1, 0, 0, 0]] * 2, [.6, .4, 0, 0, 0])]
        for P, att in casi: np.testing.assert_allclose(B2.independent_markets(P), att, atol=1e-12)

    def test_proietta(self):
        np.testing.assert_allclose(B2.proietta([[-1, 1, 1, 0, 2], [0, 0, 0, 0, 0]]), [[0, .25, .25, 0, .5], [.2] * 5])


class TestOttimo(unittest.TestCase):
    def test_enumerazione(self):
        """Istanze piccole casuali con riserve sovrapposte (banda C dentro le categorie): rilassamento+intero e solo intero = forza bruta."""
        rng = np.random.default_rng(7); frazionari = 0
        for k in range(60):
            N, L = (7, 3) if k % 4 else (4, 2)
            U = rng.random((N, L)).round(2); cat = rng.integers(0, 6, N); banda = rng.integers(0, 4, N)
            q = rng.integers(1, 3, L) if N == 7 else np.array([3, 3])
            R = np.zeros((L, 7), int)
            for l in range(L):
                for _ in range(q[l]): R[l, rng.integers(0, 7)] += 1
            fb = forza_bruta(U, q, R, cat, banda)
            for si in (False, True):
                lot, reg = B2.risolvi(U, q, R, cat, banda, solo_intero=si)
                self.assertAlmostEqual(valore(U, lot, R, cat, banda), fb, places=6, msg=(k, si, reg))
                controlla(self, lot, B2.tipi(lot, R, cat, banda, rng.permutation(N)), q, R, cat, banda)
            frazionari += reg["rilassamento_intero"] is False
        print(f"\n[enumerazione] 60 istanze; rilassamenti frazionari: {frazionari}")

    def test_rilassamento_frazionario(self):
        """Istanza trovata per ricerca (riserva C sovrapposta alla categoria): rilassamento frazionario -> milp -> ottimo della forza bruta."""
        U = np.array([[.94, .75, .74], [.38, .94, .02], [.39, .89, .94], [.68, 1, .94], [.67, .04, .01], [.84, .93, .78]])
        q = np.array([2, 1, 2]); cat = np.array([0, 0, 1, 1, 1, 5]); banda = np.array([0, 1, 1, 0, 0, 0])
        R = np.zeros((3, 7), int); R[:, [0, 1, 5]] = [[1, 0, 1], [1, 0, 0], [1, 1, 0]]
        lot, reg = B2.risolvi(U, q, R, cat, banda)
        self.assertIs(reg["rilassamento_intero"], False); self.assertTrue(reg["stato_milp"].startswith("0"))
        self.assertAlmostEqual(valore(U, lot, R, cat, banda), forza_bruta(U, q, R, cat, banda), places=9)

    def test_piccole_assegnazione(self):
        """PROVVISORIO_piccole (20): controllo indipendente con linear_sum_assignment sui posti (qui R ha solo posti aperti)."""
        for r in range(20):
            I = ns.istanza("PROVVISORIO_piccole", r); X, _, _ = ns.criteri(I); U = X @ B2.pesi_comuni(B2.proietta(I["w"]), I["par"]["pesi"])
            lot, reg = B2.risolvi(U, I["q"], I["R"], I["cat"], I["banda"]); self.assertTrue(reg["rilassamento_intero"])
            if I["R"][:, :6].sum() == 0:
                cols = np.repeat(np.arange(len(I["q"])), I["q"]); a, b = linear_sum_assignment(U[:, cols], maximize=True)
                self.assertAlmostEqual(U[lot >= 0, lot[lot >= 0]].sum(), U[a, cols[b]].sum(), places=9)
            controlla(self, lot, B2.tipi(lot, I["R"], I["cat"], I["banda"], I["lotteria"]), I["q"], I["R"], I["cat"], I["banda"])


class TestGrande(unittest.TestCase):
    def test_G2_base_r0(self):
        """40 × 8.000: ammissibilità, capacità, riserve; determinismo in processo; limite di orologio -> nessuna soluzione (ripiego)."""
        I = ns.istanza("PROVVISORIO_G2_base", 0); X, _, _ = ns.criteri(I); U = X @ B2.pesi_comuni(B2.proietta(I["w"]), "IM")
        a = (I["q"], I["R"], I["cat"], I["banda"])
        lot, reg = B2.risolvi(U, *a); lot2, _ = B2.risolvi(U, *a)
        self.assertTrue((lot == lot2).all())
        tipo = B2.tipi(lot, I["R"], I["cat"], I["banda"], I["lotteria"])
        controlla(self, lot, tipo, I["q"], I["R"], I["cat"], I["banda"])
        self.assertAlmostEqual(valore(U, lot, I["R"], I["cat"], I["banda"]), reg["obiettivo"], places=6)
        self.assertIsNone(B2.risolvi(U, *a, limite=1e-4)[0])


class TestDeterminismo(unittest.TestCase):  # §4.5 p.3: due processi, stessi hash per replica
    def test_script(self):
        if not os.environ.get("PREP_VERI"): self.skipTest("PREP_VERI non impostata")
        base = tempfile.mkdtemp(); righe = []
        for k in (1, 2):
            out = os.path.join(base, f"b2_det{k}")
            subprocess.run([sys.executable, "-I", os.path.join(QUI, "metodo.py"), "PROVVISORIO_piccole", "0", "20", out], check=True,
                           env=os.environ, capture_output=True)
            righe.append([x for x in open(os.path.join(out, "SIGILLO.txt")) if not x.rstrip().endswith(("tempi.csv", "b2_registro.csv"))])
        self.assertEqual(righe[0], righe[1])


if __name__ == "__main__":
    unittest.main()
