"""Test di B4 (congiunta §4.5 p.2 e p.3, più invarianti del §5.1). Uso, con i veri (finti) nell'ambiente: python3 -I test_metodo.py
Rigioco (§5.2 p.6 a): PROVVISORIO_G2_base r=1 (non toccata dagli altri test) con i veri in questo processo, poi `metodo.py --rigioco`
in un processo separato senza i veri, sullo stesso registro; si confrontano i sigilli.
Istanze: PROVVISORIO_piccole (20 repliche, L=5, N=30, q=1), PROVVISORIO_piccole_q (20 repliche, N=60, Q=20, riserve) e PROVVISORIO_G2_base r=0 (40 x 8.000). Veri finti, seme 12345."""
import os, subprocess, sys, tempfile
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import metodo as m
ns = m.ns
PIC, PICQ, G2 = "PROVVISORIO_piccole", "PROVVISORIO_piccole_q", "PROVVISORIO_G2_base"


class Spia(ns.Corsa):  # registra le chiamate al simulatore: ("veto", lotto, entrante, vietato) e ("ammetti", lotto, nucleo)
    def __init__(self, *a, **k): super().__init__(*a, **k); self.log = []
    def veto(self, l, i): v = super().veto(l, i); self.log.append(("veto", int(l), int(i), bool(v.any()))); return v
    def ammetti(self, l, i): super().ammetti(l, i); self.log.append(("ammetti", int(l), int(i)))


def capacita_riserve(ist, li, lotto, tipo, var):  # §4.5 p.2
    q, R, cat, banda = ist["q"], ist["R"], ist["cat"], ist["banda"]; a = lotto >= 0
    assert ((lotto >= 0) == (tipo >= 0)).all()
    assert (np.bincount(lotto[a], minlength=len(q)) <= q).all(), "capacità superata"
    assert all(lotto[i] in li[i] for i in np.flatnonzero(a)), "lotto fuori dalla lista"
    if var == "B4-0": assert set(np.unique(tipo)) <= {-1, 2}; return
    for l in range(len(q)):
        s = lotto == l
        assert (cat[s & (tipo == 0)] < 5).all() and (np.bincount(cat[s & (tipo == 0)], minlength=6)[:5] <= R[l, :5]).all()
        assert (banda[s & (tipo == 1)] == 1).all() and (s & (tipo == 1)).sum() <= R[l, 5]


def veti_rispettati(lotto, log, reg):
    """Ogni ingresso segue subito un veto() senza veti sullo stesso (lotto, nucleo); gli ingressi sono gli assegnati;
    le righe 'veto' del registro sono le chiamate vietate dei giri, con un membro che sta in quel lotto."""
    amm = [(x[1], x[2]) for x in log if x[0] == "ammetti"]
    assert sorted(amm) == sorted((int(lotto[i]), i) for i in np.flatnonzero(lotto >= 0)) and len({i for _, i in amm}) == len(amm)
    for k, x in enumerate(log):
        if x[0] == "ammetti": assert log[k - 1] == ("veto", x[1], x[2], False)
    vet = [x for x in reg if x[2] == "veto"]
    assert sum(x[0] == "veto" and x[3] for x in log) == len(vet)
    assert all(lotto[mb] == l and mb != i for i, l, _, mb in vet)


def dev_stabili(li, lotto, reg):
    for i, l, ev, mb in reg:
        if ev != "dev_stabile": continue
        k = list(li[i]); assert l in k and (lotto[i] < 0 or k.index(l) < k.index(lotto[i])) and mb == -1


def b4_0_completo(ist, li, lotto, reg):
    """B4-0: un lotto più in alto in lista con posto libero a fine procedura aveva posto anche al turno del nucleo,
    quindi deve esserci un veto registrato su quella coppia."""
    pieni = np.bincount(lotto[lotto >= 0], minlength=len(ist["q"])) >= ist["q"]; vet = {(i, l) for i, l, ev, _ in reg if ev == "veto"}
    for i in range(len(lotto)):
        for l in li[i]:
            if l < 0 or l == lotto[i]: break
            assert pieni[l] or (i, l) in vet, (i, l)


def deviazioni(r=0):  # D12 f: 20 nuclei × 3 deviazioni per variante; lotti coerenti con la lista deviata
    _, rg, dv, _, _, nc = m.replica(G2, r, ["B4-0"])
    assert len(rg) == 1 and nc[0][3] == (rg[0].evento == "veto").sum() and nc[0][5] == (rg[0].evento == "dev_stabile").sum()  # cella principale; li = ns.Corsa(G2, r, "B4-0").lista()
    assert len(dv) == 60
    for _, _, _, i, d, l in dv:
        if d == "tronca3": assert l == -1 or l in li[i][:3]
        else: assert l == -1 or l in li[i]
    assert dv == m.replica(G2, r, ["B4-0"])[2], "deviazioni non riproducibili"


def riproducibile():  # §4.5 p.3: stessi file e stesso SIGILLO.txt (tranne tempi.csv, che cambia per costruzione)
    with tempfile.TemporaryDirectory() as a, tempfile.TemporaryDirectory() as b:
        m.main(PIC, 0, 3, a); m.main(PIC, 0, 3, b)
        sa, sb = ([x for x in open(os.path.join(d, "SIGILLO.txt")) if not x.endswith("tempi.csv\n")] for d in (a, b))
        assert sa == sb and sum(x.startswith("replica ") for x in sa) == 6 and len(sa) == 10
        import pandas as pd  # cella non principale: registro vuoto, conteggi per replica
        assert len(pd.read_csv(os.path.join(a, "b4_registro.csv.gz"))) == 0 and len(pd.read_csv(os.path.join(a, "b4_conteggi.csv"))) == 6


def rigioco(r=1):
    """Sigillo con i veri (qui) = sigillo rigiocato senza i veri (processo separato): hash per replica, esito, registro, conteggi."""
    with tempfile.TemporaryDirectory() as a, tempfile.TemporaryDirectory() as b:
        m.main(G2, r, r + 1, a, rigioco=True)  # le Corse si chiudono (blocchi del registro scritti) all'uscita da main
        amb = {k: v for k, v in os.environ.items() if "VERI" not in k}  # senza i veri
        subprocess.run([sys.executable, "-I", os.path.join(os.path.dirname(os.path.abspath(__file__)), "metodo.py"), G2, str(r), str(r + 1), b,
                        "--rigioco"], env=amb, check=True)
        sa, sb = ([x for x in open(os.path.join(d, "SIGILLO.txt")) if not x.endswith("tempi.csv\n")] for d in (a, b))
        assert sa == sb and sum(x.startswith("replica ") for x in sa) == 2, "il rigioco non riproduce il sigillo"


if __name__ == "__main__":
    n = 0
    for cella, rr, ordine in ((PIC, range(20), None), (PICQ, range(20), None), (PICQ, range(20), "aperti_prima"), (G2, [0], None)):
        for r in rr:
            for var in ("B4-R", "B4-0"):
                c, c2 = Spia(cella, r, var), ns.Corsa(cella, r, var)
                if ordine: c.ist["par"]["ordine"] = c2.ist["par"]["ordine"] = ordine  # ramo `aperti_prima` sulle istanze con riserve
                lotto, tipo, _ = m.esegui(c, var)
                lotto2, tipo2, reg = m.esegui(c2, var, registro=True)
                assert (lotto == lotto2).all() and (tipo == tipo2).all()
                li = ns.Corsa(cella, r, var).lista()
                capacita_riserve(c.ist, li, lotto, tipo, var); veti_rispettati(lotto, c.log, reg); dev_stabili(li, lotto, reg)
                if var == "B4-0": b4_0_completo(c.ist, li, lotto, reg)
                n += 1
    print(f"capacità, riserve, veti, registro: {n} esecuzioni OK")
    deviazioni(); print("deviazioni: OK")
    riproducibile(); print("riproducibilità: OK")
    rigioco(); print("rigioco senza i veri, processo separato: OK")
