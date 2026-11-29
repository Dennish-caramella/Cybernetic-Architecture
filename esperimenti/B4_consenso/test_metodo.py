"""Test di B4 (congiunta §4.5 p.2 e p.3, più invarianti del §5.1). Uso: PREP_VERI=... PREP_ISTANZE=... python3 -I test_metodo.py
Istanze: PROVVISORIO_piccole (20 repliche, L=5, N=30) e PROVVISORIO_G2_base r=0 (40 x 8.000). Veri finti, seme 12345."""
import os, sys, tempfile
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import metodo as m
ns = m.ns
PIC, G2 = "PROVVISORIO_piccole", "PROVVISORIO_G2_base"


def corsa(cella, r, var, registro=False):
    """Esegue B4 registrando ogni chiamata al simulatore dei veti: (tuple(membri), entrante, vietato).
    Senza registro le chiamate sono solo quelle dei giri; con registro si aggiungono quelle delle deviazioni stabili."""
    ist, li, chiamate, orig = ns.istanza(cella, r), ns.lista(cella, r), [], ns.veti
    def spia(c, rr, membri, entrante, segnali=None):
        v = orig(c, rr, membri, entrante, segnali); chiamate.append((tuple(membri), entrante, bool(v.any()))); return v
    ns.veti = spia
    try: lotto, tipo, reg, _ = m.esegui(cella, r, ist, var, li, registro=registro)
    finally: ns.veti = orig
    return ist, li, lotto, tipo, reg, chiamate


def capacita_riserve(ist, li, lotto, tipo, var):  # §4.5 p.2
    q, R, cat, banda = ist["q"], ist["R"], ist["cat"], ist["banda"]; a = lotto >= 0
    assert ((lotto >= 0) == (tipo >= 0)).all()
    assert (np.bincount(lotto[a], minlength=len(q)) <= q).all(), "capacità superata"
    assert all(lotto[i] in li[i] for i in np.flatnonzero(a)), "lotto fuori dalla lista"
    if var == "B4-0": assert set(np.unique(tipo)) <= {-1, 2}; return
    for l in range(len(q)):
        s = (lotto == l)
        assert (cat[s & (tipo == 0)] < 5).all() and (np.bincount(cat[s & (tipo == 0)], minlength=6)[:5] <= R[l, :5]).all()
        assert (banda[s & (tipo == 1)] == 1).all() and (s & (tipo == 1)).sum() <= R[l, 5]


def veti_rispettati(lotto, chiamate, reg):
    """Ogni assegnato è entrato con una sola chiamata non vietata; per ogni lotto gli ingressi formano una catena
    (membri presenti = ingressi precedenti); le righe 'veto' del registro sono le chiamate vietate."""
    ok = [(set(mb), e) for mb, e, v in chiamate if not v]
    ent = [e for _, e in ok]
    assert sorted(ent) == sorted(np.flatnonzero(lotto >= 0).tolist()), "ingressi e assegnati non coincidono"
    for l in np.unique(lotto[lotto >= 0]):
        catena = [(mb, e) for mb, e in ok if lotto[e] == l]; presenti = set()
        for mb, e in catena: assert mb == presenti, "ingresso con membri diversi da quelli presenti"; presenti.add(e)
        assert presenti == set(np.flatnonzero(lotto == l).tolist())
    assert sum(v for *_, v in chiamate) == sum(1 for x in reg if x[2] == "veto")


def dev_stabili(cella, r, li, lotto, reg):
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


def deviazioni_esatte(cella, r, nuclei):
    """La ripartenza dalla fotografia (H-B4-7) dà lo stesso lotto dell'esecuzione completa con l'input deviato."""
    ist, li = ns.istanza(cella, r), ns.lista(cella, r)
    for var in ("B4-R", "B4-0"):
        fot = m.esegui(cella, r, ist, var, li, foto=set(nuclei))[3]
        for i in nuclei:
            w = np.array(ist["w"], float); w[i] = ns.segnale_deviato(cella, r, i)
            for dli, sg in ((li, w), (ns.lista(cella, r, devia=(i, "tronca3")), None), (ns.lista(cella, r, devia=(i, "scambia12")), None)):
                pieno = m.esegui(cella, r, ist, var, dli, segnali=sg)[0][i]
                assert m.esegui(cella, r, ist, var, dli, segnali=sg, da=fot[i], ferma=i)[0][i] == pieno, (cella, r, var, i)


def riproducibile():  # §4.5 p.3: stessi file e stesso SIGILLO.txt (tranne tempi.csv)
    with tempfile.TemporaryDirectory() as a, tempfile.TemporaryDirectory() as b:
        m.main(PIC, 0, 3, a); m.main(PIC, 0, 3, b)
        sa, sb = ([x for x in open(os.path.join(d, "SIGILLO.txt")) if not x.endswith("tempi.csv\n")] for d in (a, b))
        assert sa == sb and sum(x.startswith("replica ") for x in sa) == 6 and len(sa) == 9  # tempi.csv cambia per costruzione


if __name__ == "__main__":
    n = 0
    for cella, rr in ((PIC, range(20)), (G2, [0])):
        for r in rr:
            for var in ("B4-R", "B4-0"):
                ist, li, lotto, tipo, _, ch = corsa(cella, r, var)
                lotto2, tipo2, reg = corsa(cella, r, var, registro=True)[2:5]
                assert (lotto == lotto2).all() and (tipo == tipo2).all()
                capacita_riserve(ist, li, lotto, tipo, var); veti_rispettati(lotto, ch, reg); dev_stabili(cella, r, li, lotto, reg)
                if var == "B4-0": b4_0_completo(ist, li, lotto, reg)
                n += 1
    print(f"capacità, riserve, veti, registro: {n} esecuzioni OK")
    for r in range(20): deviazioni_esatte(PIC, r, ns.istanza(PIC, r)["dev"].astype(int).tolist())
    deviazioni_esatte(G2, 0, ns.istanza(G2, 0)["dev"].astype(int)[:3].tolist())
    print("deviazioni (ripartenza = esecuzione completa): OK")
    riproducibile(); print("riproducibilità: OK")
