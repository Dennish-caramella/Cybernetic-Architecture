"""B4, consenso all'ingresso (congiunta §5.1, D12 b): B4-R (riserve di B6) e B4-0 (senza riserve).
Uso: python3 -I metodo.py <cella> <r0> <r1> <cartella_uscita> [varianti, default B4-R,B4-0]   (repliche r0 <= r < r1)
Scrive in <cartella_uscita>: esito_sigillato, deviazioni, b4_registro (.csv.gz, deviazione del 29/11), tempi.csv, SIGILLO.txt.
Scelte di lettura [H]: esecuzioni/00_preregistrazione.txt. Nessuna casualità interna: SeedSequence([20261128, r, 4|9]) non serve."""
import hashlib, os, sys, time
import numpy as np, pandas as pd

QUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(QUI, "..", "preparatore"))  # solo nuclei_sim (che a sua volta legge $PREP_VERI)
import nuclei_sim as ns

TIPO = np.array([0, 0, 0, 0, 0, 1, 2])  # voce di R -> tipo_posto: 0-4 riserva categoria, 5 riserva C, 6 aperto
CELLE_DEV, R_DEV = ("G2_base", "PROVVISORIO_G2_base"), 100  # §3.6: G2 base, repliche 0-99


def esegui(cella, r, ist, variante, liste, segnali=None, registro=False, foto=(), da=None, ferma=None):
    """Un'esecuzione di B4. Ritorna lotto (N,), tipo_posto (N,), righe del registro [(nucleo, lotto, evento, membro)], fotografie.
    foto: nuclei di cui salvare lo stato subito prima del loro turno nel primo passaggio; da: stato salvato da cui ripartire;
    ferma: nucleo di cui basta il lotto (si esce appena è deciso). Servono solo alle deviazioni [H-B4-7]: lo stato prima del
    turno del nucleo deviante non dipende dal suo input, e un lotto occupato non cambia più."""
    N, L = len(ist["cat"]), len(ist["q"]); reg, fot = [], {}
    cat, banda = ist["cat"], ist["banda"]; aperti_prima = ist["par"]["ordine"] == "aperti_prima"
    ordine = np.argsort(ist["lotteria"], kind="stable")
    if da is None:
        if variante == "B4-R": libero = ist["R"].astype(int).copy()
        else: libero = np.zeros((L, 7), int); libero[:, 6] = ist["q"]
        lotto, tipo, membri, k0 = np.full(N, -1), np.full(N, -1), [[] for _ in range(L)], 0
    else: libero, membri, lotto, tipo, k0 = da[0].copy(), [m[:] for m in da[1]], da[2].copy(), da[3].copy(), da[4]
    def voci(i):  # voci di R ammissibili per i, nell'ordine in cui si occupano [H-B4-2]
        v = ([cat[i]] if cat[i] < 5 else []) + ([5] if banda[i] == 1 else [])
        return [6] + v if aperti_prima else v + [6]
    def giro(chi, solo_aperti, k0=0):  # True se `ferma` è deciso
        for k in range(k0, len(chi)):
            i = chi[k]
            if i in foto and not solo_aperti: fot[i] = (libero.copy(), [m[:] for m in membri], lotto.copy(), tipo.copy(), k)
            vi = [6] if solo_aperti else voci(i)
            for l in liste[i]:
                if l < 0: break
                c = next((c for c in vi if libero[l, c] > 0), None)
                if c is None: continue  # nessun posto ammissibile
                v = ns.veti(cella, r, membri[l], i, segnali)
                if v.any():
                    if registro: reg.append((i, l, "veto", membri[l][np.flatnonzero(v)[0]]))  # [H-B4-6]
                    continue
                libero[l, c] -= 1; membri[l].append(i); lotto[i], tipo[i] = l, TIPO[c]; break
            if i == ferma and (lotto[i] >= 0 or solo_aperti or variante == "B4-0"): return True
        return False
    if not giro(ordine, False, k0) and variante == "B4-R":  # secondo giro (§5.1, riserve morbide): i riservati vuoti diventano aperti
        libero[:, 6] += libero[:, :6].sum(1); libero[:, :6] = 0
        giro(ordine[lotto[ordine] < 0], True)
    if registro:  # deviazione individualmente stabile (§5.1, ambiguità 8): primo lotto più in alto in lista, con posto e senza veti
        for i in range(N):
            for l in liste[i]:
                if l < 0 or l == lotto[i]: break
                if libero[l].sum() > 0 and not ns.veti(cella, r, membri[l], i, segnali).any():
                    reg.append((i, l, "dev_stabile", -1)); break
    return lotto, tipo, reg, fot


def replica(cella, r, varianti):
    """Esito, registro, deviazioni e tempi della replica r per le varianti richieste."""
    ist = ns.istanza(cella, r); liste = ns.lista(cella, r)
    es, rg, dv, tm, hs = [], [], [], [], []
    for var in varianti:
        t0 = time.perf_counter()
        dev = cella in CELLE_DEV and r < R_DEV
        lotto, tipo, reg, fot = esegui(cella, r, ist, var, liste, registro=True, foto=set(ist["dev"].tolist()) if dev else ())
        es.append(pd.DataFrame(dict(cella=cella, replica=r, variante=var, nucleo=np.arange(len(lotto)), lotto=lotto, tipo_posto=tipo)))
        rg.append(pd.DataFrame(reg, columns=["nucleo", "lotto", "evento", "membro"]).assign(cella=cella, replica=r, variante=var))
        hs.append((var, hashlib.sha256(np.asarray(lotto, "<i4").tobytes() + np.asarray(tipo, "<i1").tobytes()).hexdigest()))
        if dev:  # deviazioni (D12 f, §3.6): raddoppia, tronca3, scambia12
            for i in ist["dev"].astype(int):
                w = np.array(ist["w"], float); w[i] = ns.segnale_deviato(cella, r, i)
                for d, li, sg in (("raddoppia", liste, w), ("tronca3", ns.lista(cella, r, devia=(i, "tronca3")), None),
                                  ("scambia12", ns.lista(cella, r, devia=(i, "scambia12")), None)):
                    dv.append((cella, r, var, i, d, esegui(cella, r, ist, var, li, segnali=sg, da=fot[i], ferma=i)[0][i]))
        tm.append((cella, r, var, time.perf_counter() - t0))  # esecuzione, registro e deviazioni della variante [H-B4-10]
    return es, rg, dv, tm, hs


def main(cella, r0, r1, out, varianti="B4-R,B4-0"):
    os.makedirs(out, exist_ok=True); varianti = varianti.split(",")
    assert set(varianti) <= {"B4-R", "B4-0"}
    ES, RG, DV, TM, HS = [], [], [], [], []
    for r in range(int(r0), int(r1)):
        es, rg, dv, tm, hs = replica(cella, r, varianti)
        ES += es; RG += rg; DV += dv; TM += tm; HS += [(cella, v, r, h) for v, h in hs]
    col = ["cella", "replica", "variante"]
    f = {"esito_sigillato.csv.gz": pd.concat(ES)[col + ["nucleo", "lotto", "tipo_posto"]],
         "b4_registro.csv.gz": pd.concat(RG)[col + ["nucleo", "lotto", "evento", "membro"]],
         "deviazioni.csv.gz": pd.DataFrame(DV, columns=col + ["nucleo", "deviazione", "lotto"]),
         "tempi.csv": pd.DataFrame(TM, columns=col + ["secondi"])}
    righe = []
    for nome, df in f.items():
        p = os.path.join(out, nome)
        df.to_csv(p, index=False, compression={"method": "gzip", "mtime": 0} if nome.endswith(".gz") else None)
        righe.append(f"{hashlib.sha256(open(p, 'rb').read()).hexdigest()}  {nome}")
    righe += [f"replica {c} {v} {r} {h}" for c, v, r, h in HS]
    open(os.path.join(out, "SIGILLO.txt"), "w").write("\n".join(righe) + "\n")


if __name__ == "__main__":
    main(*sys.argv[1:])
