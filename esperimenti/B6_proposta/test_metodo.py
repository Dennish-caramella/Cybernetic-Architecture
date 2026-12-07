"""Test di B6 (congiunta §4.5 punti 1–4 per B6; appaiamento §5.5; parità, Deviazioni 29/11 p.3 e 1-bis (e); a4.py invariato; rigioco).
Uso: con i veri finti e le istanze di esempio impostati come in INTERFACCIA §5: python3 -I test_metodo.py   (seme finto)"""
import hashlib, os, sys, tempfile
import numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
# Prima dell'import: il simulatore 1-quater legge PREP_REGISTRO e PREP_AGENTE una sola volta all'import. Registro nuovo a ogni esecuzione.
os.environ["PREP_REGISTRO"] = tempfile.mkdtemp(); os.environ["PREP_AGENTE"] = "B6"
import metodo as M  # noqa: E402
ns, a4 = M.ns, M.a4
PIC, PICQ, G2 = "PROVVISORIO_piccole", "PROVVISORIO_piccole_q", "PROVVISORIO_G2_base"
VAR = ("B6", "B6-placebo", "B6-U")


def controlla(e, ap):  # §4.5 p.2 capacità e riserve; p.1 J = 0 sulle liste inviate (nessuna coppia bloccante per la funzione di scelta)
    ist, lo, ti, li = e["ist"], e["lotto"], e["tipo"], e["liste"]
    assert ((lo < 0) == (ti < 0)).all()
    for l in range(len(ist["q"])):
        m = lo == l; R = ist["R"][l]
        assert m.sum() <= ist["q"][l]
        assert (m & (ti == 0) & ~np.isin(ist["cat"], range(5))).sum() == 0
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


def t_da_riferimento():  # DA == riferimento del preparatore (§4.5 p.4), 20 + 20 istanze, entrambi gli ordini delle riserve
    for cella in (PIC, PICQ):
        z = np.load(os.path.join(os.environ["PREP_ISTANZE"], cella, "da_atteso.npz"))
        for r in range(20):
            ist = ns.istanza(cella, r); li = z[f"r{r:03d}_liste"]
            for ap, suf in ((False, ""), (True, "_aperti_prima")):
                lo, ti = M.da(li, ist, ap)
                assert np.array_equal(lo, z[f"r{r:03d}_lotto{suf}"]) and np.array_equal(ti, z[f"r{r:03d}_tipo{suf}"]), (cella, r, suf)
    assert ns.istanza(PICQ, 0)["R"][:, :6].sum() > 0  # le piccole_q hanno riserve non nulle


def t_proprieta():  # capacità, riserve, stabilità sulle liste: tre varianti, due ordini; celle con K, m′, m diversi
    for cella in (PIC, PICQ):  # B6 completo sulle piccole, con registro (difetto 1-bis corretto in 1-ter)
        for r in range(20):
            for v in VAR:
                e = M.esegui(cella, r, v); controlla(e, False)
                lo, ti = M.da(e["liste"], e["ist"], True); controlla(dict(e, lotto=lo, tipo=ti), True)
    for v in VAR:
        e = M.esegui(G2, 0, v); controlla(e, False)
        lo, ti = M.da(e["liste"], e["ist"], True); controlla(dict(e, lotto=lo, tipo=ti), True)
    for cella in ("PROVVISORIO_G2_K3", "PROVVISORIO_G2_K10", "PROVVISORIO_G2_m1_0", "PROVVISORIO_G2_m0", "PROVVISORIO_G2_mL"):
        e = M.esegui(cella, 0, "B6"); K = e["ist"]["par"]["K"]
        assert all(x[0].shape[1] == K for x in e["giri"]); controlla(e, False)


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


def t_appaiamento():  # stesse uniformi per B6, placebo, B6-U e spinte (§5.5): le risposte dipendono solo dalle proposte
    b, p = M.esegui(G2, 0, "B6"), M.esegui(G2, 0, "B6-placebo")
    K = b["giri"][0][0]; ev = np.arange(K.shape[0]) % 2 == 0
    mix = np.where(ev[:, None], K, p["giri"][0][0])  # proposte miste, lecite per B6-U (costanti nei giri)
    a = ns.Corsa(G2, 0, "B6-U").risposte(1, mix)
    assert np.array_equal(a[ev], b["giri"][0][1][ev]) and np.array_equal(a[~ev], p["giri"][0][1][~ev])
    for cella in ("PROVVISORIO_G2_spintaA0.3", "PROVVISORIO_G2_spintaB1.0"):  # stesse proposte e risposte; cambiano solo le liste
        s = M.esegui(cella, 0, "B6"); assert s["ist"]["hash"] == b["ist"]["hash"]
        assert all(np.array_equal(x[0], y[0]) and (x[1] is None or np.array_equal(x[1], y[1])) for x, y in zip(s["giri"], b["giri"]))
        cam = np.flatnonzero((s["liste"] != b["liste"]).any(1)); assert len(cam)
        if "spintaA" in cella:  # forma A: chi cambia ha in testa un lotto proposto
            K3 = s["giri"][2][0]; assert all(s["liste"][i, 0] in K3[i] for i in cam); assert len(cam) < 0.3 * len(s["lotto"])
        controlla(s, False)


def t_parita():
    for cella in (G2, "PROVVISORIO_G2_K3", "PROVVISORIO_G2_K10"):  # giro 1 == conteggio del preparatore; lotteria decisa dalla cella
        for v, k in (("B6", "B6"), ("B6-U", "B6U")):
            e = M.esegui(cella, 0, v); p = e["ist"]["par"]
            assert e["parita"][0][1] == p[f"parita_{k}"] and all(x[2] == (p[f"spareggio_{k}"] == "lotteria") for x in e["parita"]), (cella, v)
    N, L, K = 200, 8, 3; X = np.full((N, L, 5), 0.5); X[:, 0] = 0.1; P = np.zeros((N, L, 2))  # lotti 1–7 tutti pari
    sp = np.argsort(np.random.default_rng(0).random((N, L)), 1).argsort(1)  # chiave = rango
    lo, n0, lot = M.proponi(np.full((N, 5), 0.2), X, P, K, sp)
    assert n0 == N and lot and all(list(lo[i]) == [l for l in np.argsort(sp[i]) if l != 0][:K] for i in range(N))
    lo, n0, lot = M.proponi(np.full((N, 5), 0.2), X, P, K); assert n0 == N and not lot and (lo == [1, 2, 3]).all()


def t_deviazioni():  # la corsa base prima (contratto 1-bis §2.4); ogni deviazione cambia solo la riga del nucleo deviato
    ist = ns.istanza(G2, 0); i = int(ist["dev"][0]); b = M.esegui(G2, 0, "B6"); M.esegui(G2, 0, "B6-placebo")
    for v, d in (("B6", "tronca3"), ("B6", "scambia12"), ("B6-placebo", "tronca3"), ("B6", "rifiuta"), ("B6", "raddoppia")):
        e = M.esegui(G2, 0, v, (i, d)); controlla(e, False)
        if v == "B6" and d in ("tronca3", "scambia12"):
            assert not np.delete((e["liste"] != b["liste"]).any(1), i).any()
        if d == "rifiuta": assert not np.delete((e["giri"][0][1] != b["giri"][0][1]).any(1), i).any()


def t_rigioco():  # riesecuzione pulita (§5.2 p.6 a): processo separato SENZA i veri (ambiente minimo), dal registro, stessi hash
    import subprocess
    leggi = pd.read_csv  # G2 r = 2 non è usata dagli altri test: il blocco 0 del registro è questa corsa
    d1, d2 = tempfile.mkdtemp(), tempfile.mkdtemp(); M.main(G2, 2, 3, d1)  # r = 2 < 100: con le 120 deviate (B6 e placebo)
    assert len(leggi(os.path.join(d1, "deviazioni.csv.gz"))) == 120
    env = {k: os.environ[k] for k in ("PATH", "PREP_ISTANZE", "PREP_REGISTRO", "PREP_AGENTE", "TMPDIR") if k in os.environ}  # ambiente minimo
    subprocess.run([sys.executable, "-I", os.path.join(os.path.dirname(M.__file__), "metodo.py"), G2, "2", "3", d2, "--rigioco"], env=env, check=True)
    h1, h2 = ([x for x in open(os.path.join(d, "SIGILLO.txt")) if x.startswith("replica")] for d in (d1, d2))
    assert h1 == h2 and len(h1) == 3 and len(leggi(os.path.join(d2, "deviazioni.csv.gz"))) == 0
    for f in ("esito_sigillato.csv.gz", "proposte.csv.gz"):  # file identici byte per byte
        assert open(os.path.join(d1, f), "rb").read() == open(os.path.join(d2, f), "rb").read(), f


def t_uscita():  # proposte solo nelle 4 celle principali, risposta intera (1/0, −1 al giro 3); deviazioni escluse per brevità
    P0, R0 = M.PRINCIPALI, M.REDDITO; leggi = pd.read_csv; M.pd.read_csv = lambda f, **k: (lambda c: c[c.deviazione.isna()])(leggi(f, **k))
    try:
        for princ in ((), M.PRINCIPALI):
            M.PRINCIPALI = princ; d = tempfile.mkdtemp(); M.main(G2, 0, 1, d)
            assert os.path.exists(os.path.join(d, "esito_sigillato.csv.gz"))
            assert os.path.exists(os.path.join(d, "proposte.csv.gz")) == bool(princ)
        p = leggi(os.path.join(d, "proposte.csv.gz")); e = leggi(os.path.join(d, "esito_sigillato.csv.gz"))
        assert p.risposta.dtype.kind == "i" and set(p.risposta[p.giro < 3]) <= {0, 1} and (p.risposta[p.giro == 3] == -1).all()
        assert len(p) == 3 * 3 * 8000 * 5 and set(e.variante) == set(VAR)
        M.PRINCIPALI = (); M.REDDITO = ("G2_base",); d = tempfile.mkdtemp(); M.main(G2, 0, 1, d)  # celle di reddito: proposte solo di B6
        assert set(leggi(os.path.join(d, "proposte.csv.gz")).variante) == {"B6"}
        d = tempfile.mkdtemp(); M.main("PROVVISORIO_G2_spintaA0.3", 0, 1, d)  # solo B6, solo spinta
        assert sorted(os.listdir(d)) == ["SIGILLO.txt", "spinta.csv.gz", "tempi.csv"] and set(leggi(os.path.join(d, "tempi.csv")).variante) == {"B6"}
    finally:
        M.pd.read_csv = leggi; M.PRINCIPALI, M.REDDITO = P0, R0


if __name__ == "__main__":
    for n, f in list(globals().items()):
        if n.startswith("t_"): f(); print("ok", n)
