"""Test di B6 (congiunta §4.5 punti 1–3 per B6; appaiamento §5.5; parità, Deviazioni 29/11 p.3; a4.py invariato).
Uso: PREP_VERI=<veri> PREP_ISTANZE=<istanze> python3 -I test_metodo.py   (istanze di esempio, seme finto)"""
import hashlib, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import metodo as M
ns, a4 = M.ns, M.a4
PIC, G2 = "PROVVISORIO_piccole", "PROVVISORIO_G2_base"
VAR = ("B6", "B6-placebo", "B6-U")


def controlla(e, ap):  # §4.5 p.2 capacità e riserve; p.1 J = 0 sulle liste inviate (nessuna coppia bloccante per la funzione di scelta)
    ist, lo, ti, li = e["ist"], e["lotto"], e["tipo"], e["liste"]
    assert ((lo < 0) == (ti < 0)).all()
    for l in range(len(ist["q"])):
        m = lo == l; R = ist["R"][l]
        assert m.sum() <= ist["q"][l]
        assert ((m & (ti == 0)) & ~np.isin(ist["cat"], range(5))).sum() == 0
        for g in range(5): assert (m & (ti == 0) & (ist["cat"] == g)).sum() <= R[g]
        assert (m & (ti == 1)).sum() <= R[5] and (ist["banda"][m & (ti == 1)] == 1).all()
    for i in range(len(lo)):  # assegnato solo a un lotto della propria lista; nessun lotto preferito lo accetterebbe
        riga = [x for x in li[i] if x >= 0]
        assert lo[i] < 0 or lo[i] in riga
        for l in riga[:riga.index(lo[i])] if lo[i] >= 0 else riga:
            amm, _ = M.scegli(np.r_[np.flatnonzero(lo == l), i], l, ist, ap)
            assert i not in amm, (i, l)


def t_a4():
    assert hashlib.sha256(open(M.A4, "rb").read()).hexdigest() == M.A4_SHA and os.path.abspath(a4.__file__) == M.A4


def t_criteri():  # a4.criteri01 + lotti_x == nuclei_sim.criteri (INTERFACCIA §1.6)
    ist = ns.istanza(G2, 0); X, P = M.criteri(ist, 1.0); X2, P2, _ = ns.criteri(ist)
    assert np.array_equal(X, X2) and np.array_equal(P, P2)


def t_da_riferimento():  # la nostra accettazione differita == quella di riferimento del preparatore (§4.5 p.4, 20 istanze)
    z = np.load(os.path.join(os.environ["PREP_ISTANZE"], PIC, "da_atteso.npz"))
    for r in range(20):
        li = ns.lista(PIC, r); assert np.array_equal(li, z[f"r{r:03d}_liste"])
        lo, ti = M.da(li, ns.istanza(PIC, r), False)
        assert np.array_equal(lo, z[f"r{r:03d}_lotto"]) and np.array_equal(ti, z[f"r{r:03d}_tipo"]), r


def t_proprieta():  # capacità, riserve, stabilità sulle liste, nelle tre varianti e nei due ordini delle riserve
    for r in range(20):
        for v in VAR:
            e = M.esegui(PIC, r, v); controlla(e, False)
            lo, ti = M.da(e["liste"], e["ist"], True); controlla(dict(e, lotto=lo, tipo=ti), True)
    controlla(M.esegui(G2, 0, "B6"), False)


def t_determinismo():
    for v in VAR:
        a, b = M.esegui(G2, 1, v), M.esegui(G2, 1, v)
        assert M.sha_replica(a["lotto"], a["tipo"]) == M.sha_replica(b["lotto"], b["tipo"])
        assert all(np.array_equal(x[0], y[0]) for x, y in zip(a["giri"], b["giri"]))


def t_placebo_e_U():
    ist = ns.istanza(G2, 0); K = ist["par"]["K"]
    e = M.esegui(G2, 0, "B6-placebo")
    for g in range(3): assert np.array_equal(e["giri"][g][0], ist["placebo"][g][:, :K])
    u = M.esegui(G2, 0, "B6-U")  # pesi comuni, nessun aggiornamento: K(1) = K(2) = K(3)
    assert np.array_equal(u["giri"][0][0], u["giri"][1][0]) and np.array_equal(u["giri"][0][0], u["giri"][2][0])


def t_appaiamento():  # stesse uniformi per B6, placebo e spinte (§5.5): risposte e liste dipendono solo dalle proposte
    b, p = M.esegui(G2, 0, "B6"), M.esegui(G2, 0, "B6-placebo")
    for g in (1, 2):  # B6 rieseguito dopo il placebo: stesse risposte alle stesse proposte
        assert np.array_equal(ns.risposte(G2, 0, g, b["giri"][g - 1][0]), b["giri"][g - 1][1])
    K = b["giri"][0][0]; mix = np.where(np.arange(K.shape[0])[:, None] % 2 == 0, K, p["giri"][0][0])  # proposte miste
    a = ns.risposte(G2, 0, 1, mix); ev = np.arange(K.shape[0]) % 2 == 0
    assert np.array_equal(a[ev], b["giri"][0][1][ev]) and np.array_equal(a[~ev], p["giri"][0][1][~ev])
    z = M.esegui(G2, 0, "B6", gamma=0.0, delta=0.0); assert np.array_equal(z["lotto"], b["lotto"])  # γ = δ = 0 = cella principale
    s = M.esegui(G2, 0, "B6", gamma=0.3)  # spinta A: stesse proposte; le liste cambiano solo per chi ha l'uniforme < γ
    assert all(np.array_equal(x[0], y[0]) for x, y in zip(s["giri"], b["giri"]))
    cambiate = (s["liste"] != b["liste"]).any(1); u = ns._stato(G2, 0)["us"]
    assert not cambiate[u >= 0.3].any() and cambiate.any()
    controlla(s, False); controlla(M.esegui(G2, 0, "B6", delta=1.0), False)


def t_parita():
    for v, k in (("B6", "parita_B6"), ("B6-U", "parita_B6U")):  # giro 1 == conteggio pubblicato dal preparatore
        for r in range(3): e = M.esegui(G2, r, v); assert e["parita"][0][1] == e["ist"]["par"][k], (v, r)
    N, L, K = 200, 8, 3; X = np.full((N, L, 5), 0.5); X[:, 0] = 0.1; P = np.zeros((N, L, 2))  # 7 lotti pari: tutti in parità
    sp = np.argsort(np.random.default_rng(0).random((N, L)), 1).argsort(1)  # chiave = rango
    lo, n0, lot = M.proponi(np.full((N, 5), 0.2), X, P, K, sp)
    assert n0 == N and lot
    for i in range(N): assert list(lo[i]) == [l for l in np.argsort(sp[i]) if l != 0][:K]
    X[:N - 2, 1] = 0.9  # 2 nuclei in parità su 200 = 1%: non supera, spareggio all'indice
    lo, n0, lot = M.proponi(np.full((N, 5), 0.2), X, P, 1, sp); assert n0 == 2 and not lot and (lo[N - 2:, 0] == 1).all()


def t_deviazioni():
    ist = ns.istanza(G2, 0); i = int(ist["dev"][0]); b = M.esegui(G2, 0, "B6")
    for d in ("tronca3", "scambia12"):
        e = M.esegui(G2, 0, "B6", (i, d)); diff = (e["liste"] != b["liste"]).any(1)
        assert not diff[np.arange(len(diff)) != i].any(); controlla(e, False)
    e = M.esegui(G2, 0, "B6", (i, "rifiuta"))
    assert not (e["giri"][0][1] != b["giri"][0][1])[np.arange(len(b["lotto"])) != i].any()
    controlla(M.esegui(G2, 0, "B6", (i, "raddoppia")), False)


def t_uscita():  # proposte solo nelle 4 celle principali, risposta intera (1/0, −1 al giro 3); deviazioni escluse per brevità
    import tempfile, pandas as pd
    leggi = pd.read_csv; M.pd.read_csv = lambda f, **k: (lambda c: c[c.deviazione.isna()])(leggi(f, **k))
    try:
        for princ in (M.PRINCIPALI, ()):
            M.PRINCIPALI = princ; d = tempfile.mkdtemp(); M.main(G2, 0, 1, d)
            assert os.path.exists(os.path.join(d, "esito_sigillato.csv.gz"))
            assert os.path.exists(os.path.join(d, "proposte.csv.gz")) == bool(princ)
        M.PRINCIPALI = ("G1_base", "G2_base", "G1_S5_conviventi", "G2_S5_conviventi")
        d = tempfile.mkdtemp(); M.main(G2, 0, 1, d); p = leggi(os.path.join(d, "proposte.csv.gz"))
        assert p.risposta.dtype.kind == "i" and set(p.risposta[p.giro < 3]) <= {0, 1} and (p.risposta[p.giro == 3] == -1).all()
        assert len(p) == 3 * 3 * 8000 * 5
    finally:
        M.pd.read_csv = leggi


if __name__ == "__main__":
    for n, f in list(globals().items()):
        if n.startswith("t_"): f(); print("ok", n)
