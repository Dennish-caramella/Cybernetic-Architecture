"""B1, graduatoria (congiunta §5.1 B1, DD-4 (a); scelte [H] in esecuzioni/00_preregistrazione.txt).

Uso:  python3 -I metodo.py <cella> <r0> <r1> <cartella_uscita> [--rigioco]   repliche r0..r1-1, file in <cartella_uscita>/<cella>_r<r0>-<r1>/;
      --rigioco (riesecuzione pulita, §5.2 p.6 a): salta le corse deviate, che non si rigiocano (deviazioni.csv.gz solo intestazione)
      python3 -I metodo.py sigilla <cartella_uscita> [<dest> <repo>] riunisce le parti: csv.gz e SIGILLO.txt in <dest>/
                                                                    (default esperimenti/_cache/sigilli/B1_graduatoria, fuori da git),
                                                                    copia di SIGILLO.txt e tempi.csv in <repo>/ (default sigillo/ accanto a questo file)
Simulatore: nuclei_sim.Corsa(cella, r, "B1", devia), una Corsa base e una lista() per replica (INTERFACCIA 1-ter §2.2, §7).
Variabili d'ambiente: quelle del simulatore (INTERFACCIA §2.5), lette solo da nuclei_sim. Nessuna casualità interna:
lo spareggio è la lotteria pubblica, quindi SeedSequence([20261128, r, 1]) non viene usato."""
import glob, gzip, hashlib, os, shutil, sys, time
import numpy as np
import pandas as pd

QUI = os.path.dirname(os.path.abspath(__file__))
DEST = os.path.join(QUI, "..", "_cache", "sigilli", "B1_graduatoria"); REPO = os.path.join(QUI, "sigillo")
sys.path.insert(0, os.path.join(QUI, "..", "preparatore"))
import nuclei_sim as sim

DEVIAZIONI = ("tronca3", "scambia12")  # le sole applicabili a B1 (INTERFACCIA 1-ter §2.4): celle *G2_base, r < 100, nuclei `dev`


def punteggio(ist):
    """ISBAR esteso: (16000 - ISEE)/16000*4 + 2, studenti a ISEE 16000 (DD-4 a); +10 per anziano solo (cat 2), minori, monogenitore (tip 3, 4)."""
    isee = np.where(np.isnan(ist["isee"]), 16000.0, ist["isee"])
    return (16000 - isee) / 16000 * 4 + 2 + 10 * ((ist["cat"] == 2).astype(int) + (ist["minori"] > 0) + np.isin(ist["tip"], (3, 4)))


def assegna(liste, q, ordine):
    """Dittatura seriale: nell'ordine, ogni nucleo prende il primo lotto della propria lista con un posto libero. -> lotto (N,), -1 escluso."""
    liberi = np.array(q, int); lotto = np.full(len(liste), -1, int)
    for i in ordine:
        for l in liste[i]:
            if l >= 0 and liberi[l] > 0:
                liberi[l] -= 1; lotto[i] = l; break
    return lotto


def ordine(ist):
    """Punteggio decrescente, spareggio con la lotteria (0 = priorità più alta)."""
    return np.lexsort((ist["lotteria"], -punteggio(ist)))


def hash_replica(lotto, tipo):
    return hashlib.sha256(np.asarray(lotto, "<i4").tobytes() + np.asarray(tipo, "<i1").tobytes()).hexdigest()


def replica(cella, r, rigioco=False):
    """-> (esito DataFrame, deviazioni DataFrame, tempi list)."""
    t0 = time.perf_counter()
    c = sim.Corsa(cella, r, "B1"); ist = c.ist; o = ordine(ist)
    lotto = assegna(c.lista(), ist["q"], o); tipo = np.where(lotto >= 0, 2, -1)  # nessuna riserva: ogni posto è aperto
    tempi = [(cella, r, "B1", time.perf_counter() - t0)]
    esito = pd.DataFrame(dict(cella=cella, replica=r, variante="B1", nucleo=np.arange(len(lotto)), lotto=lotto, tipo_posto=tipo))
    dev = []
    if cella.endswith("G2_base") and r < 100 and not rigioco:  # le corse deviate non si rigiocano (INTERFACCIA 1-ter §2.4)
        t0 = time.perf_counter()
        for i in ist["dev"]:
            for d in DEVIAZIONI:
                dev.append((cella, r, "B1", int(i), d, int(assegna(sim.Corsa(cella, r, "B1", (int(i), d)).lista(), ist["q"], o)[i])))
        tempi.append((cella, r, "B1_dev", time.perf_counter() - t0))  # tempo delle 40 riesecuzioni della replica [H]
    return esito, pd.DataFrame(dev, columns=["cella", "replica", "variante", "nucleo", "deviazione", "lotto"]), tempi


def scrivi_gz(df, path):  # gzip senza data né nome nell'intestazione: stessi byte a ogni riesecuzione
    with open(path, "wb") as f, gzip.GzipFile(filename="", mode="wb", fileobj=f, mtime=0) as g:
        g.write(df.to_csv(index=False, lineterminator="\n").encode())


def esegui(cella, r0, r1, out, rigioco=False):
    d = os.path.join(out, f"{cella}_r{r0:03d}-{r1:03d}"); os.makedirs(d, exist_ok=True)
    E, D, T = [], [], []
    for r in range(r0, r1):
        e, dv, t = replica(cella, r, rigioco); E.append(e); D.append(dv); T += t
    scrivi_gz(pd.concat(E), os.path.join(d, "esito_sigillato.csv.gz"))
    scrivi_gz(pd.concat(D), os.path.join(d, "deviazioni.csv.gz"))
    pd.DataFrame(T, columns=["cella", "replica", "variante", "secondi"]).to_csv(os.path.join(d, "tempi.csv"), index=False)


def sigilla(out, dest=DEST, repo=REPO):
    """Riunisce le parti (ordinate per cella, replica, nucleo) e scrive SIGILLO.txt (INTERFACCIA §3)."""
    parti = sorted(glob.glob(os.path.join(out, "*_r*-*"))); out = dest; os.makedirs(out, exist_ok=True); os.makedirs(repo, exist_ok=True)
    leggi = lambda n: pd.concat([pd.read_csv(os.path.join(p, n)) for p in parti], ignore_index=True)
    E = leggi("esito_sigillato.csv.gz").sort_values(["cella", "replica", "nucleo"], kind="stable")
    D = leggi("deviazioni.csv.gz").sort_values(["cella", "replica", "nucleo", "deviazione"], kind="stable")
    righe = []
    for n, df in (("esito_sigillato.csv.gz", E), ("deviazioni.csv.gz", D)):
        scrivi_gz(df, os.path.join(out, n))
    leggi("tempi.csv").to_csv(os.path.join(out, "tempi.csv"), index=False)
    for n in ("esito_sigillato.csv.gz", "deviazioni.csv.gz", "tempi.csv"):
        righe.append(f"{hashlib.sha256(open(os.path.join(out, n), 'rb').read()).hexdigest()}  {n}")
    for (c, v, r), g in E.groupby(["cella", "variante", "replica"], sort=True):
        righe.append(f"replica {c} {v} {r} {hash_replica(g['lotto'].to_numpy(), g['tipo_posto'].to_numpy())}")
    open(os.path.join(out, "SIGILLO.txt"), "w").write("\n".join(righe) + "\n")
    for n in ("SIGILLO.txt", "tempi.csv"): shutil.copy(os.path.join(out, n), os.path.join(repo, n))


if __name__ == "__main__":
    a = sys.argv[1:]
    if a[0] == "sigilla": sigilla(*a[1:4])
    else: esegui(a[0], int(a[1]), int(a[2]), a[3], a[4:] == ["--rigioco"])
