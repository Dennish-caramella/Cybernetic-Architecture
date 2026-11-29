"""Test del preparatore (§4.5 p.2-5 per la parte del preparatore; INTERFACCIA.md). Uso:
  PREP_VERI=<veri finti> python3 -I test_prepara.py      (dopo `prepara.py esempio`; pytest non serve)
Scrive tabelle/test_esito.json."""
import json, os, sys
import numpy as np, pandas as pd
sys.dont_write_bytecode = True
QUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, QUI)
os.environ.setdefault("PREP_ISTANZE", os.path.join(QUI, "istanza_esempio"))
import prepara as pp, nuclei_sim as ns, veri  # noqa: E402

CE, CP = "PROVVISORIO_G2_base", "PROVVISORIO_piccole"
esito = {}


def test(f):
    try: f(); esito[f.__name__] = "passa"
    except Exception as e: esito[f.__name__] = f"NON PASSA: {type(e).__name__}: {e}"
    print(f.__name__, esito[f.__name__], flush=True)


def t01_hamilton_capacita():
    for r in range(3):
        I = ns.istanza(CE, r); p = I["par"]; q = I["q"]
        assert q.sum() == p["Q"] and q.min() >= 1 and p["Q"] == max(p["L"], int(np.floor(p["T_ist"] / p["kappa"] + 0.5)))
        assert p["T_ist"] == I["in_T"].sum() and abs(p["kappa"] - 171806 / 35376) < 1e-12  # κ_T base = |T*| / capacità a FAR 1
    assert list(pp.hamilton([1, 1, 1], 4)) == [2, 1, 1] and list(pp.hamilton([5, 3, 2], 7)) == [4, 2, 1]
    rng = np.random.default_rng(0)
    for _ in range(200):  # resti maggiori: |q - quota| < 1 e somma esatta
        w = rng.random(rng.integers(2, 9)); tot = int(rng.integers(0, 50)); h = pp.hamilton(w, tot)
        assert h.sum() == tot and np.all(np.abs(h - tot * w / w.sum()) < 1)


def t02_riserve():
    t = pd.read_csv(pp.RICH, low_memory=False); cat = t.categoria.map({k: i for i, k in enumerate(pp.CAT)}).values
    v = pp.vettore_riserve(cat, pp.banda(t), pp.in_tstar(t, "b"), "proporzionali")
    assert np.allclose(v, [0.1031, 0.1570, 0.1212, 0.0040, 0.1748, 0.1010, 0.3389], atol=6e-5) and abs(v.sum() - 1) < 1e-12  # §5.7
    for f in ("senza_C", "fisse10"): assert abs(pp.vettore_riserve(cat, pp.banda(t), pp.in_tstar(t, "b"), f).sum() - 1) < 1e-12
    for r in range(3):
        I = ns.istanza(CE, r)
        assert (I["R"].sum(1) == I["q"]).all() and all((pp.hamilton(I["par"]["vettore_riserve"], q) == R).all() for q, R in zip(I["q"], I["R"]))
    assert pp.in_tstar(t, "b").sum() == 171806 and pp.in_tstar(t, "a").sum() == 213092 and pp.in_tstar(t, "c").sum() == 154092  # §2.2


def t03_independent_markets():  # §5.7 prove 1-3
    a, tt = pp.im([[0, .5, .5, 0, 0], [1 / 3, 2 / 3, 0, 0, 0], [.9, 0, .1, 0, 0]])
    assert np.allclose(a, [1 / 3, 4 / 9, 2 / 9, 0, 0], atol=1e-9) and abs(tt - 2 / 9) < 1e-9
    a, tt = pp.im([[.6, .1, .1, .1, .1], [.2] * 5, [0, 0, 0, 0, 1], [.4, .4, 0, .2, 0], [0, .5, .5, 0, 0]])
    assert np.allclose(a, [.2] * 5, atol=1e-9) and abs(tt - .1) < 1e-9
    assert np.allclose(pp.im([[1, 0, 0, 0, 0]] * 3 + [[0, 1, 0, 0, 0]] * 2)[0], [.6, .4, 0, 0, 0], atol=1e-9)


def t04_flussi_appaiati():
    S = int(os.environ.get("PREP_SEME_TEST", "12345"))
    for r in (0, 2):  # stati salvati = default_rng(SeedSequence([S, r]).spawn(3)[j])
        for j, g in enumerate(veri.flussi(r)):
            assert np.array_equal(g.random(50), np.random.default_rng(np.random.SeedSequence([S, r]).spawn(3)[j]).random(50))
    f0, f1 = pp.flussi(1), pp.flussi(1)  # flussi pubblici deterministici e uguali alla scrittura del §5.5
    ref = np.random.SeedSequence(pp.SEME_PUB).spawn(500)[1].spawn(7)
    assert all(np.array_equal(f0[k].random(9), f1[k].random(9)) for k in range(7))
    assert all(np.array_equal(pp.flussi(1)[k].random(9), np.random.default_rng(ref[k]).random(9)) for k in range(7))
    I = ns.istanza(CE, 0); N, K = len(I["w"]), I["par"]["K"]
    rnd = np.argsort(np.random.default_rng(1).random((N, 40)), 1)[:, :K]  # B6 e B6-placebo (o γ diversi) usano gli stessi uniformi
    a1, a2 = ns.risposte(CE, 0, 1, rnd), ns.risposte(CE, 0, 1, rnd); assert np.array_equal(a1, a2)
    l0, l3 = ns.lista(CE, 0, rnd), ns.lista(CE, 0, rnd, gamma=0.3); s = ns._S["us"] >= 0.3
    assert np.array_equal(l0[s], l3[s]) and not np.array_equal(l0, l3)  # la spinta tocca solo chi ha l'uniforme < γ
    J = ns.istanza(CP, 0)
    assert np.array_equal(J["lotteria"], ns.istanza(CP, 0)["lotteria"])


def t05_parita():
    for r in range(3):
        I = ns.istanza(CE, r); X, P, _ = ns.criteri(I); w = pp.a4.proietta(I["w"])
        g = pp.a4.proponi(w, X, I["par"]["K"], P * I["par"]["alpha_hat"])["gap"]
        assert (g == 0).sum() == I["par"]["parita_B6"]
        assert I["par"]["spareggio_B6"] == ("lotteria" if (g == 0).mean() > 0.01 else "indice")
        sp = I["spareggio"]; assert all(sorted(x) == list(range(40)) for x in sp[:50])  # chiave di lotteria: permutazione per nucleo


def t06_ricostruzione_g2():  # kd, xs, thr riproducono W2, dich2, strat2, U2 della Base P (seme pubblico 20261122)
    sys.path.insert(0, pp.P4); import run
    t = pd.read_csv(pp.RICH, low_memory=False, usecols=["id", "categoria"]); s = run.SEME
    G = run.generatori(t, seme=s); k = pp.g2_ricostruita(t, s)
    for a, b in (("W2", "W2"), ("dich2", "dich2"), ("strat2", "strat2"), ("tipo", "tipo2")): assert np.array_equal(k[a], G[b]), a
    Xl = G["Xl"]; s_own = np.random.default_rng(s + 99).random(50); U = k["W2"] @ Xl.T; U2 = U.copy(); tp = k["tipo"]
    m = tp == 0; U2[m] = 10 * np.floor(3 * Xl[:, k["kd"][m]].T) + Xl[:, 1][None, :]
    m = tp == 1; U2[m] = 0.3 * U[m] + 0.7 * s_own[None, :]
    m = tp == 2; U2[m] = -np.abs(Xl[:, 4][None, :] - k["xs"][m][:, None]) + 0.01 * Xl[:, 1][None, :]
    m = tp == 3; U2[m] = np.where(Xl[:, 0][None, :] < k["thr"][m][:, None], -10 + U[m], U[m])
    m = tp == 4; Z = (U[m] - U[m].mean(1, keepdims=True)) / U[m].std(1, keepdims=True); U2[m] = Z + k["rum50"]
    assert np.array_equal(U2, G["U2"])


def t07_simulatore_non_espone_utilita():
    I = ns.istanza(CE, 0); V = veri.param(I)
    assert not (set(I) & (set(V) - {"id"})), set(I) & set(V)  # nessun campo dei veri nell'istanza pubblica
    pub = [n for n in dir(ns) if not n.startswith("_") and callable(getattr(ns, n)) and getattr(ns, n).__module__ == "nuclei_sim"]
    assert sorted(pub) == ["criteri", "istanza", "lista", "risposte", "segnale_deviato", "veti"], pub
    K = np.tile(np.arange(5), (8000, 1))
    assert ns.lista(CE, 0).dtype.kind == "i" and ns.lista(CE, 0, K).dtype.kind == "i" and ns.risposte(CE, 0, 2, K).dtype == bool
    assert ns.veti(CE, 0, [1, 2, 3], 4).dtype == bool and ns.segnale_deviato(CE, 0, 7).shape == (5,)


def t08_liste_e_deviazioni():
    I = ns.istanza(CE, 1); N = len(I["w"]); K = I["spareggio"][:, :5].astype(int)
    l = ns.lista(CE, 1); assert l.shape == (N, 10) and (l >= 0).all() and all(len(set(x)) == 10 for x in l[:200])
    lb = ns.lista(CE, 1, K); assert all(len(set(x)) == 10 for x in lb[:200])
    i = int(I["dev"][0])
    assert (ns.lista(CE, 1, devia=(i, "tronca3"))[i, 3:] == -1).all()
    assert (ns.lista(CE, 1, devia=(i, "scambia12"))[i, :2] == l[i, [1, 0]]).all()
    a = ns.risposte(CE, 1, 1, K, devia=(i, "rifiuta")); assert a[i].sum() <= 1
    w = ns.segnale_deviato(CE, 1, i); assert abs(w.sum() - 1) < 1e-12
    lg = ns.lista(CE, 1, K, gamma=1.0); uh = ns._S["uhat"]; ks = K[np.arange(N), uh[np.arange(N)[:, None], K].argmax(1)]
    assert (lg[:, 0] == ks).all() and (lg >= 0).all()
    ld = ns.lista(CE, 1, K, delta=50.0); assert all(set(ld[n, :5]) == set(K[n]) for n in range(100))  # δ grande: i proposti in testa


def t09_veto():
    I = ns.istanza(CE, 0); om = ns._stato(CE, 0)["omofilo"]; cat = I["cat"]; thr = I["par"]["soglia_veto"]["75"]
    o = int(np.flatnonzero(om)[0]); diversi = np.flatnonzero((cat != cat[o]) & ~om); x, y = int(diversi[0]), int(diversi[1])
    assert not ns.veti(CE, 0, [o], x)[0]  # quota con l'ingresso 1/2 = 0,5: non sotto 0,5
    assert ns.veti(CE, 0, [o, x], y)[0]  # quota 1/3 < 0,5: veto dell'omofilo
    stesso = int(np.flatnonzero((cat == cat[o]) & (np.arange(len(cat)) != o))[0]); assert not ns.veti(CE, 0, [o, x], stesso)[0]
    w = pp.a4.proietta(I["w"]); a, b = int(np.flatnonzero(~om)[0]), int(np.flatnonzero(~om)[5])
    assert ns.veti(CE, 0, [a], b)[0] == (np.abs(w[a] - w[b]).sum() > thr)


def t10_istanze_piccole_B5():
    z = np.load(os.path.join(QUI, "istanza_esempio", CP, "da_atteso.npz"))
    for r in range(20):
        I = ns.istanza(CP, r); li, lo, tp = z[f"r{r:03d}_liste"], z[f"r{r:03d}_lotto"], z[f"r{r:03d}_tipo"]
        assert li.shape == (30, 5) and I["par"]["L"] == 5 and I["par"]["N"] == 30
        assert np.array_equal(li, ns.lista(CP, r)) and np.bincount(lo[lo >= 0], minlength=5).max() <= I["q"].max()
        assert (np.bincount(lo[lo >= 0], minlength=5) <= I["q"]).all()
        for n in range(30):  # stabilità sulle liste: nessun lotto preferito sceglierebbe n
            for l in li[n]:
                if l < 0 or l == lo[n]: break
                tenuti = [int(x) for x in np.flatnonzero(lo == l)] + [n]
                assert n not in pp.scelta(tenuti, I["q"][l], I["R"][l], I["cat"], I["banda"], I["lotteria"]), (r, n, l)
        for n in np.flatnonzero(tp == 0): assert I["R"][lo[n], I["cat"][n]] > 0  # posti riservati solo a chi ne ha diritto
        for n in np.flatnonzero(tp == 1): assert I["banda"][n] == 1
    q = np.array([2]); R = np.array([[1, 0, 0, 0, 0, 0, 1]]); cat = np.array([5, 0, 5]); bnd = np.array([0, -1, 0])
    assert pp.scelta([0, 1, 2], 2, R[0], cat, bnd, np.array([0, 2, 1])) == {1: 0, 0: 2}  # riserva alla categoria, poi lotteria
    assert pp.scelta([0, 2], 2, R[0], cat, bnd, np.array([0, 2, 1])) == {0: 2, 2: 2}  # riserva vuota -> posto aperto (morbida)


def t11_determinismo():
    os.environ["PREP_PROVVISORIO"] = "1"  # criterio 3 provvisorio, come nell'esempio
    B = pp.Basi(); c = dict(pp.celle()["G2_base"]); h1, _ = pp.costruisci(c, 0, B, os.environ["PREP_VERI"])
    m = json.load(open(os.path.join(QUI, "istanza_esempio", CE, "r000.json")))
    assert {k: pp.sha_arr(v) for k, v in h1.items()} == m["componenti"]


def t12_utilita_omofili_con_esito():
    I = ns.istanza(CE, 0); e = np.full(8000, -1); e[:800] = np.arange(800) % 40
    s = veri.quota(I, e); cat = I["cat"]; i = 5; l = e[i]
    n_c = ((e == l) & (cat == cat[i])).sum() - 1; n = (e == l).sum() - 1
    assert abs(s[i, l] - (n_c + 1) / (n + 1)) < 1e-12
    j = 900; l2 = 3; assert abs(s[j, l2] - (((e == l2) & (cat == cat[j])).sum() + 1) / ((e == l2).sum() + 1)) < 1e-12
    u0, u1 = veri.utilita(I), veri.utilita(I, e); om = ns._stato(CE, 0)["omofilo"]
    assert np.array_equal(u0[~om], u1[~om]) and not np.array_equal(u0[om], u1[om])


for f in [t01_hamilton_capacita, t02_riserve, t03_independent_markets, t04_flussi_appaiati, t05_parita, t06_ricostruzione_g2,
          t07_simulatore_non_espone_utilita, t08_liste_e_deviazioni, t09_veto, t10_istanze_piccole_B5, t11_determinismo, t12_utilita_omofili_con_esito]:
    test(f)
os.makedirs(os.path.join(QUI, "tabelle"), exist_ok=True); json.dump(esito, open(os.path.join(QUI, "tabelle", "test_esito.json"), "w"), indent=1)
sys.exit(0 if all(v == "passa" for v in esito.values()) else 1)
