"""B6, proposta della tesi (congiunta §5.1 D12 c), con B6-placebo, B6-U (Deviazioni 29/11 p.1), corse con spinta (γ, δ) e varianti α̂ = λ̂.
Uso: python3 -I metodo.py <cella> <r0> <r1> <cartella_uscita> [--rigioco]   (repliche r0 … r1-1; varianti e deviazioni da conto_esecuzioni.csv;
--rigioco: riesecuzione pulita dal registro, senza corse deviate, deviazioni.csv.gz con la sola intestazione)
Ingressi: solo l'istanza pubblica e il simulatore (esperimenti/preparatore/INTERFACCIA.md) e a4.py (importato, hash controllato).
Scelte [H]: esecuzioni/00_preregistrazione.txt. Nessuna casualità interna: placebo dal flusso [5], spareggi dalla chiave pubblica `spareggio`."""
import hashlib, os, sys, time
import numpy as np, pandas as pd

QUI = os.path.dirname(os.path.abspath(__file__)); ESP = os.path.dirname(QUI)
A4 = os.path.join(ESP, "A4_raccomandazione", "a4.py"); A4_SHA = "8059aaf1eb48366ba3fa9337e60b1e479c7b261701811e06b72e25837b7ea433"
assert hashlib.sha256(open(A4, "rb").read()).hexdigest() == A4_SHA, "a4.py modificato"
sys.path[:0] = [os.path.dirname(A4), os.path.join(ESP, "preparatore")]
import a4, nuclei_sim as ns  # noqa: E402
assert os.path.abspath(a4.__file__) == A4


PRINCIPALI = ("G1_base", "G2_base", "G1_S5_conviventi", "G2_S5_conviventi")  # proposte di B6, placebo e B6-U (coordinatore 29/11)
REDDITO = ("G2_S9_q05", "G2_S9_q09", "G2_S10_s0", "G2_S10_s1")  # proposte della sola B6 (etichetta di reddito di H-K4a; coordinatore 29/11)


def criteri(ist, alpha):  # x̃ (N,L,5) e penalità (N,L,2)·α̂ dai soli dati pubblici, con a4.criteri01 (§3.0)
    tb = np.asarray(ist["tbar"], float); N, L = tb.shape
    x0, x1, pen = a4.criteri01(tb, np.asarray(ist["cstar"], float)[None, :] * np.asarray(ist["mq"], float)[:, None] / 12, ist["budget"])
    return np.stack([x0, x1] + [np.broadcast_to(np.asarray(ist[k], float), (N, L)) for k in ("x2", "x3", "x4")], -1), alpha * pen


def proponi(w, X, P, K, sp=None):  # a4.proponi -> lotti, parità alla K-esima (descrittiva); sp: chiave `spareggio` se la cella decide la lotteria
    o = a4.proponi(w, X, K, P); n0 = int((o["gap"] == 0).sum())  # (Deviazioni 29/11 p.3 e 1-bis (e): decisione per istanza dal giro 1)
    if sp is None: return o["lotti"], n0, False
    ii = np.arange(len(w))[:, None]; s = np.argsort(sp, 1, kind="stable")  # lotti in ordine di chiave: a parità vince la chiave più bassa
    return s[ii, a4.proponi(w, X[ii, s], K, P[ii, s])["lotti"]], n0, True


def scegli(cand, l, ist, aperti_prima):  # funzione di scelta con riserve morbide (§5.1, INTERFACCIA §6) -> ammessi, tipo di posto
    c = cand[np.argsort(ist["lotteria"][cand], kind="stable")]; R = ist["R"][l]; cat = ist["cat"][c]
    preso = np.zeros(len(c), bool); t = np.full(len(c), -1)
    def prendi(m, n, tipo):
        k = np.flatnonzero(m & ~preso)[:max(int(n), 0)]; preso[k] = True; t[k] = tipo
    tutti = np.ones(len(c), bool)
    if aperti_prima: prendi(tutti, R[6], 2)
    for g in range(5): prendi(cat == g, R[g], 0)
    prendi(ist["banda"][c] == 1, R[5], 1)
    prendi(tutti, ist["q"][l] - preso.sum(), 2)
    return c[preso], t[preso]


def da(liste, ist, aperti_prima):  # accettazione differita a turni simultanei, propongono i nuclei (§5.1 B5)
    N, k = liste.shape; ptr = np.zeros(N, int); held = np.full(N, -1); tipo = np.full(N, -1)
    while True:
        a = np.flatnonzero((held < 0) & (ptr < k))
        fine = liste[a, ptr[a]] < 0; ptr[a[fine]] = k; a = a[~fine]  # −1 = fine della lista
        if len(a) == 0: break
        held[a] = liste[a, ptr[a]]
        for l in np.unique(held[a]):
            cand = np.flatnonzero(held == l); amm, t = scegli(cand, l, ist, aperti_prima)
            rif = np.setdiff1d(cand, amm); held[rif] = -1; tipo[rif] = -1; ptr[rif] += 1; tipo[amm] = t
    return held, tipo


def esegui(cella, r, variante, devia=None):
    """Una corsa (INTERFACCIA 1-bis §2.2). variante ∈ {B6, B6-placebo, B6-U}; devia = (i, raddoppia|tronca3|scambia12|rifiuta).
    γ, δ, K, β, passo, α̂ e spareggio sono quelli della cella."""
    c = ns.Corsa(cella, r, variante, devia); ist = c.ist; p = ist["par"]; K = p["K"]
    X, P = criteri(ist, p["alpha_hat"])
    w = np.array(ist["w"], float)
    if devia and devia[1] == "raddoppia": w[devia[0]] = c.segnale_deviato()
    w = a4.proietta(w)
    if variante == "B6-U": w = np.repeat(w.mean(0, keepdims=True), len(w), 0)
    sp = ist["spareggio"] if p["spareggio_B6U" if variante == "B6-U" else "spareggio_B6"] == "lotteria" else None
    giri, parita = [], []
    for g in (1, 2, 3):
        if variante == "B6-placebo": Kg = ist["placebo"][g - 1][:, :K].astype(int)
        else: Kg, n0, lot = proponi(w, X, P, K, sp); parita.append((g, n0, lot))
        a = c.risposte(g, Kg) if g < 3 else None
        giri.append((Kg, a))
        if variante == "B6" and g < 3: w = a4.aggiorna(w, X, Kg, a, p["passo"])
    liste = c.lista(Kg)
    lotto, tipo = da(liste, ist, p["ordine"] == "aperti_prima")
    return dict(lotto=lotto, tipo=tipo, giri=giri, parita=parita, liste=liste, ist=ist)


def sha_replica(lotto, tipo):
    return hashlib.sha256(np.asarray(lotto, "<i4").tobytes() + np.asarray(tipo, "<i1").tobytes()).hexdigest()


def main(cella, r0, r1, out, rigioco=False):
    c = pd.read_csv(os.path.join(ESP, "preparatore", "conto_esecuzioni.csv"))
    c = c[(c.agente == "B6") & (c.cella == cella.removeprefix("PROVVISORIO_")) & (c.esecuzioni > 0)]
    assert len(c), f"cella {cella} assente da conto_esecuzioni.csv"
    var = list(c[c.deviazione.isna()].variante); dev = c[c.deviazione.notna()]
    if "_spinta" in cella: var = ["B6"]  # γ, δ valgono solo per B6 (INTERFACCIA §2.3): il placebo qui ripeterebbe quello della cella base [H]
    T = {k: [] for k in ("esito_sigillato", "proposte", "deviazioni", "spinta", "tempi", "parita")}; righe = []
    for r in range(r0, r1):
        for v in var:
            t0 = time.perf_counter(); e = esegui(cella, r, v); s = time.perf_counter() - t0
            p = e["ist"]["par"]; N = len(e["lotto"]); nodo = np.arange(N)
            nome = v  # nelle celle α la variante resta B6 (INTERFACCIA 1-bis §3)
            T["tempi"].append(pd.DataFrame(dict(cella=[cella], replica=r, variante=nome, secondi=s)))
            righe.append(f"replica {cella} {nome} {r} {sha_replica(e['lotto'], e['tipo'])}")
            if p["gamma"] or p["delta"]:  # corse di H-K4a: proposte identiche a G2_base (stessa istanza, stesse risposte) [H]
                base = cella.split("_spinta")[0]; base += "_base" if base.endswith("G2") else ""  # G2_spintaA0.1 -> G2_base; G2_S9_q05_spinta… -> G2_S9_q05
                assert e["ist"]["hash"] == ns.istanza(base, r)["hash"], f"spinta su un'istanza diversa da {base}"
                T["spinta"].append(pd.DataFrame(dict(cella=cella, replica=r, nucleo=nodo, lotto=e["lotto"], tipo_posto=e["tipo"])))
                continue
            T["esito_sigillato"].append(pd.DataFrame(dict(cella=cella, replica=r, variante=nome, nucleo=nodo, lotto=e["lotto"], tipo_posto=e["tipo"])))
            for g, (Kg, a) in enumerate(e["giri"], 1):  # proposte solo nelle 4 celle principali (coordinatore 29/11); risposta 1/0, −1 al giro 3
                nc = cella.removeprefix("PROVVISORIO_")
                if not (nc in PRINCIPALI or (nc in REDDITO and v == "B6")): break
                K = Kg.shape[1]
                T["proposte"].append(pd.DataFrame(dict(cella=cella, replica=r, variante=nome, giro=g, nucleo=np.repeat(nodo, K),
                    posizione=np.tile(np.arange(K), N), lotto=Kg.ravel(), risposta=a.ravel().astype(int) if a is not None else -1)))
            for g, n0, lot in e["parita"]:
                T["parita"].append(pd.DataFrame(dict(cella=[cella], replica=r, variante=nome, giro=g, parita=n0, lotteria=lot)))
        for _, d in () if rigioco else dev[dev.R > r].iterrows():  # le deviate non si rigiocano (INTERFACCIA 1-ter §7 p.3)
            for i in ns.istanza(cella, r)["dev"]:
                t0 = time.perf_counter(); e = esegui(cella, r, d.variante, (int(i), d.deviazione)); s = time.perf_counter() - t0
                T["deviazioni"].append(pd.DataFrame(dict(cella=[cella], replica=r, variante=d.variante, nucleo=int(i), deviazione=d.deviazione, lotto=int(e["lotto"][i]))))
                T["tempi"].append(pd.DataFrame(dict(cella=[cella], replica=r, variante=f"{d.variante}/{d.deviazione}", secondi=s)))
    os.makedirs(out, exist_ok=True); sig = []
    if rigioco: T["deviazioni"] = [pd.DataFrame(columns=["cella", "replica", "variante", "nucleo", "deviazione", "lotto"])]
    for k, v in T.items():
        if not v: continue
        f = f"{k}.csv" if k == "tempi" else f"{k}.csv.gz"
        pd.concat(v).to_csv(os.path.join(out, f), index=False, compression=None if k == "tempi" else dict(method="gzip", mtime=0))
        sig.append(f"{hashlib.sha256(open(os.path.join(out, f), 'rb').read()).hexdigest()}  {f}")
    open(os.path.join(out, "SIGILLO.txt"), "w").write("\n".join(sig + righe) + "\n")


if __name__ == "__main__":
    a = [x for x in sys.argv[1:] if x != "--rigioco"]
    main(a[0], int(a[1]), int(a[2]), a[3], "--rigioco" in sys.argv)
