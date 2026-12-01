"""B5 - accettazione differita con riserve (congiunta §5.1 "B5" e "funzione di scelta del lotto con riserve", §3.0 priorità, §3.6 deviazioni,
§5.2 p.4 sigillo, Deviazioni 29/11: .csv.gz invece di .parquet; INTERFACCIA.md §1-§3, §6).

Uso: python3 -I metodo.py <cella> <r0> <r1> <cartella_uscita> [--rigioco]   (repliche r0 <= r < r1)
--rigioco: riesecuzione dal registro (§5.2 p.6 a; INTERFACCIA 1-ter §7 p.3): si saltano le corse deviate, che non si rigiocano
(deviazioni.csv.gz con la sola intestazione). Regola comune del coordinatore.
Env: PREP_ISTANZE (istanze), PREP_REGISTRO e le altre variabili del simulatore (lette solo da lui, INTERFACCIA §2.5),
PREP_SIM (cartella di nuclei_sim.py; default ../preparatore). Simulatore: solo ns.Corsa(cella, r, "B5", devia), .ist e .lista() una volta
(contratto d'uso di B5, INTERFACCIA §2.2); nessun nome con "_" di nuclei_sim.
B5 non usa casualità interna: la lotteria è pubblica (flusso [2]) e le liste vengono dal simulatore. Il flusso riservato
SeedSequence([20261128, r, 5]) (§5.5) non viene quindi mai consumato [H, 00_preregistrazione.txt H-B5-6]."""
import gzip, hashlib, os, sys, time
import numpy as np, pandas as pd

QUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.environ.get("PREP_SIM", os.path.join(QUI, "..", "preparatore")))
import nuclei_sim as ns  # interfaccia pubblica 1-bis: Corsa(...).lista()

DEV = ("tronca3", "scambia12")  # le sole deviazioni di B5 (§3.6; INTERFACCIA §2.4): celle *G2_base, r < 100, nuclei ist['dev']


def scegli(cand, q, R, cat, banda, lot, aperti_prima=False):
    """Funzione di scelta del lotto con riserve (§5.1). cand: posizioni dei candidati; q: capacità; R (7,): posti per voce
    (0-4 categorie, 5 riserva C, 6 aperti); priorità = lotteria (0 = più alta). Ritorna (ammessi, tipo): 0 riserva di categoria,
    1 riserva C, 2 aperto. Ordine: (1) R[c] ai candidati di c; (2) R[5] alla banda C non ancora ammessa; (3) il resto a tutti.
    aperti_prima: prima R[6] posti aperti a tutti, poi (1), (2), (3) (variante del multiverso)."""
    c = cand[np.argsort(lot[cand], kind="stable")]
    t = np.full(len(c), -1, np.int8)
    if aperti_prima: t[:R[6]] = 2
    for k in range(5): t[np.flatnonzero((t < 0) & (cat[c] == k))[:R[k]]] = 0
    t[np.flatnonzero((t < 0) & (banda[c] == 1))[:R[5]]] = 1
    t[np.flatnonzero(t < 0)[:q - (t >= 0).sum()]] = 2  # posti rimasti, compresi i riservati vuoti (riserve morbide)
    return c[t >= 0], t[t >= 0]


def da(liste, q, R, cat, banda, lot, aperti_prima=False):
    """Accettazione differita a turni simultanei, propongono i nuclei (Gale-Shapley; ogni lotto tiene scegli(tenuti + nuove)).
    liste (N,k) di posizioni di lotto, -1 = fine lista. Ritorna lotto (N,) int32 (-1 escluso) e tipo (N,) int8 (-1 escluso)."""
    N, k = liste.shape
    lotto = np.full(N, -1, np.int32); tipo = np.full(N, -1, np.int8); nxt = np.zeros(N, int)
    while True:
        p = np.flatnonzero((lotto < 0) & (nxt < k))
        if not len(p): return lotto, tipo
        d = liste[p, nxt[p]]; nxt[p] += 1
        nxt[p[d < 0]] = k; p, d = p[d >= 0], d[d >= 0]
        for l in np.unique(d):
            cand = np.r_[np.flatnonzero(lotto == l), p[d == l]]
            lotto[cand] = -1; tipo[cand] = -1
            a, t = scegli(cand, q[l], R[l], cat, banda, lot, aperti_prima)
            lotto[a] = l; tipo[a] = t


def h_replica(lotto, tipo):  # INTERFACCIA §3
    return hashlib.sha256(np.asarray(lotto, "<i4").tobytes() + np.asarray(tipo, "<i1").tobytes()).hexdigest()


def scrivi_gz(df, path):  # gzip con mtime = 0 e senza nome: stesso contenuto, stesso hash
    with open(path, "wb") as f, gzip.GzipFile(filename="", fileobj=f, mode="wb", mtime=0) as g: g.write(df.to_csv(index=False).encode())


def main(cella, r0, r1, out, rigioco=False):
    os.makedirs(out, exist_ok=True)
    esiti, devs, tempi, hr = [], [], [], []
    for r in range(r0, r1):
        t0 = time.perf_counter(); c = ns.Corsa(cella, r, "B5"); ist = c.ist
        arg = (ist["q"], ist["R"], ist["cat"], ist["banda"], ist["lotteria"], ist["par"]["ordine"] == "aperti_prima")
        lotto, tipo = da(c.lista(), *arg); t1 = time.perf_counter()
        N = len(lotto)
        esiti.append(pd.DataFrame(dict(cella=cella, replica=r, variante="B5", nucleo=np.arange(N), lotto=lotto, tipo_posto=tipo)))
        tempi.append((cella, r, "B5", round(t1 - t0, 4))); hr.append(f"replica {cella} B5 {r} {h_replica(lotto, tipo)}")
        del c  # chiude la Corsa: il simulatore scrive il suo blocco di registro (INTERFACCIA 1-ter §7 p.3)
        # deviazioni: stessa condizione del simulatore (G2_base; PROVVISORIO_G2_base in sviluppo); non in rigioco
        if cella.endswith("G2_base") and r < 100 and not rigioco:
            for i in map(int, ist["dev"]):
                for d in DEV: devs.append((cella, r, "B5", i, d, int(da(ns.Corsa(cella, r, "B5", (i, d)).lista(), *arg)[0][i])))
            tempi.append((cella, r, "B5/deviazioni", round(time.perf_counter() - t1, 4)))
    files = {"esito_sigillato.csv.gz": pd.concat(esiti, ignore_index=True),
             "deviazioni.csv.gz": pd.DataFrame(devs, columns=["cella", "replica", "variante", "nucleo", "deviazione", "lotto"])}
    for n, df in files.items(): scrivi_gz(df, os.path.join(out, n))
    pd.DataFrame(tempi, columns=["cella", "replica", "variante", "secondi"]).to_csv(os.path.join(out, "tempi.csv"), index=False)
    righe = [f"{hashlib.sha256(open(os.path.join(out, n), 'rb').read()).hexdigest()}  {n}" for n in [*files, "tempi.csv"]]
    open(os.path.join(out, "SIGILLO.txt"), "w").write("\n".join(righe + hr) + "\n")


if __name__ == "__main__":
    a = [x for x in sys.argv[1:] if x != "--rigioco"]
    main(a[0], int(a[1]), int(a[2]), a[3], rigioco="--rigioco" in sys.argv[1:])
