"""Test dei bracci di E (prereg/01 §5, arresto se uno fallisce). python3 -I test_bracci.py  (PREP_ISTANZE = istanza_esempio se non impostata)
B6-T richiede i veri (finti) in PREP_VERI e un PREP_REGISTRO: senza, quel test si salta e va dichiarato."""
import os, sys, unittest
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bracci as E  # noqa: E402

CELLA = "PROVVISORIO_G2_base"


class Bracci(unittest.TestCase):
    def test_b2t_solo_T_capacita_piena(self):
        for r in (0, 1):
            I = E.ns.istanza(CELLA, r)
            for ind in (False, True):
                lot, tipo = E.b2_t(I, ind); a = lot >= 0
                self.assertEqual(int((a & ~I["in_T"]).sum()), 0)
                self.assertEqual(int(a.sum()), int(min(I["q"].sum(), I["in_T"].sum())))
                self.assertTrue(np.all(np.bincount(lot[a], minlength=len(I["q"])) <= I["q"]))
                self.assertTrue(np.array_equal(tipo < 0, ~a))

    def test_b2ti_ottimo_per_utilita_individuale(self):  # stessi vincoli e slack minimo in entrambi (M grande): B2-TI non fa peggio di B2-T su Σ û individuale
        I = E.ns.istanza(CELLA, 0); X, _, _ = E.ns.criteri(I); U = (X * E.B2.proietta(I["w"])[:, None, :]).sum(2)
        s = lambda lot: U[lot >= 0, lot[lot >= 0]].sum()
        self.assertGreaterEqual(s(E.b2_t(I, True)[0]) + 1e-6, s(E.b2_t(I)[0]))

    def test_determinismo(self):
        I = E.ns.istanza(CELLA, 0)
        self.assertEqual(E.B2.sha_replica(*E.b2_t(I)), E.B2.sha_replica(*E.b2_t(E.ns.istanza(CELLA, 0))))

    @unittest.skipUnless(os.environ.get("PREP_VERI") and os.environ.get("PREP_REGISTRO"), "servono veri finti e registro")
    def test_b6t_solo_T_e_liste_di_B6(self):
        lot, tipo = E.b6_t(CELLA, 0); I = E.ns.istanza(CELLA, 0)
        self.assertEqual(int(((lot >= 0) & ~I["in_T"]).sum()), 0)
        self.assertTrue(np.all(np.bincount(lot[lot >= 0], minlength=len(I["q"])) <= I["q"]))


if __name__ == "__main__":
    unittest.main(verbosity=2)
