"""Test del valutatore su esiti FINTI (congiunta §4.5 p.6). Istanze d'esempio del preparatore (seme finto 12345) e veri FINTI:
PREP_VERI=<cartella dei veri finti> python3 -I test_valuta.py [cartella di lavoro]
Nessun valore di verità: le attese sono proprietà costruite a mano (metodi sintetici, conteggi iniettati)."""
import gzip, hashlib, json, os, shutil, sys, time
import numpy as np, pandas as pd

QUI = os.path.dirname(os.path.abspath(__file__)); ESEMPIO = os.path.join(QUI, "..", "preparatore", "istanza_esempio")
LAV = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.environ.get("TMPDIR", "/tmp"), "test_valuta"))
shutil.rmtree(LAV, ignore_errors=True); os.makedirs(os.path.join(LAV, "ist"))
os.makedirs(os.path.join(LAV, "ist", "_comp"))
for f in os.listdir(os.path.join(ESEMPIO, "_comp")): os.symlink(os.path.abspath(os.path.join(ESEMPIO, "_comp", f)), os.path.join(LAV, "ist", "_comp", f))
# campo per lotto `accesso_fermata_s` (deviazione 1/12): quello dell'istanza d'esempio se c'è; altrimenti SIMULATO, 600 + 25·l secondi
# (oltre 1.200 s le posizioni l >= 25; fra 850 e 1.200 s le 11…24) [H-T3]
M0 = json.load(open(os.path.join(ESEMPIO, "PROVVISORIO_G2_base", "r000.json")))
SIMULATO = not any("accesso_fermata_s" in np.load(os.path.join(ESEMPIO, "_comp", h + ".npz")).files for h in M0["componenti"].values())
np.savez(os.path.join(LAV, "ist", "_comp", "fermate_simulate.npz"), accesso_fermata_s=600.0 + 25 * np.arange(40))
for p in ("piccole", "piccole_q"): os.symlink(os.path.abspath(os.path.join(ESEMPIO, f"PROVVISORIO_{p}")), os.path.join(LAV, "ist", p))
RED = ("S9_q05", "S9_q09", "S10_s0", "S10_s1"); V_SPINTE = ("spintaA0.1", "spintaA0.3", "spintaB0.5", "spintaB1.0")
CELLE = (["G1_base", "G2_base", "G1_S5_conviventi", "G2_S5_conviventi", "G1_ris_senza_C", "G2_ris_senza_C", "G1_S5_ris_senza_C", "G2_S5_ris_senza_C"]
         + [f"{g}_{s}" for g in ("G1", "G2") for s in RED + ("tbar_raggiungibili",)] + [f"{p}_{z}" for p in ["G2"] + [f"G2_{s}" for s in RED] for z in V_SPINTE])
for c in CELLE:  # tutte le celle sono l'istanza G2 d'esempio (3 repliche) più il campo simulato: solo per collaudare il codice [H-T1]
    os.makedirs(os.path.join(LAV, "ist", c))
    for r in range(3):
        m = json.load(open(os.path.join(ESEMPIO, "PROVVISORIO_G2_base", f"r{r:03d}.json"))); m["componenti"].update({"fermate": "fermate_simulate"} if SIMULATO else {})
        json.dump(m, open(os.path.join(LAV, "ist", c, f"r{r:03d}.json"), "w"))
os.environ.update(PREP_REGISTRO=os.path.join(LAV, "registro"), PREP_ISTANZE=os.path.join(LAV, "ist"), CONFRONTO_LAVORO=os.path.join(LAV, "lavoro"), CONFRONTO_OUT=os.path.join(LAV, "out"))
sys.path.insert(0, QUI)
import valuta as V, nuclei_sim as ns, veri

ESITI = {}


def esito(nome, ok):
    ESITI[nome] = "passa" if ok else "NON PASSA"; print(nome, ESITI[nome], flush=True)


# ------------------------------------------------ metodi finti
def valido(ist, e, rng):
    """tipo_posto valido per un esito che rispetta la capacità: riserva della categoria, poi C, poi aperto."""
    t = np.where(e >= 0, 2, -1); R = ist["R"].copy()
    for i in np.flatnonzero(e >= 0):
        l, c = e[i], ist["cat"][i]
        if c < 5 and R[l, c] > 0: t[i] = 0; R[l, c] -= 1
        elif ist["banda"][i] == 1 and R[l, 5] > 0: t[i] = 1; R[l, 5] -= 1
    return t


def dittatura(ist, u, chi):
    """Ciascuno di `chi`, in ordine, prende il lotto con la massima utilità vera fra quelli con posti liberi (capacità rispettata)."""
    e = np.full(len(u), -1); lib = ist["q"].copy()
    for i in chi:
        if lib.sum() == 0: break
        l = np.where(lib > 0, u[i], -np.inf).argmax(); e[i] = l; lib[l] -= 1
    return e


def casuale(ist, chi, rng):
    e = np.full(len(ist["cat"]), -1); posti = rng.permutation(np.repeat(np.arange(len(ist["q"])), ist["q"]))
    k = min(len(chi), len(posti)); e[np.asarray(chi)[:k]] = posti[:k]; return e


# ------------------------------------------------ t01-t07: funzioni elementari
def t01_ranghi():
    u = np.array([[3., 2, 1, 0], [1, 1, 1, 0], [0, 5, 5, 1]]); r = V.ranghi(u, np.array([0, 1, -1]))
    esito("t01_ranghi (parità a rango medio, esclusi NaN)", r[0] == 1 and r[1] == 2 and np.isnan(r[2]))


def bruto_J(ist, u, e, t):
    N, L = u.shape; lot = ist["lotteria"]; inv = 0
    def diritto(i, k):  # i ha diritto al posto occupato da k?
        return {0: ist["cat"][i] == ist["cat"][k], 1: ist["banda"][i] == 1, 2: True}[int(t[k])]
    for i in np.flatnonzero(ist["in_T"]):
        ui = u[i, e[i]] if e[i] >= 0 else -np.inf; trovato = False
        for k in np.flatnonzero(e >= 0):
            if u[i, e[k]] > ui and k != i:
                di, dk = diritto(i, k), diritto(k, k)
                if (di and not dk) or (di == dk and lot[i] < lot[k]): trovato = True; break
        inv += trovato
    return inv / ist["in_T"].sum()


def bruto_ott(ist, e, t):
    N = len(e); L = len(ist["q"]); lot = ist["lotteria"]; o = np.zeros((N, L), bool)
    for i in range(N):
        for l in range(L):
            if e[i] == l: o[i, l] = True; continue
            for g in range(7):  # 0-4 riserve delle categorie, 5 riserva C, 6 aperti
                if g < 5: dir_, cap, hold = ist["cat"][i] == g, ist["R"][l, g], (e == l) & (t == 0) & (ist["cat"] == g)
                elif g == 5: dir_, cap, hold = ist["banda"][i] == 1, ist["R"][l, 5], (e == l) & (t == 1)
                else: dir_, cap, hold = True, ist["q"][l], (e == l) & (t == 2)
                if not dir_ or cap == 0: continue
                vuoto = hold.sum() < cap if g < 6 else (e == l).sum() < ist["q"][l]
                if vuoto or (hold.any() and lot[i] < lot[hold].max()): o[i, l] = True
    return o


def t02_t03_invidia_ottenibili():
    rng = np.random.default_rng(7); okJ = okO = True
    for cella, r in [(c, r) for c in ("piccole", "piccole_q") for r in range(20)]:
        ist = ns.istanza(cella, r); u = rng.normal(size=ist["tbar"].shape)
        for _ in range(5):
            chi = rng.permutation(len(u))[:rng.integers(0, len(u))]
            e = casuale(ist, chi, rng); t = valido(ist, e, rng)
            if rng.random() < 0.3: t = np.where(e >= 0, 2, -1)  # metodo senza riserve
            okJ &= abs(V.invidia(ist, u, e, t) - bruto_J(ist, u, e, t)) < 1e-12
            okO &= (V.ottenibili(ist, e, t) == bruto_ott(ist, e, t)).all()
    esito("t02_invidia = forza bruta (§3.2), 200 esiti su 40 istanze piccole (anche con riserve)", okJ)
    esito("t03_ottenibili = forza bruta (§3.9), 200 esiti", okO)


def t04_considerati_autovalutazione():
    ist = ns.istanza("G2_base", 0); uh = V.autovalutazione(ist); p = ist["par"]
    K = np.random.default_rng(1).permuted(np.tile(np.arange(40), (8000, 1)), axis=1)[:, :5]
    c6 = ns.Corsa("G2_base", 0, "B6"); c6.risposte(1, K); c6.risposte(2, K)
    C = V.considerati(ist, uh, K); li = c6.lista(K).astype(int); ii = np.arange(8000)[:, None]
    l0 = ns.Corsa("G2_base", 0, "B5").lista().astype(int); C0 = V.considerati(ist, uh, np.zeros((8000, 0), int))
    esito("t04_autovalutazione e insieme considerato coerenti col simulatore (û identico; lista ⊆ C; |C| = 15 con e senza proposte, DD-7 a)",
          np.array_equal(uh, ns._vero("G2_base", 0)["uh"]) and C[ii, np.maximum(li, 0)].all() and (C.sum(1) == 15).all()
          and C0[ii, np.maximum(l0, 0)].all() and (C0.sum(1) == p["m1"] + p["m"]).all())


def t05_metriche_a_mano():
    ist = ns.istanza("piccole", 0); N, L = ist["tbar"].shape; X, P, c = ns.criteri(ist); u = np.tile(np.arange(L, 0, -1.), (N, 1))
    T = np.flatnonzero(ist["in_T"]); e = np.full(N, -1); e[T[:3]] = 0  # 3 nuclei di T* nel lotto 0 (il migliore per tutti)
    m, rk = V.metriche(ist, u, e, valido(ist, e, None), X, P, c, np.zeros(N, bool))
    cat = ist["cat"]; p = np.bincount(cat[T[:3]], minlength=6) / 3; pop = np.bincount(cat, minlength=6) / N
    Dcat = (1 - (p ** 2).sum()) / (1 - (pop ** 2).sum())
    ok = (m["rbar"] == 0 and m["T3"] == 1 and abs(m["V"] - (1 - 3 / ist["q"].sum())) < 1e-12 and abs(m["e"] - (1 - 3 / len(T))) < 1e-12
          and abs(m["Dcat"] - Dcat) < 1e-12 and m["viol_cap"] == (3 > ist["q"][0]) and m["incoerenti"] == 0)
    e2 = np.full(N, -1); e2[:] = 0; m2, _ = V.metriche(ist, u, e2, np.where(e2 >= 0, 2, -1), X, P, c, np.zeros(N, bool))
    tutti_peggio = np.full(N, L - 1); m3, _ = V.metriche(ist, u, tutti_peggio, np.full(N, 2), X, P, c, np.zeros(N, bool))
    esito("t05_metriche a mano (rbar, T3, V, e, Dcat; 'tutti al peggiore' rbar = 1; capacità violata rilevata)",
          ok and m2["viol_cap"] >= 1 and m3["rbar"] == 1 and m3["T3"] == 0)


def t05b_esposizione_fuori_milano():
    ist = ns.istanza("G2_base", 1); N = 8000; rng = np.random.default_rng(3); e = casuale(ist, rng.permutation(N)[:900], rng)
    ist["netto_eq"] = veri.param(ist)["netto_eq"][ist["riga"]]; st = ist["origine"] == 2; A = (e >= 0) & ist["in_T"]
    from scipy.stats import rankdata
    y = np.full(N, np.nan); y[~st] = rankdata(ist["netto_eq"][~st]); xs, ys = [], []
    for i in np.flatnonzero(A & ~st):  # forza bruta: media degli altri non studenti del lotto
        o = np.flatnonzero((e == e[i]) & ~st); o = o[o != i]
        if len(o): xs.append(y[i]); ys.append(y[o].mean())
    E = V.esposizione(ist, e, A, ~st); g = {x["gruppo"] for x in V.sottogruppi(ist, np.ones(N), e, ns.criteri(ist)[2])}
    esito("t05b_esposizione con netto_eq dei veri = forza bruta; sottogruppo fuori_milano presente",
          not np.isnan(ist["netto_eq"][~st]).any() and abs(E - np.corrcoef(xs, ys)[0, 1]) < 1e-12 and "fuori_milano" in g)


def t05c_fermate():
    ist = ns.istanza("G2_base", 0); N = 8000; rng = np.random.default_rng(5); e = casuale(ist, rng.permutation(N)[:800], rng); T = ist["in_T"]
    a = T & (e >= 0); m = V.fermate(ist, e, T); acc = ist["accesso_fermata_s"][e[a]]
    print(f"  campo accesso_fermata_s {'SIMULATO' if SIMULATO else 'dell istanza d esempio'}: oltre 1.200 s {m['fermata_oltre1200']:.4f}, 850-1.200 s {m['fermata_850_1200']:.4f}")
    senza = V.fermate({k: v for k, v in ist.items() if k != "accesso_fermata_s"}, e, T)
    sim = V.fermate(dict(ist, accesso_fermata_s=600.0 + 25 * np.arange(40)), e, T)  # anche le due bande non vuote, con valori costruiti
    esito("t05c_quote di assegnati a lotti con fermata > 1.200 s e in (850; 1.200] s; NaN se il campo manca",
          m["fermata_oltre1200"] == np.mean(acc > 1200) and m["fermata_850_1200"] == np.mean((acc > 850) & (acc <= 1200))
          and np.isnan(senza["fermata_oltre1200"]) and sim["fermata_oltre1200"] == np.mean(e[a] >= 25)
          and sim["fermata_850_1200"] == np.mean((e[a] >= 11) & (e[a] <= 24)) and sim["fermata_850_1200"] > 0)


def t06_controlli_riserve():
    ist = ns.istanza("G2_base", 0); N = 8000; e = np.full(N, -1); t = np.full(N, -1)
    non_c = np.flatnonzero(ist["banda"] != 1)[:1]; e[non_c] = 0; t[non_c] = 1  # non della banda C su un posto della riserva C
    cat5 = np.flatnonzero(ist["cat"] == 5)[:1]; e[cat5] = 1; t[cat5] = 0     # "nessuna categoria" su una riserva di categoria
    m = V.controlli(ist, e, t); e2 = e.copy(); j = np.flatnonzero(e == -1)[0]; e2[j] = 3; m2 = V.controlli(ist, e2, t)
    esito("t06_controlli §4.5 p.2 (riserve occupate da chi non ne ha diritto; lotto senza tipo)", m["viol_ris"] == 2 and m2["incoerenti"] >= 1)


def t07_p_holm():
    V.B_BOOT = 10000; V._IDX.clear()
    p1 = V.p_contro(V.boot_media(np.full(50, -0.2)), -0.05, ">="); p2 = V.p_contro(V.boot_media(np.zeros(50)), -0.05, ">=")
    p3 = V.p_contro(V.boot_media(np.zeros(50)), 0.0, ">"); p4 = V.p_contro(V.boot_media(np.zeros(50)), 0.0, ">="); p5 = V.p_contro(V.boot_media(np.full(50, np.nan)), 0.5, "<=")
    h = V.holm({"a": 0.001, "b": 0.004, "c": 0.0045, "d": 0.03, "e": 0.5, "f": 0.9, "g": 0.006})
    # soglie Holm: 0,025/7=0,00357 (a ok), /6=0,00417 (b ok), /5=0,005 (c ok), /4=0,00625 (g ok), /3=0,00833 (d no) -> d, e, f no
    esito("t07_p bootstrap contro la soglia e Holm (casi a mano)", p1 == 1 / 10001 and p2 == 1 and p3 == 1 / 10001 and p4 == 1 and p5 == 1
          and [h[k][0] for k in "abcgdef"] == [True] * 4 + [False] * 3)


# ------------------------------------------------ t08: sigilli finti end to end
def scrivi_sigillo(cartella, tab):
    os.makedirs(cartella, exist_ok=True); righe = []
    for nome, df in tab.items():
        p = os.path.join(cartella, nome); df.to_csv(p, index=False, compression="gzip")
        righe.append(f"{hashlib.sha256(open(p, 'rb').read()).hexdigest()}  {nome}")
    es = tab["esito_sigillato.csv.gz"]
    for (c, v, r), g in es.groupby(["cella", "variante", "replica"]):
        g = g.sort_values("nucleo"); righe.append(f"replica {c} {v} {r} {V.sha_replica(g.lotto.values, g.tipo_posto.values)}")
    open(os.path.join(cartella, "SIGILLO.txt"), "w").write("\n".join(righe) + "\n")


def t08_fine_a_fine():
    rng = np.random.default_rng(12345); codici = {"q7": "B6", "k2": "B2", "z9": "B1", "m4": "B5", "a1": "B0", "b3": "B3-R", "c8": "B4-R"}
    inv = {v: k for k, v in codici.items()}; es, pr, sp = [], [], []
    for cella in [c for c in CELLE if "spinta" not in c]:
        senza_c = "senza_C" in cella
        for r in range(3):
            ist = ns.istanza(cella, r); u = veri.utilita(ist); N = len(u); Q = ist["q"].sum()
            ordine = np.argsort(ist["lotteria"]); T = ist["in_T"]
            primi = ordine[:Q]  # stessi nuclei per B6, B2, B0, B3-R: comparabilità esatta
            m = {"B6": dittatura(ist, u, primi), "B2": casuale(ist, primi, rng), "B0": casuale(ist, primi, rng), "B3-R": casuale(ist, primi, rng),
                 "B1": dittatura(ist, u, ordine[T[ordine]])}  # B1 solo T*: più T* di B6 -> comparabilità violata
            m["B5"] = m["B6"]; m["B4-R"] = m["B6"]
            if senza_c: m["B6"] = casuale(ist, ordine[Q:2 * Q], rng)  # B6 senza riserva C su altri nuclei: la condizione 4 di H-D ha Δ ≠ 0
            for v, e in m.items():
                es.append(pd.DataFrame(dict(cella=cella, replica=r, variante=inv[v], nucleo=np.arange(N), lotto=e, tipo_posto=valido(ist, e, rng))))
            if cella == "G2_base" or cella in [f"G2_{s}" for s in RED]:  # proposte anche nelle G2 di reddito (serve, vedi dubbi)
                K = rng.permuted(np.tile(np.arange(40), (N, 1)), axis=1)[:, :5]
                for giro in (1, 3):
                    pr.append(pd.DataFrame(dict(cella=cella, replica=r, variante=inv["B6"], giro=giro, nucleo=np.repeat(np.arange(N), 5),
                                                posizione=np.tile(np.arange(5), N), lotto=K.ravel(), risposta=giro == 1)))
                for z in [f"{'G2' if cella == 'G2_base' else cella}_{x}" for x in V_SPINTE]:  # corse con spinta = stesso esito di B6: gamma-tilde = 0, H-K4a deve fallire
                    sp.append(pd.DataFrame(dict(cella=z, replica=r, variante=inv["B6"], nucleo=np.arange(N), lotto=m["B6"], tipo_posto=valido(ist, m["B6"], rng))))
    es = pd.concat(es); a = es.variante.isin([inv["B6"]])
    scrivi_sigillo(os.path.join(LAV, "sig", "B6"), {"esito_sigillato.csv.gz": es[a], "proposte.csv.gz": pd.concat(pr), "spinta.csv.gz": pd.concat(sp)})
    os.makedirs(os.path.join(LAV, "repo_B"), exist_ok=True)
    scrivi_sigillo(os.path.join(LAV, "sig", "altri"), {"esito_sigillato.csv.gz": es[~a]})
    shutil.move(os.path.join(LAV, "sig", "altri", "SIGILLO.txt"), os.path.join(LAV, "repo_B", "SIGILLO.txt"))  # SIGILLO nel repo, dati in _cache
    n_righe = len(es) + sum(map(len, sp)); byte = sum(os.path.getsize(os.path.join(LAV, "sig", d, f)) for d in ("B6", "altri")
                                                     for f in os.listdir(os.path.join(LAV, "sig", d)) if f in ("esito_sigillato.csv.gz", "spinta.csv.gz"))
    t0 = time.time()
    V.fase_metriche([os.path.join(LAV, "sig", "B6"), os.path.join(LAV, "sig", "altri") + "::" + os.path.join(LAV, "repo_B", "SIGILLO.txt")])
    t1 = time.time() - t0
    json.dump(codici, open(os.path.join(LAV, "chiave.json"), "w")); t0 = time.time(); D = V.fase_decidi(os.path.join(LAV, "chiave.json")); t2 = time.time() - t0
    met = pd.read_csv(os.path.join(LAV, "out", "metriche.csv.gz"), dtype={"variante": str})
    n_val = len(met); print(f"  tempi: metriche {t1:.1f} s per {n_val} valutazioni (cella, replica, variante); decidi {t2:.1f} s; "
                          f"sigillo {byte / n_righe:.2f} byte/riga csv.gz su {n_righe} righe", flush=True)
    b6 = met[met.variante == "q7"]; b2 = met[met.variante == "k2"]
    esito("t08a_cecità: la fase metriche vede solo codici (nessun nome di metodo nelle tabelle)", set(met.variante) == set(codici))
    esito("t08b_hash per replica ricontrollati (sha_ok = 1; spinta: solo hash del file) e nessuna violazione di capacità o riserve", (met[~met.cella.str.contains("spinta")].sha_ok == 1).all()
          and (met[["viol_cap", "viol_ris", "incoerenti", "mancanti"]] == 0).all().all())
    att = []  # atteso del posto casuale: media sui nuclei di T* dei ranghi normalizzati pesati per q_l / Q (scipy, indipendente)
    from scipy.stats import rankdata
    for r in range(3):
        ist = ns.istanza("G2_base", r); u = veri.utilita(ist); rk = (rankdata(-u, axis=1) - 1) / (u.shape[1] - 1)
        att.append((rk[ist["in_T"]] @ (ist["q"] / ist["q"].sum())).mean())
    b2g = b2[b2.cella == "G2_base"]; b6g = b6[b6.cella == "G2_base"]
    print(f"  posto casuale: rbar {b2g.rbar.mean():.4f}, atteso {np.mean(att):.4f}; dittatura vera {b6g.rbar.mean():.4f}")
    esito("t08c_posto casuale: rbar = atteso pesato per capacità (±0,02); dittatura sulla verità migliore di 0,1",
          abs(b2g.rbar.mean() - np.mean(att)) < 0.02 and b6g.rbar.mean() < b2g.rbar.mean() - 0.1)
    esito("t08d_H-K1a passa (B6 dittatura vera contro B2 casuale, comparabilità esatta)", D["H-K1a"]["esito"] == "passa"
          and D["H-K1a"]["p"] == 1 / 10001 and max(abs(v) for v in D["H-K1a"]["comp"].values()) < 1e-12)
    esito("t08e_H-K1b non interpretabile (B1 assegna più T*)", D["H-K1b"]["esito"] == "non interpretabile")
    esito("t08f_H-K1c e H-K3 non passano (B5 = B4-R = B6: Δ = 0)", D["H-K1c"]["esito"] == "non passa" and D["H-K3"]["esito"] == "non passa")
    esito("t08g_H-K4a non passa con spinta senza effetto (gamma-tilde = 0)", D["H-K4a"]["esito"] == "non passa"
          and all(abs(g) < 1e-12 for g in D["H-K4a"]["gamma_tilde"].values()))
    esito("t08h_etichetta di reddito: celle di reddito identiche -> 'regge al reddito' (anche H-K4a, con le spinte S9/S10)",
          D["H-K1a"]["reddito"] == "regge al reddito" and D["H-K4a"]["reddito"] == "regge al reddito" and D["H-K4a"]["reddito_decisioni"] == ["non passa"] * 4)
    cnd = pd.read_csv(os.path.join(LAV, "out", "condizioni.csv")); x = cnd[cnd.condizione == "quota <=10k con C - senza C"]
    att = [np.mean(met[(met.cella == z) & (met.variante == "q7")].sort_values("replica").q10_A.values
                   - met[(met.cella == V.SENZA_C[z]) & (met.variante == "q7")].sort_values("replica").q10_A.values) for z in V.PRINCIPALI]
    esito("t08j_H-D condizione 4 sulle 4 celle principali appaiate alle celle senza riserva C (registro 29/11 p.1)",
          len(x) == 4 and np.allclose(x.set_index("cella").loc[V.PRINCIPALI].stima.values, att) and any(abs(a) > 0 for a in att))
    rie = pd.read_csv(os.path.join(LAV, "out", "riepilogo.csv")).set_index(["cella", "variante"])
    sk = pd.read_csv(os.path.join(LAV, "sig", "altri", "esito_sigillato.csv.gz"), dtype={"variante": str}).query("cella == 'G2_base' and variante == 'k2'")
    att = [V.fermate(ns.istanza("G2_base", r), g.sort_values("nucleo").lotto.values, ns.istanza("G2_base", r)["in_T"])["fermata_oltre1200"] for r, g in sk.groupby("replica")]
    sg = pd.read_csv(os.path.join(LAV, "out", "sottogruppi.csv.gz"))
    esito("t08l_quote delle fermate nel riepilogo per metodo e cella e nei sottogruppi (deviazione 1/12 p.1)",
          abs(rie.loc[("G2_base", "B2"), "fermata_oltre1200"] - np.mean(att)) < 1e-12 and sg.fermata_oltre1200.notna().any())
    st = {h: D[h].get("sensibilita_tbar", {}) for h in ("H-K1a", "H-K1b", "H-K1c", "H-K2", "H-K3", "H-D", "H-S")}
    esito("t08m_cella t̄ senza i non raggiungibili: sensibilità riportata per primaria e secondarie, stessa decisione su dati identici",
          all(v.get("uguale") for v in st.values()) and st["H-K1a"]["decisione"] == "passa")
    ctr = D["_controllo_riuso"]
    esito("t08k_nessun riuso fuori da 'cambia input' = 0", ctr["riuso_non_ammesso_tolto"] == [] and ctr["violazioni_tolte"] == [])
    # rovescio: stessi dati, chiave scambiata (B6 <-> B2): la primaria non deve passare
    c2 = dict(codici, q7="B2", k2="B6"); json.dump(c2, open(os.path.join(LAV, "chiave2.json"), "w"))
    D2 = V.fase_decidi(os.path.join(LAV, "chiave2.json"))
    esito("t08i_chiave scambiata: H-K1a non passa", D2["H-K1a"]["esito"] == "non passa")
    return t1 / n_val, t2


# ------------------------------------------------ t09: stimatori di H-K4a con conteggi iniettati
def t09_hk4a_iniettato():
    R = 500
    def tab(gt01, gt03, e05, e1):
        o = np.full(R, 100.); base = dict(om_a=np.full(R, 5.), om_o=o, om_b=np.full(R, 10.), om_o1=o, I_exc=np.full(R, 5 / 8000))  # γ̂0 = 0,05; p_ott = 0,1
        k = 0.95 * 0.1; d = {"G2_base": base}
        for z, ex in (("G2_spintaA0.1", gt01 * k), ("G2_spintaA0.3", gt03 * k), ("G2_spintaB0.5", e05), ("G2_spintaB1.0", e1)):
            d[z] = dict(om_a=np.full(R, 5 + 100 * ex), om_o=o)
        return lambda z, v, c: d[z][c]
    p1, r1, i1 = V.hk4a(tab(0.1, 0.3, 0.01, 0.02)); p2, _, i2 = V.hk4a(tab(0.2, 0.3, 0.01, 0.02)); p3, _, _ = V.hk4a(tab(0.1, 0.3, 0.02, 0.01))
    esito("t09_H-K4a: gamma-tilde ricostruito esatto (0,1; 0,3); passa; fallisce con gamma-tilde = 0,2 o monotonia rovesciata",
          abs(i1["gamma_tilde"][0.1] - 0.1) < 1e-12 and abs(i1["gamma_tilde"][0.3] - 0.3) < 1e-12 and p1 <= 0.025 and p2 > 0.025 and p3 > 0.025)


# ------------------------------------------------ t10: taglia e potenza della primaria con differenze iniettate
def t10_taglia_potenza(nsim=400, B=2000):
    """Δ per replica ~ N(mu, sd), R = 500, 4 celle indipendenti; regola: p contro -0,05 in ogni cella, p_H = max <= 0,025.
    B ridotto a 2000 e indici bootstrap fissi (seme 20261129) solo per il tempo del test [H-T2]."""
    V.B_BOOT = B; V._IDX.clear(); rng = np.random.default_rng(99); R, sd = 500, 0.2; res = {}
    for nome, mu in (("taglia (mu = -0,05)", -0.05), ("mu = -0,05 - 0,125 sd", -0.05 - 0.125 * sd), ("mu = -0,05 - 0,2 sd", -0.05 - 0.2 * sd), ("mu = 0", 0.0)):
        cella = np.array([[V.p_contro(V.boot_media(rng.normal(mu, sd, R)), -0.05, ">=") <= 0.025 for _ in range(4)] for _ in range(nsim)])
        res[nome] = (cella.mean(), cella.all(1).mean())
        print(f"  {nome}: rifiuto per cella {cella.mean():.3f}; primaria (4 celle) {cella.all(1).mean():.3f}", flush=True)
    V.B_BOOT = 10000; V._IDX.clear()
    se = np.sqrt(0.025 * 0.975 / (4 * nsim))
    esito("t10_taglia per cella ≤ 0,025 + 2 es; potenza per cella a -0,05-0,125 sd ≈ 0,8 (±0,06); mu = 0 mai",
          res["taglia (mu = -0,05)"][0] <= 0.025 + 2 * se and abs(res["mu = -0,05 - 0,125 sd"][0] - 0.8) < 0.06 and res["mu = 0"][1] == 0)
    return res


# ------------------------------------------------ t11: guadagno dalla manipolazione (§3.6) con deviazioni costruite
def t11_guadagni():
    ist = ns.istanza("G2_base", 0); u = veri.utilita(ist); N = len(u); e = dittatura(ist, u, np.argsort(ist["lotteria"])[:ist["q"].sum()])
    mm = {("G2_base", "x"): np.stack([e, np.where(e >= 0, 2, -1)])[:, None, :].astype(np.int8), ("G2_base", "y"): np.stack([e, np.where(e >= 0, 2, -1)])[:, None, :].astype(np.int8)}
    z = ns._std(veri.utilita(ist, e)); dv = ist["dev"]; best = z.argmax(1); worst = z.argmin(1)
    zmu = np.where(e >= 0, z[np.arange(N), np.maximum(e, 0)], z.min(1))
    d = pd.concat([pd.DataFrame(dict(cella="G2_base", variante="x", replica=0, nucleo=dv, deviazione="tronca3", lotto=worst[dv])),  # 1 deviazione: G = max(0, ·)
                   pd.DataFrame(dict(cella="G2_base", variante="y", replica=0, nucleo=np.repeat(dv, 4), deviazione=np.tile(["raddoppia", "tronca3", "scambia12", "rifiuta"], 20),
                                     lotto=np.ravel(np.stack([worst[dv], worst[dv], -np.ones(20, int), worst[dv]], 1))))])  # 4 deviazioni: G può essere < 0
    G = V.guadagni(d, mm).set_index(["variante", "nucleo"]).G
    att_x = np.maximum(0, z[dv, worst[dv]] - zmu[dv]); att_y = np.maximum(z[dv, worst[dv]], z[dv].min(1)) - zmu[dv]
    esito("t11_guadagni: G = max(0, ·) con deviazioni non applicabili; G = max sulle 4 altrimenti; escluso = lotto peggiore",
          np.allclose(G["x"].loc[dv].values, att_x) and np.allclose(G["y"].loc[dv].values, att_y) and (att_x == 0).all() and (att_y <= 0).all())


# ------------------------------------------------ t12: controlli del §5.2 p.6 (a) e (b)
def t12_controlli_5_2():
    vero = V.SHA_S; V.SHA_S = hashlib.sha256(b"12345").hexdigest()  # S finto solo per il test
    a, b = V.repliche_pulite(12345), V.repliche_pulite(12345); V.SHA_S = vero
    try: V.repliche_pulite(12345); rifiuta = False
    except AssertionError: rifiuta = True
    sig = os.path.join(LAV, "repo_B", "SIGILLO.txt"); es = os.path.join(LAV, "sig", "altri", "esito_sigillato.csv.gz")
    d = pd.read_csv(es, dtype={"cella": str, "variante": str}); ok_hash = V.confronta_hash(sig, es) == []
    d.loc[(d.cella == "G2_base") & (d.variante == "k2") & (d.replica == 1) & (d.nucleo == 0), "lotto"] = 7
    d.loc[(d.cella == "G2_base") & (d.variante == "k2") & (d.replica == 1) & (d.nucleo == 0), "tipo_posto"] = 2
    f2 = os.path.join(LAV, "pulito.csv.gz"); d.to_csv(f2, index=False); diverse = V.confronta_hash(sig, f2)
    m = os.path.join(LAV, "metodo_finto"); os.makedirs(m, exist_ok=True)
    open(os.path.join(m, "buono.py"), "w").write("import nuclei_sim as ns\nimport os\nc = ns.Corsa('G2_base', 0, 'B5')\nl = c.lista()\n"
                                                "d.to_csv(os.path.join('sigillo', 'esito_sigillato.csv.gz'))\n")
    cattivi = ["import veri", "z = ns._vero('G2_base', 0)", "import inspect", "x = os.environ['PREP_VERI']", "os.putenv('A', '1')",
               "import signal", "m = sys.modules['nuclei_sim']", "from nuclei_sim import _considerati", "f = c.__closure__", "os._exit(0)",
               "p = '../B5_accettazione/sigillo'.replace('B5', 'esperimenti/B5')"]
    da_leggere = ["y = c._membri", "getattr(c, nome)", "np.save('/tmp/x.npy', a)", "open('/home/qualcosa').read()", "sys.exit(1)"]
    open(os.path.join(m, "cattivo.py"), "w").write("\n".join(cattivi + da_leggere) + "\n")
    cc = V.controllo_codice(m); cv = [x for x in cc["vietati"] if "cattivo.py" in x]; cl = [x for x in cc["da_leggere"] if "cattivo.py" in x]
    print(f"  codice: {len(cv)} vietate su {len(cattivi)}, {len(cl)} da leggere su {len(da_leggere)}; buono.py: {[x.split(':', 2)[2] for x in cc['da_leggere'] if 'buono.py' in x]}")
    esito("t12_§5.2 p.6: 20 repliche distinte per cella, riproducibili, S sbagliato rifiutato; hash riprodotti e 1 replica alterata trovata; "
          "difesa 3: tutte le righe vietate trovate, quelle ambigue da leggere a mano, nessuna vietata nel metodo pulito",
          a == b and all(len(set(v)) == 20 for v in a.values()) and rifiuta and ok_hash and diverse == ["G2_base k2 1"]
          and len(cv) == len(cattivi) and len(cl) == len(da_leggere) and not any("buono.py" in x for x in cc["vietati"]))


# ------------------------------------------------ t13: riesecuzione pulita con controlla_registro.py e rigioco_pulito.sh
METODO = """
import os, sys, numpy as np, pandas as pd
sys.path.insert(0, os.path.join(os.getcwd(), 'esperimenti', 'preparatore'))
import nuclei_sim as ns
righe = []
for r in range(3):
    c = ns.Corsa('G2_base', r, 'B5'); e = c.lista()[:, 0].astype(int)  # metodo finto: primo della lista, capacità ignorata
    righe.append(pd.DataFrame(dict(cella='G2_base', replica=r, variante='B5', nucleo=np.arange(len(e)), lotto=e, tipo_posto=np.where(e >= 0, 2, -1))))
    del c
pd.concat(righe).to_csv(sys.argv[1] if len(sys.argv) > 1 else 'esito.csv.gz', index=False)
"""


def t13_rigioco_pulito():
    import subprocess
    reg = os.path.join(LAV, "registro_t13"); out = os.path.join(LAV, "t13"); os.makedirs(os.path.join(LAV, "tmp"), exist_ok=True); os.makedirs(out, exist_ok=True)
    os.environ["TMPDIR"] = os.path.join(LAV, "tmp")  # le cartelle del rigioco (mktemp -d) restano nella cartella di lavoro del test
    f = os.path.join(out, "metodo.py"); open(f, "w").write(METODO)
    env = dict(os.environ, PREP_REGISTRO=reg, PREP_AGENTE="B5", PYTHONPATH=os.path.join(QUI, "..", "preparatore"))
    vivo = subprocess.run([sys.executable, f, os.path.join(out, "esito_sigillato.csv.gz")], env=env, cwd=os.path.join(QUI, "..", ".."), capture_output=True, text=True)
    es = pd.read_csv(os.path.join(out, "esito_sigillato.csv.gz")); scrivi_sigillo(out, {"esito_sigillato.csv.gz": es})
    cmd = f"python3 -I - <<'FINE'\n{METODO}\nFINE"
    D = V.controllo_pulito(reg, "B5", os.path.join(out, "SIGILLO.txt"), "esito.csv.gz", "HEAD", os.path.join(LAV, "ist"), cmd,
                           ["esperimenti/preparatore/nuclei_sim.py"], celle=["G2_base"], R=3)
    cmd3 = f"python3 -I - <<'FINE'\n{METODO.replace('righe = []', 'righe = []; c0 = ns.Corsa(\"G2_base\", 0, \"B5\"); c0.lista(); c0.lista(np.zeros((8000, 5), int))')}\nFINE"
    D3 = V.controllo_pulito(reg, "B5", os.path.join(out, "SIGILLO.txt"), "esito.csv.gz", "HEAD", os.path.join(LAV, "ist"), cmd3,
                            ["esperimenti/preparatore/nuclei_sim.py"], celle=["G2_base"], R=3)  # chiamata fuori contratto/non registrata
    open(os.path.join(reg, "B5", "estraneo.txt"), "w").write("x")  # un file estraneo nel registro deve far fallire il controllo
    D2 = V.controllo_pulito(reg, "B5", os.path.join(out, "SIGILLO.txt"), "esito.csv.gz", "HEAD", os.path.join(LAV, "ist"), cmd,
                            ["esperimenti/preparatore/nuclei_sim.py"], celle=["G2_base"], R=3)
    print(f"  rigioco: vivo {vivo.returncode} {vivo.stderr[-200:]}; pulito {D['conforme']} {D['registro'][:2]} {D['rigioco_errore'][-200:]} {D['hash_diverse'][:2]}; con estraneo {D2['registro'][:1]}; fuori contratto: codice {D3['rigioco_codice']} {D3['rigioco_errore'][-120:]}")
    esito("t13_riesecuzione pulita (controlla_registro.py + rigioco_pulito.sh, senza PREP_VERI): conforme; non conforme con un file estraneo nel registro o con una chiamata fuori contratto nel rigioco",
          vivo.returncode == 0 and D["conforme"] and not D2["conforme"] and any("estraneo" in x for x in D2["registro"])
          and not D3["conforme"] and D3["rigioco_codice"] != 0)

# ------------------------------------------------ t14: filtro del conto e delle violazioni in decidi (deviazione 9/12)
def t14_filtro_conto():
    o1, o2 = os.path.join(LAV, "out"), os.path.join(LAV, "out_t14"); shutil.rmtree(o2, ignore_errors=True); shutil.copytree(o1, o2)
    m = pd.read_csv(os.path.join(o2, "metriche.csv.gz"), dtype={"variante": str})
    extra = m[(m.cella == "G2_base") & (m.variante == "k2")].assign(variante="zz", riuso=True)  # codice che la cella non prevede
    m.loc[(m.cella == "G2_S9_q05") & (m.variante == "k2"), "viol_cap"] = 1                    # violazione di capacità
    pd.concat([m, extra]).to_csv(os.path.join(o2, "metriche.csv.gz"), index=False)
    os.environ["CONFRONTO_OUT"] = o2; D = V.fase_decidi(os.path.join(LAV, "chiave.json")); os.environ["CONFRONTO_OUT"] = o1
    c = D["_controllo_riuso"]
    esito("t14_decidi toglie le varianti fuori dal conto e quelle con violazioni; la primaria resta, l'etichetta di reddito segnala la cella mancante",
          c["varianti_fuori_dal_conto_tolte"] == ["G2_base zz"] and c["violazioni_tolte"] == ["G2_S9_q05 B2"]
          and D["H-K1a"]["esito"] == "passa" and D["H-K1a"]["reddito"] == "manca una cella")


if __name__ == "__main__":
    t01_ranghi(); t02_t03_invidia_ottenibili(); t04_considerati_autovalutazione(); t05_metriche_a_mano(); t05b_esposizione_fuori_milano(); t05c_fermate()
    t06_controlli_riserve(); t07_p_holm(); t11_guadagni()
    tv, td = t08_fine_a_fine(); t12_controlli_5_2(); t13_rigioco_pulito(); t14_filtro_conto(); t09_hk4a_iniettato(); pot = t10_taglia_potenza()
    json.dump(dict(esiti=ESITI, secondi_per_valutazione=tv, secondi_decidi=td, potenza={k: list(v) for k, v in pot.items()}),
              open(os.path.join(LAV, "test_esito.json"), "w"), indent=1)
    print("TUTTI PASSANO" if all(v == "passa" for v in ESITI.values()) else "ALCUNI NON PASSANO")
