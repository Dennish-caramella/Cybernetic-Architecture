"""Valutatore del confronto cieco B0-B6 (congiunta §3, §4, §5.2 p.5-6; D12 h). Scelte [H] di lettura: esecuzioni/00_preregistrazione.txt (H-V*).

Due fasi, separate per la cecità (§5.2 p.6):
  python3 -I valuta.py metriche <dati>[::<SIGILLO.txt>] [...]   metriche per replica sui codici anonimi; nessuna chiave
     <dati> = cartella degli esiti .csv.gz (es. esperimenti/_cache/sigilli/<metodo>/, fuori da git); SIGILLO.txt è in <dati>
     oppure nel percorso dopo '::' (copia nel repo, esperimenti/B<n>_<nome>/sigillo/SIGILLO.txt). Senza SIGILLO.txt si ferma.
  python3 -I valuta.py decidi <chiave.json>                 regola del §4 dopo la chiave {codice: variante}
Variabili d'ambiente: PREP_ISTANZE (istanze pubbliche), PREP_VERI (veri, solo dopo i sigilli), CONFRONTO_LAVORO (cache degli
esiti, fuori dal repo), CONFRONTO_OUT (tabelle; default risultati/ qui accanto), PREP_SEME (facoltativa: controllo dell'hash di S).
Sigilli in .csv.gz (deviazione del 29/11), colonne di INTERFACCIA.md §3; spinta.csv.gz con colonna `variante` (codice di B6)."""
import glob, hashlib, json, os, sys
import numpy as np, pandas as pd
from scipy import stats

QUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.abspath(os.path.join(QUI, "..", "preparatore")))
import nuclei_sim as ns  # API pubblica: istanza, criteri; _std è la standardizzazione usata anche da veri.py

SEME_BOOT, B_BOOT, ALFA = 20261129, 10000, 0.025
SHA_S = "d26e5d68f14f4d9bc6a6d2ffad007cdc3bdd1aa42803316ab01fe5841da6d9af"
PRINCIPALI = ["G1_base", "G2_base", "G1_S5_conviventi", "G2_S5_conviventi"]
REDDITO = ["S9_q05", "S9_q09", "S10_s0", "S10_s1"]
T6 = [1, 2, 4, 5, 0]  # famiglie, anziani soli, giovani soli e nuovi arrivati, nessuna categoria, studenti (DD-1 b)
SPINTE = ("spintaA0.1", "spintaA0.3", "spintaB0.5", "spintaB1.0")  # celle <pre>_<spinta>, pre = G2 (base) o G2_<scenario di reddito>
SENZA_C = {"G1_base": "G1_ris_senza_C", "G2_base": "G2_ris_senza_C", "G1_S5_conviventi": "G1_S5_ris_senza_C", "G2_S5_conviventi": "G2_S5_ris_senza_C"}


CELLA_TBAR = "tbar_raggiungibili"  # suffisso della cella "t̄ con i non raggiungibili esclusi" (G1_…, G2_…; deviazione 1/12) [H-V25: nome da confermare]


def fermate(ist, e, msk):
    """Deviazione 1/12 (1): quota dei nuclei di msk assegnati a lotti con accesso a una fermata servita > 1.200 s e (descrittiva) in
    (850; 1.200] s, campo per lotto `accesso_fermata_s`; denominatore = assegnati di msk [H-V24]. NaN se il campo manca."""
    a = msk & (e >= 0)
    if "accesso_fermata_s" not in ist or not a.any(): return dict(fermata_oltre1200=np.nan, fermata_850_1200=np.nan)
    s = np.asarray(ist["accesso_fermata_s"], float)[e[a]]
    return dict(fermata_oltre1200=float(np.mean(s > 1200)), fermata_850_1200=float(np.mean((s > 850) & (s <= 1200))))


def base_spinta(cella):
    """Cella senza spinta (corsa gamma = delta = 0) di una cella con spinta; None se la cella non ha spinta."""
    if "_spinta" not in cella: return None
    pre = cella.split("_spinta")[0]; return "G2_base" if pre == "G2" else pre
OUT = lambda: os.environ.get("CONFRONTO_OUT", os.path.join(QUI, "risultati"))


def sha(b): return hashlib.sha256(b).hexdigest()


def sha_replica(lotto, tipo): return sha(np.asarray(lotto, "<i4").tobytes() + np.asarray(tipo, "<i1").tobytes())


# ---------------------------------------------------------------- metriche su un esito (una replica, una variante)

def ranghi(u, e):
    """Rango vero del lotto assegnato (1 = migliore; parità a rango medio [H-V3]); NaN per gli esclusi."""
    N = len(e); a = e >= 0; uc = np.where(a, u[np.arange(N), np.maximum(e, 0)], np.nan)[:, None]
    return np.where(a, 1 + (u > uc).sum(1) + ((u == uc).sum(1) - 1) / 2, np.nan)


def _gruppo_posto(ist, t):  # gruppo di posto dell'occupante: 0-5 riserva della propria categoria, 6 riserva C, 7 aperto
    return np.where(t == 0, ist["cat"], np.where(t == 1, 6, 7))


def _diritto(ist):  # (N,8): i ha diritto al gruppo
    cat = ist["cat"]; d = np.ones((len(cat), 8), bool); d[:, :6] = cat[:, None] == np.arange(6); d[:, 6] = ist["banda"] == 1
    return d


def invidia(ist, u, e, t):
    """J (§3.2) su T*: i invidia se esiste l e un occupante k di l con u_il > u_i,mu(i) e i pi_l k. Priorità sul posto di k
    (tipo dal sigillo): chi ha diritto al gruppo precede, poi la lotteria (§3.0) [H-V4]. Esclusi: u = -inf."""
    N, L = u.shape; a = e >= 0; g = _gruppo_posto(ist, t)
    key = np.where(_diritto(ist), 0, N) + ist["lotteria"].astype(np.int64)[:, None]
    mk = np.full((L, 8), -1, np.int64); np.maximum.at(mk, (e[a], g[a]), key[a, g[a]])
    batte = (key[:, None, :] < mk[None, :, :]).any(2)
    ui = np.where(a, u[np.arange(N), np.maximum(e, 0)], -np.inf)
    return (batte & (u > ui[:, None])).any(1)[ist["in_T"]].mean()


def ottenibili(ist, e, t):
    """(N,L) lotti ottenibili a fine corsa (§3.9, ambiguità 12) [H-V10]. Per ogni gruppo a cui i ha diritto: entra se il gruppo ha
    posti non presi da chi ne ha diritto (riserve) o il lotto ha posti liberi (aperti), oppure se la sua lotteria precede quella
    dell'ultimo ammesso del gruppo. Il proprio lotto è sempre ottenibile."""
    N = len(e); L = len(ist["q"]); a = e >= 0; g = _gruppo_posto(ist, t); lot = ist["lotteria"]
    n = np.zeros((L, 8), int); np.add.at(n, (e[a], g[a]), 1)
    mx = np.full((L, 8), -1); np.maximum.at(mx, (e[a], g[a]), lot[a])
    cap = np.zeros((L, 8), int); cap[:, :5] = ist["R"][:, :5]; cap[:, 6] = ist["R"][:, 5]
    vuoto = n < cap; vuoto[:, 7] = n.sum(1) < ist["q"]; cap[:, 7] = ist["q"]
    o = (_diritto(ist)[:, None, :] & (cap > 0)[None] & (vuoto[None] | (lot[:, None, None] < mx[None]))).any(2)
    o[np.flatnonzero(a), e[a]] = True
    return o


def considerati(ist, uhat, prop):
    """Insieme considerato C_i (§5.3, DD-7 a): la stessa funzione del simulatore, per non avere due copie della regola."""
    return ns._considerati(ist["par"], uhat, ist["perm4"].astype(int), np.asarray(prop))


def omega(ist, u, uhat, e, t, K):
    """Conteggi del §3.9 su tutti gli N: a (Omega e mu in K), o (Omega), b (Omega, mu fuori K, k* ottenibile), o1 (Omega, mu fuori K)."""
    N = len(e); ii = np.arange(N); O = ottenibili(ist, e, t); ok = considerati(ist, uhat, K) & O
    ls = np.where(ok, u, -np.inf).argmax(1); Om = ok.any(1) & ~(K == ls[:, None]).any(1)
    muK = (K == e[:, None]).any(1) & (e >= 0); ks = K[ii, uhat[ii[:, None], K].argmax(1)]
    return dict(om_a=(Om & muK).sum(), om_o=Om.sum(), om_b=(Om & ~muK & O[ii, ks]).sum(), om_o1=(Om & ~muK).sum(), a_sys=muK.mean(), I_exc=(Om & muK).sum() / N)


def diversita(ist, e, k, ncl):
    """D-tilde (§3.4): media dei Simpson dei lotti con almeno 2 assegnati (tutti gli assegnati [H-V6]) / Simpson del bacino dell'istanza."""
    a = e >= 0; n = np.zeros((len(ist["q"]), ncl)); np.add.at(n, (e[a], k[a]), 1); nl = n.sum(1); m = nl >= 2
    p = np.bincount(k, minlength=ncl) / len(k); Dpop = 1 - (p ** 2).sum()
    if not m.any() or Dpop == 0: return np.nan
    return (nl[m] * (1 - ((n[m] / nl[m, None]) ** 2).sum(1))).sum() / nl[m].sum() / Dpop


def esposizione(ist, e, A, ns_):
    """E (§3.5): corr(y_i, media di y degli altri non studenti del lotto) su A senza studenti. y = rango del netto equivalente dei
    veri (`netto_eq`, INTERFACCIA 1-bis §4) fra i non studenti dell'istanza; ripiego sull'ISEE proxy solo con veri senza netto_eq."""
    v = ist["netto_eq"] if "netto_eq" in ist else ist["isee"]
    y = np.full(len(e), np.nan); y[ns_] = stats.rankdata(v[ns_]); L = len(ist["q"]); m = (e >= 0) & ns_
    s = np.bincount(e[m], y[m], L); c = np.bincount(e[m], None, L); j = A & ns_
    cj = c[e[j]] - 1; ok = cj > 0
    if ok.sum() < 3: return np.nan
    return np.corrcoef(y[j][ok], ((s[e[j]] - y[j]) / np.maximum(cj, 1))[ok])[0, 1]


def controlli(ist, e, t):
    """§4.5 p.2: capacità, riserve occupate solo da chi ne ha diritto e non oltre R, coerenza lotto/tipo, righe mancanti (-2)."""
    L = len(ist["q"]); a = e >= 0; n = np.bincount(e[a], None, L); cat = ist["cat"]
    r0 = np.zeros((L, 6)); m0 = a & (t == 0); np.add.at(r0, (e[m0], cat[m0]), 1)
    m1 = a & (t == 1); r1 = np.bincount(e[m1], None, L)
    return dict(viol_cap=int((n > ist["q"]).sum()), viol_ris=int((r0[:, :5] > ist["R"][:, :5]).sum() + (r0[:, 5] > 0).sum()
                + (r1 > ist["R"][:, 5]).sum() + (m1 & (ist["banda"] != 1)).sum()),
                incoerenti=int(((e == -1) != (t == -1)).sum() + (e >= L).sum()), mancanti=int((e == -2).sum()))


def metriche(ist, u, e, t, X, P, c, omofilo):
    """Tutte le metriche del §3 per un esito (tranne G, Omega e quelle per sottogruppo). A = assegnati di T*."""
    N, L = u.shape; e = np.asarray(e, int); t = np.asarray(t, int); ok = controlli(ist, e, t)
    e = np.where(e < 0, -1, e); a = e >= 0; T = ist["in_T"]; A = a & T; stud = ist["origine"] == 2; ns_ = ~stud
    rk = ranghi(u, e); B = ist["budget"]; ii = np.arange(N); cA = np.where(a, c[ii, np.maximum(e, 0)], np.nan)
    sost = cA <= B; classe = ist["classe"][np.maximum(e, 0)]; dev = ist["canone_omi"][np.maximum(e, 0)] * ist["mq"] <= B
    An = A & ns_; band = ist["banda"]; C = band == 1
    m = dict(ok, T_ist=int(T.sum()), nA=int(A.sum()), rbar=np.nanmean((rk[A] - 1) / (L - 1)) if A.any() else np.nan,
             T3=np.mean(rk[A] <= 3) if A.any() else np.nan,
             rbar_escl=np.mean(np.where(A, (rk - 1) / L, 1.0)[T]),  # esclusi a rango L+1, normalizzato su L [H-V5]
             J=invidia(ist, u, e, t), e=1 - A.sum() / T.sum(), V=1 - a.sum() / ist["q"].sum())
    for k in range(6):
        Tk = T & (ist["cat"] == k); m[f"e{k}"] = 1 - (A & Tk).sum() / Tk.sum() if Tk.any() else np.nan
        m[f"X{k}"] = m[f"e{k}"] / m["e"] if m["e"] > 0 else np.nan
    sm = lambda x, msk: x[msk].mean() if msk.any() else np.nan
    m.update(Scoop=sm(sost, An), Scoop_nuovi=sm(sost, An & (classe != 1)), Scoop_riuso=sm(sost, An & (classe == 1)),
             Scoop_C_nuovi=sm(sost, An & C & (classe != 1)), Scoop_C_riuso=sm(sost, An & C & (classe == 1)),
             Sdev=sm(dev, An & ~np.isnan(ist["canone_omi"][np.maximum(e, 0)])))
    eta4 = np.where(stud, 3, np.minimum(ist["eta"], 2))
    m.update(Dcat=diversita(ist, e, ist["cat"].astype(int), 6), Deta=diversita(ist, e, eta4.astype(int), 4), E=esposizione(ist, e, A, ns_))
    fa = np.bincount(band[An], None, 4) / max(An.sum(), 1); ft = np.bincount(band[T & ns_], None, 4) / (T & ns_).sum()
    m.update(Scr=0.5 * np.abs(fa - ft).sum() if An.any() else np.nan, quotaC_A=fa[1], quotaC_T=ft[1], dC=fa[1] - ft[1],
             q10_A=fa[0], q16_A=fa[0] + fa[1], q16_T=ft[0] + ft[1], d16=fa[0] + fa[1] - ft[0] - ft[1],
             stud_rapporto=(sm(stud, A) / sm(stud, T)) if (T & stud).any() else np.nan,
             cap_stud=(a & stud).sum() / ist["q"].sum())
    # tenuta (§3.11) [H-V8]: esce se c > 1,1 B, rango vero nell'ultimo quarto (> 3L/4), omofilo con quota della propria categoria < 0,2
    ncat = np.zeros((L, 6)); np.add.at(ncat, (e[a], ist["cat"][a]), 1); nl = ncat.sum(1)
    q = np.where(a, ncat[np.maximum(e, 0), ist["cat"]] / np.maximum(nl[np.maximum(e, 0)], 1), 1)
    esce = (cA > 1.1 * B) | (rk > 0.75 * L) | (omofilo & (q < 0.2))
    m["Ten"] = 1 - esce[A].mean() if A.any() else np.nan
    m.update(fermate(ist, e, T))
    return m, rk


def sottogruppi(ist, rk, e, c):
    """§2.3: per gruppo di T*, n, assegnati, rango medio, T3, esclusione, sostenibilità. Ancore fuori Milano: campo assente [L]."""
    T = ist["in_T"]; st = ist["origine"] == 2; L = len(ist["q"]); a = e >= 0
    sost = np.where(a, c[np.arange(len(e)), np.maximum(e, 0)] <= ist["budget"], False)
    G = {f"cat{k}": ist["cat"] == k for k in range(6)}
    G.update({f"banda{b}": ist["banda"] == b for b in range(4)})
    G.update(fg_omi=ist["fg_omi"] & ~st, fg_annunci=ist["fg_annunci"] & ~st, stud_dsu1=st & (ist["dsu"] == 1), stud_dsu0=st & (ist["dsu"] == 0))
    if "fuori_milano" in ist: G["fuori_milano"] = ist["fuori_milano"].astype(bool)
    out = []
    for g, msk in G.items():
        g_T = T & msk; g_A = g_T & a; nA = int(g_A.sum())
        out.append(dict(gruppo=g, nT=int(g_T.sum()), nA=nA, rbar=np.mean((rk[g_A] - 1) / (L - 1)) if nA else np.nan,
                        T3=np.mean(rk[g_A] <= 3) if nA else np.nan, e=1 - nA / g_T.sum() if g_T.any() else np.nan,
                        Scoop=np.nan if (msk & st).all() or not nA else sost[g_A].mean(), **fermate(ist, e, g_T)))
    return out


def autovalutazione(ist):
    import veri
    z = ns._std(veri.utilita(ist)); gb = veri.flussi(ist["par"]["r"])[1]
    return z + ist["par"]["sigma"] * gb.standard_normal(z.shape)


# ---------------------------------------------------------------- fase 1: lettura dei sigilli e metriche per replica

def leggi_sigilli(cartelle, lavoro):
    """Controlla gli SHA-256 dei file in SIGILLO.txt e distribuisce gli esiti in memmap (2,R,N) int8 per (cella, variante)."""
    mm, prop, dev, b4, rep = {}, {}, [], [], {}
    par = {}
    def P(cella):
        if cella not in par: par[cella] = ns.istanza(cella, 0)["par"]
        return par[cella]
    def apri(diz, cella, var, forma, nome):
        if (cella, var) not in diz:
            diz[(cella, var)] = np.lib.format.open_memmap(os.path.join(lavoro, f"{nome}__{cella}__{var}.npy"), "w+", np.int8, forma)
            diz[(cella, var)][:] = -2
        return diz[(cella, var)]
    for arg in cartelle:
        d, _, fs = arg.partition("::"); fs = fs or os.path.join(d, "SIGILLO.txt")
        righe = [x.split() for x in open(fs).read().splitlines() if x.strip()]
        for x in righe:
            if len(x) == 2 and os.path.exists(os.path.join(d, x[1])):  # i file assenti in <dati> (tempi.csv nel repo) si controllano lì
                assert sha(open(os.path.join(d, x[1]), "rb").read()) == x[0], f"SHA-256 di {d}/{x[1]} diverso dal sigillo"
            elif len(x) == 2 and x[1].endswith(".csv.gz"): raise FileNotFoundError(f"{x[1]} sigillato ma assente in {d}")
            elif len(x) == 5 and x[0] == "replica": rep[(x[1], x[2], int(x[3]))] = x[4]
        for f, tab in (("esito_sigillato.csv.gz", 0), ("spinta.csv.gz", 1)):
            if not os.path.exists(os.path.join(d, f)): continue
            for ch in pd.read_csv(os.path.join(d, f), chunksize=4_000_000, dtype={"cella": str, "variante": str}):
                if tab: ch["variante"] = ch["variante"] if "variante" in ch else os.environ["CONFRONTO_SPINTA_VARIANTE"]
                for (cella, var), g in ch.groupby(["cella", "variante"]):
                    p = P(cella); x = apri(mm, cella, var, (2, p["R"], p["N"]), "esito")
                    x[0, g.replica.values, g.nucleo.values] = g.lotto.values; x[1, g.replica.values, g.nucleo.values] = g.tipo_posto.values
        f = os.path.join(d, "proposte.csv.gz")
        if os.path.exists(f):
            for ch in pd.read_csv(f, chunksize=4_000_000, dtype={"cella": str, "variante": str}):
                ch = ch[ch.giro == 3]
                for (cella, var), g in ch.groupby(["cella", "variante"]):
                    p = P(cella); x = apri(prop, cella, var, (p["R"], p["N"], p["K"]), "proposte")
                    x[g.replica.values, g.nucleo.values, g.posizione.values] = g.lotto.values
        for f, lst in (("deviazioni.csv.gz", dev), ("b4_registro.csv.gz", b4)):
            if os.path.exists(os.path.join(d, f)): lst.append(pd.read_csv(os.path.join(d, f), dtype={"cella": str, "variante": str}))
    for x in list(mm.values()) + list(prop.values()): x.flush()
    return mm, prop, (pd.concat(dev) if dev else None), (pd.concat(b4) if b4 else None), rep


def fase_metriche(cartelle):
    import veri
    if "PREP_SEME" in os.environ: assert sha(os.environ["PREP_SEME"].encode()) == SHA_S, "hash di S diverso dal §5.5 (arresto, §8 p.7)"
    lavoro = os.environ["CONFRONTO_LAVORO"]; os.makedirs(lavoro, exist_ok=True); os.makedirs(OUT(), exist_ok=True)
    mm, prop, dev, b4, rep = leggi_sigilli(cartelle, lavoro)
    man = json.load(open(os.path.join(os.environ["PREP_VERI"], "MANIFEST.json")))
    json.dump(dict(seme_vero=man.get("seme_vero"), manifest_sha=sha(json.dumps(man, sort_keys=True).encode())), open(os.path.join(OUT(), "veri.json"), "w"))  # veri finti? (MANIFEST)
    celle = sorted({c for c, _ in mm}); rk_main = {}; tab = os.path.join(lavoro, "tabelle"); os.makedirs(tab, exist_ok=True)
    for cella in celle:
        if os.environ.get("CONFRONTO_RIPRENDI") and (cella not in PRINCIPALI or os.environ["CONFRONTO_RIPRENDI"] == "tutte") and all(os.path.exists(os.path.join(tab, f"{n}__{cella}.csv.gz")) for n in ("metriche", "sottogruppi", "deterministiche")):
            continue  # dev. 9/12: ripresa dopo un riavvio; celle già scritte (le principali si rifanno per i ranghi in memmap)
        righe, sotto, det = [], [], []  # scritte per cella: la memoria resta piccola sull'intera campagna
        par = ns.istanza(cella, 0)["par"]; rif = f"{par['gen'].split('_')[0]}_base"
        codici = {v: mm[(cella, v)] for c, v in mm if c == cella}; propri = set(codici)
        if base_spinta(cella) is None:  # riuso dell'esito della cella principale per le varianti assenti (§5.4, "cambia input" = 0) [H-V12]
            codici.update({v: x[:, :par["R"]] for (c, v), x in mm.items() if c == rif and v not in codici})  # dev. 8/12: prime R repliche (§5.5)
        presenti = np.flatnonzero(np.any([(x[0] != -2).any(1) for x in codici.values()], 0))  # repliche con almeno un esito
        for r in presenti[presenti < par["R"]]:
            r = int(r); ist = ns.istanza(cella, r); X, Pn, c = ns.criteri(ist); N, L = c.shape
            V = veri.param(ist)
            if "netto_eq" in V: ist["netto_eq"] = V["netto_eq"][ist["riga"]]  # E (§3.5): netto equivalente dei veri
            omof = (V["tipo"][ist["riga"]] == 1) if "tipo" in V else np.zeros(N, bool)
            u0 = None if par["gen"] == "G2" else veri.utilita(ist); uh = None
            det.append(dict(cella=cella, replica=r, Q=int(ist["q"].sum()), **{f"q_{p}": float(np.percentile(ist["q"], p)) for p in (0, 25, 50, 75, 100)},
                            **{f"stud_sost_{k}_dsu{s}": float(np.mean((ist["cstar"][ist["classe"] == (k == "riuso")][0] * ist["mq"] / 12 <= ist["budget"])[(ist["origine"] == 2) & (ist["dsu"] == s)]))
                               if ((ist["classe"] == (k == "riuso")).any() and ((ist["origine"] == 2) & (ist["dsu"] == s)).any()) else np.nan
                               for k in ("nuovo", "riuso") for s in (0, 1)}))
            for var, x in codici.items():
                if r >= x.shape[1] or (x[0, r] == -2).all(): continue
                e, t = x[0, r].astype(int), x[1, r].astype(int)
                u = u0 if u0 is not None else veri.utilita(ist, np.where(e < 0, -1, e))
                m, rk = metriche(ist, u, e, t, X, Pn, c, omof)
                h = rep.get((cella, var, r)); m["sha_ok"] = np.nan if h is None else float(h == sha_replica(e, t))
                bs = base_spinta(cella); kc = (cella, var) if (cella, var) in prop else ((bs, var) if bs and (bs, var) in prop else None)
                if kc is not None and r < prop[kc].shape[0] and (prop[kc][r] >= 0).all():
                    if uh is None: uh = autovalutazione(ist)
                    m.update(omega(ist, u, uh, np.where(e < 0, -1, e), t, prop[kc][r].astype(int)))
                righe.append(dict(cella=cella, variante=var, replica=r, riuso=var not in propri, **m))
                sotto += [dict(cella=cella, variante=var, replica=r, **s) for s in sottogruppi(ist, rk, np.where(e < 0, -1, e), c)]
                if cella in PRINCIPALI:
                    k = (cella, var)
                    if k not in rk_main:
                        rk_main[k] = np.lib.format.open_memmap(os.path.join(lavoro, f"ranghi__{cella}__{var}.npy"), "w+", np.int8, (par["R"], N)); rk_main[k][:] = -1
                    rk_main[k][r] = np.where(ist["in_T"] & ~np.isnan(rk), 2 * np.nan_to_num(rk), -1)
        for nome, x in (("metriche", righe), ("sottogruppi", sotto), ("deterministiche", det)):
            pd.DataFrame(x).to_csv(os.path.join(tab, f"{nome}__{cella}.csv.gz"), index=False)
    for nome in ("metriche", "sottogruppi", "deterministiche"):
        pd.concat([pd.read_csv(os.path.join(tab, f"{nome}__{c}.csv.gz"), dtype={"variante": str}) for c in celle]).to_csv(
            os.path.join(OUT(), f"{nome}.csv.gz"), index=False)
    if dev is not None: guadagni(dev, mm).to_csv(os.path.join(OUT(), "guadagni.csv.gz"), index=False)
    if b4 is not None:
        b4.groupby(["cella", "variante", "replica", "evento"]).nucleo.nunique().unstack(fill_value=0).reset_index().to_csv(os.path.join(OUT(), "b4_registro.csv"), index=False)


def guadagni(dev, mm):
    """G_i (§3.6) per (variante, replica, nucleo): max sulle deviazioni registrate di z(mu^d(i)) - z(mu(i)); z = utilità vera
    standardizzata sugli L lotti, con la composizione di mu per gli omofili; escluso = lotto peggiore [H-V9]. Le deviazioni
    assenti dal sigillo sono "non applicabili" e valgono 0 (§3.6)."""
    import veri
    out = []
    for (cella, var, r), g in dev.groupby(["cella", "variante", "replica"]):
        ist = ns.istanza(cella, r); x = mm[(cella, var)]; e = np.where(x[0, r] < 0, -1, x[0, r]).astype(int)
        z = ns._std(veri.utilita(ist, e)); zz = lambda i, l: np.where(l >= 0, z[i, np.maximum(l, 0)], z[i].min(1))
        g = g.assign(gain=zz(g.nucleo.values, g.lotto.values) - zz(g.nucleo.values, e[g.nucleo.values]))
        for i, h in g.groupby("nucleo"):
            out.append(dict(cella=cella, variante=var, replica=r, nucleo=i, n_dev=len(h), G=max(0.0, h.gain.max()) if len(h) < 4 else h.gain.max()))  # < 4 deviazioni: le altre sono 'non applicabili' (0)
    return pd.DataFrame(out)


# ---------------------------------------------------------------- fase 2: regola di decisione (§4)

_IDX = {}


def indici(R):
    if R not in _IDX: _IDX[R] = np.random.default_rng(SEME_BOOT).integers(0, R, (B_BOOT, R))
    return _IDX[R]


def p_contro(m, s, h0):
    """p bootstrap unilaterale contro la soglia (§4.1): (1 + #{medie bootstrap dalla parte di H0}) / (B + 1)."""
    return (1 + ({">=": m >= s, "<=": m <= s, ">": m > s}[h0] | np.isnan(m)).sum()) / (len(m) + 1)  # media non definita: lato di H0 [H-V11]


def boot_media(x): return np.nanmean(np.asarray(x, float)[indici(len(x))], 1)


def holm(p):
    """Holm a ALFA sui valori in p (dict); ritorna {ipotesi: (rifiutata, soglia del gradino)}."""
    o = sorted(p, key=lambda k: p[k]); res, ferma = {}, False
    for j, k in enumerate(o):
        s = ALFA / (len(o) - j); ferma = ferma or p[k] > s; res[k] = (not ferma, s)
    return res


class Tabella:
    def __init__(s, met, chiave):
        met = met.assign(variante=met.variante.map(lambda v: chiave.get(v, v)))
        s.d = {k: g.sort_values("replica") for k, g in met.groupby(["cella", "variante"])}

    def __call__(s, cella, var, col):
        if (cella, var) not in s.d: raise KeyError(f"manca {var} in {cella}")
        return s.d[(cella, var)][col].to_numpy(float)


def specifiche(M):
    """Ipotesi del §1.4 e §4.2: (nome, celle, funzione cella -> valori per replica, soglia, H0, soglie di sensibilità)."""
    d = lambda a, b, col: (lambda z: M(z, a, col) - M(z, b, col))
    lv = lambda a, col: (lambda z: M(z, a, col))
    G2 = ["G2_base", "G2_S5_conviventi"]
    k1 = lambda b, celle: [(f"rbar B6-{b}", celle, d("B6", b, "rbar"), -0.05, ">=", [-0.02, -0.10])]
    def senza_c(z): y = M(SENZA_C[z], "B6", "q10_A"); return M(z, "B6", "q10_A")[:len(y)] - y
    return {
        "H-K1a": dict(comp="B2", cond=k1("B2", PRINCIPALI)), "H-K1b": dict(comp="B1", cond=k1("B1", PRINCIPALI)),
        "H-K1c": dict(comp="B5", cond=k1("B5", G2)),
        "H-K1d": dict(cond=[("J B6-B5", PRINCIPALI, d("B6", "B5", "J"), 0.01, ">=", [0.005, 0.02])]),
        "H-K2": dict(cond=[("Dcat B6-B3-R", PRINCIPALI, d("B6", "B3-R", "Dcat"), 0.10, "<=", [0.05, 0.20]),
                           ("rbar B6-B3-R", PRINCIPALI, d("B6", "B3-R", "rbar"), 0.05, ">=", [])], reddito=False),
        "H-K3": dict(cond=[(f"e{c} B6-B4-R", PRINCIPALI, d("B6", "B4-R", f"e{c}"), 0.0, ">=", []) for c in T6]
                     + [("V B6-B4-R", PRINCIPALI, d("B6", "B4-R", "V"), 0.0, ">", [])]),
        "H-D": dict(cond=[("quota C assegnati - T*", PRINCIPALI, lv("B6", "dC"), 0.0, "<=", []),
                          ("Scoop banda C nuovi", PRINCIPALI, lv("B6", "Scoop_C_nuovi"), 0.5, "<=", [0.25, 0.75]),
                          ("Scoop banda C riuso", PRINCIPALI, lv("B6", "Scoop_C_riuso"), 0.5, "<=", [0.25, 0.75]),
                          ("quota <=10k con C - senza C", PRINCIPALI, senza_c, -0.02, "<=", [])]),  # registro 29/11 p.1
        "H-S": dict(cond=[("Scr B6-B0", PRINCIPALI, d("B6", "B0", "Scr"), 0.05, ">=", [0.02, 0.10]),
                          ("quota <16k assegnati - T*", PRINCIPALI, lv("B6", "d16"), -0.02, "<=", [])]),
    }


def comparabile(M, b, celle):
    """Condizione di comparabilità (§1.4) per cella: media su r di (|A_B6 ∩ T*| - |A_b ∩ T*|) / |T*_ist| >= -0,02."""
    return {z: float(np.mean((M(z, "B6", "nA") - M(z, b, "nA")) / M(z, "B6", "T_ist"))) for z in celle}


def valuta_ipotesi(spec, M, celle_map=lambda c: c, soglia_alt=False):
    righe, pH = [], 0.0
    for nome, celle, f, s, h0, alt in spec["cond"]:
        for z in celle:
            z2 = celle_map(z)
            if z2 is None: continue
            x = f(z2); m = boot_media(x); p = p_contro(m, s, h0); pH = max(pH, p)
            r = dict(condizione=nome, cella=z2, soglia=s, H0=f"E {h0} {s}", stima=float(np.nanmean(x)), p=p, R=len(x), R_nan=int(np.isnan(x).sum()),
                     d=float(np.nanmean(x) / np.nanstd(x, ddof=1)) if np.nanstd(x) > 0 else np.nan, boot=m)
            xx = x[~np.isnan(x)] - s
            r["wilcoxon_p"] = float(stats.wilcoxon(xx, alternative="less" if h0 == ">=" else "greater").pvalue) if (xx != 0).sum() > 0 else np.nan
            if soglia_alt: r.update({f"p_soglia_{a}": p_contro(m, a, h0) for a in alt})
            righe.append(r)
    return pH, righe


def hk4a(M, pre="G2"):
    """H-K4a (§1.4, §3.9) su G2 base: equivalenza di gamma-tilde per gamma in {0,1; 0,3} (due H0 unilaterali ciascuna) e monotonia
    in delta. Rapporti delle medie sulle repliche; bootstrap congiunto sulle stesse repliche (appaiate fra le corse)."""
    b0 = "G2_base" if pre == "G2" else pre; col = lambda z, c: M(z if z != "G2_base" else b0, "B6", c); I = indici(len(col("G2_base", "om_a")))
    bm = lambda x: np.asarray(x, float)[I].mean(1)
    g0 = lambda mean: mean(col("G2_base", "om_a")) / mean(col("G2_base", "om_o"))
    pott = lambda mean: mean(col("G2_base", "om_b")) / mean(col("G2_base", "om_o1"))
    exc = lambda z, mean: mean(col(z, "om_a")) / mean(col(z, "om_o")) - g0(mean)
    gt = lambda z, mean: exc(z, mean) / ((1 - g0(mean)) * pott(mean))
    cond = []
    for g in (0.1, 0.3):
        z = f"{pre}_spintaA{g}"; f = lambda mean, z=z, g=g: gt(z, mean) - g
        cond += [(f"gamma-tilde({g}) - {g} > -0,05", z, f, -0.05, "<="), (f"gamma-tilde({g}) - {g} < +0,05", z, f, 0.05, ">=")]
    zb5, zb1 = f"{pre}_spintaB0.5", f"{pre}_spintaB1.0"
    cond += [("exc(0,5) > 0", zb5, lambda mean: exc(zb5, mean), 0.0, "<="),
             ("exc(1) - exc(0,5) > 0", zb1, lambda mean: exc(zb1, mean) - exc(zb5, mean), 0.0, "<=")]
    righe = [dict(condizione=n, cella=z, soglia=s, H0=f"E {h0} {s}", stima=float(f(np.mean)), p=p_contro(f(bm), s, h0)) for n, z, f, s, h0 in cond]
    return max(r["p"] for r in righe), righe, dict(gamma0=float(g0(np.mean)), p_ott=float(pott(np.mean)), I_exc=float(col("G2_base", "I_exc").mean()),
                                                   gamma_tilde={g: float(gt(f"{pre}_spintaA{g}", np.mean)) for g in (0.1, 0.3)})


def fase_decidi(chiave_file):
    chiave = json.load(open(chiave_file)); met = pd.read_csv(os.path.join(OUT(), "metriche.csv.gz"), dtype={"variante": str})
    conto = pd.read_csv(os.environ.get("CONFRONTO_CONTO", os.path.join(QUI, "..", "preparatore", "conto_esecuzioni.csv")))
    cv = conto[conto.deviazione.isna()].set_index(["cella", "variante"]).cambia_input
    met = met.assign(variante=met.variante.map(lambda v: chiave.get(v, v)))
    esiti = {}; mv = met.groupby(["cella", "variante"]).agg(riuso=("riuso", "first"), viol=("viol_cap", "sum"), vr=("viol_ris", "sum"))
    fuori = [(c, v) for c, v in mv.index if (c, v) not in cv.index]  # dev. 9/12: riuso H-V12 di varianti che la cella non prevede
    non_amm = [(c, v) for (c, v), x in mv.iterrows() if x.riuso and cv.get((c, v), 0) == 1]
    viol = [(c, v) for (c, v), x in mv.iterrows() if x.viol + x.vr > 0 and (c, v) not in fuori]
    togli = set(fuori) | set(non_amm) | set(viol)
    esiti["_controllo_riuso"] = dict(  # riuso ammesso solo dove il conto dice "cambia input" = 0 (§5.4); celle del conto senza esito
        varianti_fuori_dal_conto_tolte=[f"{c} {v}" for c, v in fuori], riuso_non_ammesso_tolto=[f"{c} {v}" for c, v in non_amm],
        violazioni_tolte=[f"{c} {v}" for c, v in viol],
        mancanti=[f"{c} {v}" for (c, v) in cv.index if (c, v) not in mv.index and (base_spinta(c) is None or v == "B6")])
    met = met[[(c, v) not in togli for c, v in zip(met.cella, met.variante)]]
    M = Tabella(met, chiave); spec = specifiche(M); dett = []
    for h, sp in spec.items():
        try: pH, rr = valuta_ipotesi(sp, M, soglia_alt=True)
        except KeyError as ex: esiti[h] = dict(p=np.nan, nota=f"non calcolabile: {ex}"); continue
        comp = comparabile(M, sp["comp"], sorted({z for c in sp["cond"] for z in c[1]})) if "comp" in sp else {}
        esiti[h] = dict(p=pH, comp=comp, interpretabile=all(v >= -0.02 for v in comp.values()))
        dett += [dict(ipotesi=h, **r) for r in rr]
    sec = [h for h in spec if h != "H-K1a" and not np.isnan(esiti[h]["p"])]
    hb = holm({h: (esiti[h]["p"] if esiti[h]["interpretabile"] else 1.0) for h in sec})  # non interpretabile: p = 1 [H-V13]
    for h in spec:
        E = esiti[h]
        if np.isnan(E["p"]): E["esito"] = E["nota"]; continue
        rif, s = (E["p"] <= ALFA, ALFA) if h == "H-K1a" else hb[h]
        E.update(alfa=s, esito="non interpretabile" if not E["interpretabile"] else ("passa" if rif else "non passa"))
    for r in dett:  # IC percentile al livello del gradino raggiunto (§4.1): si riportano, non decidono
        a_ = esiti[r["ipotesi"]].get("alfa", ALFA); m = r.pop("boot")
        r.update(ic_livello=1 - 2 * a_, ic_inf=float(np.nanpercentile(m, 100 * a_)), ic_sup=float(np.nanpercentile(m, 100 * (1 - a_))))
    try:
        p4, r4, info4 = hk4a(M); esiti["H-K4a"] = dict(p=p4, alfa=ALFA, esito="passa" if p4 <= ALFA else "non passa", **info4)
        dec = []  # etichetta di reddito (registro 29/11 p.2): corse con spinta nelle 4 popolazioni di reddito
        for sc in REDDITO:
            try: dec.append("passa" if hk4a(M, f"G2_{sc}")[0] <= ALFA else "non passa")
            except KeyError: dec.append("manca")
        esiti["H-K4a"].update(reddito_decisioni=dec, reddito="manca una cella" if "manca" in dec else
                              ("regge al reddito" if all(x == esiti["H-K4a"]["esito"] for x in dec) else "non regge al reddito"))
        dett += [dict(ipotesi="H-K4a", **{k: v for k, v in r.items() if k != "boot"}) for r in r4]
    except KeyError as ex: esiti["H-K4a"] = dict(p=np.nan, esito=f"non calcolabile: {ex}")
    # etichetta di reddito (§4.3) [H-V15]: stessa regola e stessa soglia raggiunta, celle G1/G2 dello scenario al posto delle principali
    def ricalcola(h, sp, suff):  # stessa regola, stessa comparabilità e stessa soglia raggiunta, celle G1/G2_<suff> al posto delle principali
        mp = lambda z: None if "S5" in z else f"{z.split('_')[0]}_{suff}"
        try:
            pH, _ = valuta_ipotesi(dict(sp, cond=[c for c in sp["cond"] if not c[0].startswith("quota <=10k")]), M, mp)  # H-V15
            comp = comparabile(M, sp["comp"], [mp(z) for z in sp["cond"][0][1] if mp(z)]) if "comp" in sp else {}
            return pH, (("passa" if pH <= esiti[h]["alfa"] else "non passa") if all(v >= -0.02 for v in comp.values()) else "non interpretabile")
        except KeyError: return np.nan, "manca"
    for h, sp in spec.items():
        if "alfa" not in esiti[h]: continue
        p_t, d_t = ricalcola(h, sp, CELLA_TBAR)  # deviazione 1/12 (2): sensibilità riportata, non decide [H-V25]
        esiti[h]["sensibilita_tbar"] = dict(p=p_t, decisione=d_t, uguale=d_t == esiti[h]["esito"])
        if not sp.get("reddito", True): continue
        dec = [ricalcola(h, sp, sc)[1] for sc in REDDITO]
        esiti[h]["reddito_decisioni"] = dec
        esiti[h]["reddito"] = "manca una cella" if "manca" in dec else ("regge al reddito" if all(x == esiti[h]["esito"] for x in dec) else "non regge al reddito")
    os.makedirs(OUT(), exist_ok=True)
    pd.DataFrame(dett).to_csv(os.path.join(OUT(), "condizioni.csv"), index=False)
    json.dump(esiti, open(os.path.join(OUT(), "decisioni.json"), "w"), indent=1, default=float, ensure_ascii=False)
    descrittive(met, chiave, M)
    return esiti


def descrittive(met, chiave, M):
    """Riepilogo per cella e variante, multiverso (rbar di B6 contro B2, B1, B5, B6-U con IC 95%), intersezione, sigma di rottura,
    B6-U, varianti alpha, a_sys - a_plac, G."""
    met = met.assign(variante=met.variante.map(lambda v: chiave.get(v, v)))
    met.drop(columns="replica").groupby(["cella", "variante"]).mean(numeric_only=True).to_csv(os.path.join(OUT(), "riepilogo.csv"))
    mv = []
    for cella in sorted(met.cella.unique()):
        b6 = [v for v in met[met.cella == cella].variante.unique() if v.startswith("B6") and v not in ("B6-placebo", "B6-U")]
        for v6 in b6:
            for b in ("B2", "B1", "B5", "B6-U", "B6-placebo"):
                try: x = M(cella, v6, "rbar") - M(cella, b, "rbar")
                except (KeyError, ValueError): continue
                m = boot_media(x); mv.append(dict(cella=cella, contrasto=f"{v6}-{b}", stima=np.nanmean(x), ic_inf=np.percentile(m, 2.5), ic_sup=np.percentile(m, 97.5), R=len(x)))
        try: mv.append(dict(cella=cella, contrasto="a_sys B6 - B6-placebo", stima=np.nanmean(M(cella, "B6", "a_sys") - M(cella, "B6-placebo", "a_sys"))))
        except (KeyError, ValueError): pass
    mv = pd.DataFrame(mv); mv.to_csv(os.path.join(OUT(), "multiverso.csv"), index=False)
    inter = []  # rango sull'intersezione A_B6 ∩ A_b ∩ T*, appaiato per nucleo (§1.4)
    inv = {v: k for k, v in chiave.items()}; lav = os.environ["CONFRONTO_LAVORO"]
    for cella in PRINCIPALI:
        for b in ("B2", "B1", "B5"):
            f6, fb = (os.path.join(lav, f"ranghi__{cella}__{inv.get(v, v)}.npy") for v in ("B6", b))
            if not (os.path.exists(f6) and os.path.exists(fb)): continue
            r6, rb = np.load(f6, mmap_mode="r"), np.load(fb, mmap_mode="r"); L = ns.istanza(cella, 0)["par"]["L"]
            d = [((r6[r][m] - rb[r][m]) / 2 / (L - 1)).mean() for r in range(len(r6)) for m in [(r6[r] >= 0) & (rb[r] >= 0)] if m.any()]
            inter.append(dict(cella=cella, contrasto=f"B6-{b}", diff_rbar_intersezione=np.mean(d), R=len(d)))
    pd.DataFrame(inter).to_csv(os.path.join(OUT(), "intersezione.csv"), index=False)
    rott = []  # sigma_self di rottura: interpolazione lineare della media di rbar B6 - b sui tre sigma, soglia -0,05 (solo descrittivo)
    for g in ("G1", "G2"):
        for b in ("B2", "B5"):
            try:
                s = [(sg, np.nanmean(M(z, "B6", "rbar") - M(z, b, "rbar"))) for sg, z in ((0.1, f"{g}_sigma0.1"), (0.3, f"{g}_base"), (1.0, f"{g}_sigma1.0"))]
            except KeyError: continue
            x = [v for v in zip(s, s[1:]) if (v[0][1] + 0.05) * (v[1][1] + 0.05) <= 0 and v[0][1] != v[1][1]]
            rott.append(dict(gen=g, contrasto=f"B6-{b}", punti=s, sigma_rottura=(x[0][0][0] + (-0.05 - x[0][0][1]) * (x[0][1][0] - x[0][0][0]) / (x[0][1][1] - x[0][0][1])) if x else np.nan))
    pd.DataFrame(rott).to_csv(os.path.join(OUT(), "sigma_rottura.csv"), index=False)
    f = os.path.join(OUT(), "guadagni.csv.gz")
    if os.path.exists(f):
        g = pd.read_csv(f, dtype={"variante": str}); g["variante"] = g.variante.map(lambda v: chiave.get(v, v))
        g.groupby("variante").G.agg(["mean", "std", "count"]).to_csv(os.path.join(OUT(), "guadagni_medi.csv"))


# ---------------------------------------------------------------- controlli del §5.2 p.6 (a) e (b)

def repliche_pulite(S):
    """(a) 20 repliche per cella principale, scelte dopo la rivelazione di S: default_rng(SeedSequence(S)).choice(500, 20) per cella,
    nell'ordine di PRINCIPALI [H-V22]. Controlla prima l'hash di S (§5.5)."""
    assert sha(str(S).encode()) == SHA_S, "hash di S diverso dal §5.5 (arresto, §8 p.7)"
    g = np.random.default_rng(np.random.SeedSequence(int(S)))
    return {c: sorted(int(x) for x in g.choice(500, 20, replace=False)) for c in PRINCIPALI}


def confronta_hash(sigillo_txt, esito_pulito):
    """(a) SHA-256 per replica dell'esito rieseguito in cartella pulita (simulatore in rigioco, senza PREP_VERI) contro SIGILLO.txt.
    Ritorna le righe (cella, variante, r) diverse o assenti dal sigillo; vuoto = riesecuzione riprodotta."""
    rep = {tuple(x[1:4]): x[4] for x in map(str.split, open(sigillo_txt)) if len(x) == 5 and x[0] == "replica"}
    d = pd.read_csv(esito_pulito, dtype={"cella": str, "variante": str}); out = []
    for (c, v, r), g in d.groupby(["cella", "variante", "replica"]):
        g = g.sort_values("nucleo")
        if rep.get((c, v, str(r))) != sha_replica(g.lotto.values, g.tipo_posto.values): out.append(f"{c} {v} {r}")
    return out


PREP = os.path.abspath(os.path.join(QUI, "..", "preparatore"))


def _privati_simulatore():  # nomi "_" definiti in nuclei_sim (modulo e Corsa), letti dal sorgente congelato
    import re
    t = open(os.path.join(PREP, "nuclei_sim.py")).read()
    return sorted(set(re.findall(r"^(?:def |class )?(_\w+)\s*[=(]", t, re.M) + re.findall(r"self\.(_\w+)", t)) - {"__init__", "__del__"})


def regole_codice():
    """Difesa 3 di INTERFACCIA.md 1-quater (§5.2 p.6 b). "vietato": non ha usi legittimi in un metodo; "da leggere a mano": può essere
    legittimo (es. scrivere in sigillo/) e va controllato riga per riga [H-V26]."""
    import re
    pv = "|".join(map(re.escape, _privati_simulatore()))
    vietati = [
        r"\b(nuclei_sim|ns)\s*\.\s*_\w", r"\bfrom\s+nuclei_sim\s+import\b.*\b_\w", r"__closure__", r"__globals__", r"__code__",  # privati del simulatore
        r"\b(import|from)\s+(gc|inspect|weakref|ctypes|importlib)\b", r"\bsys\s*\.\s*modules\b", r"\bfinalize\b", r"__import__",  # introspezione
        r"\b(import|from)\s+(veri|prepara)\b", r"P_popolazione_v4", r"\brun\.py\b", r"G3_veri_astratti", r"prereg_pilota",  # verità e pilota
        r"PREP_(VERI|REGISTRO|REGISTRA|AGENTE|ISTANZE|SEME)", r"\bos\s*\.\s*(putenv|unsetenv)\b", r"\benviron\s*\[[^]]*\]\s*=", r"\benviron\s*\.\s*(update|pop|setdefault|clear)\b",  # ambiente
        r"\bos\s*\.\s*_exit\b", r"\b(import|from)\s+signal\b", r"\bsignal\s*\.",  # chiusure anomale
        r"esperimenti/B\d", r"_cache/(preparatore|sigilli|P_popolazione)"]  # altri metodi, registro, sigilli, popolazione
    leggere = [
        r"\.\s*(" + pv + r")\b", r"__dict__", r"\bvars\s*\(", r"\bgetattr\s*\(", r"\bsetattr\s*\(",  # privati su oggetti, introspezione generica
        r"\bos\s*\.\s*(environ|getenv)\b", r"\bsys\s*\.\s*exit\b", r"\b(exec|eval|compile)\s*\(", r"\b(subprocess|os\s*\.\s*system|os\s*\.\s*popen)\b",
        r"\bopen\s*\(", r"\bnp\s*\.\s*(save|savez|savez_compressed|load|fromfile)\b", r"\.(to_csv|to_parquet|to_pickle|tofile)\s*\(", r"\bpickle\b", r"\bshutil\b",
        r"\bos\s*\.\s*(replace|rename|remove|unlink|makedirs|mkdir|listdir|walk|scandir)\b", r"\bpd\s*\.\s*read_", r"\bjson\s*\.\s*(load|dump)\b",
        r"\bglob\b", r"\bPath\s*\(", r"/tmp\b", r"\bexpanduser\b|\bHOME\b|~/", r"_cache"]
    return vietati, leggere


def controllo_codice(*percorsi):
    """(b) Scansione dei .py del metodo e dei moduli locali che importa (cartelle o file): righe "vietate" e righe "da leggere a mano"
    secondo la difesa 3. Non è una prova: l'esito della lettura va nel report [I]."""
    import re
    vietati, leggere = regole_codice(); out = {"vietati": [], "da_leggere": []}
    file = [f for p in percorsi for f in (sorted(glob.glob(os.path.join(p, "**", "*.py"), recursive=True)) if os.path.isdir(p) else [p])]
    for f in file:
        for n, riga in enumerate(open(f, encoding="utf-8", errors="replace"), 1):
            for k, pats in (("vietati", vietati), ("da_leggere", leggere)):
                hit = [p for p in pats if re.search(p, riga)]
                if hit: out[k].append(f"{f}:{n}: {riga.strip()[:160]}"); break  # una riga vietata non si ripete fra quelle da leggere
    return out


def controllo_pulito(registro, agente, sigillo_txt, esito_rel, commit, istanze, comando, percorsi, celle=None, R=500):
    """(a) Riesecuzione pulita completa: (1) controlla_registro.py sul registro dell'agente (catena, contratto, membri dei veti, blob,
    nessun file estraneo); (2) rigioco_pulito.sh: il codice del metodo estratto dal commit in una cartella nuova, ambiente vuoto, senza
    PREP_VERI, simulatore in rigioco sul registro; (3) SHA-256 per replica dell'esito del rigioco (esito_rel nella cartella del codice)
    contro SIGILLO.txt. Conforme se le tre liste sono vuote e il rigioco termina con codice 0 [H-V27]."""
    import subprocess
    arg = [sys.executable, "-I", os.path.join(PREP, "controlla_registro.py"), os.path.join(registro, agente)]
    if celle: arg += ["--celle", ",".join(celle)]
    cr = subprocess.run(arg + ["--R", str(R)], capture_output=True, text=True)
    pr = [] if cr.returncode == 0 else cr.stdout.strip().splitlines() or [cr.stderr.strip()[-300:]]
    rg = subprocess.run(["bash", os.path.join(PREP, "rigioco_pulito.sh"), commit, istanze, registro, agente, comando] + list(percorsi), capture_output=True, text=True)
    cart = [x.split(": ", 1)[1] for x in rg.stdout.splitlines() if x.startswith("cartella del rigioco: ")]
    es = os.path.join(cart[0], "codice", esito_rel) if cart else None
    diverse = confronta_hash(sigillo_txt, es) if es and os.path.exists(es) else ["esito del rigioco assente"]
    return dict(registro=pr, rigioco_codice=rg.returncode, rigioco_errore=rg.stderr.strip()[-500:], cartella=cart[0] if cart else None, hash_diverse=diverse,
                conforme=not pr and rg.returncode == 0 and not diverse)


if __name__ == "__main__":
    if sys.argv[1] == "metriche": fase_metriche(sys.argv[2:])
    elif sys.argv[1] == "decidi": print(json.dumps(fase_decidi(sys.argv[2]), indent=1, default=float, ensure_ascii=False))
    elif sys.argv[1] == "repliche": print(json.dumps(repliche_pulite(sys.argv[2])))
    elif sys.argv[1] == "hash": d = confronta_hash(sys.argv[2], sys.argv[3]); print("riprodotta" if not d else "DIVERSE: " + "; ".join(d)); sys.exit(bool(d))
    elif sys.argv[1] == "codice": print(json.dumps(controllo_codice(*sys.argv[2:]), indent=1, ensure_ascii=False))
    elif sys.argv[1] == "pulito":  # pulito <registro> <agente> <SIGILLO.txt> <esito_rel> <commit> <istanze> <comando> <percorso_git>...
        a = sys.argv[2:]; d = controllo_pulito(*a[:7], a[7:]); print(json.dumps(d, indent=1, ensure_ascii=False)); sys.exit(0 if d["conforme"] else 1)
