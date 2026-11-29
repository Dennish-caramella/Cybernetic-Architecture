"""Test di B1 (congiunta §4.5 p.2, p.3; §5.1 B1). Uso: PREP_ISTANZE=... PREP_VERI=... python3 -I test_metodo.py
Istanze: PROVVISORIO_piccole (20 repliche, L=5, N=30) e PROVVISORIO_G2_base (3 repliche, 40 x 8.000)."""
import os, sys, tempfile
import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import metodo as m
sim = m.sim
CASI = [("PROVVISORIO_piccole", r) for r in range(20)] + [("PROVVISORIO_G2_base", r) for r in range(3)]


def test_punteggio():
    """ISBAR esteso a mano: ISEE 0 -> 6; 16.000 -> 2; 32.000 -> -2 (senza troncamento); studente (NaN) -> 2; bonus di 10 cumulabili."""
    ist = dict(isee=np.array([0, 16000, 32000, np.nan, 8000, 8000]), cat=np.array([5, 5, 5, 0, 2, 1]),
               minori=np.array([0, 0, 0, 0, 0, 2]), tip=np.array([0, 0, 0, 0, 0, 3]))
    assert np.allclose(m.punteggio(ist), [6, 2, -2, 2, 14, 24])
    o = m.ordine(dict(ist, lotteria=np.array([5, 4, 3, 2, 1, 0])))
    assert list(o) == [5, 4, 0, 3, 1, 2]  # 1 e 3 a pari punteggio (2): vince la lotteria più bassa (3 prima di 1)


def controlla(cella, r):
    ist = sim.istanza(cella, r); q = ist["q"]; L = len(q)
    liste = sim.lista(cella, r); o = m.ordine(ist); lotto = m.assegna(liste, q, o)
    N = len(lotto); p = m.punteggio(ist); rif = sorted(range(N), key=lambda i: (-p[i], ist["lotteria"][i]))  # ordine di riferimento, scritto a parte
    rango = np.empty(N, int); rango[rif] = np.arange(N)
    # p.2 capacità mai superata (e un solo lotto per nucleo per costruzione dell'array)
    occ = np.bincount(lotto[lotto >= 0], minlength=L); assert (occ <= q).all()
    # ogni nucleo assegnato ha il lotto nella propria lista
    assert all(lotto[i] in liste[i] for i in np.flatnonzero(lotto >= 0))
    # stabilità rispetto alla priorità comune (= unica assegnazione stabile = dittatura seriale):
    # ogni lotto della lista sopra μ(i) (tutta la lista se escluso) è pieno di nuclei con priorità più alta di i
    ultimo = np.full(L, -1); np.maximum.at(ultimo, lotto[lotto >= 0], rango[lotto >= 0])  # rango dell'ultimo ammesso
    for i in range(N):
        sopra = liste[i][liste[i] >= 0]
        if lotto[i] >= 0: sopra = sopra[: list(sopra).index(lotto[i])]
        for l in sopra:
            assert occ[l] == q[l] and ultimo[l] < rango[i], (cella, r, i, l)
    # non spreco: se qualcuno è escluso pur avendo lotti in lista, quei lotti sono pieni (coperto sopra); se Q >= N tutti i nuclei con lista sono assegnati
    # p.2 riserve: B1 non ha riserve; ogni posto occupato è aperto
    e, dv, _ = m.replica(cella, r)
    assert (e["lotto"].to_numpy() == lotto).all() and ((e["tipo_posto"] == 2) == (e["lotto"] >= 0)).all() and ((e["tipo_posto"] == -1) == (e["lotto"] == -1)).all()
    # p.3 determinismo
    e2, dv2, _ = m.replica(cella, r); assert e.equals(e2) and dv.equals(dv2)
    # deviazioni: il lotto registrato è quello della riesecuzione con la sola lista di i cambiata
    for _, x in dv.iterrows():
        ld = sim.lista(cella, r, devia=(x.nucleo, x.deviazione))
        assert (np.delete(ld, x.nucleo, 0) == np.delete(liste, x.nucleo, 0)).all()
        assert m.assegna(ld, q, o)[x.nucleo] == x.lotto
    return len(dv)


def test_file_deterministici():
    """Stessi byte e stesso SIGILLO.txt rieseguendo (gzip senza data)."""
    out = []
    for _ in range(2):
        d = tempfile.mkdtemp(); m.esegui("PROVVISORIO_piccole", 0, 20, d); m.sigilla(d, d, os.path.join(d, "repo"))
        out.append([open(os.path.join(d, n), "rb").read() for n in ("esito_sigillato.csv.gz", "deviazioni.csv.gz")]
                   + [[x for x in open(os.path.join(d, "SIGILLO.txt")) if "tempi.csv" not in x]])
    assert out[0] == out[1]


if __name__ == "__main__":
    test_punteggio(); print("punteggio: ok")
    ndev = sum(controlla(c, r) for c, r in CASI); print(f"capacità, liste, stabilità sulla priorità, tipo di posto, determinismo, deviazioni ({ndev}): ok su {len(CASI)} istanze")
    test_file_deterministici(); print("file del sigillo deterministici: ok")
