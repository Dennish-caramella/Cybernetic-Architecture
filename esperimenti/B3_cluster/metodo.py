"""B3, cluster per somiglianza: varianti B3-R e B3-0 (congiunta §5.1 D12 a; regole comuni sulle riserve morbide; §5.5; INTERFACCIA.md).
Uso: python3 -I metodo.py <cella> <r0> <r1> <cartella_uscita> [--rigioco]   (repliche r0…r1 comprese).
Scrive in <cartella_uscita>: esito_sigillato.csv.gz, deviazioni.csv.gz (righe solo per G2_base, r < 100; con --rigioco solo
intestazione, perché le corse deviate non si rigiocano: INTERFACCIA 1-ter §7.3), tempi.csv, SIGILLO.txt.
Scelte [H] di lettura: esecuzioni/00_preregistrazione.txt."""
import hashlib, os, sys, time, warnings
import numpy as np, pandas as pd
from scipy.cluster.vq import kmeans2

QUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(QUI, "..", "preparatore"))  # con -I serve il percorso; il simulatore importa da lì il proprio modulo dei veri
import nuclei_sim as ns  # API pubblica (INTERFACCIA 1-bis): istanza, criteri, Corsa(...).segnale_deviato()

K = {"B3-R": 3, "B3-0": 8}  # §5.5: k del flusso interno
CELLE_DEV = ("G2_base", "PROVVISORIO_G2_base")  # §3.6: deviazioni su G2 base, repliche 0–99 (la seconda solo per lo sviluppo)


def proietta(w):
    """Segnali sul simplesso: negativi a 0 e rinormalizzati, riga nulla -> pesi uguali; come a4.proietta secondo nuclei_sim [H-B3-1]."""
    w = np.clip(np.asarray(w, float), 0, None); s = w.sum(1, keepdims=True)
    return np.where(s > 0, w / np.where(s > 0, s, 1), 0.2)


def assegna(w, X, q, R, cat, banda, lotteria, rng, riserve=True, aperti_prima=False):
    """Un'esecuzione di B3. w (N,5) pesi dichiarati sul simplesso; X (N,L,5) criteri; q (L,); R (L,7) posti per voce.
    Ritorna lotto (N,) int (-1 escluso) e tipo (N,) int8 (0 riserva di categoria, 1 riserva C, 2 aperto, -1 escluso)."""
    N, L = X.shape[:2]
    U = np.einsum("ilj,ij->il", X, w)  # utilità dichiarata w_i · x̃_il
    with warnings.catch_warnings():  # gruppi vuoti: kmeans2 tiene il centroide precedente [H-B3-3]
        warnings.simplefilter("ignore"); _, g = kmeans2(w, L, iter=100, minit="++", rng=rng)
    lib = np.array(R, int) if riserve else np.c_[np.zeros((L, 6), int), q]  # posti liberi per voce; B3-0: tutti aperti
    lotto = np.full(N, -1); tipo = np.full(N, -1, np.int8)

    def voci(i):  # posti a cui i ha diritto durante il passaggio, nell'ordine della funzione di scelta [H-B3-4]
        v = ([cat[i]] if cat[i] < 5 else []) + ([5] if banda[i] == 1 else [])
        return [6] + v if aperti_prima else v + [6]

    def entra(i, l):
        for c in voci(i):
            if lib[l, c]:
                lib[l, c] -= 1; lotto[i] = l; tipo[i] = 0 if c < 5 else 1 if c == 5 else 2; return True
        return False

    ordine = np.argsort(lotteria, kind="stable")
    gruppi = [m for m in (ordine[g[ordine] == k] for k in range(L)) if len(m)]  # membri in ordine di lotteria
    gruppi.sort(key=lambda m: lotteria[m[0]])  # gruppi per lotteria minima dei membri
    residui = []
    for m in gruppi:
        aperti = lib.sum(1) > 0  # lotti con almeno un posto libero, di qualunque voce [H-B3-2]
        if not aperti.any(): break
        l = np.flatnonzero(aperti)[U[m][:, aperti].mean(0).argmax()]  # massima utilità dichiarata media; parità: indice più basso
        residui += [i for i in m if not entra(i, l)]
    for i in sorted(residui, key=lambda i: lotteria[i]):  # residui: lotto migliore tra quelli con un posto ammissibile
        ok = np.flatnonzero(lib[:, voci(i)].sum(1) > 0)
        if len(ok): entra(i, ok[U[i, ok].argmax()])
    for i in ordine[lotto[ordine] < 0]:  # secondo giro: i posti riservati rimasti vuoti diventano aperti [H-B3-5]
        ok = np.flatnonzero(lib.sum(1) > 0)
        if not len(ok): break
        l = ok[U[i, ok].argmax()]; lib[l, np.flatnonzero(lib[l])[0]] -= 1; lotto[i] = l; tipo[i] = 2
    return lotto, tipo


def hash_replica(lotto, tipo):
    return hashlib.sha256(np.asarray(lotto, "<i4").tobytes() + np.asarray(tipo, "<i1").tobytes()).hexdigest()


def replica(cella, r, rigioco=False):
    """Esiti, deviazioni e tempi di una replica per le due varianti."""
    ist = ns.istanza(cella, r); p = ist["par"]  # B3 non chiama il simulatore (contratto §2.2), salvo segnale_deviato nelle deviazioni
    X = ns.criteri(ist)[0]; w = proietta(ist["w"])
    a = (X, ist["q"], ist["R"], ist["cat"], ist["banda"], ist["lotteria"])
    esiti, dev, tempi = [], [], []
    for v, k in K.items():
        kw = dict(riserve=v == "B3-R", aperti_prima=p["ordine"] == "aperti_prima")
        rng = lambda: np.random.default_rng(np.random.SeedSequence([20261128, r, k]))
        t = time.perf_counter(); lotto, tipo = assegna(w, *a, rng(), **kw)
        tempi.append((cella, r, v, time.perf_counter() - t))
        esiti.append(pd.DataFrame(dict(cella=cella, replica=r, variante=v, nucleo=np.arange(len(lotto)), lotto=lotto, tipo_posto=tipo)))
        if cella in CELLE_DEV and r < 100 and not rigioco:  # le corse deviate non si rigiocano (INTERFACCIA 1-ter §7.3)
            t = time.perf_counter()
            for i in ist["dev"]:
                wd = w.copy(); wd[i] = ns.Corsa(cella, r, v, devia=(int(i), "raddoppia")).segnale_deviato()
                dev.append((cella, r, v, int(i), "raddoppia", int(assegna(wd, *a, rng(), **kw)[0][i])))
            tempi.append((cella, r, v + ":raddoppia", time.perf_counter() - t))
    return esiti, dev, tempi


def main(cella, r0, r1, out, rigioco=False):
    os.makedirs(out, exist_ok=True); gz = dict(method="gzip", mtime=0)  # mtime fisso: stesso file, stesso hash
    E, D, T = [], [], []
    for r in range(r0, r1 + 1):
        e, d, t = replica(cella, r, rigioco); E += e; D += d; T += t
    E = pd.concat(E, ignore_index=True)
    E.to_csv(os.path.join(out, "esito_sigillato.csv.gz"), index=False, compression=gz)
    file = ["esito_sigillato.csv.gz", "deviazioni.csv.gz", "tempi.csv"]
    pd.DataFrame(D, columns=["cella", "replica", "variante", "nucleo", "deviazione", "lotto"]).to_csv(
        os.path.join(out, "deviazioni.csv.gz"), index=False, compression=gz)
    pd.DataFrame(T, columns=["cella", "replica", "variante", "secondi"]).to_csv(os.path.join(out, "tempi.csv"), index=False)
    with open(os.path.join(out, "SIGILLO.txt"), "w") as f:
        for n in file: f.write(f"{hashlib.sha256(open(os.path.join(out, n), 'rb').read()).hexdigest()}  {n}\n")
        for (v, r), x in E.groupby(["variante", "replica"], sort=True):
            f.write(f"replica {cella} {v} {r} {hash_replica(x['lotto'], x['tipo_posto'])}\n")


if __name__ == "__main__":
    c, r0, r1, o = sys.argv[1:5]; main(c, int(r0), int(r1), o, sys.argv[5:] == ["--rigioco"])
