"""B4, consenso all'ingresso (congiunta §5.1, D12 b): B4-R (riserve di B6) e B4-0 (senza riserve).
Uso: python3 -I metodo.py <cella> <r0> <r1> <cartella_uscita> [varianti, default B4-R,B4-0] [--rigioco]   (repliche r0 <= r < r1)
--rigioco: riesecuzione pulita (§5.2 p.6 a), salta le corse deviate, che non si rigiocano (deviazioni.csv.gz con la sola intestazione).
Scrive in <cartella_uscita>: esito_sigillato, deviazioni, b4_registro (.csv.gz, deviazione del 29/11), b4_conteggi.csv, tempi.csv,
SIGILLO.txt. b4_registro completo solo nelle 4 celle principali; b4_conteggi (veti, ingressi, deviazioni stabili) per ogni replica
(decisione del coordinatore, esecuzioni/registro.txt, 1/12).
Liste e veti solo da nuclei_sim.Corsa. Scelte di lettura [H]: esecuzioni/00_preregistrazione.txt. Nessuna casualità interna."""
import hashlib, os, sys, time
import numpy as np, pandas as pd

QUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(QUI, "..", "preparatore"))  # solo nuclei_sim
import nuclei_sim as ns

PRINCIPALI = {"G1_base", "G2_base", "G1_S5_conviventi", "G2_S5_conviventi"}  # registro completo (prefisso PROVVISORIO_ ignorato)
TIPO = np.array([0, 0, 0, 0, 0, 1, 2])  # voce di R -> tipo_posto: 0-4 riserva categoria, 5 riserva C, 6 aperto


def esegui(corsa, variante, registro=False):
    """Un'esecuzione di B4 su una Corsa nuova. Ritorna lotto (N,), tipo_posto (N,), righe del registro [(nucleo, lotto, evento, membro)]."""
    ist = corsa.ist; liste = corsa.lista(); N, L = len(ist["cat"]), len(ist["q"]); reg = []
    if variante == "B4-R": libero = ist["R"].astype(int).copy()
    else: libero = np.zeros((L, 7), int); libero[:, 6] = ist["q"]
    cat, banda = ist["cat"], ist["banda"]; aperti_prima = ist["par"]["ordine"] == "aperti_prima"
    lotto, tipo, membri = np.full(N, -1), np.full(N, -1), [[] for _ in range(L)]
    def voci(i):  # voci di R ammissibili per i, nell'ordine in cui si occupano [H-B4-2]
        v = ([cat[i]] if cat[i] < 5 else []) + ([5] if banda[i] == 1 else [])
        return [6] + v if aperti_prima else v + [6]
    def giro(chi, solo_aperti):
        for i in chi:
            vi = [6] if solo_aperti else voci(i)
            for l in liste[i]:
                if l < 0: break
                c = next((c for c in vi if libero[l, c] > 0), None)
                if c is None: continue  # nessun posto ammissibile: il simulatore non si interroga
                v = corsa.veto(l, i)
                if v.any():
                    if registro: reg.append((i, l, "veto", membri[l][np.flatnonzero(v)[0]]))  # primo membro che vieta [H-B4-5]
                    continue
                corsa.ammetti(l, i); libero[l, c] -= 1; membri[l].append(i); lotto[i], tipo[i] = l, TIPO[c]; break
    ordine = np.argsort(ist["lotteria"], kind="stable")
    giro(ordine, False)
    if variante == "B4-R":  # secondo giro (§5.1, riserve morbide): i riservati vuoti diventano aperti [H-B4-3]
        libero[:, 6] += libero[:, :6].sum(1); libero[:, :6] = 0
        giro(ordine[lotto[ordine] < 0], True)
    if registro:  # deviazione individualmente stabile (§5.1, ambiguità 8) [H-B4-4]
        for i in range(N):
            for l in liste[i]:
                if l < 0 or l == lotto[i]: break
                if libero[l].sum() > 0 and not corsa.veto(l, i).any(): reg.append((i, l, "dev_stabile", -1)); break
    return lotto, tipo, reg


def replica(cella, r, varianti, rigioco=False):
    """Esito, registro, deviazioni (§3.6, D12 f), tempi e hash della replica r per le varianti richieste."""
    es, rg, dv, tm, hs, nc = [], [], [], [], [], []
    for var in varianti:
        t0 = time.perf_counter(); c = ns.Corsa(cella, r, var)
        lotto, tipo, reg = esegui(c, var, registro=True)
        es.append(pd.DataFrame(dict(cella=cella, replica=r, variante=var, nucleo=np.arange(len(lotto)), lotto=lotto, tipo_posto=tipo)))
        ev = [x[2] for x in reg]; nc.append((cella, r, var, ev.count("veto"), int((lotto >= 0).sum()), ev.count("dev_stabile")))
        if cella.removeprefix("PROVVISORIO_") in PRINCIPALI:
            rg.append(pd.DataFrame(reg, columns=["nucleo", "lotto", "evento", "membro"]).assign(cella=cella, replica=r, variante=var))
        hs.append((var, hashlib.sha256(np.asarray(lotto, "<i4").tobytes() + np.asarray(tipo, "<i1").tobytes()).hexdigest()))
        if cella.endswith("G2_base") and r < 100 and not rigioco:  # G2 base, repliche 0-99, 20 nuclei del flusso [6]
            for i in c.ist["dev"].astype(int).tolist():
                for d in ("raddoppia", "tronca3", "scambia12"):
                    dv.append((cella, r, var, i, d, int(esegui(ns.Corsa(cella, r, var, devia=(i, d)), var)[0][i])))
        tm.append((cella, r, var, time.perf_counter() - t0))  # esecuzione, registro e deviazioni della variante [H-B4-10]
    return es, rg, dv, tm, hs, nc


def main(cella, r0, r1, out, varianti="B4-R,B4-0", rigioco=False):
    os.makedirs(out, exist_ok=True); varianti = varianti.split(",")
    assert set(varianti) <= {"B4-R", "B4-0"}
    ES, RG, DV, TM, HS, NC = [], [], [], [], [], []
    for r in range(int(r0), int(r1)):
        es, rg, dv, tm, hs, nc = replica(cella, r, varianti, rigioco)
        ES += es; RG += rg; DV += dv; TM += tm; NC += nc; HS += [(cella, v, r, h) for v, h in hs]
    col = ["cella", "replica", "variante"]
    f = {"esito_sigillato.csv.gz": pd.concat(ES)[col + ["nucleo", "lotto", "tipo_posto"]],
         "b4_registro.csv.gz": pd.concat(RG or [pd.DataFrame(columns=col + ["nucleo", "lotto", "evento", "membro"])])[col + ["nucleo", "lotto", "evento", "membro"]],
         "b4_conteggi.csv": pd.DataFrame(NC, columns=col + ["veti", "ingressi", "dev_stabili"]),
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
    a = sys.argv[1:]; main(*[x for x in a if x != "--rigioco"], rigioco="--rigioco" in a)
