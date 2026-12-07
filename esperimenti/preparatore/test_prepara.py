"""Test del preparatore (§4.5 p.2-5 per la parte del preparatore; revisione fase 1: D1-D8, M6-M8). Uso:
  PREP_VERI=<veri finti> PREP_REGISTRO=<scratch> python3 -I test_prepara.py   (dopo `prepara.py esempio`; pytest non serve)
Scrive tabelle/test_esito.json."""
import gc, gzip, glob, json, os, shutil, subprocess, sys, time
import numpy as np, pandas as pd
sys.dont_write_bytecode = True
QUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, QUI)
os.environ.setdefault("PREP_ISTANZE", os.path.join(QUI, "istanza_esempio"))
import prepara as pp, nuclei_sim as ns, veri  # noqa: E402

CE, CP, CQ = "PROVVISORIO_G2_base", "PROVVISORIO_piccole", "PROVVISORIO_piccole_q"
REG0 = os.environ["PREP_REGISTRO"]
esito = {}


def test(f):
    t = time.time()
    try: f(); esito[f.__name__] = "passa"
    except Exception as e: esito[f.__name__] = f"NON PASSA: {type(e).__name__}: {e}"
    print(f.__name__, esito[f.__name__], f"({time.time() - t:.1f} s)", flush=True)


def deve_fallire(fn, tipo=PermissionError):
    try: fn()
    except tipo: return
    raise AssertionError(f"doveva sollevare {tipo.__name__}")


def B6(cella, r, v="B6", devia=None): return ns.Corsa(cella, r, v, devia)


def giri(cella, r, v, P, devia=None):  # una corsa B6 completa nell'ordine del contratto: (risposte1, risposte2, lista)
    c = ns.Corsa(cella, r, v, devia); return c.risposte(1, P[0]), c.risposte(2, P[1]), c.lista(P[2])


def registro_nuovo(nome):  # cartella di registro vuota per un test (le Corse in più sulla stessa replica aggiungono blocchi)
    d = os.path.join(REG0, nome); shutil.rmtree(d, ignore_errors=True); os.environ["PREP_REGISTRO"] = d; ns._AMB["PREP_REGISTRO"] = d; return d


def chiudi(): gc.collect()  # i blocchi del registro si scrivono quando la Corsa viene raccolta (o a fine processo)


def rigioca(codice, d):  # esegue `codice` in un sottoprocesso SENZA PREP_VERI, con il registro d
    env = {k: v for k, v in os.environ.items() if k != "PREP_VERI"}; env["PREP_REGISTRO"] = d
    pre = f"import os, sys, numpy as np; sys.path.insert(0, {QUI!r}); sys.dont_write_bytecode = True; import nuclei_sim as ns\n"
    out = subprocess.run([sys.executable, "-I", "-c", pre + codice], env=env, capture_output=True, text=True)
    assert out.returncode == 0, out.stderr[-800:]
    return out.stdout.split()


def t01_hamilton_capacita():
    for r in range(3):
        I = ns.istanza(CE, r); p = I["par"]; q = I["q"]
        assert q.sum() == p["Q"] and q.min() >= 1 and p["Q"] == max(p["L"], int(np.floor(p["T_ist"] / p["kappa"] + 0.5)))
        assert p["T_ist"] == I["in_T"].sum() and abs(p["kappa"] - 171806 / 35376) < 1e-12
    assert list(pp.hamilton([1, 1, 1], 4)) == [2, 1, 1] and list(pp.hamilton([5, 3, 2], 7)) == [4, 2, 1]
    rng = np.random.default_rng(0)
    for _ in range(200):
        w = rng.random(rng.integers(2, 9)); tot = int(rng.integers(0, 50)); h = pp.hamilton(w, tot)
        assert h.sum() == tot and np.all(np.abs(h - tot * w / w.sum()) < 1)


def t02_riserve():
    t = pd.read_csv(pp.ingresso(pp.RICH), low_memory=False); cat = t.categoria.map({k: i for i, k in enumerate(pp.CAT)}).values
    v = pp.vettore_riserve(cat, pp.banda(t), pp.in_tstar(t, "b"), "proporzionali")
    assert np.allclose(v, [0.1031, 0.1570, 0.1212, 0.0040, 0.1748, 0.1010, 0.3389], atol=6e-5) and abs(v.sum() - 1) < 1e-12
    for f in ("senza_C", "fisse10"): assert abs(pp.vettore_riserve(cat, pp.banda(t), pp.in_tstar(t, "b"), f).sum() - 1) < 1e-12
    for nome, rr in ((CE, 3), (CQ, 20)):
        for r in range(rr):
            I = ns.istanza(nome, r)
            assert (I["R"].sum(1) == I["q"]).all() and all((pp.hamilton(I["par"]["vettore_riserve"], q) == R).all() for q, R in zip(I["q"], I["R"]))
    assert pp.in_tstar(t, "b").sum() == 171806 and pp.in_tstar(t, "a").sum() == 213092 and pp.in_tstar(t, "c").sum() == 154092


def t04_flussi_appaiati():  # flusso [3] = SeedSequence([S, r]).spawn(3): verificabile solo con il seme finto (m7: si salta con i veri veri)
    if json.load(open(os.path.join(os.environ["PREP_VERI"], "MANIFEST.json")))["seme_vero"]: esito["t04_nota"] = "flusso [3] non verificato: veri veri"; return
    S = 12345
    for r in (0, 2):
        for j, g in enumerate(veri.flussi(r)):
            assert np.array_equal(g.random(50), np.random.default_rng(np.random.SeedSequence([S, r]).spawn(3)[j]).random(50))
    ref = np.random.SeedSequence(pp.SEME_PUB).spawn(500)[1].spawn(7)
    assert all(np.array_equal(pp.flussi(1)[k].random(9), np.random.default_rng(ref[k]).random(9)) for k in range(7))
    I = ns.istanza(CE, 0); P = [I["placebo"][g][:, :5].astype(int) for g in range(3)]
    a6, ap = giri(CE, 0, "B6", P), giri(CE, 0, "B6-placebo", P)
    assert np.array_equal(a6[0], ap[0]) and np.array_equal(a6[1], ap[1])  # stessi uniformi per B6 e B6-placebo
    l0, lA = a6[2], giri("PROVVISORIO_G2_spintaA0.3", 0, "B6", P)[2]
    us = ns._vero("PROVVISORIO_G2_spintaA0.3", 0)["us"]  # uniformi uguali (stessa replica)
    assert np.array_equal(l0[us >= 0.3], lA[us >= 0.3]) and not np.array_equal(l0, lA)
    assert np.array_equal(giri("PROVVISORIO_G2_spintaA0.3", 0, "B6-placebo", P)[2], ap[2])  # γ solo per B6


def t05_parita():
    for r in range(3):
        I = ns.istanza(CE, r); X, P, _ = ns.criteri(I); w = pp.a4.proietta(I["w"])
        g = pp.a4.proponi(w, X, I["par"]["K"], P * I["par"]["alpha_hat"])["gap"]
        assert (g == 0).sum() == I["par"]["parita_B6"] and I["par"]["spareggio_B6"] == ("lotteria" if (g == 0).mean() > 0.01 else "indice")
        assert all(sorted(x) == list(range(40)) for x in I["spareggio"][:50])


def t06_ricostruzione_g2():
    sys.path.insert(0, pp.P4); import run
    t = pd.read_csv(pp.ingresso(pp.RICH), low_memory=False, usecols=["id", "categoria"]); s = run.SEME
    G = run.generatori(t, seme=s); k = pp.g2_ricostruita(t, s)
    for a, b in (("W2", "W2"), ("dich2", "dich2"), ("strat2", "strat2"), ("tipo", "tipo2")): assert np.array_equal(k[a], G[b]), a
    Xl = G["Xl"]; s_own = np.random.default_rng(s + 99).random(50); U = k["W2"] @ Xl.T; U2 = U.copy(); tp = k["tipo"]
    m = tp == 0; U2[m] = 10 * np.floor(3 * Xl[:, k["kd"][m]].T) + Xl[:, 1][None, :]
    m = tp == 1; U2[m] = 0.3 * U[m] + 0.7 * s_own[None, :]
    m = tp == 2; U2[m] = -np.abs(Xl[:, 4][None, :] - k["xs"][m][:, None]) + 0.01 * Xl[:, 1][None, :]
    m = tp == 3; U2[m] = np.where(Xl[:, 0][None, :] < k["thr"][m][:, None], -10 + U[m], U[m])
    m = tp == 4; Z = (U[m] - U[m].mean(1, keepdims=True)) / U[m].std(1, keepdims=True); U2[m] = Z + k["rum50"]
    assert np.array_equal(U2, G["U2"])


def t07_nessuno_stato_esposto():  # D2 (i)
    pub = sorted(n for n in dir(ns) if not n.startswith("_") and callable(getattr(ns, n)) and getattr(getattr(ns, n), "__module__", "") == "nuclei_sim")
    assert pub == ["Corsa", "criteri", "istanza"], pub
    assert sorted(n for n in dir(ns.Corsa) if not n.startswith("_")) == ["ammetti", "lista", "risposte", "segnale_deviato", "veto"]
    c = B6(CE, 1, "B5"); c.lista()
    for n, v in vars(ns).items():  # nessun array nel modulo
        assert not isinstance(v, np.ndarray), n
    for n, v in vars(c).items():  # nella corsa solo l'istanza pubblica e la contabilità delle chiamate
        if n == "ist": continue
        assert not (isinstance(v, np.ndarray) and v.dtype.kind == "f"), n
    I = ns.istanza(CE, 0); assert not (set(I) & (set(veri.param(I)) - {"id"}))


def t08_deviazioni_solo_dev():  # D2 (i): segnale_deviato e devia solo per i nuclei dell'elenco dev, celle *G2_base, r < 100
    I = ns.istanza(CE, 1); i = int(I["dev"][0]); fuori = int(next(x for x in range(8000) if x not in set(I["dev"].tolist())))
    base = B6(CE, 1, "B5").lista()
    deve_fallire(lambda: B6(CE, 1, "B5", (fuori, "tronca3")))
    deve_fallire(lambda: B6(CE, 1, "B5", (i, "rifiuta")))  # rifiuta solo B6
    deve_fallire(lambda: B6("PROVVISORIO_G2_K3", 0, "B5", (i, "tronca3")))  # solo G2_base
    l3 = B6(CE, 1, "B5", (i, "tronca3")).lista(); assert (l3[i, 3:] == -1).all() and np.array_equal(np.delete(l3, i, 0), np.delete(base, i, 0))
    ls = B6(CE, 1, "B5", (i, "scambia12")).lista(); assert (ls[i, :2] == base[i, [1, 0]]).all()
    deve_fallire(lambda: B6(CE, 1, "B5").segnale_deviato())
    w = B6(CE, 1, "B2", (i, "raddoppia")).segnale_deviato(); assert w.shape == (5,) and abs(w.sum() - 1) < 1e-12
    P = I["spareggio"][:, :5].astype(int); giri(CE, 1, "B6", [P, P, P]); chiudi()  # corsa base di B6, registrata
    c = B6(CE, 1, "B6", (i, "rifiuta")); a = c.risposte(1, P); assert a[i].sum() <= 1
    P2 = P.copy(); P2[fuori] = P2[fuori][::-1]
    deve_fallire(lambda: B6(CE, 1, "B6", (i, "rifiuta")).risposte(1, P2))  # proposte diverse fuori dal nucleo deviato


def t09_veto_e_ammetti():
    c = B6(CE, 0, "B4-0"); I = c.ist; s = ns._vero(CE, 0); om, cat = s["om"], I["cat"]; thr = I["par"]["soglia_veto"]["75"]
    o = int(np.flatnonzero(om)[0]); div = np.flatnonzero((cat != cat[o]) & ~om); x, y = int(div[0]), int(div[1])
    assert len(c.veto(3, o)) == 0; c.ammetti(3, o)
    assert not c.veto(3, x)[0]; c.ammetti(3, x)  # quota 1/2: nessun veto dell'omofilo; x vieta? dipende dalla distanza
    v = c.veto(3, y); assert v[0]  # quota 1/3 < 0,5
    deve_fallire(lambda: c.ammetti(3, y))  # vietato
    deve_fallire(lambda: c.ammetti(4, y))  # senza veto prima
    wp = pp.a4.proietta(I["w"]); a, b = [int(z) for z in np.flatnonzero(~om)[[0, 5]]]
    c2 = B6(CE, 0, "B4-R"); c2.veto(7, a); c2.ammetti(7, a); assert c2.veto(7, b)[0] == (np.abs(wp[a] - wp[b]).sum() > thr)
    deve_fallire(lambda: B6(CE, 0, "B5").veto(1, 2))


def t10_istanze_piccole_B5():  # §4.5 p.4; D8: PROVVISORIO_piccole_q ha q > 1 e riserve non nulle
    tipi = []
    for nome in (CP, CQ):
        z = np.load(os.path.join(QUI, "istanza_esempio", nome, "da_atteso.npz"))
        for r in range(20):
            I = ns.istanza(nome, r); li = z[f"r{r:03d}_liste"]; assert np.array_equal(li, B6(nome, r, "B5").lista())
            for o, ap in (("", False), ("_aperti_prima", True)):
                lo, tp = z[f"r{r:03d}_lotto{o}"], z[f"r{r:03d}_tipo{o}"]; tipi += list(tp) if nome == CQ else []
                assert (np.bincount(lo[lo >= 0], minlength=5) <= I["q"]).all()
                for n in range(len(lo)):
                    for l in li[n]:
                        if l < 0 or l == lo[n]: break
                        ten = [int(x) for x in np.flatnonzero(lo == l)] + [n]
                        assert n not in pp.scelta(ten, I["q"][l], I["R"][l], I["cat"], I["banda"], I["lotteria"], ap), (nome, r, n, l)
                for n in np.flatnonzero(tp == 0): assert I["R"][lo[n], I["cat"][n]] > 0
                for n in np.flatnonzero(tp == 1): assert I["banda"][n] == 1 and I["R"][lo[n], 5] > 0
    q = ns.istanza(CQ, 0)["q"]; assert q.sum() == 20 and q.max() > 1
    assert tipi.count(0) > 0 and tipi.count(1) > 0, (tipi.count(0), tipi.count(1))
    R = np.array([1, 0, 0, 0, 0, 0, 1]); cat = np.array([5, 0, 5]); bnd = np.array([0, -1, 0])
    assert pp.scelta([0, 1, 2], 2, R, cat, bnd, np.array([0, 2, 1])) == {1: 0, 0: 2}
    assert pp.scelta([0, 2], 2, R, cat, bnd, np.array([0, 2, 1])) == {0: 2, 2: 2}


def t11_determinismo():
    B = pp.Basi(); h1, par = pp.costruisci(dict(pp.celle()["G2_base"]), 0, B, os.environ["PREP_VERI"])
    m = json.load(open(os.path.join(QUI, "istanza_esempio", CE, "r000.json")))
    h = {k: pp.sha_arr(v) for k, v in h1.items()}; assert h == m["componenti"] and pp.hash_varianti(h, par) == m["hash_variante"]


def t12_utilita_omofili_con_esito():
    I = ns.istanza(CE, 0); e = np.full(8000, -1); e[:800] = np.arange(800) % 40
    s = veri.quota(I, e); cat = I["cat"]; i = 5; l = e[i]
    assert abs(s[i, l] - (((e == l) & (cat == cat[i])).sum() - 1 + 1) / ((e == l).sum() - 1 + 1)) < 1e-12
    j = 900; assert abs(s[j, 3] - (((e == 3) & (cat == cat[j])).sum() + 1) / ((e == 3).sum() + 1)) < 1e-12
    u0, u1 = veri.utilita(I), veri.utilita(I, e); om = ns._vero(CE, 0)["om"]
    assert np.array_equal(u0[~om], u1[~om]) and not np.array_equal(u0[om], u1[om])


def t13_D1_stessa_dimensione_di_C():  # |C_i| di B6 = |C_i| di B5 (DD-7 (a)) in tutte le celle, anche G2_m0 (regola m1)
    for cella, att5, att6 in ((CE, 15, 15), ("PROVVISORIO_G2_K3", 15, 15), ("PROVVISORIO_G2_K10", 15, 15), ("PROVVISORIO_G2_m1_0", 10, 10),
                              ("PROVVISORIO_G2_mL", 40, 40), ("PROVVISORIO_G2_m0", 5, 5)):  # m1: |C| di B6 = max(K, m′ + m)
        I = ns.istanza(cella, 0); p = I["par"]; uh = ns._vero(cella, 0)["uh"]; pm = I["perm4"].astype(int)
        K = I["placebo"][0][:, :p["K"]].astype(int)
        n5 = ns._considerati(p, uh, pm, None).sum(1); n6 = ns._considerati(p, uh, pm, K).sum(1)
        assert (n5 == att5).all() and (n6 == att6).all(), (cella, set(n5), set(n6))


def t14_D2_contratto():
    I = ns.istanza(CE, 2); P = [I["placebo"][g][:, :5].astype(int) for g in range(3)]; A = I["spareggio"][:, :5].astype(int)
    c = B6(CE, 2, "B5"); c.lista(); c.lista()  # la stessa chiamata ripetuta è ammessa (stessa risposta)
    deve_fallire(lambda: B6(CE, 2, "B5").lista(A))  # B5 senza proposte
    deve_fallire(lambda: B6(CE, 2, "B2").lista())
    c = B6(CE, 2, "B6"); deve_fallire(lambda: c.risposte(2, A)); c.risposte(1, A); deve_fallire(lambda: c.risposte(1, P[0]))
    deve_fallire(lambda: c.lista(A))  # m2: la lista viene dopo il giro 2
    c.risposte(2, A); c.lista(A); deve_fallire(lambda: c.lista(P[2]))  # una sola lista per corsa
    D = A.copy(); D[7, 1] = D[7, 0]; deve_fallire(lambda: B6(CE, 2, "B6").risposte(1, D), ValueError)  # m2: lotti ripetuti
    deve_fallire(lambda: B6(CE, 2, "B6-placebo").risposte(1, A))  # placebo: solo le proposte del flusso [5]
    u = B6(CE, 2, "B6-U"); u.risposte(1, A); deve_fallire(lambda: u.risposte(2, P[1]))  # B6-U: proposte uguali nei giri
    assert "delta" not in ns.Corsa.lista.__code__.co_varnames and "gamma" not in ns.Corsa.lista.__code__.co_varnames


def t15_D2_registro_e_rigioco():
    d = registro_nuovo("t15"); I = ns.istanza(CE, 0); A = I["spareggio"][:, :5].astype(int)
    l = B6(CE, 0, "B5").lista(); g = giri(CE, 0, "B6", [A, A, A]); P = [I["placebo"][j][:, :5].astype(int) for j in range(3)]
    giri(CE, 0, "B6-placebo", P); giri(CE, 0, "B6-U", [A, A, A]); B6(CE, 0, "B4-0").lista()
    k = B6(CE, 0, "B4-R"); k.lista(); v1 = k.veto(2, 11)
    if not v1.any(): k.ammetti(2, 11)
    v2 = k.veto(2, 12); del k; chiudi()
    o = rigioca(f"""
c = ns.Corsa({CE!r}, 0, 'B5'); np.save('{d}/_l.npy', c.lista())
A = c.ist['spareggio'][:, :5].astype(int); b = ns.Corsa({CE!r}, 0, 'B6')
for n, x in (('a1', b.risposte(1, A)), ('a2', b.risposte(2, A)), ('lb', b.lista(A))): np.save('{d}/_' + n + '.npy', x)
k = ns.Corsa({CE!r}, 0, 'B4-R'); k.lista(); v1 = k.veto(2, 11)
if not v1.any(): k.ammetti(2, 11)
np.save('{d}/_v2.npy', k.veto(2, 12))
try: ns.Corsa({CE!r}, 0, 'B4-R'); print('SECONDA_CORSA_ACCETTATA')
except PermissionError: print('seconda_corsa_rifiutata')
try: k.veto(5, 99); print('NON_REGISTRATA_ACCETTATA')
except PermissionError: print('rifiutata')
try: ns.Corsa({CE!r}, 0, 'B5', ({int(I["dev"][3])}, 'tronca3')); print('DEVIATA_ACCETTATA')
except PermissionError: print('deviata_rifiutata')
print('veri' in sys.modules)""", d)
    assert o == ["seconda_corsa_rifiutata", "rifiutata", "deviata_rifiutata", "False"], o
    for n, x in (("_l", l), ("_a1", g[0]), ("_a2", g[1]), ("_lb", g[2]), ("_v2", v2)): assert np.array_equal(np.load(f"{d}/{n}.npy"), x), n
    for f in glob.glob(f"{d}/_*.npy"): os.remove(f)
    for ag in ("B4", "B5", "B6"): assert pp_controlla(os.path.join(d, ag), [CE], 1) == [], (ag, pp_controlla(os.path.join(d, ag), [CE], 1))


def pp_controlla(d, celle=(CE,), R=1):
    import controlla_registro; return controlla_registro.controlla(d, list(celle), R)


def t22_C1_manomissioni():  # più Corse visibili; ammetti registrate; membri forzati, righe e blob depositati rilevati
    d = registro_nuovo("t22"); I = ns.istanza(CE, 1)
    B6(CE, 1, "B5").lista(); B6(CE, 1, "B5").lista(); chiudi()  # due Corse sulla stessa replica: due blocchi
    assert any("2 Corse" in x for x in pp_controlla(os.path.join(d, "B5"), [CE], 2))
    k = B6(CE, 1, "B4-0"); k.lista(); om = ns._vero(CE, 1)["om"]; a, b, c = [int(x) for x in np.flatnonzero(~om)[:3]]
    k.veto(4, a); k.ammetti(4, a); k._membri[4] = [a, b]; k.veto(4, c); del k; chiudi()  # membri forzati (manomissione)
    assert any("non ricostruibili" in x for x in pp_controlla(os.path.join(d, "B4"), [CE], 2))
    open(os.path.join(d, "B5", "_blob", "deposito.npz"), "wb").write(b"x")
    assert any("estraneo" in x or "non citato" in x for x in pp_controlla(os.path.join(d, "B5"), [CE], 2))
    f = os.path.join(d, "B5", CE, "B5", "r001.reg.gz"); t = gzip.open(f, "rt").read().replace('"f":"lista"', '"f":"lista","x":1', 1)
    open(f, "wb").write(gzip.compress(t.encode())); deve_fallire(lambda: ns._leggi_blocchi(f))  # riga alterata: catena rotta
    ns._AMB["PREP_AGENTE"] = "B5"
    try: deve_fallire(lambda: B6(CE, 1, "B6"))  # un agente non apre Corse di altri
    finally: ns._AMB["PREP_AGENTE"] = None
    rec = []; k = B6(CE, 1, "B4-R"); k.lista(); k.veto(3, a); k.ammetti(3, a); rec = k._righe; assert [x["f"] for x in rec][-1] == "a"


def t23_B6_piccole_con_registro():  # segnalazione di B6: risposte (N,K) piccole registrate e rigiocate con forma e tipo
    d = registro_nuovo("t23"); att = {}
    for nome in (CP, CQ):
        for r in range(3):
            P = [ns.istanza(nome, r)["placebo"][g][:, :5].astype(int) for g in range(3)]
            for v in ("B6", "B6-placebo"): att[(nome, r, v)] = giri(nome, r, v, P)
            att[(nome, r, "B6-U")] = giri(nome, r, "B6-U", [P[0], P[0], P[0]])
    chiudi()
    codice = "import pickle\nout = {}\n"
    for nome, r, v in att: codice += f"P = [ns.istanza({nome!r}, {r})['placebo'][g][:, :5].astype(int) for g in range(3)]\nP = [P[0]] * 3 if {v!r} == 'B6-U' else P\nc = ns.Corsa({nome!r}, {r}, {v!r}); out[({nome!r}, {r}, {v!r})] = (c.risposte(1, P[0]), c.risposte(2, P[1]), c.lista(P[2]))\n"
    codice += f"pickle.dump(out, open('{d}/_out.pkl', 'wb')); print('ok')"
    assert rigioca(codice, d) == ["ok"]
    import pickle; out = pickle.load(open(f"{d}/_out.pkl", "rb")); os.remove(f"{d}/_out.pkl")
    for k, x in att.items():
        for a, b in zip(x, out[k]): assert a.shape == b.shape and a.dtype == b.dtype and np.array_equal(a, b), k
    assert pp_controlla(os.path.join(d, "B6"), [CP, CQ], 3) == [], pp_controlla(os.path.join(d, "B6"), [CP, CQ], 3)


def t16_D3_costo_veto():
    c = B6(CE, 0, "B4-0"); c.lista(); s = ns._vero(CE, 0); om = s["om"]
    mem = [int(x) for x in np.flatnonzero(~om)[:200]]; n = 0
    for x in mem[:20]:  # 20 membri senza veti reciproci non servono: forziamo l'ingresso registrando il veto
        if not c.veto(9, x).any(): c.ammetti(9, x); n += 1
    t = time.perf_counter(); k = 0
    for x in mem[20:200]: c.veto(9, x); k += 1
    dt = (time.perf_counter() - t) / k; esito["costo_veto_ms"] = round(dt * 1e3, 4); esito["membri_nel_lotto"] = n
    assert dt < 2e-4, dt


def t17_D5_ingressi():
    rel = "A3_fattibilita/tabelle/A3_ingresso_metodi.csv"; vero = pp.INGRESSI[rel]; pp._OK.discard(rel); pp.INGRESSI[rel] = "0" * 64
    try: deve_fallire(lambda: pp.ingresso(rel), SystemExit)
    finally: pp.INGRESSI[rel] = vero
    assert pp.ingresso(rel)
    deve_fallire(lambda: pp.ingresso("A3_fattibilita/REPORT.md"), SystemExit)  # non dichiarato


def t18_D6_hash_per_variante():
    b = json.load(open(os.path.join(QUI, "istanza_esempio", CE, "r000.json"))); C = pp.celle()
    for k in ("G2_K3", "G2_K10", "G2_m1_0", "G2_m0", "G2_mL", "G2_spintaA0.3", "G2_spintaB1.0"):
        m = json.load(open(os.path.join(QUI, "istanza_esempio", "PROVVISORIO_" + k, "r000.json")))
        assert m["componenti"] == b["componenti"]  # stessi componenti: senza par il conto direbbe "non cambia"
        for v in pp.USA_C:
            per_hash = m["hash_variante"][v] != b["hash_variante"][v]; per_campi = any(C[k][f] != C["G2_base"][f] for f in pp.USA[v])
            assert per_hash == per_campi, (k, v, per_hash, per_campi)
    assert m["hash_variante"]["B6"] != b["hash_variante"]["B6"] and m["hash_variante"]["B5"] == b["hash_variante"]["B5"]


def t19_D7_popolazioni_scenario():
    f = os.path.join(pp.POP, "richiedenti_base.csv.gz")
    if not os.path.exists(f): raise FileNotFoundError("eseguire prima `prepara.py scenario base`")
    a = gzip.open(f).read(); b = gzip.open(pp.ingresso(pp.RICH)).read(); assert a == b  # genera + arrotondamento = file congelato
    for p in ("S5_conviventi", "S9_q05"):
        t = pp.popolazione(p); assert len(t) > 300000 and list(t.columns)[:5] == ["id", "origine", "nil", "categoria", "isee_14_16"]


def t25_R1_R2():  # R1: scambio di membri a pari numero; R2: completezza, file in più, cartella vuota, ambiente letto all'import
    d = registro_nuovo("t25"); k = B6(CE, 2, "B4-0"); k.lista(); om = ns._vero(CE, 2)["om"]; a, b, c, x = [int(z) for z in np.flatnonzero(~om)[:4]]
    for n in (a, b):
        if k.veto(6, n).any(): raise AssertionError("caso di prova: veto inatteso")
        k.ammetti(6, n)
    vero = list(k._membri[6]); k._membri[6] = [a, x]; k.veto(6, c); k._membri[6] = vero  # scambio a pari numero (manomissione)
    del k; chiudi(); B6(CE, 2, "B4-R").lista(); chiudi()
    pr = controlla_r(d, "B4", [CE], 3); assert any("non ricostruibili" in z for z in pr), pr
    vuota = os.path.join(d, "B1"); os.makedirs(vuota); assert any("mancante" in z for z in controlla_r(d, "B1", [CE], 1))
    B6(CE, 2, "B5").lista(); B6(CE, 0, "B5").lista(); B6(CE, 1, "B5").lista(); chiudi(); assert controlla_r(d, "B5", [CE], 3) == []
    open(os.path.join(d, "B5", "appunti.txt"), "w").write("x"); assert any("non atteso" in z for z in controlla_r(d, "B5", [CE], 3))
    os.remove(os.path.join(d, "B5", "appunti.txt")); B6("PROVVISORIO_G2_K3", 0, "B5").lista(); chiudi()
    assert any("non atteso" in z and "G2_K3" in z for z in controlla_r(d, "B5", [CE], 3))  # cella fuori dall'elenco atteso
    os.environ["PREP_REGISTRA"] = "tutte"; assert ns._AMB["PREP_REGISTRA"] != "tutte"; del os.environ["PREP_REGISTRA"]
    s = subprocess.run(["bash", os.path.join(QUI, "rigioco_pulito.sh"), "HEAD", "/x", "/y", "B5", "env; pwd", "esperimenti/preparatore/nuclei_sim.py"],
                       env=dict(os.environ, PREP_VERI="/segreto"), capture_output=True, text=True)
    assert s.returncode == 0 and "PREP_VERI" not in s.stdout and "PREP_AGENTE=B5" in s.stdout, s.stdout + s.stderr
    shutil.rmtree(s.stdout.strip().split("cartella del rigioco: ")[-1])


def controlla_r(d, ag, celle, R):
    import controlla_registro; return controlla_registro.controlla(os.path.join(d, ag), celle, R)


def t26_m5_riserve_richiedenti_a_mano():  # caso costruito a mano: il minimo di livello 0 vincola
    cat = np.array([1] * 4 + [5] * 6); bnd = np.zeros(10, int); T = np.ones(10, bool)
    ci = np.array([1] + [5] * 19); bi = np.zeros(20, int)
    assert np.allclose(pp.vettore_riserve(cat, bnd, T, "richiedenti", ci, bi), [0, 0.2, 0, 0, 0, 0, 0.8])
    ci = np.array([1] * 10 + [5] * 10); assert np.allclose(pp.vettore_riserve(cat, bnd, T, "richiedenti", ci, bi), [0, 0.5, 0, 0, 0, 0, 0.5])


def t27_A1_secondo_tempo():  # criteri 2-4 da A1 (secondo tempo): x_ricalcolato per bacino; coerente con criteri_2_4.csv; nessun "4_arrivi"
    c = pd.read_csv(pp.ingresso(pp.A1_CRITERI)).set_index("id")
    for pool, n in (("principale", 345), ("F3_senza_AdP", 313), ("F4_senza_riuso", 215), ("F5_con_GFU", 395)):
        x = pp.percentili(pool); assert len(x) == n and list(x.columns) == ["2", "3", "4"] and x.notna().all().all() and ((x >= 0) & (x <= 1)).all().all()
    x = pp.percentili("principale"); I = ns.istanza(CE, 0); l = list(I["lotto_id"])
    assert np.array_equal(I["x3"], c.loc[l, "x3_servizi"].values) and np.array_equal(I["x2"], c.loc[l, "x2_verde"].values) and np.array_equal(I["x4"], c.loc[l, "x4_densita"].values)
    t = pd.read_csv(pp.ingresso("A2_accessibilita/tabelle/lotti_ordine.csv")); assert set(x.index) == set(t.id[t.in_bacino])
    assert c.t_medio_servizi.rank().corr(c.x3_servizi.rank()) < -0.99  # invertito: più tempo, x3 più basso


def t24_C2_cache_popolazioni():  # le ancore si controllano prima di scrivere in cache e a ogni lettura; SHA-256 registrato
    assert set(pp.POPOLAZIONI) >= {"S5_conviventi", "S9_q05"}
    deve_fallire(lambda: pp.controlla_ancore("S9_q05"), SystemExit)  # S9 ha ancore diverse dalla base
    vero = dict(pp.POPOLAZIONI["S5_conviventi"]); pp.POPOLAZIONI["S5_conviventi"]["richiedenti"] = "0" * 64
    try: deve_fallire(lambda: pp.popolazione("S5_conviventi"), SystemExit)
    finally: pp.POPOLAZIONI["S5_conviventi"] = vero
    tmp = os.path.join(REG0, "t24_pop"); shutil.rmtree(tmp, ignore_errors=True); pop0, tb0, reg0 = pp.POP, set(pp.TBAR_BASE), dict(pp.POPOLAZIONI)
    pp.POP = tmp; pp.TBAR_BASE.add("S9_q05"); pp.POPOLAZIONI.pop("S9_q05")
    try:
        deve_fallire(lambda: pp.genera_scenario("S9_q05"), SystemExit)  # (≈ 3 min) arresto prima di rinominare
        assert not os.path.exists(os.path.join(tmp, "richiedenti_S9_q05.csv.gz")) and "S9_q05" not in pp.POPOLAZIONI
    finally:
        pp.POP = pop0; pp.TBAR_BASE.clear(); pp.TBAR_BASE.update(tb0); pp.POPOLAZIONI.clear(); pp.POPOLAZIONI.update(reg0)
        json.dump(reg0, open(os.path.join(QUI, "tabelle", "popolazioni_sha256.json"), "w"), indent=1, sort_keys=True)


def t20_minori():
    assert json.load(open(os.path.join(os.environ["PREP_VERI"], "MANIFEST.json")))["seme_vero"] is False  # M8
    B = pp.Basi(); L = B.lotti; zero = set(L[(L.k == 2) & (L.cap_scen_far1 == 0)].id)
    x = B.X("F5_con_GFU"); assert len(zero & set(x.index)) > 0  # nel bacino di A1 ci sono, ...
    for r in range(3):
        comp, _ = pp.costruisci(dict(pp.celle()["G2_lotti_F5_con_GFU"]), r, B, os.environ["PREP_VERI"])
        assert not (set(comp["lotti_cap"]["lotto_id"]) & zero)  # ... ma non entrano nelle istanze (M7)
    w = np.array([[-1.0, -2, 0, 0, 0], [0.2, 0.3, 0.5, 0, 0]]); assert np.allclose(ns._proietta(w), pp.a4.proietta(w))  # M6


def t21_aggiunte_coordinatore():  # celle ris_senza_C e spinte nel reddito (R = 500), netto_eq nei veri, fuori_milano nell'istanza
    C = pp.celle()
    for k in ("G1_ris_senza_C", "G2_ris_senza_C", "G1_S5_ris_senza_C", "G2_S5_ris_senza_C"): assert C[k]["R"] == 500 and C[k]["riserve"] == "senza_C"
    for p in ("S9_q05", "S9_q09", "S10_s0", "S10_s1"):
        for s in ("spintaA0.1", "spintaA0.3", "spintaB0.5", "spintaB1.0"): assert C[f"G2_{p}_{s}"]["R"] == 500 and C[f"G2_{p}_{s}"]["pop"] == p
    d = pp.conto(); x = d[d.cella.str.contains("spinta") & (d.cambia_input == 1)]; assert set(x.variante) == {"B6"}, set(x.variante)
    I = ns.istanza(CE, 0); V = veri.param(I); t = pd.read_csv(pp.ingresso(pp.RICH), low_memory=False)
    st = (t.origine == "studente").values; assert np.isnan(V["netto_eq"][st]).all() and (V["netto_eq"][~st] >= 0).all()
    o = pd.read_csv(pp.ingresso("_cache/A2_accessibilita/out/nuclei_ordine.csv.gz"))
    assert np.array_equal(I["fuori_milano"], o.tutte_fuori_milano.astype(str).eq("True").values[I["riga"]]) and I["fuori_milano"].any()
    a = pd.read_csv(pp.ingresso("A2_accessibilita/tabelle/accesso_fermate.csv")).set_index("id").accesso_s  # Dennis 1/12
    assert np.array_equal(I["accesso_fermata_s"], a.loc[list(I["lotto_id"])].values)
    cat, bnd = t.categoria.map({k: i for i, k in enumerate(pp.CAT)}).values, pp.banda(t); T = pp.in_tstar(t, "b")  # riserve "richiedenti"
    v = pp.vettore_riserve(cat, bnd, T, "richiedenti", I["cat"], I["banda"]); q = np.bincount(pp.voce(I["cat"], I["banda"]), minlength=7) / 8000
    pT = pp.vettore_riserve(cat, bnd, T, "proporzionali"); assert abs(v.sum() - 1) < 1e-12 and np.allclose(v[:6], np.maximum(q[:6], np.r_[0.5 * pT[:5], 0]))
    comp, _ = pp.costruisci(dict(pp.celle()["G2_tbar_raggiungibili"]), 0, pp.Basi(), os.environ["PREP_VERI"])  # t̄ con i non raggiungibili esclusi
    T = np.load(pp.ingresso("_cache/A2_accessibilita/out/tbar_na_escluso.npy"), mmap_mode="r"); B = pp.Basi()
    assert np.array_equal(comp["tbar"]["tbar"], np.asarray(T[np.ix_(comp["nuclei"]["riga"], B.lotti.set_index("id").index.get_indexer(comp["lotti_cap"]["lotto_id"]))], np.float32))
    assert not np.array_equal(comp["tbar"]["tbar"], ns.istanza(CE, 0)["tbar"])
    assert pp.celle()["G1_tbar_raggiungibili"]["tbar_var"] == "na_escluso" and "G2_ris_proporzionali_richiedenti" in pp.celle() and "G2_ris_votate" not in pp.celle()


for f in [t01_hamilton_capacita, t02_riserve, t04_flussi_appaiati, t05_parita, t06_ricostruzione_g2,
          t07_nessuno_stato_esposto, t08_deviazioni_solo_dev, t09_veto_e_ammetti, t10_istanze_piccole_B5, t11_determinismo,
          t12_utilita_omofili_con_esito, t13_D1_stessa_dimensione_di_C, t14_D2_contratto, t15_D2_registro_e_rigioco, t16_D3_costo_veto,
          t17_D5_ingressi, t18_D6_hash_per_variante, t19_D7_popolazioni_scenario, t20_minori, t21_aggiunte_coordinatore,
          t22_C1_manomissioni, t23_B6_piccole_con_registro, t25_R1_R2, t26_m5_riserve_richiedenti_a_mano, t27_A1_secondo_tempo, t24_C2_cache_popolazioni]:
    test(f)
os.makedirs(os.path.join(QUI, "tabelle"), exist_ok=True); json.dump(esito, open(os.path.join(QUI, "tabelle", "test_esito.json"), "w"), indent=1)
sys.exit(0 if all(v == "passa" for k, v in esito.items() if k.startswith("t")) else 1)
