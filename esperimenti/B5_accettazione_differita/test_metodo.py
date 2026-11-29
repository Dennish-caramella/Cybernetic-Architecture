"""Test di B5 (congiunta §4.5 p.1-4). Uso: PREP_VERI=<veri finti> PREP_ISTANZE=<istanze> python3 -I test_metodo.py
Istanze di sviluppo: PROVVISORIO_piccole (20 x L=5, N=30, con da_atteso.npz) e PROVVISORIO_G2_base (3 x 40 x 8.000)."""
import hashlib, os, sys, tempfile
import numpy as np

QUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, QUI)
import metodo as M
sim = M.sim
D = os.environ.get("PREP_ISTANZE", os.path.join(QUI, "..", "preparatore", "istanza_esempio"))
CASI = [("PROVVISORIO_piccole", r) for r in range(20)] + [("PROVVISORIO_G2_base", r) for r in range(3)]


def test_scelta_a_mano():
    lot = np.arange(6); cat = np.array([5, 5, 1, 1, 5, 2]); banda = np.array([0, 1, 1, 2, 1, -1])
    R = np.array([0, 1, 1, 0, 0, 1, 0])  # 1 posto famiglie (cat 1), 1 anziani (cat 2), 1 riserva C; q = 4
    a, t = M.scegli(np.arange(6), 4, R, cat, banda, lot)
    # (1) cat1 -> 2 (lotteria più alta fra 2,3); cat2 -> 5; (2) C -> 1 (banda 1, il nucleo 2 è già ammesso e non consuma C); (3) 1 aperto -> 0
    assert dict(zip(a, t)) == {2: 0, 5: 0, 1: 1, 0: 2}, dict(zip(a, t))
    a, t = M.scegli(np.array([0, 3, 4]), 4, R, cat, banda, lot)  # riserva cat2 senza candidati: diventa aperta (morbida)
    assert dict(zip(a, t)) == {3: 0, 4: 1, 0: 2}
    a, t = M.scegli(np.arange(6), 2, np.array([0, 1, 0, 0, 0, 0, 1]), cat, banda, lot, aperti_prima=True)
    assert dict(zip(a, t)) == {0: 2, 2: 0}  # prima 1 aperto (nucleo 0), poi la riserva di cat1
    a, t = M.scegli(np.arange(6), 2, np.array([0, 1, 0, 0, 0, 0, 1]), cat, banda, lot)
    assert dict(zip(a, t)) == {2: 0, 0: 2}
    a, t = M.scegli(np.array([3, 2]), 1, np.array([0, 1, 0, 0, 0, 0, 0]), cat, banda, lot)
    assert dict(zip(a, t)) == {2: 0}


def da_sequenziale(liste, q, R, cat, banda, lot, ap):
    """Controllo indipendente dall'ordine: una proposta per volta (McVitie-Wilson), nuclei in ordine inverso di indice."""
    N, k = liste.shape; lotto = np.full(N, -1); tipo = np.full(N, -1); nxt = np.zeros(N, int); coda = list(range(N - 1, -1, -1))
    while coda:
        i = coda.pop()
        if nxt[i] >= k or liste[i, nxt[i]] < 0: continue
        l = liste[i, nxt[i]]; nxt[i] += 1
        cand = np.r_[np.flatnonzero(lotto == l), i]; lotto[cand] = -1; tipo[cand] = -1
        a, t = M.scegli(cand, q[l], R[l], cat, banda, lot, ap); lotto[a] = l; tipo[a] = t
        coda += [j for j in cand[::-1] if lotto[j] < 0]
    return lotto, tipo


def proprieta(ist, liste, lotto, tipo):
    q, R, cat, banda, lot = ist["q"], ist["R"], ist["cat"], ist["banda"], ist["lotteria"]; ap = ist["par"]["ordine"] == "aperti_prima"
    N, L = len(lotto), len(q)
    assert len(np.unique(lot)) == N  # lotteria senza parità
    assert ((lotto >= -1) & (lotto < L)).all() and ((lotto < 0) == (tipo < 0)).all()  # un solo lotto per nucleo
    for l in range(L):
        m = lotto == l; n = np.bincount(tipo[m], minlength=3)
        assert m.sum() <= q[l]  # capacità
        for c in range(5):  # riserve di categoria: solo chi ne ha diritto, al più R; se non piene nessun membro di c entra da altra voce
            mc = m & (tipo == 0) & (cat == c); assert mc.sum() <= R[l, c]
            if mc.sum() < R[l, c]: assert not (m & (cat == c) & (tipo == 1 if ap else tipo != 0)).any()  # aperti_prima: c può entrare dagli aperti iniziali
        assert (cat[m & (tipo == 0)] < 5).all()
        mC = m & (tipo == 1); assert mC.sum() <= R[l, 5] and (banda[mC] == 1).all()
        if mC.sum() < R[l, 5] and not ap: assert not (m & (banda == 1) & (tipo == 2)).any()  # con aperti_prima la banda C può entrare dagli aperti iniziali
        a, t = M.scegli(np.flatnonzero(m), q[l], R[l], cat, banda, lot, ap)  # l'esito è un punto fisso della scelta
        assert set(a) == set(np.flatnonzero(m)) and all(tipo[a] == t)
    for i in range(N):  # razionalità individuale e stabilità (J = 0 sulle preferenze dichiarate, §4.5 p.1)
        li = [x for x in liste[i] if x >= 0]
        if lotto[i] >= 0: assert lotto[i] in li
        for l in li[: li.index(lotto[i]) if lotto[i] >= 0 else len(li)]:  # lotti preferiti a mu(i)
            a, _ = M.scegli(np.r_[np.flatnonzero(lotto == l), i], q[l], R[l], cat, banda, lot, ap)
            assert i not in a, f"coppia bloccante ({i}, {l})"


def test_istanze():
    atteso = np.load(os.path.join(D, "PROVVISORIO_piccole", "da_atteso.npz"))
    for cella, r in CASI:
        ist = sim.istanza(cella, r); liste = sim.lista(cella, r)
        arg = (ist["q"], ist["R"], ist["cat"], ist["banda"], ist["lotteria"], ist["par"]["ordine"] == "aperti_prima")
        lotto, tipo = M.da(liste, *arg)
        if cella == "PROVVISORIO_piccole":  # §4.5 p.4: coincidenza con l'accettazione differita di riferimento
            assert (liste == atteso[f"r{r:03d}_liste"]).all(), (cella, r, "liste")
            assert (lotto == atteso[f"r{r:03d}_lotto"]).all() and (tipo == atteso[f"r{r:03d}_tipo"]).all(), (cella, r)
        l2, t2 = da_sequenziale(liste, *arg); assert (l2 == lotto).all() and (t2 == tipo).all(), (cella, r, "ordine")
        proprieta(ist, liste, lotto, tipo)
        for ap in (True,):  # anche la variante "aperti_prima" (riserve diverse nella G2 base)
            a2 = arg[:5] + (ap,); la, ta = M.da(liste, *a2); proprieta(dict(ist, par=dict(ist["par"], ordine="aperti_prima")), liste, la, ta)
            lb, tb = da_sequenziale(liste, *a2); assert (lb == la).all() and (tb == ta).all()


def test_deviazioni():  # troncare o scambiare non migliora mai il lotto sulla lista dichiarata (B5 a prova di manipolazione) [I]
    for r in range(3):
        cella = "PROVVISORIO_G2_base"; ist = sim.istanza(cella, r); liste = sim.lista(cella, r)
        arg = (ist["q"], ist["R"], ist["cat"], ist["banda"], ist["lotteria"], False); lotto, _ = M.da(liste, *arg)
        pos = lambda i, l: list(liste[i]).index(l) if l >= 0 else 99
        for i in map(int, ist["dev"]):
            for d in M.DEV:
                ld = M.da(sim.lista(cella, r, devia=(i, d)), *arg)[0][i]; assert pos(i, ld) >= pos(i, lotto[i]), (r, i, d)


def test_determinismo():  # §4.5 p.3: stessa uscita rieseguendo
    with tempfile.TemporaryDirectory() as t:
        for k in "ab": M.main("PROVVISORIO_G2_base", 0, 2, os.path.join(t, k))
        s = [open(os.path.join(t, k, "SIGILLO.txt")).read().splitlines() for k in "ab"]
        assert [x for x in s[0] if "tempi" not in x] == [x for x in s[1] if "tempi" not in x]
        assert sum(x.startswith("replica") for x in s[0]) == 2 and any("deviazioni.csv.gz" in x for x in s[0])


if __name__ == "__main__":
    for f in (test_scelta_a_mano, test_istanze, test_deviazioni, test_determinismo):
        f(); print("ok", f.__name__)
