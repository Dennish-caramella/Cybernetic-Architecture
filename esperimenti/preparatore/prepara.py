"""Preparatore delle istanze del confronto B0-B6 (congiunta §5.2 p.2, §5.4, §5.5, §5.7; interpretazioni [H] in
esecuzioni/00_preregistrazione.txt). Non esegue metodi. Uso (sempre python3 -I):
  PREP_SEME=<S> PREP_VERI=<dir fuori dal repo> prepara.py veri [cella,...]          file dei veri: una volta, prima delle istanze
  PREP_VERI=<dir> PREP_ISTANZE=<dir> prepara.py istanze [cella,...] [--R n]        istanze pubbliche (manifest + componenti)
  prepara.py conto                                                                 conto_esecuzioni.csv (stima, §5.4)
  PREP_VERI=<scratch> prepara.py esempio                                           istanza_esempio/ con seme FINTO 12345
Il seme vero si accetta solo se SHA-256(str(S)) = HASH_S; PREP_FINTO=1 ammette un seme finto (le uscite lo dichiarano)."""
import glob, gzip, hashlib, json, os, sqlite3, sys, tempfile
import numpy as np, pandas as pd
sys.dont_write_bytecode = True  # niente __pycache__ nelle cartelle congelate
QUI = os.path.dirname(os.path.abspath(__file__)); ESP = os.path.dirname(QUI)
sys.path[:0] = [QUI, os.path.join(ESP, "A4_raccomandazione")]
import a4  # noqa: E402  (solo per contare le parità alla K-esima posizione, deviazione 29/11 p.3; hash in INGRESSI)

SEME_PUB, R_MAX = 20261128, 500
HASH_S = "d26e5d68f14f4d9bc6a6d2ffad007cdc3bdd1aa42803316ab01fe5841da6d9af"
P4 = os.path.join(ESP, "P_popolazione_v4"); A2O = os.path.join(ESP, "_cache", "A2_accessibilita", "out")
RICH = "P_popolazione_v4/tabelle/richiedenti_base.csv.gz"
CAT = ["studenti fuori sede", "famiglie con figli minorenni", "anziani soli", "giovani coppie", "giovani soli e nuovi arrivati", "nessuna categoria"]
VOCI = CAT[:5] + ["riserva C", "posti aperti"]  # colonne delle riserve per lotto
ORIG = ["residente", "nuovo arrivo", "studente"]
GEN = ["G1", "G2", "G3_S01", "G3_S03"]
TBAR_BASE = {"base", "S5_conviventi", "S10_s0", "S10_s1", "S3_annunci"}  # stesse ancore della base [I, run.py; verificato a runtime]
POP = os.path.join(ESP, "_cache", "preparatore", "popolazioni")  # richiedenti degli scenari, rigenerati con run.py congelato

# Ingressi e SHA-256 dei FILE (D5): ogni lettura li controlla e si ferma se cambiano. Per l'esecuzione vera il coordinatore aggiorna i blocchi
# marcati DA AGGIORNARE con le consegne finali (A1 secondo tempo, A2 accettata) e registra la modifica come deviazione datata.
# Nota: per i t̄ A2 pubblica in esito_scenari.json l'hash dei byte dell'array; qui vale l'hash del file .npy.
A1_PERCENTILE = "A1_multicriterio/tabelle/percentile_per_bacino.csv"  # A1 secondo tempo (consegnato il 7/12, in revisione)
A1_CRITERI = "A1_multicriterio/tabelle/criteri_2_4.csv"
INGRESSI = {
    "P_popolazione_v4/run.py": "a44573bb417b15e05d03ffa31924aae046b21c714ac332b9dc67f10cdbe58386",
    "P_popolazione_v4/tabelle/richiedenti_base.csv.gz": "5afda2b76720202d87db321f38c00f238978557fd12792cc53472f74a5cbd04e",
    "P_popolazione_v4/tabelle/ancore_richiedenti_base.csv.gz": "1c68512f65b834488f5690b7727f18c1e2aab27f9044339cc8b3a00736869c75",
    "L_lotti_v7/lotti_v7.gpkg": "5d464a3c9b3ac195c8f6a3146cff1a5619445a71250c2a9d9f11ab53768d22ac",
    A1_PERCENTILE: "6c3871eb0f2a0591a33d3a47b6e8a4572910de3f4002da41dbbf4eeae1d5132a",  # A1 secondo tempo (criteri 2, 3, 4; x_ricalcolato per bacino)
    A1_CRITERI: "0d02aadd0c7734cc0422378e16c4434f2580f4d356791cc2312085c255d182aa",  # A1: x2_verde, x3_servizi, x4_densita sui 345 (controllo)
    "A1_multicriterio/tabelle/nil.csv": "a231ec6b1fe61ec471981d07ca7f87ca04e0c67da3f140ac64a2ffcd173caae9",  # A1: superficie dei NIL (non letto qui)
    "A3_fattibilita/tabelle/A3_ingresso_metodi.csv": "e43282f4f7b6b28da403d5336621a4d1a0f2e7fddda29cc166e29d057ecb1d5c",
    "A4_raccomandazione/a4.py": "8059aaf1eb48366ba3fa9337e60b1e479c7b261701811e06b72e25837b7ea433",
    "A2_accessibilita/tabelle/lotti_ordine.csv": "122d83816c4d783670a5e941fa39a78312c2c9757b9e4d5a6955bb6a8bde5c66",  # A2 accettata (Dennis, 1/12; esito.json)
    "_cache/A2_accessibilita/out/nuclei_ordine.csv.gz": "60aa24a19979857c2129d4e79a1668b196b3523a86872fefa078a72c069949c0",  # A2 accettata (Dennis, 1/12; esito.json)
    "_cache/A2_accessibilita/out/tbar_base.npy": "12760e73d0be843efa22494f0199fe666a3cec7358218ae01ea91f386b183705",  # A2 accettata (Dennis, 1/12; esito.json)
    "_cache/A2_accessibilita/out/tbar_S8_residenza.npy": "bf73112037b2f04052cc7a208f7ffd2e6654c01aaa9249a3f60c214071d4e7a6",  # A2 accettata (Dennis, 1/12; esito.json)
    "A2_accessibilita/tabelle/accesso_fermate.csv": "1ef0dd52e252b269baf44aa1515d22a784c59684b58ceeb00e4b3b9cd8b61ce0",  # A2 accettata (esito.json)
    "_cache/A2_accessibilita/out/tbar_na_escluso.npy": "42555596e8001ebbfe75ccdf9ecbdd835c34d444fe1b5e287cd4e013c744d280",  # A2 1/12 (esito_aggiunte.json: hash dei byte e6681d1c… verificato)
    # A2, scenari (accettati 1/12; esito_scenari.json riporta l'hash dei byte dell'array, verificato uguale per i file qui sotto)
    "_cache/A2_accessibilita/out/tbar_S9_q05.npy": "5b811c5c1cdb17fbad630a1957b831b7c3a7c75d4b4305c5669fd940ac05ec4c",
    "_cache/A2_accessibilita/out/tbar_S9_q09.npy": "8744dff78210e6687816c738c6dee84a3bc28b20d10274b304d954820637582d",
    "_cache/A2_accessibilita/out/tbar_S2_stud50k.npy": "751ad3ecba2233cf00bf60e4a11145b797154c954e9bba72660b47b002c60c00",
    "_cache/A2_accessibilita/out/tbar_S2_stud90k.npy": "abe7b573aa37226340df8a4902022760286fd7874f6acb7da4b019e0c3d5b47c",
    "_cache/A2_accessibilita/out/nuclei_ordine_S9_q05.csv.gz": "07b23f65c9b502cd072d97f23ed18decbcc58193a0cfa184a38e1928d89a0f9a",
    "_cache/A2_accessibilita/out/nuclei_ordine_S9_q09.csv.gz": "72c6b03be23828a6bd78eb2e30a57df4f1d7a6e548ef01391bd1930fbf0da4d0",
    "_cache/A2_accessibilita/out/nuclei_ordine_S2_stud50k.csv.gz": "5c3bbb7cd2348b76323024297e0cef617843439b46f6d91a7febf4abe8bace24",
    "_cache/A2_accessibilita/out/nuclei_ordine_S2_stud90k.csv.gz": "56aa76922470ae5beead1c38fb3d8d4e6b61a4015f419bc06450627eb3478516",
}
# Popolazioni di scenario generate dal preparatore con run.py congelato (C2): SHA-256 del file scritto; controllato a ogni lettura.
POPOLAZIONI = json.load(open(os.path.join(QUI, "tabelle", "popolazioni_sha256.json"))) if os.path.exists(os.path.join(QUI, "tabelle", "popolazioni_sha256.json")) else {}
_OK = set()
def ingresso(rel):  # percorso assoluto di un ingresso, dopo il controllo dell'hash (una volta per processo)
    f = os.path.join(ESP, rel)
    if rel not in _OK:
        if rel not in INGRESSI: sys.exit(f"ingresso non dichiarato in INGRESSI: {rel}")
        if INGRESSI[rel] is None: sys.exit(f"[L] SHA-256 di {rel} non ancora dichiarato in INGRESSI: arresto")
        h = hashlib.sha256()
        with open(f, "rb") as fh:
            for b in iter(lambda: fh.read(1 << 24), b""): h.update(b)
        if h.hexdigest() != INGRESSI[rel]: sys.exit(f"SHA-256 cambiato: {rel} ({h.hexdigest()[:12]}…): arresto")
        _OK.add(rel)
    return f

# ------------------------------------------------------------------ celle (§5.6 + deviazioni del 29/11)
BASE = dict(pop="base", gen="G2", R=500, tstar="b", kappa=None, far="1", regione="tarata", q="q50", pool="principale", cura="lotto",
            sup=1.0, tbar_var="", riserve="proporzionali", ordine="riservati_prima", pesi="IM", sigma=0.3, m1=5, m=10, kmax=10, K=5, beta=5.0,
            passo=0.1, veto=75, alpha_hat=1.0, gamma=0.0, delta=0.0, L=40, N=8000, Q_fisso=None)

def celle():
    C = {}
    def c(nome, **k): C[nome] = dict(BASE, **k)
    for p in ("base", "S5_conviventi"):
        for g in ("G1", "G2"): c(f"{g}_{p}", gen=g, pop=p)
    for p in ("S9_q05", "S9_q09", "S10_s0", "S10_s1"):
        for g in ("G1", "G2"): c(f"{g}_{p}", gen=g, pop=p)
    s = dict(R=200)
    for p in ("S2_stud50k", "S2_stud90k", "S3_annunci"): c(f"G2_{p}", pop=p, **s)
    for g in ("G1", "G2"):
        for t in ("a", "c"): c(f"{g}_DD1{t}", gen=g, tstar=t, **s)
        for v in (0.1, 1.0): c(f"{g}_sigma{v}", gen=g, sigma=v, **s)
        for f in (0.85, 1.18): c(f"{g}_sup{f}", gen=g, sup=f, **s)  # 29/11 p.5 [H: celle e R]
        c(f"{g}_cura_residenza", gen=g, cura="residenza", **s)  # 29/11 p.8 [H: celle e R]
        for a in (0.0, 0.5, 2.0): c(f"{g}_alpha{a}", gen=g, alpha_hat=a, **s)  # 29/11 p.2, solo B6 [H]
    for k in (2.0, 4.7, 8.6, 10.4): c(f"G2_kappa{k}", kappa=k, **s)
    for f in ("05", "2"): c(f"G2_FAR{f}", far=f, **s)
    for rg in ("cubo", "bandi_deserti"): c(f"G2_cstar_{rg}", regione=rg, **s)
    for q in ("q05", "q95"): c(f"G2_cstar_{q}", q=q, **s)
    c("G2_m1_0", m1=0, **s); c("G2_m0", m=0, **s); c("G2_mL", m=40, **s)
    for v in (3, 10): c(f"G2_K{v}", K=v, **s)
    for v in (1.0, 20.0): c(f"G2_beta{v}", beta=v, **s)
    for v in (0.02, 0.5): c(f"G2_passo{v}", passo=v, **s)
    for v in (90, 95): c(f"G2_veto{v}", veto=v, **s)
    for v in ("richiedenti", "fisse10"): c("G2_ris_proporzionali_richiedenti" if v == "richiedenti" else f"G2_ris_{v}", riserve=v, **s)  # ex "votate" (Dennis 1/12)
    for g in ("G1", "G2"): c(f"{g}_tbar_raggiungibili", gen=g, tbar_var="na_escluso", **s)  # t̄ con i non raggiungibili esclusi (Dennis 1/12)
    for g, pp_ in (("G1", "base"), ("G2", "base"), ("G1", "S5_conviventi"), ("G2", "S5_conviventi")):  # H-D cond. 4, R = 500 (coordinatore 29/11)
        c(f"{g}_ris_senza_C" if pp_ == "base" else f"{g}_S5_ris_senza_C", gen=g, pop=pp_, riserve="senza_C")
    c("G2_ris_aperti_prima", ordine="aperti_prima", **s)
    for v in ("media", "mediana"): c(f"G2_pesi_{v}", pesi=v, **s)
    for v in ("F3_senza_AdP", "F4_senza_riuso", "F5_con_GFU"): c(f"G2_lotti_{v}", pool=v, **s)
    for g in ("G3_S01", "G3_S03"): c(g, gen=g, **s)
    for v in (0.1, 0.3): c(f"G2_spintaA{v}", gamma=v)  # H-K4a, R = 500, solo B6
    for v in (0.5, 1.0): c(f"G2_spintaB{v}", delta=v)
    for p in ("S9_q05", "S9_q09", "S10_s0", "S10_s1"):  # spinte anche nelle popolazioni di reddito, solo B6, R = 500 (coordinatore 29/11)
        for v in (0.1, 0.3): c(f"G2_{p}_spintaA{v}", pop=p, gamma=v)
        for v in (0.5, 1.0): c(f"G2_{p}_spintaB{v}", pop=p, delta=v)
    return C

# ------------------------------------------------------------------ utilità minime
def hamilton(w, tot):  # resti maggiori; a parità di resto vince la posizione più bassa [H]
    w = np.asarray(w, float); x = tot * w / w.sum(); f = np.floor(x).astype(int)
    f[np.argsort(-(x - f), kind="stable")[:tot - f.sum()]] += 1; return f

def sha_arr(d):  # hash di contenuto di un componente (indipendente dal formato zip)
    h = hashlib.sha256()
    for k in sorted(d):
        a = np.ascontiguousarray(d[k]); assert a.dtype != object, k; h.update(f"{k}|{a.dtype.str}|{a.shape}|".encode()); h.update(a.tobytes())
    return h.hexdigest()

def seme():
    S = int(os.environ["PREP_SEME"]); ok = hashlib.sha256(str(S).encode()).hexdigest() == HASH_S
    if not ok and os.environ.get("PREP_FINTO") != "1": sys.exit("SHA-256 del seme diverso dal §5.5: arresto")
    return S, ok

def flussi(r):  # flussi pubblici [0]..[6] della replica r: = SeedSequence(20261128).spawn(500)[r].spawn(7) (§5.5), senza stato; [3] non si usa
    return [np.random.default_rng(np.random.SeedSequence(SEME_PUB, spawn_key=(r, k))) for k in range(7)]

# ------------------------------------------------------------------ ingressi
def lotti_tutti():  # 433 lotti in ordine di colonna di A2, con capacità (Base L v7), c* e canone (A3), percentili (A1)
    o = pd.read_csv(ingresso("A2_accessibilita/tabelle/lotti_ordine.csv"))
    assert list(o.colonna) == list(range(len(o))) and len(o) == 433 and o.in_bacino.sum() == 345
    g = pd.read_sql("select id, classe, cap_far05, cap_far1, cap_far2, cap_recupero, cap_scen_far05, cap_scen_far1, cap_scen_far2 from lotti",
                    sqlite3.connect(ingresso("L_lotti_v7/lotti_v7.gpkg"))).set_index("id")
    a3 = pd.read_csv(ingresso("A3_fattibilita/tabelle/A3_ingresso_metodi.csv")).set_index("id")
    d = o.set_index("id").join(g.drop(columns="classe")).join(a3[["canone_omi_P"] + [c for c in a3 if c.startswith("cstar_")]])
    d = d.join(pd.read_csv(ingresso("A2_accessibilita/tabelle/accesso_fermate.csv")).set_index("id")[["accesso_s"]])  # secondi a piedi alla fermata servita
    nuovo = a3[a3.classe == "lotto edificabile"].iloc[0]  # c* uguale per tutti i lotti della stessa variante (A3, I3)
    gfu = ~d.classe.isin(["lotto edificabile", "lotto da riusare"])
    for c in [c for c in a3 if c.startswith("cstar_")]: d.loc[gfu, c] = nuovo[c]  # GFU = nuovo [H]; canone OMI GFU: NaN [L]
    d["k"] = np.select([d.classe == "lotto edificabile", d.classe == "lotto da riusare"], [0, 1], 2)
    return d.reset_index()

def percentili(pool):  # A1: x_ricalcolato sul bacino della cella (DECISIONI 28/11 DA-2); criterio 3 già invertito; "4_arrivi" non si usa
    p = pd.read_csv(ingresso(A1_PERCENTILE), dtype={"criterio": str})
    x = p[p.variante == pool].pivot(index="id", columns="criterio", values="x_ricalcolato")
    if pool == "principale":  # controllo: coincide con criteri_2_4.csv sui 345 lotti
        c = pd.read_csv(ingresso(A1_CRITERI)).set_index("id").loc[x.index]
        assert len(x) == 345 and all(np.allclose(x[k], c[v], atol=0) for k, v in (("2", "x2_verde"), ("3", "x3_servizi"), ("4", "x4_densita"))), "A1 incoerente"
    return x[["2", "3", "4"]]

def popolazione(pop):  # richiedenti della popolazione della cella, nell'ordine del file (§2.5), con la precisione del file della base
    if pop == "base": t = pd.read_csv(ingresso(RICH), low_memory=False)
    else:
        f = os.path.join(POP, f"richiedenti_{pop}.csv.gz")
        if pop not in POPOLAZIONI or not os.path.exists(f): genera_scenario(pop)
        if sha_file(f) != POPOLAZIONI[pop]["richiedenti"]: sys.exit(f"SHA-256 della popolazione {pop} diverso dal registro: arresto")
        if pop in TBAR_BASE: controlla_ancore(pop)  # C2: ricontrollo a ogni lettura
        t = pd.read_csv(f, low_memory=False)
    t["mq"] = t.mq.fillna(45.0)  # studenti a 45 m² (DD-2)
    return t

def controlla_ancore(pop, f=None):  # le ancore dello scenario devono essere quelle della base, se si usa il t̄ della base
    f = f or os.path.join(POP, f"ancore_{pop}.csv.gz")
    if pop in POPOLAZIONI and sha_file(f) != POPOLAZIONI[pop]["ancore"]: sys.exit(f"SHA-256 delle ancore di {pop} diverso: arresto")
    k = ["id", "tipo", "x", "y"]
    a = pd.read_csv(f, compression="gzip").sort_values(k)[k].reset_index(drop=True)
    b = pd.read_csv(ingresso("P_popolazione_v4/tabelle/ancore_richiedenti_base.csv.gz")).sort_values(k)[k].reset_index(drop=True)
    if not a.equals(b): sys.exit(f"ancore di {pop} diverse dalla base: serve t̄ da A2 [L]")

def genera_scenario(pop):
    """Rigenera i richiedenti dello scenario con run.py congelato, con le stesse colonne e lo stesso arrotondamento (%.2f) di
    richiedenti_base.csv.gz (run.esegui + completa). Scrive in file temporanei; se le ancore devono essere quelle della base (TBAR_BASE)
    le controlla PRIMA di rinominare; registra gli SHA-256 in tabelle/popolazioni_sha256.json (C2)."""
    ingresso("P_popolazione_v4/run.py"); sys.path.insert(0, P4); import run
    tt, anc = run.genera(run.SEME, False, **run.SCENARI[pop])[:2]; tt["tip"] = tt.tip.astype(int)
    tt = tt[[c for c in run.COL + run.EXTRA if c in tt.columns]]; ric = tt[tt.richiedente]
    os.makedirs(POP, exist_ok=True); fr, fa = (os.path.join(POP, f"{x}_{pop}.csv.gz") for x in ("richiedenti", "ancore"))
    ric.to_csv(fr + ".tmp", index=False, float_format="%.2f", compression="gzip")
    anc[anc.id.isin(ric.id)].to_csv(fa + ".tmp", index=False, float_format="%.1f", compression="gzip")
    if pop in TBAR_BASE: controlla_ancore(pop, fa + ".tmp")  # si ferma prima di rinominare: nessun file valido resta in cache
    cont = {k: hashlib.sha256(gzip.open(f + ".tmp").read()).hexdigest() for k, f in (("contenuto_richiedenti", fr), ("contenuto_ancore", fa))}
    vecchio = POPOLAZIONI.get(pop, {})
    if any(k in vecchio and vecchio[k] != v for k, v in cont.items()):  # m2: una rigenerazione diversa da quella registrata si ferma
        sys.exit(f"rigenerazione di {pop} diversa da quella registrata: arresto")
    os.replace(fr + ".tmp", fr); os.replace(fa + ".tmp", fa)
    POPOLAZIONI[pop] = dict(cont, richiedenti=sha_file(fr), ancore=sha_file(fa))
    json.dump(POPOLAZIONI, open(os.path.join(QUI, "tabelle", "popolazioni_sha256.json"), "w"), indent=1, sort_keys=True)

def tbar_file(pop, cura, n_righe, var=""):
    if var: assert pop == "base" and cura == "lotto"; f = f"tbar_{var}.npy"
    elif pop in TBAR_BASE: f = "tbar_base.npy" if cura == "lotto" else "tbar_S8_residenza.npy"
    else: f = f"tbar_{pop}.npy" if cura == "lotto" else f"tbar_{pop}_S8_residenza.npy"
    rel = "_cache/A2_accessibilita/out/" + f
    if not os.path.exists(os.path.join(ESP, rel)): sys.exit(f"[L] manca {rel} (A2 non lo consegna): arresto")
    T = np.load(ingresso(rel), mmap_mode="r"); assert T.shape == (n_righe, 433), (rel, T.shape)
    return T

def fuori_milano(pop, t):  # tutte le ancore fuori Milano (A2), nell'ordine dei richiedenti della popolazione
    rel = "_cache/A2_accessibilita/out/" + ("nuclei_ordine.csv.gz" if pop in TBAR_BASE else f"nuclei_ordine_{pop}.csv.gz")
    if not os.path.exists(os.path.join(ESP, rel)): sys.exit(f"[L] manca {rel} (A2 non lo consegna): arresto")
    o = pd.read_csv(ingresso(rel)); assert (o.id.values == t.id.values).all(), rel
    return o.tutte_fuori_milano.astype(str).eq("True").values

def in_tstar(t, regola):  # §2.2, DD-1
    st = (t.origine == "studente").values; res = (t.canone_mese > t.budget).values
    stu = {"a": np.ones(len(t), bool), "b": (t.idoneo_dsu.astype(str) == "True").values, "c": np.zeros(len(t), bool)}[regola]
    return np.where(st, stu, res)

def banda(t):  # -1 studenti; 0 <=10k; 1 banda C (10k,16k]; 2 (16k,40k]; 3 >40k
    i = t.isee.values; return np.where(t.origine.values == "studente", -1, np.select([i <= 1e4, i <= 1.6e4, i <= 4e4], [0, 1, 2], 3))

def voce(cat, bnd):  # voce della partizione di T* (§5.7): categoria, poi banda C senza categoria, poi aperti
    return np.where(cat < 5, cat, np.where(bnd == 1, 5, 6))

def vettore_riserve(cat, bnd, T, regola, cat_ist=None, bnd_ist=None):
    p = np.bincount(voce(cat[T], bnd[T]), minlength=7) / T.sum()
    if regola == "proporzionali": return p
    if regola == "senza_C": v = p.copy(); v[6] += v[5]; v[5] = 0; return v
    if regola == "fisse10": v = p.copy(); v[:5] = 0.10; v[6] = 1 - v[:6].sum(); return v  # [H] C resta proporzionale
    if regola == "richiedenti":  # proporzionali ai richiedenti dell'istanza (ex H-P15, senza IM), minimo = 50% della quota su T* (DD-3)
        v = np.bincount(voce(cat_ist, bnd_ist), minlength=7) / len(cat_ist); v[:5] = np.maximum(v[:5], 0.5 * p[:5]); v[6] = max(0.0, 1 - v[:6].sum())
        return v / v.sum()
    raise ValueError(regola)

def scelta(cand, q, Rl, cat, bnd, lotteria, aperti_prima=False):
    """Funzione di scelta del lotto con riserve morbide (§5.1): {nucleo: tipo di posto}; 0 = riserva della categoria, 1 = riserva C, 2 = aperto."""
    cand = sorted(cand, key=lambda i: lotteria[i]); adm = {}
    def prendi(pool, n, t):
        for i in pool:
            if n <= 0: break
            if i not in adm: adm[i] = t; n -= 1
    if aperti_prima: prendi(cand, Rl[6], 2)  # variante del multiverso [H]
    for c in range(5): prendi([i for i in cand if cat[i] == c], Rl[c], 0)
    prendi([i for i in cand if bnd[i] == 1], Rl[5], 1)
    prendi(cand, q - len(adm), 2)
    return adm

def da_riferimento(liste, q, R, cat, bnd, lotteria, aperti_prima=False):
    """Accettazione differita di riferimento (§4.5 p.4), proponenti i nuclei. liste (N,k) posizioni di lotto, -1 = vuoto.
    Ritorna (lotto, tipo): lotto -1 = escluso; tipo come in scelta()."""
    N = len(liste); nxt = np.zeros(N, int); tenuti = [[] for _ in q]; lotto = np.full(N, -1); tipo = np.full(N, -1)
    scegli = lambda l, cand: scelta(cand, q[l], R[l], cat, bnd, lotteria, aperti_prima)
    liberi = list(range(N)); k = liste.shape[1]
    while True:  # turni simultanei: ogni nucleo libero propone al lotto successivo della lista
        prop = {}
        for i in liberi:
            if nxt[i] < k and liste[i, nxt[i]] >= 0: prop.setdefault(int(liste[i, nxt[i]]), []).append(i); nxt[i] += 1
        if not prop: break
        liberi = []
        for l, nuovi in prop.items():
            adm = scegli(l, tenuti[l] + nuovi)
            for i in tenuti[l] + nuovi:
                if i in adm: lotto[i] = l; tipo[i] = adm[i]
                else: lotto[i] = -1; tipo[i] = -1; liberi.append(i)
            tenuti[l] = list(adm)
    return lotto, tipo

# ------------------------------------------------------------------ file dei veri (§5.2 p.2, §5.5)
def g2_ricostruita(t, s):  # ripete le estrazioni di run.generatori, flusso g2, con n_lotti = 50 (§3.0): kd, xs, thr
    g2 = np.random.default_rng(np.random.SeedSequence(s).spawn(9)[7]); N = len(t)
    tipo = g2.integers(0, 5, N); W2 = g2.dirichlet(np.ones(5), N); kd = g2.integers(0, 5, N)
    xs = np.full(N, np.nan); xs[tipo == 2] = g2.uniform(0.3, 0.7, (tipo == 2).sum())
    thr = np.full(N, np.nan); thr[tipo == 3] = g2.uniform(0.3, 0.7, (tipo == 3).sum())
    rum50 = g2.standard_normal(((tipo == 4).sum(), 50))
    dich = np.clip(W2 + 0.1 * g2.standard_normal(W2.shape), 0, None); strat = g2.random(N) < 0.1
    dich[strat, W2[strat].argmax(1)] *= 2; dich /= dich.sum(1, keepdims=True)
    return dict(tipo=tipo, W2=W2, kd=kd, xs=xs, thr=thr, dich2=dich, strat2=strat, rum50=rum50)

def scrivi_veri(cel, S, dove, vero):
    sys.path.insert(0, P4); import run
    os.makedirs(dove, exist_ok=True); man = {}
    for pop in sorted({c["pop"] for c in cel.values()}):
        t = popolazione(pop); G = run.generatori(t, seme=S); k = g2_ricostruita(t, S)
        assert np.array_equal(k["W2"], G["W2"]) and np.array_equal(k["dich2"], G["dich2"]) and np.array_equal(k["tipo"], G["tipo2"])
        st = (t.origine == "studente").values; sc = np.array([run.SCALA_ISEE[min(int(d), 5)] for d in t.dim])
        neq = np.where(st, np.nan, t.netto / sc)  # [H] scala ISEE della Base P
        neo = np.where(st, np.nan, t.netto / (1 + 0.5 * (t.dim - t.minori - 1) + 0.3 * t.minori))  # m9: scala OCSE modificata (come run.py S8)
        par = {"G1": dict(W=G["W1"], A=G["A1"], Lam=G["L1"], segnale=G["W1"]),
               "G2": dict(W=G["W2"], tipo=G["tipo2"], kd=k["kd"], xs=k["xs"], thr=k["thr"], segnale=G["dich2"]),
               "G3_S01": dict(W=G["W3"], A=G["A3"], Lam=G["L3"], segnale=G["S01"]),
               "G3_S03": dict(W=G["W3"], A=G["A3"], Lam=G["L3"], segnale=G["S03"])}
        for g in sorted({c["gen"] for c in cel.values() if c["pop"] == pop}):
            f = f"param_{pop}_{g}.npz"; np.savez(os.path.join(dove, f), id=t.id.values, netto_eq=neq, netto_eq_ocse=neo, **par[g]); man[f] = sha_file(os.path.join(dove, f))
    st = {str(r): [np.random.default_rng(x).bit_generator.state for x in np.random.SeedSequence([S, r]).spawn(3)] for r in range(R_MAX)}
    json.dump(st, open(os.path.join(dove, "stati.json"), "w"), default=str); man["stati.json"] = sha_file(os.path.join(dove, "stati.json"))
    man["seme_vero"] = bool(vero)  # M8: un booleano, mai S
    json.dump(man, open(os.path.join(dove, "MANIFEST.json"), "w"), indent=1)
    return man

def sha_file(f): return hashlib.sha256(open(f, "rb").read()).hexdigest()

# ------------------------------------------------------------------ istanze pubbliche (§5.2 p.2, §5.4, §5.7)
class Basi:  # ingressi caricati una volta per popolazione
    def __init__(s): s.lotti = lotti_tutti(); s.pop = {}; s.pct = {}; s.par = {}
    def P(s, pop):
        if pop not in s.pop: t = popolazione(pop); t["fuori_milano"] = fuori_milano(pop, t); s.pop = {pop: t}  # una popolazione per volta
        return s.pop[pop]
    def X(s, pool):
        if pool not in s.pct: s.pct[pool] = percentili(pool)
        return s.pct[pool]
    def V(s, pop, gen, veri):
        k = (pop, gen)
        if k not in s.par: s.par = {k: dict(np.load(os.path.join(veri, f"param_{pop}_{gen}.npz"), allow_pickle=False))}
        return s.par[k]

def costruisci(c, r, B, veri):
    """Componenti dell'istanza pubblica della cella c (dict) e della replica r. Ritorna (componenti, par)."""
    L, N = c["L"], c["N"]; f = flussi(r); t = B.P(c["pop"]); x = B.X(c["pool"])
    fa = {"05": "far05", "1": "far1", "2": "far2"}[c["far"]]
    peso = lambda d: np.select([d.k == 0, d.k == 1], [d[f"cap_{fa}"], d.cap_recupero], d[f"cap_scen_{fa}"]).astype(float)  # GFU: scenario [H]
    lt = B.lotti.set_index("id").loc[x.index]  # bacino della cella, in ordine di colonna A2
    lt = lt[~((lt.k == 2) & (peso(lt) == 0))]  # M7: GFU a capacità 0 fuori (come D5 della congiunta)
    li = f[0].choice(len(lt), L, replace=False); ni = f[1].choice(len(t), N, replace=False)  # ordine di estrazione [H]
    l = lt.iloc[li]; n = t.iloc[ni]
    cat_all = t.categoria.map({k: i for i, k in enumerate(CAT)}).values; bnd_all = banda(t); T_all = in_tstar(t, c["tstar"])
    cat, bnd, T = cat_all[ni], bnd_all[ni], T_all[ni]
    w = peso(l); cap_p = peso(B.lotti[B.lotti.in_bacino]).sum()
    kappa = c["kappa"] or T_all.sum() / cap_p  # κ_T = |T*| / capacità del bacino principale al FAR della cella [H]
    Q = c["Q_fisso"] or max(L, int(np.floor(T.sum() / kappa + 0.5)))  # Q_fisso solo nelle istanze piccole dei test (D8)
    q = 1 + hamilton(w, Q - L) if Q > L else np.ones(L, int)
    v = vettore_riserve(cat_all, bnd_all, T_all, c["riserve"], cat, bnd)
    R = np.array([hamilton(v, qq) for qq in q])
    lot = np.empty(N, np.int32); lot[f[2].permutation(N)] = np.arange(N)
    perm4 = np.argsort(f[4].random((N, L)), 1).astype(np.int16)
    plac = np.stack([np.argsort(f[5].random((N, L)), 1) for _ in range(3)]).astype(np.int16)
    dev = np.sort(f[6].choice(N, min(20, N), replace=False))
    spar = np.argsort(np.argsort(np.random.default_rng(np.random.SeedSequence([SEME_PUB, r, 10])).random((N, L)), 1), 1).astype(np.int16)
    tb = np.asarray(tbar_file(c["pop"], c["cura"], len(t), c["tbar_var"])[np.ix_(ni, B.lotti.set_index("id").index.get_indexer(l.index))], np.float32)
    V = B.V(c["pop"], c["gen"], veri); assert np.array_equal(V["id"][ni], n.id.values)
    comp = dict(
        lotti_cap=dict(lotto_id=np.array(l.index.tolist(), dtype="U8"), classe=l.k.values.astype(np.int8), q=q.astype(np.int32)),
        lotti_ris=dict(R=R.astype(np.int32)),
        lotti_x=dict(x2=x.loc[l.index, "2"].values, x3=x.loc[l.index, "3"].values, x4=x.loc[l.index, "4"].values,
                     cstar=l[f"cstar_{c['regione']}_{c['q']}"].values.astype(float), canone_omi=l.canone_omi_P.values.astype(float), accesso_fermata_s=l.accesso_s.values.astype(float)),
        nuclei=dict(riga=ni.astype(np.int32), nucleo_id=n.id.values.astype(np.int64), cat=cat.astype(np.int8),
                    origine=n.origine.map({k: i for i, k in enumerate(ORIG)}).values.astype(np.int8), eta=n.eta.values.astype(np.int8),
                    tip=n.tip.values.astype(np.int8), dim=n.dim.values.astype(np.int8), minori=n.minori.values.astype(np.int8),
                    isee=n.isee.values.astype(float), budget=n.budget.values.astype(float), mq=(n.mq.values * c["sup"]).astype(float),
                    dsu=n.idoneo_dsu.astype(str).map({"True": 1, "False": 0}).fillna(-1).values.astype(np.int8),
                    in_T=T, banda=bnd.astype(np.int8), fg_omi=(n.fascia_grigia_omi.astype(str) == "True").values,
                    fg_annunci=(n.fascia_grigia_annunci.astype(str) == "True").values, fuori_milano=n.fuori_milano.values),
        segnali=dict(w=np.asarray(V["segnale"][ni], float)),
        tbar=dict(tbar=tb),
        casuali=dict(lotteria=lot, perm4=perm4, placebo=plac, spareggio=spar, dev=dev.astype(np.int32)))
    # parità alla K-esima posizione nel giro 1 (segnali) e per B6-U (media dei segnali proiettati) (29/11 p.3)
    import nuclei_sim as ns
    X, P, _ = ns.criteri(dict(**comp["lotti_x"], **comp["nuclei"], **comp["tbar"]))
    P = P * c["alpha_hat"]; ws = a4.proietta(comp["segnali"]["w"])
    g6 = a4.proponi(ws, X, c["K"], P)["gap"]; gu = a4.proponi(np.tile(ws.mean(0), (N, 1)), X, c["K"], P)["gap"]
    mv = os.path.join(veri, "MANIFEST.json")  # m5: il simulatore controlla di leggere gli stessi veri
    par = dict({k: c[k] for k in BASE}, r=r, manifest_veri=sha_file(mv), seme_vero=json.load(open(mv))["seme_vero"], Q=int(Q), kappa=float(kappa), T_ist=int(T.sum()), vettore_riserve=[float(a) for a in v],
               soglia_veto=soglie_veto(ws), parita_B6=int((g6 == 0).sum()), parita_B6U=int((gu == 0).sum()),
               spareggio_B6="lotteria" if (g6 == 0).mean() > 0.01 else "indice", spareggio_B6U="lotteria" if (gu == 0).mean() > 0.01 else "indice")
    return comp, par  # spareggio deciso per istanza sul giro 1, vale per i tre giri (H-P24 rivista)

_SV = {}
def soglie_veto(ws):  # percentili 75/90/95 delle distanze l1 tra coppie (segnali proiettati) del bacino dell'istanza [H]
    k = hashlib.sha256(ws.tobytes()).hexdigest()
    if k not in _SV:
        d = np.concatenate([np.abs(ws[i + 1:] - ws[i]).sum(1) for i in range(len(ws) - 1)])  # coppie i < j
        _SV.clear(); _SV[k] = {str(p): float(v) for p, v in zip((75, 90, 95), np.percentile(d, [75, 90, 95]))}
    return _SV[k]

def scrivi_istanza(nome, c, r, B, veri, dove):
    comp, par = costruisci(c, r, B, veri); os.makedirs(os.path.join(dove, "_comp"), exist_ok=True); h = {}
    for k, d in comp.items():
        h[k] = sha_arr(d); f = os.path.join(dove, "_comp", h[k] + ".npz")
        if not os.path.exists(f): np.savez_compressed(f, **d)
    os.makedirs(os.path.join(dove, nome), exist_ok=True)
    json.dump(dict(cella=nome, r=r, componenti=h, hash_variante=hash_varianti(h, par), par=par), open(os.path.join(dove, nome, f"r{r:03d}.json"), "w"), indent=1)
    return h

# ------------------------------------------------------------------ conto delle esecuzioni (§5.4, stima)
AGENTE = {"B0": "B0", "B1": "B1", "B2": "B2", "B3-R": "B3", "B3-0": "B3", "B4-R": "B4", "B4-0": "B4", "B5": "B5", "B6": "B6", "B6-placebo": "B6", "B6-U": "B6"}
# secondi per esecuzione, simulatore compreso: misure degli agenti dei metodi comunicate dal coordinatore il 29/11 (B3 per variante, B6 per corsa) [S];
# B4: pilota §9.1 più il simulatore misurato in 1-bis (stato e lista ≈ 0,25 s; ≈ 23.000 chiamate a veto × 0,04 ms ≈ 1 s per replica) [I]
T_REP = {"B0": .04, "B1": .15, "B2": 9.0, "B3-R": 1.86, "B3-0": 1.86, "B4-R": 1.31 + 1.25, "B4-0": 1.15 + 1.25, "B5": .24, "B6": .64, "B6-placebo": .64, "B6-U": .64}
# Hash d'ingresso per variante (D6): componenti usati + campi di par usati (comprese le risposte del simulatore, via gen, σ, m', m, K, β, γ, δ)
LISTE_C, LISTE_P = ["lotti_x", "nuclei", "tbar", "casuali"], ["pop", "gen", "sigma", "m1", "m", "kmax"]
TUTTI = ["lotti_cap", "lotti_ris", "lotti_x", "nuclei", "segnali", "tbar", "casuali"]
USA_C = {"B0": ["lotti_cap", "casuali"], "B1": ["lotti_cap"] + LISTE_C, "B2": ["lotti_cap", "lotti_ris", "lotti_x", "nuclei", "segnali", "tbar"],
         "B3-R": ["lotti_cap", "lotti_ris", "lotti_x", "nuclei", "segnali", "tbar"], "B3-0": ["lotti_cap", "lotti_x", "nuclei", "segnali", "tbar"],
         "B4-R": ["lotti_cap", "lotti_ris", "segnali"] + LISTE_C, "B4-0": ["lotti_cap", "segnali"] + LISTE_C, "B5": ["lotti_cap", "lotti_ris"] + LISTE_C,
         "B6": TUTTI, "B6-placebo": TUTTI, "B6-U": TUTTI}
USA_P = {"B0": [], "B1": LISTE_P, "B2": ["pesi"], "B3-R": ["ordine"], "B3-0": [], "B4-R": LISTE_P + ["veto", "ordine"], "B4-0": LISTE_P + ["veto"],
         "B5": LISTE_P + ["ordine"], "B6": LISTE_P + ["ordine", "K", "beta", "passo", "alpha_hat", "gamma", "delta"],
         "B6-placebo": LISTE_P + ["ordine", "K", "beta"], "B6-U": LISTE_P + ["ordine", "K", "beta", "alpha_hat"]}
# campi di cella da cui dipende ogni componente (per il conto prima di costruire le istanze)
CAMPI = {"lotti_cap": ["pop", "tstar", "kappa", "far", "pool", "L", "N", "Q_fisso"], "lotti_ris": ["pop", "tstar", "kappa", "far", "pool", "L", "N", "riserve"],
         "lotti_x": ["pool", "regione", "q", "L"], "nuclei": ["pop", "tstar", "sup", "N"], "segnali": ["pop", "gen", "N"], "tbar": ["pop", "cura", "tbar_var", "pool", "L", "N"],
         "casuali": ["L", "N"]}
USA = {v: sorted(set(sum((CAMPI[k] for k in USA_C[v]), [])) | set(USA_P[v])) for v in USA_C}
DEV = {"raddoppia": ["B2", "B3-R", "B3-0", "B4-R", "B4-0", "B6"], "tronca3": ["B1", "B4-R", "B4-0", "B5", "B6", "B6-placebo"],
       "scambia12": ["B1", "B4-R", "B4-0", "B5", "B6", "B6-placebo"], "rifiuta": ["B6"]}  # §3.6

def hash_varianti(h, par):
    return {v: hashlib.sha256(json.dumps([[h[k] for k in USA_C[v]], [par[k] for k in USA_P[v]]]).encode()).hexdigest() for v in USA_C}

def conto():
    """Regola "cambia input" (§5.4): dagli hash per variante dei manifest r000 se esistono in $PREP_ISTANZE (fonte = hash), altrimenti dai campi."""
    C = celle(); righe = []  # riferimento: la cella principale, o la cella di reddito, con la stessa popolazione e lo stesso generatore
    princ = {(C[k]["pop"], C[k]["gen"]): k for k in ["G1_base", "G2_base", "G1_S5_conviventi", "G2_S5_conviventi"] +
             [f"{g}_{p}" for g in ("G1", "G2") for p in ("S9_q05", "S9_q09", "S10_s0", "S10_s1")]}
    D = os.environ.get("PREP_ISTANZE", ""); man = lambda k: os.path.join(D, k, "r000.json")
    for nome, c in C.items():
        p = princ.get((c["pop"], c["gen"]))
        for v in AGENTE:
            if v == "B6-U" and nome not in ("G1_base", "G2_base", "G1_S5_conviventi", "G2_S5_conviventi"): continue  # B6-U solo nelle principali [H]
            if p is None or nome == p: cambia, fonte = 1, "principale o senza principale"
            elif D and os.path.exists(man(nome)) and os.path.exists(man(p)):
                cambia, fonte = int(json.load(open(man(nome)))["hash_variante"][v] != json.load(open(man(p)))["hash_variante"][v]), "hash"
            else: cambia, fonte = int(any(c[k] != C[p][k] for k in USA[v])), "campi"
            righe.append(dict(variante=v, agente=AGENTE[v], cella=nome, deviazione="", R=c["R"], cambia_input=cambia, fonte=fonte,
                              esecuzioni=c["R"] * cambia, ore_stimate=round(c["R"] * cambia * t_esec(v) / 3600, 3)))
    for d, vs in DEV.items():
        for v in AGENTE:
            a = int(v in vs)
            righe.append(dict(variante=v, agente=AGENTE[v], cella="G2_base", deviazione=d, R=100, cambia_input=a, fonte="§3.6", esecuzioni=20 * 100 * a,
                              ore_stimate=round(20 * 100 * a * t_esec(v) / 3600, 3)))
    d = pd.DataFrame(righe); d.to_csv(os.path.join(QUI, "conto_esecuzioni.csv"), index=False)
    s = d.groupby("agente")[["esecuzioni", "ore_stimate"]].sum(); s.to_csv(os.path.join(QUI, "conto_per_agente.csv")); print(s.to_string())
    return d

def t_esec(v): return T_REP[v]

# ------------------------------------------------------------------ main
def main(a):
    C = celle(); sel = [x for x in (a[1].split(",") if len(a) > 1 and not a[1].startswith("--") else C)]
    if a[0] == "veri":
        S, vero = seme(); print(json.dumps(scrivi_veri({k: C[k] for k in sel}, S, os.environ["PREP_VERI"], vero), indent=1))
    elif a[0] == "istanze":
        if not json.load(open(os.path.join(os.environ["PREP_VERI"], "MANIFEST.json")))["seme_vero"] and os.environ.get("PREP_FINTO") != "1":
            sys.exit("i veri in PREP_VERI sono FINTI (seme_vero = false): arresto")
        B = Basi(); dove = os.environ["PREP_ISTANZE"]; Rn = int(a[a.index("--R") + 1]) if "--R" in a else None
        for g in sorted({(C[k]["pop"], C[k]["gen"]) for k in sel}):  # r fuori e celle dentro: le soglie del veto si calcolano una volta
            cs = [k for k in sel if (C[k]["pop"], C[k]["gen"]) == g]
            for r in range(max(Rn or C[k]["R"] for k in cs)):
                for k in cs:
                    if r < (Rn or C[k]["R"]): scrivi_istanza(k, C[k], r, B, os.environ["PREP_VERI"], dove)
            print(g, flush=True)
    elif a[0] == "conto": conto()
    elif a[0] == "esempio": esempio()
    elif a[0] == "scenario": genera_scenario(a[1])
    elif a[0] == "verifica": sys.exit(1 if verifica(os.environ["PREP_ISTANZE"], os.environ["PREP_VERI"], "--hash" in a) else 0)

def verifica(dove, veri, hash_completo=False):
    """Controllo dopo `istanze`: per ogni cella R manifest, stessi veri (manifest_veri, seme_vero), componenti presenti; con
    hash_completo ricalcola lo SHA-256 di contenuto di ogni componente. Ritorna l'elenco dei problemi."""
    C = celle(); mv = sha_file(os.path.join(veri, "MANIFEST.json")); sv = json.load(open(os.path.join(veri, "MANIFEST.json")))["seme_vero"]; P = []; comp = set()
    for k, c in C.items():
        fs = sorted(glob.glob(os.path.join(dove, k, "r*.json")))
        if [os.path.basename(f) for f in fs] != [f"r{r:03d}.json" for r in range(c["R"])]: P.append(f"{k}: {len(fs)} manifest invece di {c['R']}")
        for f in fs:
            m = json.load(open(f)); comp |= set(m["componenti"].values())
            if m["par"]["manifest_veri"] != mv or m["par"]["seme_vero"] != sv: P.append(f"{f}: veri diversi"); break
    for h in sorted(comp):
        f = os.path.join(dove, "_comp", h + ".npz")
        if not os.path.exists(f): P.append(f"componente mancante {h}"); continue
        if hash_completo:
            with np.load(f) as z: 
                if sha_arr({k: z[k] for k in z.files}) != h: P.append(f"componente alterato {h}")
    print("\n".join(P) or f"istanze conformi: {len(C)} celle, {len(comp)} componenti"); return P

def esempio():  # istanza_esempio/ con seme FINTO 12345 e ingressi PROVVISORI (vedi LEGGIMI)
    os.environ.update(PREP_FINTO="1", PREP_SEME="12345"); veri = os.environ["PREP_VERI"]
    os.environ.setdefault("PREP_REGISTRO", tempfile.mkdtemp(prefix="registro_esempio_"))  # m3: mai un registro implicito nel repo
    C = celle(); S, vero = seme(); E = os.path.join(QUI, "istanza_esempio"); os.environ["PREP_ISTANZE"] = E
    scrivi_veri({"G2_base": C["G2_base"]}, S, veri, vero); B = Basi()
    for r in range(3): scrivi_istanza("PROVVISORIO_G2_base", C["G2_base"], r, B, veri, E)
    for k in ("G2_K3", "G2_K10", "G2_m1_0", "G2_m0", "G2_mL", "G2_spintaA0.3", "G2_spintaB1.0"):  # stessi componenti, altro par (test D1, D6)
        scrivi_istanza("PROVVISORIO_" + k, C[k], 0, B, veri, E)
    import nuclei_sim as ns
    for nome, p in (("PROVVISORIO_piccole", dict(C["G2_base"], L=5, N=30, R=20)),            # §4.5 p.4 come scritto: Q = L, q = 1
                    ("PROVVISORIO_piccole_q", dict(C["G2_base"], L=5, N=60, R=20, Q_fisso=20))):  # D8: q > 1 e riserve non nulle
        sol = {}
        for r in range(20):
            scrivi_istanza(nome, p, r, B, veri, E); ist = ns.istanza(nome, r); li = ns.Corsa(nome, r, "B5").lista()
            sol[f"r{r:03d}_liste"] = li
            for o, ap in (("", False), ("_aperti_prima", True)):
                lo, tp = da_riferimento(li, ist["q"], ist["R"], ist["cat"], ist["banda"], ist["lotteria"], ap)
                sol[f"r{r:03d}_lotto{o}"] = lo; sol[f"r{r:03d}_tipo{o}"] = tp
        np.savez(os.path.join(E, nome, "da_atteso.npz"), **sol)

if __name__ == "__main__":
    main(sys.argv[1:])
