"""Pilota pre-congelamento (§9 della pre-registrazione congiunta): prova dei tempi B0-B6 e pilota di H-K4a.

Utilità, nuclei e segnali FINTI, seme pubblico 1. Nessun uso dei generatori della Base P, di _cache/ o del seme S.
Dai dati reali si usano solo le capacità dei 345 lotti del bacino (Base L v7) come pesi della regola del §5.4.
Non è un'implementazione ufficiale dei metodi: serve solo a misurare tempi e distorsione.
Uso: python3 run_pilota.py [R_pilota]   (scrive esito_pilota.json accanto allo script)
"""
import json, sqlite3, sys, time
from pathlib import Path
import numpy as np
from scipy.cluster.vq import kmeans2
from scipy.optimize import Bounds, LinearConstraint, milp
from scipy.sparse import coo_matrix, csr_matrix
from scipy.spatial.distance import pdist

QUI = Path(__file__).resolve().parent
SEME = 1                       # [H] seme pubblico del pilota (non è il 20261128 né S)
KAPPA = 4.86                   # §2.4, κ_T base
# categorie: 0 famiglie con minori, 1 anziani soli, 2 giovani soli e nuovi arrivi, 3 studenti, 4 giovani coppie, 5 nessuna
QB = [.117, .121, .177, .172, .0039, .409]                 # quote del bacino, §2.1
QR = [.157, .121, .175, .103, .004]                        # quote in T* (DD-1 b), §2.2 / §5.7
QC = 34721 / 171806                                        # riserva C = quota banda C in T*, §2.2
PT = 171806 / 343108                                       # quota di T* nel bacino (finto: Bernoulli)


def capacita_bacino():
    c = sqlite3.connect(QUI.parents[1] / 'esperimenti/L_lotti_v7/lotti_v7.gpkg')
    w = [r[0] for r in c.execute("select cap_far1 from lotti where classe='lotto edificabile' and id!='E00170'")]
    w += [r[0] for r in c.execute("select cap_recupero from lotti where classe='lotto da riusare' and cap_recupero>0")]
    assert len(w) == 345, len(w)
    return np.array(w, float)


def hamilton(tot, w):
    x = tot * np.asarray(w, float) / np.sum(w); f = np.floor(x).astype(int)
    f[np.argsort(-(x - f), kind='stable')[:tot - f.sum()]] += 1
    return f


def zeta(u): return (u - u.mean(1, keepdims=True)) / u.std(1, keepdims=True)


def istanza(r, L, N, W345):
    """Istanza finta G2 base. Flussi come §5.5 ma da SeedSequence(SEME); il 'segreto' è un altro seme pubblico."""
    f = [np.random.default_rng(s) for s in np.random.SeedSequence(SEME).spawn(r + 1)[r].spawn(7)]
    seg = [np.random.default_rng(s) for s in np.random.SeedSequence([SEME, 999, r]).spawn(3)]
    lotti = f[0].choice(345, L, replace=False)
    cat = f[1].choice(6, N, p=np.array(QB) / sum(QB))
    tstar = f[1].random(N) < PT
    isee = np.where(cat == 3, np.nan, f[1].uniform(0, 40000, N))                  # finto
    bandC = (isee > 10000) & (isee <= 16000)
    Q = max(L, int(round(tstar.sum() / KAPPA)))   # shortcut: §5.4 non dice cosa fare se Q < L (istanze piccole del §4.5.4)
    q = 1 + hamilton(Q - L, W345[lotti])                                         # §5.4 (1)+(2)
    ris = np.array([hamilton(ql, QR + [QC, max(0, 1 - sum(QR) - QC)])[:6] for ql in q])  # (L,6): 5 cat + C
    g = seg[0]                                                                   # utilità vere finte (forma G2)
    X = g.random((N, L, 5)); X[:, :, 2:] = g.random((L, 3))
    raw = g.uniform(-.5, 1, (N, L)); X[:, :, 1] = np.clip(raw, 0, 1)
    W = g.dirichlet(np.ones(5), N); tipo = g.integers(5, size=N)                 # 0 lessic.,1 omofilo,2 polar.,3 soglia,4 rumore
    kd, xs, thr = g.integers(5, size=N), g.random(N), g.uniform(.2, .6, N)
    U = np.einsum('nlj,nj->nl', X, W); u = U.copy(); n = np.arange(N)
    u[tipo == 0] = (10 * np.floor(3 * X[n, :, kd]) + X[:, :, 1])[tipo == 0]
    u[tipo == 2] = (-np.abs(X[:, :, 4] - xs[:, None]) + .01 * X[:, :, 1])[tipo == 2]
    u[tipo == 3] = (U - 10 * (X[:, :, 0] < thr[:, None]))[tipo == 3]
    u[tipo == 4] = (zeta(U) + g.standard_normal((N, L)))[tipo == 4]
    # shortcut: omofili con U ex ante (la quota s dopo l'assegnazione non serve per tempi e H-K4a pilota)
    u -= np.maximum(0, 1 - 2 * X[:, :, 0]) + np.maximum(0, -raw)                # termini α, λ con α=λ=1
    z = zeta(u)
    dich = W * np.exp(.3 * g.standard_normal((N, 5))); dich /= dich.sum(1, keepdims=True)
    uh = z + .3 * seg[1].standard_normal((N, L))                                  # autovalutazione, σ_self=0,3
    lot = f[2].permutation(N)                                                     # rango di lotteria (0 = migliore)
    return dict(L=L, N=N, q=q, ris=ris, cat=cat, bandC=bandC, tstar=tstar, isee=isee, X=X, z=z, uh=uh,
                dich=dich, tipo=tipo, lot=lot, f=f, seg=seg, r=r)


def considerato(I, K, mp, m, rng):
    N, L = I['uh'].shape; a = np.arange(N)[:, None]; inc = np.zeros((N, L), bool)
    if K is not None: inc[a, K] = True
    inc[a, np.argsort(-np.where(inc, -np.inf, I['uh']), 1)[:, :mp]] = True
    inc[a, np.argsort(-np.where(inc, -np.inf, rng.random((N, L))), 1)[:, :m]] = True
    return inc


def lista(I, inc, k=10): return np.argsort(-np.where(inc, I['uh'], -np.inf), 1)[:, :k]


# ---------- funzione di scelta con riserve (§5.1) e accettazione differita ----------
def scegli(cand, l, I, aperte=False):
    cand = cand[np.argsort(I['lot'][cand])]; tipo = np.full(len(cand), -1); r = I['ris'][l]
    if not aperte:
        for c in range(5): tipo[np.flatnonzero((I['cat'][cand] == c) & (tipo < 0))[:r[c]]] = c
        tipo[np.flatnonzero(I['bandC'][cand] & (tipo < 0))[:r[5]]] = 5
    tipo[np.flatnonzero(tipo < 0)[:I['q'][l] - (tipo >= 0).sum()]] = 6
    k = tipo >= 0
    return cand[k], tipo[k]


def da(I, lst, aperte=False):
    N, k = lst.shape; ptr = np.zeros(N, int); held = [np.zeros(0, int)] * I['L']; tp = [np.zeros(0, int)] * I['L']
    libero = np.arange(N)
    while True:
        att = libero[ptr[libero] < k]
        if not att.size: break
        prop = lst[att, ptr[att]]; ptr[att] += 1; rif = []
        for l in np.unique(prop):
            cand = np.concatenate([held[l], att[prop == l]])
            held[l], tp[l] = scegli(cand, l, I, aperte)
            rif.append(np.setdiff1d(cand, held[l]))
        libero = np.concatenate(rif)
    mu = np.full(N, -1); tipo = np.full(N, -1)
    for l in range(I['L']): mu[held[l]] = l; tipo[held[l]] = tp[l]
    return mu, tipo


def stabile(I, lst, mu):  # nessun nucleo è scelto da un lotto che preferisce al proprio (J=0 sulle liste)
    for i in range(I['N']):
        for l in lst[i]:
            if l == mu[i]: break
            assert i not in scegli(np.append(np.flatnonzero(mu == l), i), l, I)[0], (i, l)


def soglie(I, mu, tipo):
    """Soglia d'ingresso finale per tipo di posto (§3.9): inf se il tipo non è saturo, -inf se non ha posti."""
    L = I['L']; cut = np.full((7, L), -np.inf); lot = I['lot']
    for l in range(L):
        dentro = mu == l; nres = 0
        for t in range(6):
            sel = dentro & (tipo == t); nres += sel.sum()
            if I['ris'][l, t] > 0: cut[t, l] = lot[sel].max() if sel.sum() == I['ris'][l, t] else np.inf
        sel = dentro & (tipo == 6); po = I['q'][l] - nres
        if po > 0: cut[6, l] = lot[sel].max() if sel.sum() == po else np.inf
    libero = np.bincount(mu[mu >= 0], minlength=L) < I['q']
    lo = I['lot'][:, None]; c = np.minimum(I['cat'], 4)
    ott = libero[None, :] | (lo <= cut[6][None, :]) | ((I['cat'] < 5)[:, None] & (lo <= cut[c]))
    return ott | (I['bandC'][:, None] & (lo <= cut[5][None, :]))


# ---------- metodi (versioni da pilota) ----------
def B0(I):
    rng = np.random.default_rng(np.random.SeedSequence([20261128, I['r'], 0])); lib = I['q'].copy(); mu = np.full(I['N'], -1)
    for i in np.argsort(I['lot']):
        ok = np.flatnonzero(lib > 0)
        if not ok.size: break
        mu[i] = rng.choice(ok); lib[mu[i]] -= 1
    return mu


def B1(I):
    lst, _ = I['liste']; isee = np.where(np.isnan(I['isee']), 16000, I['isee'])           # DD-4 (a)
    pt = (16000 - isee) / 16000 * 4 + 2 + 10 * (I['cat'] == 1) + 10 * (I['cat'] == 0)  # monogenitore: dato assente nel finto
    lib = I['q'].copy(); mu = np.full(I['N'], -1)
    for i in np.lexsort((I['lot'], -pt)):
        for l in lst[i]:
            if lib[l] > 0: mu[i] = l; lib[l] -= 1; break
    return mu


def im(P, it=200):  # Independent Markets, Freeman et al. Def. 4.2 e 5.1, ricerca binaria (§5.7)
    n, m = P.shape; k = np.arange(n + 1)[:, None]
    med = lambda t: np.median(np.vstack([np.broadcast_to(np.minimum(t * (n - k), 1), (n + 1, m)), P]), 0)
    lo, hi = 0., 1.
    for _ in range(it):
        t = (lo + hi) / 2
        if med(t).sum() < 1: lo = t
        else: hi = t
    return med(hi), hi


def B2(I, limite=60, prima_lp=False, presolve=True):
    N, L = I['N'], I['L']; wb, _ = im(I['dich']); uh = I['X'] @ wb; M = 10 * uh.max()
    nx = N * L; gruppi = [I['cat'] == c for c in range(5)] + [I['bandC']]
    righe, colonne, rhs_lo = [], [], []  # vincoli di riserva solo dove r_gl > 0
    A1 = coo_matrix((np.ones(nx), (np.repeat(np.arange(N), L), np.arange(nx))), (N, nx + 6 * L))
    A2 = coo_matrix((np.ones(nx), (np.tile(np.arange(L), N), np.arange(nx))), (L, nx + 6 * L))
    for g, mem in enumerate(gruppi):
        for l in range(L):
            if I['ris'][l, g] == 0: continue
            idx = np.flatnonzero(mem) * L + l
            righe += [len(rhs_lo)] * (len(idx) + 1); colonne += list(idx) + [nx + g * L + l]; rhs_lo.append(I['ris'][l, g])
    A3 = coo_matrix((np.ones(len(righe)), (righe, colonne)), (len(rhs_lo), nx + 6 * L))
    c = np.concatenate([-uh.ravel(), np.full(6 * L, M)])
    cons = [LinearConstraint(csr_matrix(A1), -np.inf, 1), LinearConstraint(csr_matrix(A2), -np.inf, I['q'])]
    if rhs_lo: cons.append(LinearConstraint(csr_matrix(A3), rhs_lo, np.inf))
    arg = dict(constraints=cons, bounds=Bounds(0, np.r_[np.ones(nx), np.full(6 * L, np.inf)]))
    if prima_lp:  # variante del pilota: se il rilassamento continuo è già intero, è ottimo anche per il MILP
        res = milp(c, integrality=np.zeros(nx + 6 * L), **arg)
        if res.x is not None and np.all(np.minimum(res.x[:nx], 1 - res.x[:nx]) < 1e-6):
            x = res.x[:nx].reshape(N, L) > .5
            return np.where(x.any(1), x.argmax(1), -1), dict(stato='lp_intero', gap=0.0)
    res = milp(c, integrality=np.r_[np.ones(nx), np.zeros(6 * L)], options=dict(time_limit=limite, mip_rel_gap=1e-3, presolve=presolve), **arg)
    info = dict(stato=int(res.status), gap=None if getattr(res, 'mip_gap', None) is None else float(res.mip_gap))
    if res.x is None: return np.full(N, -1), dict(info, stato='nessuna_soluzione')   # caso non previsto dal §5.1
    x = res.x[:nx].reshape(N, L) > .5
    return np.where(x.any(1), x.argmax(1), -1), info


def tipo_posto(I, i, l, occ, riserve):
    """Posto ammissibile in un algoritmo a passaggio unico: prima la propria riserva, poi C, poi aperto."""
    if riserve:
        c = I['cat'][i]
        if c < 5 and occ[l, c] < I['ris'][l, c]: return c
        if I['bandC'][i] and occ[l, 5] < I['ris'][l, 5]: return 5
        return 6 if occ[l, 6] < I['q'][l] - I['ris'][l].sum() else -1
    return 6 if occ[l, 6] < I['q'][l] else -1


def B3(I, riserve):
    rng = np.random.default_rng(np.random.SeedSequence([20261128, I['r'], 3 if riserve else 8]))
    _, lab = kmeans2(I['dich'], I['L'], iter=100, minit='++', seed=rng)
    ud = np.einsum('nlj,nj->nl', I['X'], I['dich']); occ = np.zeros((I['L'], 7), int); mu = np.full(I['N'], -1)
    pieno = lambda: occ.sum(1) >= I['q']; residui = []
    gr = [np.flatnonzero(lab == g) for g in np.unique(lab)]
    for mem in sorted(gr, key=lambda m: I['lot'][m].min()):
        ok = ~pieno()
        if not ok.any(): break
        l = np.flatnonzero(ok)[np.argmax(ud[mem][:, ok].mean(0))]
        for i in mem[np.argsort(I['lot'][mem])]:
            t = tipo_posto(I, i, l, occ, riserve)
            if t < 0: residui.append(i)
            else: mu[i] = l; occ[l, t] += 1
    for i in sorted(residui, key=lambda i: I['lot'][i]):
        if pieno().all(): break
        for l in np.argsort(-ud[i]):
            t = tipo_posto(I, i, l, occ, riserve)
            if t >= 0: mu[i] = l; occ[l, t] += 1; break
    return mu


def B4(I, riserve, perc=75):
    lst, _ = I['liste']; d = I['dich']; omo = I['tipo'] == 1
    soglia = np.percentile(pdist(d, 'cityblock'), perc)
    occ = np.zeros((I['L'], 7), int); mu = np.full(I['N'], -1); memb = [[] for _ in range(I['L'])]

    def veto(i, l):
        m = np.array(memb[l], int)
        if not m.size: return False
        cats = np.append(I['cat'][m], I['cat'][i])
        quota = (cats[:-1, None] == cats[None, :]).sum(1) / len(cats)
        return bool(((omo[m]) & (quota < .5)).any() or ((~omo[m]) & (np.abs(d[m] - d[i]).sum(1) > soglia)).any())

    veti = 0
    for i in np.argsort(I['lot']):
        for l in lst[i]:
            t = tipo_posto(I, i, l, occ, riserve)
            if t < 0: continue
            if veto(i, l): veti += 1; continue
            mu[i] = l; occ[l, t] += 1; memb[l].append(i); break
    dev = 0                                    # deviazioni individualmente stabili (quota su tutti gli N)
    for i in range(I['N']):
        for l in lst[i]:
            if l == mu[i]: break
            if tipo_posto(I, i, l, occ, riserve) >= 0 and not veto(i, l): dev += 1; break
    return mu, dict(veti=veti, tasso_dev_is=dev / I['N'])


def B5(I): return da(I, I['liste'][0])[0]


def B6(I, placebo=False, gamma=0.0):
    """Tre proposte (A4 finto = top-K di w·x), due giri di feedback, insieme K+m'+m, spinta di forma A, DA."""
    N, L = I['N'], I['L']; a = np.arange(N)[:, None]; w = I['dich'].copy(); z = I['z']
    rf = np.random.default_rng(np.random.SeedSequence([SEME, 999, I['r']]).spawn(3)[2])   # flusso [3](c)
    rp = I['f5']()
    medz = np.median(z, 1)
    for giro in range(3):
        K = np.argsort(rp.random((N, L)), 1)[:, :5] if placebo else np.argsort(-np.einsum('nlj,nj->nl', I['X'], w), 1)[:, :5]
        if giro == 2: break
        acc = rf.random((N, 5)) < 1 / (1 + np.exp(-5 * (z[a, K] - medz[:, None])))
        for p in range(5):
            for q_ in range(5):
                s = acc[:, p] & ~acc[:, q_]
                if not s.any(): continue
                dx = I['X'][s, K[s, p]] - I['X'][s, K[s, q_]]
                w[s] += .1 * (1 - 1 / (1 + np.exp(-(w[s] * dx).sum(1))))[:, None] * dx
        w = np.maximum(w, 0); w /= w.sum(1, keepdims=True)
    inc = considerato(I, K, 5, 5, I['f4']())
    lst = lista(I, inc); ks = K[np.arange(N), np.argmax(I['uh'][a, K], 1)]
    spinto = (rf.random(N) < gamma) & (lst[:, 0] != ks)          # estrazione dopo il feedback: uguale per ogni γ
    for i in np.flatnonzero(spinto): lst[i] = np.r_[ks[i], lst[i][lst[i] != ks[i]]][:10]
    mu, tipo = da(I, lst)
    return mu, dict(K=K, inc=inc, ks=ks, tipo=tipo, lst=lst)


def stima_k4a(I, mu, info, ott=None):
    """§3.9: Ω_i = {ℓ*_i ∉ K_i}; γ̂ = Pr[μ(i)∈K_i | Ω_i]; p_ott con le soglie della stessa corsa."""
    N = I['N']; ott = soglie(I, mu, info['tipo']) if ott is None else ott
    cand = info['inc'] & ott; esiste = cand.any(1)
    ls = np.argmax(np.where(cand, I['z'], -np.inf), 1)
    inK = lambda l: (info['K'] == l[:, None]).any(1)
    om = esiste & ~inK(ls); mk = inK(mu) & (mu >= 0)
    g = mk[om].mean(); pott = ott[np.arange(N), info['ks']][om & ~mk].mean()
    return dict(gamma_hat=float(g), p_ott=float(pott), n_omega=int(om.sum()), n_senza_ott=int((~esiste).sum()))


# ---------- verifiche minime ----------
def verifiche():
    e1, t1 = im(np.array([[0, .5, .5, 0, 0], [1 / 3, 2 / 3, 0, 0, 0], [.9, 0, .1, 0, 0]]))
    assert np.allclose(e1, [1 / 3, 4 / 9, 2 / 9, 0, 0], atol=1e-6) and abs(t1 - 2 / 9) < 1e-6
    e2, _ = im(np.array([[.6, .1, .1, .1, .1], [.2] * 5, [0, 0, 0, 0, 1], [.4, .4, 0, .2, 0], [0, .5, .5, 0, 0]]))
    assert np.allclose(e2, [.2] * 5, atol=1e-6)
    assert np.allclose(im(np.array([[1, 0, 0, 0, 0]] * 3 + [[0, 1, 0, 0, 0]] * 2))[0], [.6, .4, 0, 0, 0], atol=1e-6)
    W = capacita_bacino()
    for r in range(20):                                  # §4.5 punto 4 in piccolo: L=5, N=30
        I = prepara(r, 5, 30, W)
        mu, tipo = da(I, I['liste'][0]); stabile(I, I['liste'][0], mu)
        assert (np.bincount(mu[mu >= 0], minlength=5) <= I['q']).all()
        for f in (lambda: B0(I), lambda: B1(I), lambda: B3(I, True), lambda: B4(I, True)[0], lambda: B6(I)[0]):
            m = f(); assert (np.bincount(m[m >= 0], minlength=5) <= I['q']).all()
    return W


def prepara(r, L, N, W):
    I = istanza(r, L, N, W)
    I['f4'] = lambda: np.random.default_rng(np.random.SeedSequence(SEME).spawn(r + 1)[r].spawn(7)[4])
    I['f5'] = lambda: np.random.default_rng(np.random.SeedSequence(SEME).spawn(r + 1)[r].spawn(7)[5])
    I['liste'] = (lambda inc: (lista(I, inc), inc))(considerato(I, None, 5, 10, I['f4']()))
    return I


# ---------- celle del §5.6 e conteggio delle esecuzioni per variante ----------
V = ['B0', 'B1', 'B2', 'B2_NP', 'B2_LP', 'B3R', 'B3_0', 'B4R', 'B4_0', 'B5', 'B6', 'B6P']
TUTTI = set(V); PREF = TUTTI - {'B0'}; LISTE = {'B1', 'B4R', 'B4_0', 'B5', 'B6', 'B6P'}
RIS = {'B2', 'B2_NP', 'B2_LP', 'B3R', 'B4R', 'B5', 'B6', 'B6P'}
CELLE = [('principali', 4, 500, TUTTI), ('reddito', 8, 500, TUTTI), ('studenti S2', 2, 200, TUTTI),
         ('DD-1 a,c x G1,G2', 4, 200, TUTTI), ('canoni S3', 1, 200, TUTTI), ('kappa', 4, 200, TUTTI),
         ('FAR', 2, 200, TUTTI), ('costo', 4, 200, PREF), ('sigma_self x G1,G2', 4, 200, LISTE),
         ("m'=0", 1, 200, LISTE), ('m in {0,L}', 2, 200, LISTE), ('K, beta, passo', 6, 200, {'B6', 'B6P'}),
         ('veto 90/95', 2, 200, {'B4R', 'B4_0'}), ('riserve', 4, 200, RIS), ('pesi comuni', 2, 200, {'B2', 'B2_NP', 'B2_LP'}),
         ('lotti', 3, 200, TUTTI), ('G3', 2, 200, PREF), ('H-K4a gamma,delta', 4, 200, {'B6'})]
# deviazioni §3.6: 100 repliche x 20 nuclei x deviazioni che cambiano l'input della variante [I]
NDEV = dict(B0=0, B1=2, B2=1, B2_NP=1, B2_LP=1, B3R=1, B3_0=1, B4R=3, B4_0=3, B5=2, B6=4, B6P=0)


def esecuzioni(v, R_sens=200):  # R_sens=100: passo (2) della catena di ripiego del §5.4
    return sum(n * (R if R == 500 else R_sens) for _, n, R, s in CELLE if v in s) + 100 * 20 * NDEV[v]


def prova_tempi(L, N, W, rep=3):
    t = {v: [] for v in V}; extra = []
    for r in range(rep):
        I = prepara(r, L, N, W)
        corse = dict(B0=lambda: B0(I), B1=lambda: B1(I), B2=lambda: B2(I), B2_NP=lambda: B2(I, presolve=False), B2_LP=lambda: B2(I, prima_lp=True), B3R=lambda: B3(I, True),
                     B3_0=lambda: B3(I, False), B4R=lambda: B4(I, True), B4_0=lambda: B4(I, False),
                     B5=lambda: B5(I), B6=lambda: B6(I), B6P=lambda: B6(I, placebo=True))
        for v, f in corse.items():
            t0 = time.perf_counter(); out = f(); t[v].append(time.perf_counter() - t0)
            mu = out[0] if isinstance(out, tuple) else out
            assert (np.bincount(mu[mu >= 0], minlength=L) <= I['q']).all(), v
            if isinstance(out, tuple) and v in ('B2', 'B2_NP', 'B2_LP', 'B4R', 'B4_0'): extra.append(dict(v=v, r=r, **out[1]))
        print(f'  replica {r}: ' + ' '.join(f'{v}={t[v][-1]:.1f}s' for v in V), flush=True)
    med = {v: float(np.median(t[v])) for v in V}
    def agenti(Rs):
        o = {v: esecuzioni(v, Rs) * med[v] / 3600 for v in V}
        return dict(B0=o['B0'], B1=o['B1'], B2=o['B2'], B2_NP=o['B2_NP'], B2_LP=o['B2_LP'], B3=o['B3R'] + o['B3_0'],
                    B4=o['B4R'] + o['B4_0'], B5=o['B5'], B6=o['B6'] + o['B6P'])
    return dict(L=L, N=N, Q_medio=float(np.mean([prepara(r, L, N, W)['q'].sum() for r in range(rep)])),
                secondi_per_replica=t, mediana_s=med, esecuzioni=dict((v, esecuzioni(v)) for v in V),
                ore_per_agente=agenti(200), ore_per_agente_sens_R100=agenti(100), dettagli=extra)


def boot(x, B=10000, seme=20261129):
    x = np.asarray(x); rng = np.random.default_rng(seme)
    m = x[rng.integers(len(x), size=(B, len(x)))].mean(1)
    return [float(x.mean()), float(np.percentile(m, 2.5)), float(np.percentile(m, 97.5))], m


def pilota_k4a(L, N, W, R):
    righe = []
    for r in range(R):
        I = prepara(1000 + r, L, N, W)                    # repliche diverse da quelle della prova dei tempi
        mu0, inf0 = B6(I); s0 = stima_k4a(I, mu0, inf0); ott0 = soglie(I, mu0, inf0['tipo'])
        riga = dict(r=r, **{k + '_0': v for k, v in s0.items()})
        for g in (.1, .3):
            mu, inf = B6(I, gamma=g)
            riga[f'gamma_hat_{g}'] = stima_k4a(I, mu, inf)['gamma_hat']                      # Ω dalla corsa con γ
            riga[f'gamma_hat_{g}_omega0'] = stima_k4a(I, mu, inf, ott0)['gamma_hat']          # Ω dalla corsa γ=0 [variante]
        righe.append(riga); print(f'  H-K4a replica {r}: γ̂(0)={s0["gamma_hat"]:.3f} p_ott={s0["p_ott"]:.3f}', flush=True)
    return dict(tutte=riassunto(righe), prime_200=riassunto(righe[:200]), repliche=righe)


def riassunto(righe):
    R = len(righe)
    g0 = np.array([x['gamma_hat_0'] for x in righe]); po = np.array([x['p_ott_0'] for x in righe])
    out = dict(R=R, gamma_hat_0=boot(g0)[0], p_ott=boot(po)[0], repliche_p_ott_zero=int((po == 0).sum()),
               n_omega_mediana=float(np.median([x['n_omega_0'] for x in righe])), n_senza_ottenibile_mediana=float(np.median([x['n_senza_ott_0'] for x in righe])))
    rng = np.random.default_rng(20261129); idx = rng.integers(R, size=(10000, R))
    tost = lambda bm, g: [float((1 + (bm <= g - .05).sum()) / (len(bm) + 1)), float((1 + (bm >= g + .05).sum()) / (len(bm) + 1))]
    for g in (.1, .3):
        for suf in ('', '_omega0'):
            gg = np.array([x[f'gamma_hat_{g}{suf}'] for x in righe])
            with np.errstate(divide='ignore', invalid='ignore'): gt = (gg - g0) / ((1 - g0) * po)   # γ̃ per replica
            ok = np.isfinite(gt); (m, lo, hi), bm = boot(gt[ok])
            # stimatore di rapporto: medie sulle repliche, poi rapporto; bootstrap delle repliche
            rap = lambda i: (gg[i].mean(-1) - g0[i].mean(-1)) / ((1 - g0[i].mean(-1)) * po[i].mean(-1))
            br = rap(idx); pr = tost(br, g)
            out[f'gamma_tilde_{g}{suf}'] = dict(
                per_replica=dict(media_IC95=[m, lo, hi], repliche_escluse=int((~ok).sum()), p_TOST=tost(bm, g),
                                 passa=bool(max(tost(bm, g)) <= .025)),
                rapporto=dict(stima_IC95=[float(rap(np.arange(R))), float(np.percentile(br, 2.5)), float(np.percentile(br, 97.5))],
                              p_TOST=pr, passa=bool(max(pr) <= .025)))
    return out


if __name__ == '__main__':
    R_pil = int(sys.argv[1]) if len(sys.argv) > 1 else 50
    W = verifiche(); print('verifiche ok', flush=True)
    esito = dict(seme=SEME, nota='utilità FINTE; non un esito di metodo', verifiche='IM esempi 1-3; DA stabile e capacità su 20 istanze L=5 N=30')
    esito['tempi'] = [prova_tempi(40, 8000, W)]
    budget_ok = lambda T: max(v for k, v in T['ore_per_agente'].items() if k not in ('B2_NP', 'B2_LP')) <= 72   # regola letterale
    esito['tempi'].append(prova_tempi(20, 4000, W))   # sempre, per confronto
    scelta = next((T for T in esito['tempi'] if budget_ok(T)), esito['tempi'][-1])
    esito['dimensione_risultante'] = dict(L=scelta['L'], N=scelta['N'], nel_budget=budget_ok(scelta), regola='B2 con opzioni HiGHS predefinite')
    esito['H_K4a'] = {f"{L}x{N}": pilota_k4a(L, N, W, R_pil) for L, N in ((40, 8000), (20, 4000))}
    (QUI / 'esito_pilota.json').write_text(json.dumps(esito, indent=1, ensure_ascii=False, default=lambda o: o.tolist()))
    print(json.dumps({k: esito[k] for k in ('dimensione_risultante',)}, ensure_ascii=False))
