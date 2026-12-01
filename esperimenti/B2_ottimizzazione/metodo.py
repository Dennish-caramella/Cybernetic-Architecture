"""B2, ottimizzazione dall'alto (congiunta §5.1 B2, D12 e; DD-8 (a); §5.4 ripiego; §5.7 Independent Markets).
Uso: python3 -I metodo.py <cella> <r0> <r1> <cartella_uscita> [--senza-deviazioni]   (repliche r0 ... r1-1)
--senza-deviazioni: per la riesecuzione pulita (rigioco), dove le corse deviate non si rigiocano (INTERFACCIA 1-ter §2.4, §7 p.3).
Cartella d'uscita della campagna: esperimenti/_cache/sigilli/B2_ottimizzazione/<cella>/ (fuori da git); nel repo SIGILLO.txt e tempi.csv.
Scrive esito_sigillato.csv.gz, deviazioni.csv.gz, tempi.csv, b2_registro.csv, SIGILLO.txt (formato: INTERFACCIA.md §3,
.csv.gz per la deviazione del 29/11). Se una replica non dà una soluzione ammissibile entro 60 s: scrive il registro ed esce con 3.
Scelte di lettura [H]: esecuzioni/00_preregistrazione.txt. Nessuna casualità interna: SeedSequence([20261128, r, 2]) non serve."""
import hashlib, os, sys, time
import numpy as np, pandas as pd, scipy
from scipy.optimize import Bounds, LinearConstraint, linprog, milp
from scipy.sparse import coo_matrix
from scipy.optimize._highspy import _core as _hc

QUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(QUI, "..", "preparatore"))
import nuclei_sim as ns  # noqa: E402

LIMITE, TOL, GAP = 60.0, 1e-9, 1e-3
VERSIONI = f"scipy {scipy.__version__}; HiGHS {_hc.HIGHS_VERSION_MAJOR}.{_hc.HIGHS_VERSION_MINOR}.{_hc.HIGHS_VERSION_PATCH}"


def proietta(w):
    """Segnali sul simplesso: negativi a 0 e rinormalizzati; riga nulla -> pesi uguali [H-B2-2] (come nuclei_sim.veti/segnale_deviato)."""
    w = np.clip(np.asarray(w, float), 0, None); s = w.sum(1, keepdims=True)
    return np.where(s > 0, w / np.where(s > 0, s, 1), 1 / w.shape[1])


def independent_markets(P, it=200):
    """Freeman et al. 2022, Def. 4.2 e 5.1: A_j = med(f_0(t*),...,f_n(t*), p_1j,...,p_nj), f_k(t) = min(t(n-k), 1); bisezione su t (§5.7)."""
    P = np.asarray(P, float); n, m = P.shape; k = np.arange(n + 1)
    med = lambda t: np.median(np.vstack([np.repeat(np.minimum(t * (n - k), 1.0)[:, None], m, 1), P]), 0)
    lo, hi = 0.0, 1.0
    for _ in range(it):
        mid = (lo + hi) / 2
        if med(mid).sum() < 1: lo = mid
        else: hi = mid
    return med(hi)


def pesi_comuni(W, regola):
    """w̄ della cella: 'IM' (base), 'media', 'mediana' (mediana per coordinata, poi rinormalizzata) [H-B2-3]."""
    if regola == "IM": return independent_markets(W)
    if regola == "media": return W.mean(0)
    if regola == "mediana": v = np.median(W, 0); return v / v.sum()
    raise ValueError(regola)


def risolvi(U, q, R, cat, banda, limite=LIMITE, solo_intero=False):
    """Programma del §5.1: max Σ U x − M Σ s; Σ_l x_il ≤ 1; Σ_i x_il = q_l (capacità piena se N ≥ Q [H-B2-4]);
    Σ_{i∈g} y^g_il + s_gl ≥ r_gl per g = categorie 0-4 (cat == g) e riserva C (banda == 1); x ∈ {0,1}, s ≥ 0; M = 10 max U.
    Un nucleo, un posto (decisione del coordinatore del 29/11): per i nuclei doppi D (categoria e banda C) y^cat = a, y^C = b,
    a_il + b_il ≤ x_il, a, b ∈ [0, 1] continue; per gli altri y = x. Con x intero la copertura è un flusso, quindi intera [I].
    Passi DD-8 (a): rilassamento con linprog (HiGHS); se intero entro 1e-9 si arrotonda; altrimenti milp (gap 0,001). Limite di orologio
    totale `limite`. Ritorna (lotto per nucleo o None se nessuna soluzione ammissibile entro il limite, registro)."""
    N, L = U.shape; q = np.asarray(q, int); nx = N * L; M = 10 * float(U.max())
    D = np.flatnonzero((cat < 5) & (banda == 1)); nD = len(D); pos = np.full(N, -1); pos[D] = np.arange(nD)
    na = nx + nD * L; nb = na + nD * L                                                     # x | a (D×L) | b (D×L) | s
    gl = [(g, l) for g in range(6) for l in range(L) if R[l, g] > 0]; ns_ = len(gl)
    rows, cols, vals = [np.repeat(np.arange(N), L)], [np.arange(nx)], [np.ones(nx)]       # righe 0..N-1: nuclei
    rows.append(N + np.tile(np.arange(L), N)); cols.append(np.arange(nx)); vals.append(np.ones(nx))  # righe N..N+L-1: lotti
    k = np.arange(nD * L); r0 = N + L; ij = (D[:, None] * L + np.arange(L)).ravel()          # righe a + b − x ≤ 0
    rows += [r0 + k] * 3; cols += [nx + k, na + k, ij]; vals += [np.ones(nD * L), np.ones(nD * L), -np.ones(nD * L)]
    lb = [np.full(N, -np.inf), q.astype(float), np.full(nD * L, -np.inf)]; ub = [np.ones(N), q.astype(float), np.zeros(nD * L)]
    if N < q.sum(): lb[0] = np.ones(N); lb[1] = np.full(L, -np.inf)                       # pochi nuclei: tutti assegnati
    r0 += nD * L
    for j, (g, l) in enumerate(gl):                                                       # righe delle riserve
        ii = np.flatnonzero(cat == g) if g < 5 else np.flatnonzero(banda == 1); d = pos[ii] >= 0
        cc = np.where(d, (nx if g < 5 else na) + pos[ii] * L + l, ii * L + l)
        rows += [np.full(len(ii) + 1, r0 + j)]; cols += [np.r_[cc, nb + j]]; vals += [np.ones(len(ii) + 1)]
    A = coo_matrix((np.concatenate(vals), (np.concatenate(rows), np.concatenate(cols))), shape=(r0 + ns_, nb + ns_)).tocsr()
    lb = np.r_[np.concatenate(lb), [R[l, g] for g, l in gl]]; ub = np.r_[np.concatenate(ub), np.full(ns_, np.inf)]
    c = np.r_[-U.ravel(), np.zeros(2 * nD * L), np.full(ns_, M)]
    bnd = [(0, 1)] * nb + [(0, np.inf)] * ns_
    reg = dict(rilassamento_intero=None, stato_lp="", stato_milp="", gap=np.nan, obiettivo=np.nan, M=M, n_slack=ns_, n_doppi=nD)
    t0 = time.perf_counter(); x = None
    if not solo_intero:
        eq = lb == ub; up = np.isfinite(ub) & ~eq; lo_ = np.isfinite(lb) & ~eq
        res = linprog(c, A_ub=A[up | lo_].multiply(np.where(up, 1, -1)[up | lo_][:, None]).tocsr(),
                      b_ub=np.where(up, ub, -lb)[up | lo_], A_eq=A[eq], b_eq=ub[eq], bounds=bnd, method="highs",
                      options=dict(time_limit=max(limite - (time.perf_counter() - t0), 1e-3)))
        reg["stato_lp"] = f"{res.status}: {res.message}"
        if res.status == 0:
            xr = res.x[:nx]; reg["rilassamento_intero"] = bool(np.all(np.minimum(np.abs(xr), np.abs(1 - xr)) < TOL))
            if reg["rilassamento_intero"]: x = np.round(xr); reg["obiettivo"] = -res.fun; reg["gap"] = 0.0
    if x is None and (solo_intero or reg["rilassamento_intero"] is False):
        resto = limite - (time.perf_counter() - t0)
        if resto > 0:
            res = milp(c, integrality=np.r_[np.ones(nx), np.zeros(2 * nD * L + ns_)], bounds=Bounds(*np.array(bnd, float).T),
                       constraints=LinearConstraint(A, lb, ub), options=dict(time_limit=resto, mip_rel_gap=GAP))
            reg["stato_milp"] = f"{res.status}: {res.message}"
            if res.x is not None:
                x = np.round(res.x[:nx]); reg["obiettivo"] = -res.fun; reg["gap"] = float(getattr(res, "mip_gap", np.nan))
    reg["secondi_solutore"] = time.perf_counter() - t0
    if x is None or reg["secondi_solutore"] > limite: return None, reg  # nessuna soluzione entro il limite: ripiego (§5.4)
    X = x.reshape(N, L); lot = np.where(X.sum(1) > 0.5, X.argmax(1), -1)
    return lot, reg


def tipi(lot, R, cat, banda, lotteria):
    """Tipo di posto, un nucleo un posto: per ogni lotto, posti delle categorie ai membri (prima chi non è della banda C, poi i doppi,
    ciascun gruppo in ordine di lotteria), poi riserva C alla banda C non ancora etichettata, poi aperti [H-B2-5 rivista].
    Così i posti etichettati come riserva sono il massimo possibile, cioè quelli coperti dal programma. −1 = escluso."""
    tipo = np.where(lot >= 0, 2, -1).astype(np.int8); resto = np.array(R[:, :6], int)
    ordine = np.lexsort((lotteria, banda == 1))  # categorie: prima i non doppi
    for i in ordine:
        l, g = lot[i], cat[i]
        if l >= 0 and g < 5 and resto[l, g] > 0: resto[l, g] -= 1; tipo[i] = 0
    for i in np.argsort(lotteria, kind="stable"):
        l = lot[i]
        if l >= 0 and tipo[i] == 2 and banda[i] == 1 and resto[l, 5] > 0: resto[l, 5] -= 1; tipo[i] = 1
    return tipo


def sha_replica(lot, tipo):
    return hashlib.sha256(np.asarray(lot, "<i4").tobytes() + np.asarray(tipo, "<i1").tobytes()).hexdigest()


def main(cella, r0, r1, out, deviazioni=True):
    if hasattr(os, "sched_setaffinity"): os.sched_setaffinity(0, {min(os.sched_getaffinity(0))})  # un solo core (HiGHS)
    os.makedirs(out, exist_ok=True)
    esiti, devs, tempi, regs, hashes = [], [], [], [], []

    def scrivi_registro():
        pd.DataFrame(regs).to_csv(os.path.join(out, "b2_registro.csv"), index=False)

    for r in range(r0, r1):
        t0 = time.perf_counter()
        I = ns.istanza(cella, r); X, _, _ = ns.criteri(I); W = proietta(I["w"]); regola = I["par"]["pesi"]
        arg = (I["q"], I["R"], I["cat"], I["banda"])
        wbar = pesi_comuni(W, regola)
        lot, reg = risolvi(X @ wbar, *arg)
        regs.append(dict(cella=cella, replica=r, deviazione="", nucleo=-1, pesi=regola, wbar=" ".join(f"{v:.17g}" for v in wbar),
                         **reg, versioni=VERSIONI))
        if lot is None:
            scrivi_registro(); print(f"RIPIEGO §5.4: {cella} r={r} senza soluzione ammissibile entro {LIMITE} s", file=sys.stderr); sys.exit(3)
        tipo = tipi(lot, I["R"], I["cat"], I["banda"], I["lotteria"])
        N = len(lot); hashes.append((r, sha_replica(lot, tipo)))
        esiti.append(pd.DataFrame(dict(cella=cella, replica=r, variante="B2", nucleo=np.arange(N), lotto=lot, tipo_posto=tipo)))
        sec = time.perf_counter() - t0; tempi.append(dict(cella=cella, replica=r, variante="B2", secondi=sec))
        if deviazioni and cella.endswith("G2_base") and r < 100:  # deviazione 'raddoppia' (§3.6, D12 f; INTERFACCIA 1-bis §2.4): unica per B2
            for i in I["dev"]:
                t1 = time.perf_counter(); W2 = W.copy()
                try: W2[i] = ns.Corsa(cella, r, "B2", devia=(int(i), "raddoppia")).segnale_deviato()
                except PermissionError as e: sys.exit(f"{e}: nel rigioco usare --senza-deviazioni")
                w2 = pesi_comuni(W2, regola)
                if np.array_equal(w2, wbar): lot2, reg2 = lot, dict(stato_lp="riuso: w̄ identico al bit")  # stesso programma, esito deterministico
                else:
                    lot2, reg2 = risolvi(X @ w2, *arg)
                regs.append(dict(cella=cella, replica=r, deviazione="raddoppia", nucleo=int(i), pesi=regola,
                                 wbar=" ".join(f"{v:.17g}" for v in w2), **reg2, versioni=VERSIONI))
                if lot2 is None:
                    scrivi_registro(); print(f"RIPIEGO §5.4: {cella} r={r} deviazione nucleo {i}", file=sys.stderr); sys.exit(3)
                devs.append(dict(cella=cella, replica=r, variante="B2", nucleo=int(i), deviazione="raddoppia", lotto=int(lot2[i])))
                tempi.append(dict(cella=cella, replica=r, variante="B2_raddoppia", secondi=time.perf_counter() - t1))
        print(f"{cella} r={r} {reg['stato_lp'][:1]} intero={reg['rilassamento_intero']} lp {reg['secondi_solutore']:.2f}s tot {sec:.2f}s", flush=True)
    gz = dict(method="gzip", mtime=0)
    pd.concat(esiti).to_csv(os.path.join(out, "esito_sigillato.csv.gz"), index=False, compression=gz)
    pd.DataFrame(devs, columns=["cella", "replica", "variante", "nucleo", "deviazione", "lotto"]).to_csv(
        os.path.join(out, "deviazioni.csv.gz"), index=False, compression=gz)
    pd.DataFrame(tempi).to_csv(os.path.join(out, "tempi.csv"), index=False); scrivi_registro()
    fl = ["esito_sigillato.csv.gz", "deviazioni.csv.gz", "tempi.csv", "b2_registro.csv"]
    with open(os.path.join(out, "SIGILLO.txt"), "w") as f:
        for n in fl: f.write(f"{hashlib.sha256(open(os.path.join(out, n), 'rb').read()).hexdigest()}  {n}\n")
        for r, h in hashes: f.write(f"replica {cella} B2 {r} {h}\n")


if __name__ == "__main__":
    a = [x for x in sys.argv[1:] if x != "--senza-deviazioni"]
    if len(a) != 4 or len(sys.argv) - 1 - len(a) > 1: sys.exit(__doc__)
    main(a[0], int(a[1]), int(a[2]), a[3], deviazioni="--senza-deviazioni" not in sys.argv)
