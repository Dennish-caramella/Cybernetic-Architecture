"""Test di B5 (congiunta §4.5 p.1-4). Uso: python3 -I test_metodo.py, con le variabili del simulatore per i veri finti
(INTERFACCIA §5), PREP_ISTANZE=<istanze> e PREP_REGISTRO=<cartella temporanea>.
Istanze di sviluppo (INTERFACCIA 1-bis §5): PROVVISORIO_piccole (20 x L=5, N=30, q=1), PROVVISORIO_piccole_q (20 x L=5, N=60, Q=20,
con riserve), entrambe con da_atteso.npz, e PROVVISORIO_G2_base (3 x 40 x 8.000)."""
import gzip, os, subprocess, sys, tempfile
import numpy as np

QUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, QUI)
import metodo as M
ns = M.ns
D = os.environ.get("PREP_ISTANZE", os.path.join(QUI, "..", "preparatore", "istanza_esempio"))
PICCOLE = ("PROVVISORIO_piccole", "PROVVISORIO_piccole_q")
CASI = [(c, r) for c in PICCOLE for r in range(20)] + [("PROVVISORIO_G2_base", r) for r in range(3)]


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
    atteso = {c: np.load(os.path.join(D, c, "da_atteso.npz")) for c in PICCOLE}
    riservati = 0
    for cella, r in CASI:
        c = ns.Corsa(cella, r, "B5"); ist = c.ist; liste = c.lista()
        assert ist["par"]["ordine"] == "riservati_prima"
        for ap, suf in ((False, ""), (True, "_aperti_prima")):  # anche la variante "aperti_prima"
            arg = (ist["q"], ist["R"], ist["cat"], ist["banda"], ist["lotteria"], ap)
            lotto, tipo = M.da(liste, *arg)
            if cella in PICCOLE:  # §4.5 p.4: coincidenza con l'accettazione differita di riferimento del preparatore
                a = atteso[cella]; k = f"r{r:03d}_"
                assert (liste == a[k + "liste"]).all(), (cella, r, "liste")
                assert (lotto == a[k + "lotto" + suf]).all() and (tipo == a[k + "tipo" + suf]).all(), (cella, r, suf)
                riservati += int((tipo[lotto >= 0] < 2).sum())
            l2, t2 = da_sequenziale(liste, *arg); assert (l2 == lotto).all() and (t2 == tipo).all(), (cella, r, suf, "ordine")
            proprieta(dict(ist, par=dict(ist["par"], ordine="aperti_prima" if ap else "riservati_prima")), liste, lotto, tipo)
    assert riservati > 0  # le istanze piccole esercitano davvero le riserve
    print("  posti riservati occupati nelle piccole (due ordini):", riservati)


def test_deviazioni():  # troncare o scambiare non migliora mai il lotto sulla lista dichiarata (B5 a prova di manipolazione) [I]
    for r in range(3):
        cella = "PROVVISORIO_G2_base"; c = ns.Corsa(cella, r, "B5"); ist = c.ist; liste = c.lista()
        arg = (ist["q"], ist["R"], ist["cat"], ist["banda"], ist["lotteria"], False); lotto, _ = M.da(liste, *arg)
        pos = lambda i, l: list(liste[i]).index(l) if l >= 0 else 99
        for i in map(int, ist["dev"]):
            for d in M.DEV:
                ld = M.da(ns.Corsa(cella, r, "B5", (i, d)).lista(), *arg)[0][i]; assert pos(i, ld) >= pos(i, lotto[i]), (r, i, d)


def test_determinismo():  # §4.5 p.3: stessa uscita rieseguendo; poi rigioco in un processo nuovo senza i veri (§5.2 p.6 a)
    with tempfile.TemporaryDirectory() as t:
        # nuclei_sim legge le variabili PREP_* una volta all'import (1-quater): ogni corsa in un processo nuovo con ambiente esplicito
        reg = dict(PREP_REGISTRO=os.path.join(t, "registro"), PREP_AGENTE="B5")
        corsa = lambda k, env, *x: subprocess.run([sys.executable, "-I", os.path.join(QUI, "metodo.py"), "PROVVISORIO_G2_base", "0", "2",
                                                   os.path.join(t, k), *x], env=env, check=True)
        for k in "ab": corsa(k, dict(os.environ, **reg))  # con i veri finti: due blocchi per replica; il rigioco legge il primo
        corsa("c", dict({k: os.environ[k] for k in ("PATH", "PREP_ISTANZE") if k in os.environ}, **reg), "--rigioco")  # ambiente minimo: niente veri
        s = [[x for x in open(os.path.join(t, k, "SIGILLO.txt")).read().splitlines() if "tempi" not in x] for k in "abc"]
        assert s[0] == s[1], s
        assert sum(x.startswith("replica") for x in s[0]) == 2 and any("deviazioni.csv.gz" in x for x in s[0])
        rep = lambda v: [x for x in v if x.startswith("replica") or "esito" in x]
        assert rep(s[2]) == rep(s[0]), s  # rigioco: stesso esito per replica
        dv = gzip.open(os.path.join(t, "c", "deviazioni.csv.gz"), "rt").read().splitlines()
        assert dv == ["cella,replica,variante,nucleo,deviazione,lotto"], dv  # nessuna corsa deviata

if __name__ == "__main__":
    for f in (test_scelta_a_mano, test_istanze, test_deviazioni, test_determinismo):
        f(); print("ok", f.__name__)
