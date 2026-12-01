"""Test di B2 (congiunta §4.5 p.2, p.3, p.5; ottimalità con controllo indipendente). python3 -I test_metodo.py
Serve PREP_ISTANZE (istanza_esempio). I processi separati (determinismo, rigioco) ricevono un ambiente scritto per elenco, senza i veri."""
import gzip, itertools, os, subprocess, sys, tempfile, unittest
import numpy as np
from scipy.optimize import linear_sum_assignment
from scipy.sparse import csr_matrix
from scipy.sparse.csgraph import maximum_flow

QUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, QUI)
import metodo as B2  # noqa: E402
SENZA_VERI = {n: os.environ[n] for n in ("PATH", "HOME", "TMPDIR", "PREP_ISTANZE", "PREP_REGISTRO") if n in os.environ}
ns = B2.ns


def copertura(A, l, R, cat, banda):
    """Posti riservati del lotto l coperti con "un nucleo, un posto", per ogni riga di A (assegnazioni): massimo, per enumerazione,
    su k_g = numero di nuclei doppi della categoria g mandati sulla riserva C (controllo indipendente dall'etichettatura del metodo)."""
    A = np.atleast_2d(A); inl = A == l; dop = (cat < 5) & (banda == 1)
    n = [(inl & (cat == g) & ~dop).sum(1) for g in range(5)]; d = [(inl & (cat == g) & dop).sum(1) for g in range(5)]
    c0 = (inl & (cat == 5) & (banda == 1)).sum(1); gs = [g for g in range(5) if (dop & (cat == g)).any()]; best = np.zeros(len(A), int)
    for k in itertools.product(*[range((dop & (cat == g)).sum() + 1) for g in gs]):
        kk = dict(zip(gs, k)); ok = np.all([d[g] >= kk[g] for g in gs], 0) if gs else np.ones(len(A), bool)
        cov = sum(np.minimum(R[l, g], n[g] + d[g] - kk.get(g, 0)) for g in range(5)) + np.minimum(R[l, 5], c0 + sum(k))
        best = np.maximum(best, np.where(ok, cov, 0))
    return best


def forza_bruta(U, q, R, cat, banda):
    """Ottimo per enumerazione di tutte le (L+1)^N assegnazioni (riserve morbide un nucleo un posto, capacità piena se N ≥ Q)."""
    N, L = U.shape; M = 10 * U.max()
    A = np.array(list(itertools.product(range(-1, L), repeat=N)))
    cnt = np.stack([(A == l).sum(1) for l in range(L)], 1)
    ok = (cnt == q).all(1) if N >= q.sum() else ((A >= 0).all(1) & (cnt <= q).all(1))
    A = A[ok]; val = np.where(A >= 0, U[np.arange(N), np.maximum(A, 0)], 0).sum(1)
    for l in range(L): val -= M * (R[l, :6].sum() - copertura(A, l, R, cat, banda))
    return val.max()


def valore(U, lot, R, cat, banda):
    M = 10 * U.max(); v = U[lot >= 0, lot[lot >= 0]].sum()
    return v - M * sum(R[l, :6].sum() - copertura(lot, l, R, cat, banda)[0] for l in range(R.shape[0]))


def flusso(lot, l, R, cat, banda):
    """Copertura massima del lotto l con un flusso (sorgente -> nucleo -> voce di riserva -> pozzo): altro controllo indipendente."""
    ii = np.flatnonzero(lot == l); n = len(ii); S, T = n + 6, n + 7; e = []
    for k, i in enumerate(ii):
        e.append((S, k, 1))
        if cat[i] < 5: e.append((k, n + int(cat[i]), 1))
        if banda[i] == 1: e.append((k, n + 5, 1))
    e += [(n + g, T, int(R[l, g])) for g in range(6)]
    a, b, w = map(np.array, zip(*e))
    return maximum_flow(csr_matrix((w.astype(np.int32), (a, b)), shape=(n + 8, n + 8)), S, T).flow_value


def ungherese(U, R, cat, banda):
    """Controllo indipendente: assegnazione ungherese nucleo -> posto; un posto riservato vale U + M se occupato da chi ne ha diritto.
    Valore − M × (posti riservati) = Σ U − M × (riservati non coperti), cioè l'obiettivo "un nucleo, un posto" (capacità piena se N ≥ Q)."""
    M = 10 * U.max(); lot_p = np.repeat(np.repeat(np.arange(R.shape[0]), 7), R.ravel()); voce = np.tile(np.arange(7), R.shape[0]).repeat(R.ravel())
    dir_ = np.where(voce[None, :] < 5, cat[:, None] == voce[None, :], (voce[None, :] == 5) & (banda[:, None] == 1))
    V = U[:, lot_p] + M * dir_; a, b = linear_sum_assignment(V, maximize=True)
    return V[a, b].sum() - M * R[:, :6].sum()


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
            U = rng.random((N, L)).round(2); cat = rng.choice([0, 1, 5], N); banda = rng.integers(0, 3, N)
            q = rng.integers(1, 3, L) if N == 7 else np.array([3, 3])
            R = np.zeros((L, 7), int)
            for l in range(L):
                for _ in range(q[l]): R[l, rng.integers(0, 7)] += 1
            fb = forza_bruta(U, q, R, cat, banda)
            for si in (False, True):
                lot, reg = B2.risolvi(U, q, R, cat, banda, solo_intero=si)
                self.assertAlmostEqual(valore(U, lot, R, cat, banda), fb, places=6, msg=(k, si, reg))
                tipo = B2.tipi(lot, R, cat, banda, rng.permutation(N)); controlla(self, lot, tipo, q, R, cat, banda)
                self.assertEqual((tipo >= 0).sum() - (tipo == 2).sum(), sum(copertura(lot, l, R, cat, banda)[0] for l in range(L)))
            frazionari += reg["rilassamento_intero"] is False
        print(f"\n[enumerazione] 60 istanze; rilassamenti frazionari: {frazionari}")

    def test_rilassamento_frazionario(self):
        """Ramo automatico rilassamento non intero -> milp. Con "un nucleo, un posto" non ho trovato rilassamenti frazionari (0 su 6.000
        istanze piccole): la tolleranza si forza a −1, così il rilassamento risulta non intero; milp deve dare l'ottimo della forza bruta."""
        U = np.array([[.94, .75, .74], [.38, .94, .02], [.39, .89, .94], [.68, 1, .94], [.67, .04, .01], [.84, .93, .78]])
        q = np.array([2, 1, 2]); cat = np.array([0, 0, 1, 1, 1, 5]); banda = np.array([0, 1, 1, 0, 0, 0])
        R = np.zeros((3, 7), int); R[:, [0, 1, 5]] = [[1, 0, 1], [1, 0, 0], [1, 1, 0]]
        tol = B2.TOL; B2.TOL = -1.0
        try: lot, reg = B2.risolvi(U, q, R, cat, banda)
        finally: B2.TOL = tol
        self.assertIs(reg["rilassamento_intero"], False); self.assertTrue(reg["stato_milp"].startswith("0"))
        self.assertAlmostEqual(valore(U, lot, R, cat, banda), forza_bruta(U, q, R, cat, banda), places=9)

    def test_piccole_assegnazione(self):
        """PROVVISORIO_piccole (q = 1) e PROVVISORIO_piccole_q (q > 1, riserve non nulle), 20 + 20: ottimo = assegnazione ungherese sui posti."""
        for cella in ("PROVVISORIO_piccole", "PROVVISORIO_piccole_q"):
            for r in range(20):
                I = ns.istanza(cella, r); X, _, _ = ns.criteri(I); U = X @ B2.pesi_comuni(B2.proietta(I["w"]), I["par"]["pesi"])
                lot, reg = B2.risolvi(U, I["q"], I["R"], I["cat"], I["banda"]); self.assertTrue(reg["rilassamento_intero"])
                self.assertAlmostEqual(reg["obiettivo"], ungherese(U, I["R"], I["cat"], I["banda"]), places=6, msg=(cella, r))
                self.assertAlmostEqual(valore(U, lot, I["R"], I["cat"], I["banda"]), reg["obiettivo"], places=6, msg=(cella, r))
                tipo = B2.tipi(lot, I["R"], I["cat"], I["banda"], I["lotteria"]); controlla(self, lot, tipo, I["q"], I["R"], I["cat"], I["banda"])
                self.assertEqual(((tipo == 0) | (tipo == 1)).sum(), sum(flusso(lot, l, I["R"], I["cat"], I["banda"]) for l in range(len(I["q"]))))


class TestGrande(unittest.TestCase):
    def test_G2_base_r0(self):
        """40 × 8.000: ammissibilità, capacità, riserve; determinismo in processo; limite di orologio -> nessuna soluzione (ripiego)."""
        I = ns.istanza("PROVVISORIO_G2_base", 0); X, _, _ = ns.criteri(I); U = X @ B2.pesi_comuni(B2.proietta(I["w"]), "IM")
        a = (I["q"], I["R"], I["cat"], I["banda"])
        lot, reg = B2.risolvi(U, *a); lot2, _ = B2.risolvi(U, *a)
        self.assertTrue((lot == lot2).all())
        tipo = B2.tipi(lot, I["R"], I["cat"], I["banda"], I["lotteria"])
        controlla(self, lot, tipo, I["q"], I["R"], I["cat"], I["banda"])
        self.assertAlmostEqual(reg["obiettivo"], ungherese(U, I["R"], I["cat"], I["banda"]), places=6)
        # nessun posto riservato coperto due volte: posti etichettati come riserva = flusso massimo per lotto = riservati − scarti del programma
        cop = sum(flusso(lot, l, I["R"], I["cat"], I["banda"]) for l in range(len(I["q"])))
        scarti = (U[lot >= 0, lot[lot >= 0]].sum() - reg["obiettivo"]) / reg["M"]
        self.assertEqual(((tipo == 0) | (tipo == 1)).sum(), cop)
        self.assertAlmostEqual(I["R"][:, :6].sum() - cop, scarti, places=6)
        print(f"\n[G2 r0] riservati {I['R'][:, :6].sum()}, coperti {cop}, scarti {scarti:.6f}, intero {reg['rilassamento_intero']}, "
              f"{reg['secondi_solutore']:.1f} s")
        self.assertIsNone(B2.risolvi(U, *a, limite=1e-4)[0])
        # rigioco (INTERFACCIA 1-ter): senza veri e con --rigioco lo script dà lo stesso hash; senza l'opzione si ferma
        env = SENZA_VERI; out = tempfile.mkdtemp(); cmd = [sys.executable, "-I", os.path.join(QUI, "metodo.py"),
               "PROVVISORIO_G2_base", "0", "1"]
        subprocess.run(cmd + [out, "--rigioco"], check=True, env=env, capture_output=True)
        self.assertIn(f"replica PROVVISORIO_G2_base B2 0 {B2.sha_replica(lot, tipo)}\n", open(os.path.join(out, "SIGILLO.txt")).read())
        dv = open(os.path.join(out, "deviazioni.csv.gz"), "rb").read()
        self.assertEqual(gzip.decompress(dv).decode().strip(), "cella,replica,variante,nucleo,deviazione,lotto")  # solo intestazione
        p = subprocess.run(cmd + [tempfile.mkdtemp()], env=env, capture_output=True, text=True)
        self.assertNotEqual(p.returncode, 0); self.assertIn("--rigioco", p.stderr)


class TestDeterminismo(unittest.TestCase):  # §4.5 p.3: due processi, stessi hash per replica
    def test_script(self):
        base = tempfile.mkdtemp(); righe = []
        for k in (1, 2):
            out = os.path.join(base, f"b2_det{k}")
            subprocess.run([sys.executable, "-I", os.path.join(QUI, "metodo.py"), "PROVVISORIO_piccole_q", "0", "20", out], check=True,
                           env=SENZA_VERI, capture_output=True)
            righe.append([x for x in open(os.path.join(out, "SIGILLO.txt")) if not x.rstrip().endswith(("tempi.csv", "b2_registro.csv"))])
        self.assertEqual(righe[0], righe[1])


if __name__ == "__main__":
    unittest.main()
