"""Simulatore dei nuclei abitativi per B0-B6 (congiunta §5.3, §5.1 B4/B6, §3.6, §5.5; INTERFACCIA.md). Non restituisce mai utilità.
Funzioni pubbliche: istanza, criteri; classe Corsa (una variante su una replica): lista, risposte, veto, ammetti, segnale_deviato.
Modalità: con $PREP_VERI nell'ambiente risponde dai veri e REGISTRA ogni chiamata in $PREP_REGISTRO; senza $PREP_VERI RIGIOCA dal
registro e si ferma su una chiamata non registrata (riesecuzione pulita, §5.2 p.6 a). Il contratto d'uso di ogni variante è controllato."""
import hashlib, json, os
import numpy as np

QUI = os.path.dirname(os.path.abspath(__file__))
SOLO_LISTA = {"B1", "B4-R", "B4-0", "B5"}
B6F = {"B6", "B6-placebo", "B6-U"}
PRINCIPALI = {"G1_base", "G2_base", "G1_S5_conviventi", "G2_S5_conviventi"}  # registro obbligatorio (riesecuzione pulita, §5.2 p.6 a)
VARIANTI = SOLO_LISTA | B6F | {"B0", "B2", "B3-R", "B3-0"}
DEVIAZIONI = {"raddoppia": {"B2", "B3-R", "B3-0", "B4-R", "B4-0", "B6"}, "tronca3": {"B1", "B4-R", "B4-0", "B5", "B6", "B6-placebo"},
              "scambia12": {"B1", "B4-R", "B4-0", "B5", "B6", "B6-placebo"}, "rifiuta": {"B6"}}  # §3.6


def istanza(cella, r):
    """Istanza pubblica: dict di array (INTERFACCIA.md §1) più 'par' (parametri) e 'hash' (SHA-256 dei componenti)."""
    d = os.environ.get("PREP_ISTANZE", os.path.join(QUI, "istanza_esempio"))
    m = json.load(open(os.path.join(d, cella, f"r{r:03d}.json")))
    out = dict(par=m["par"], hash=m["componenti"], hash_variante=m.get("hash_variante", {}))
    for h in m["componenti"].values():
        with np.load(os.path.join(d, "_comp", h + ".npz")) as z: out.update({k: z[k] for k in z.files})
    return out


def criteri(ist):
    """Dati pubblici -> X (N,L,5) criteri in [0,1], P (N,L,2) penalità (tempo, costo) con α = λ = 1, c (N,L) costo €/mese (§3.0)."""
    tb = np.asarray(ist["tbar"], float); B = np.asarray(ist["budget"], float)[:, None]
    c = np.asarray(ist["cstar"], float)[None, :] * np.asarray(ist["mq"], float)[:, None] / 12
    N, L = tb.shape; one = np.ones((N, 1))
    X = np.stack([1 - np.minimum(1, tb / 90), np.clip((B - c) / B, 0, 1)] + [one * np.asarray(ist[k], float)[None, :] for k in ("x2", "x3", "x4")], -1)
    return X, np.stack([np.maximum(0, tb - 45) / 45, np.maximum(0, c - B) / B], -1), c


def _std(u):  # standardizzazione sui lotti dell'istanza (ddof 0); varianza nulla -> 0 [H]
    s = u.std(1, keepdims=True); return np.where(s > 0, (u - u.mean(1, keepdims=True)) / np.where(s > 0, s, 1), 0.0)


def _proietta(w):  # come a4.proietta: troncamento a 0 e rinormalizzazione; riga tutta <= 0 -> uniforme
    w = np.clip(np.asarray(w, float), 0, None); t = w.sum(-1, keepdims=True); return np.where(t > 0, w / np.where(t > 0, t, 1), 1 / w.shape[-1])


def _motore():  # verità della sola coppia (cella, r) corrente, chiusa qui dentro (non è un attributo del modulo né della corsa)
    st = {}
    def vero(cella, r):
        if st.get("k") != (cella, r):
            import veri
            ist = istanza(cella, r); p = ist["par"]; N, L = ist["tbar"].shape; _, gb, gc = veri.flussi(r)
            z = _std(veri.utilita(ist)); uh = z + p["sigma"] * gb.standard_normal((N, L))  # §5.3; flusso [3](b)
            u = (gc.random((N, p["K"])), gc.random((N, p["K"]))); us = gc.random(N)  # flusso [3](c), ordine del §5.5
            V = veri.param(ist); g = ist["riga"]
            st.clear(); st.update(k=(cella, r), z=z, uh=uh, u=u, us=us, wp=_proietta(ist["w"]), om=(V["tipo"][g] == 1) if "tipo" in V else np.zeros(N, bool),
                                  jpref=V["W"][g].argmax(1), lpref=uh.argmax(1))
        return st
    return vero


_vero = _motore()


def _considerati(p, uh, perm4, proposte):  # maschera (N,L) di C_i (§5.3, DD-7 (a)); con proposte i casuali sono max(0, m − K)
    N, L = uh.shape; ii = np.arange(N)[:, None]; M = np.zeros((N, L), bool); m = p["m"]
    if proposte is not None: M[ii, proposte] = True; m = max(0, m - proposte.shape[1])
    if p["m1"]: M[ii, np.argsort(-np.where(M, -np.inf, uh), 1, kind="stable")[:, :p["m1"]]] = True
    add = ~np.take_along_axis(M, perm4, 1); add &= np.cumsum(add, 1) <= m
    np.put_along_axis(M, perm4, np.take_along_axis(M, perm4, 1) | add, 1)
    return M


def _h(d):  # hash degli argomenti di una chiamata
    h = hashlib.sha256()
    for k in sorted(d):
        a = np.ascontiguousarray(np.asarray(d[k])); h.update(f"{k}|{a.dtype.str}|{a.shape}|".encode()); h.update(a.tobytes())
    return h.hexdigest()


class Corsa:
    """Una esecuzione della `variante` sulla replica r della cella; devia = (i, 'raddoppia'|'tronca3'|'scambia12'|'rifiuta') per le
    deviazioni del §3.6 (solo celle *G2_base, r < 100, i nell'elenco `dev`, variante ammessa). Ogni nuova Corsa riparte da zero."""

    def __init__(self, cella, r, variante, devia=None):
        if variante not in VARIANTI: raise ValueError(f"variante sconosciuta {variante}")
        self.cella, self.r, self.variante, self.devia = cella, r, variante, devia
        self.ist = istanza(cella, r); self.N, self.L = self.ist["tbar"].shape; self.K = self.ist["par"]["K"]
        if devia is not None:
            i, d = devia
            if not (d in DEVIAZIONI and variante in DEVIAZIONI[d] and cella.endswith("G2_base") and r < 100 and i in set(self.ist["dev"].tolist())):
                raise PermissionError("deviazione fuori dal contratto (§3.6): nucleo, cella, replica o variante non ammessi")
        self.vivo = "PREP_VERI" in os.environ
        self._scrivi = self.vivo and (os.environ.get("PREP_REGISTRA", "principali") == "tutte" or cella in PRINCIPALI or cella.startswith("PROVVISORIO_"))
        reg = os.environ.get("PREP_REGISTRO", os.path.join(QUI, "..", "_cache", "preparatore", "registro"))
        self._blob = os.path.join(reg, "_blob"); suf = f"_dev{devia[0]}_{devia[1]}" if devia else ""
        self._file = os.path.join(reg, cella, variante, f"r{r:03d}{suf}.jsonl")
        self._fbase = os.path.join(reg, cella, variante, f"r{r:03d}.jsonl") if devia else None  # corsa base, letta solo se servono le proposte
        if self._scrivi: os.makedirs(os.path.dirname(self._file), exist_ok=True); os.makedirs(self._blob, exist_ok=True); self._fh = open(self._file, "w", buffering=1)
        self._reg = {}
        if not self.vivo: self._reg = self._leggi(self._file)
        self._fatte = {}; self._membri = {}; self._ok = None; self._P = []

    def _leggi(self, f):
        if not os.path.exists(f): raise FileNotFoundError(f"registro mancante: {f} (la corsa base va eseguita prima della deviazione)")
        return {(x["f"], x["in"]): x for x in map(json.loads, open(f))}

    def _salva(self, a):  # blob compresso, nominato con l'hash del contenuto (liste e proposte condivise tra corse)
        a = np.asarray(a); h = _h({"a": a}); f = os.path.join(self._blob, h + ".npz")
        if not os.path.exists(f): np.savez_compressed(f, a=a)
        return h

    def _chiama(self, f, args, calc, una=False):
        k = (f, _h(args)[:16])
        if k in self._fatte: return self._fatte[k]  # la stessa chiamata ripetuta dà la stessa risposta
        if una and any(x[0] == f for x in self._fatte): raise PermissionError(f"{self.variante}: una sola chiamata '{f}' per corsa")
        if self.vivo:
            out = calc(); rec = {"f": f, "in": k[1]}
            if not self._scrivi: self._fatte[k] = out; return out  # risposte piccole in linea (veto), grandi come blob; proposte salvate per le deviazioni
            if out.dtype == bool and out.size <= 256: rec["b"] = "".join("1" if x else "0" for x in out)
            else: rec["out"] = self._salva(out)
            if "proposte" in args: rec["arg"] = self._salva(args["proposte"])
            self._fh.write(json.dumps(rec, separators=(",", ":")) + "\n")
        else:
            if k not in self._reg: raise PermissionError(f"chiamata non registrata in {self._file}: {f}")
            x = self._reg[k]; out = np.array([c == "1" for c in x["b"]], bool) if "b" in x else np.load(os.path.join(self._blob, x["out"] + ".npz"))["a"]
        self._fatte[k] = out; return out

    def _proposte(self, f, P, giro):
        P = np.asarray(P, np.int64)
        if P.shape != (self.N, self.K) or P.min() < 0 or P.max() >= self.L: raise ValueError("proposte: forma (N, K) di posizioni di lotto")
        if self.variante == "B6-placebo" and not np.array_equal(P, self.ist["placebo"][giro - 1][:, :self.K]): raise PermissionError("placebo: le proposte sono quelle del flusso [5]")
        if self.variante == "B6-U" and self._P and not np.array_equal(P, self._P[0]): raise PermissionError("B6-U: stesse proposte in tutti i giri")
        if self._fbase is not None:  # deviazione: le proposte possono cambiare solo nella riga del nucleo deviato
            b = [x for x in self._leggi(self._fbase).values() if x["f"] == f]
            if not b: raise PermissionError(f"la corsa base non ha la chiamata {f}")
            Pb = np.load(os.path.join(self._blob, b[0]["arg"] + ".npz"))["a"]; diff = np.flatnonzero((Pb != P).any(1))
            if not set(diff) <= {self.devia[0]}: raise PermissionError("deviazione: proposte diverse dalla corsa base fuori dal nucleo deviato")
        self._P.append(P); return P

    def lista(self, proposte=None):
        """Liste inviate (N, kmax) di posizioni di lotto, -1 = vuoto. B1, B4, B5: senza proposte. B6, B6-placebo, B6-U: proposte = K^(3) (N,K).
        Le spinte γ e δ della cella valgono solo per B6. Nelle deviazioni tronca3 e scambia12 cambia la sola riga del nucleo deviato."""
        v = self.variante; f = "lista"
        if v not in SOLO_LISTA | B6F or (proposte is None) != (v in SOLO_LISTA): raise PermissionError(f"{v}: lista non prevista con questi argomenti")
        if proposte is not None: proposte = self._proposte(f, proposte, 3)
        args = {} if proposte is None else {"proposte": proposte}
        return self._chiama(f, args, lambda: self._calc_lista(proposte), una=True)

    def _calc_lista(self, proposte):
        s = _vero(self.cella, self.r); p = self.ist["par"]; uh = s["uh"]; N, L = uh.shape; ii = np.arange(N)[:, None]
        M = _considerati(p, uh, self.ist["perm4"].astype(int), proposte)
        sc = uh.copy(); gamma = delta = 0.0
        if self.variante == "B6": gamma, delta = p["gamma"], p["delta"]
        if delta: sc[ii, proposte] += delta  # forma B
        k = min(p["kmax"], L); out = np.argsort(-np.where(M, sc, -np.inf), 1, kind="stable")[:, :k]
        out[np.arange(k)[None, :] >= M.sum(1)[:, None]] = -1
        if gamma:  # forma A: k* = migliore dei proposti per û
            ks = proposte[np.arange(N), uh[ii, proposte].argmax(1)]
            for i in np.flatnonzero(s["us"] < gamma):
                row = [x for x in out[i] if x != ks[i] and x >= 0]; out[i] = np.r_[[ks[i]] + row[:k - 1], [-1] * k][:k]
        if self.devia and self.devia[1] == "tronca3": out[self.devia[0], 3:] = -1
        if self.devia and self.devia[1] == "scambia12": out[self.devia[0], :2] = out[self.devia[0], [1, 0]]
        return out.astype(np.int16)

    def risposte(self, giro, proposte):
        """Accetto (True) / rifiuto (N,K) per il giro 1 o 2 (B6, B6-placebo, B6-U); una chiamata per giro, prima il giro 1.
        P(accetto) = σ(β(z − mediana dei z sui L lotti)), uniformi del flusso [3](c). Deviazione 'rifiuta': il nucleo deviato accetta solo il
        proprio lotto preferito (massimo di û) se è proposto."""
        v = self.variante; f = f"risposte{giro}"
        if v not in B6F or giro not in (1, 2): raise PermissionError(f"{v}: risposte non previste")
        if giro == 2 and not any(x[0] == "risposte1" for x in self._fatte): raise PermissionError("prima il giro 1")
        P = self._proposte(f, proposte, giro); args = {"proposte": P}
        def calc():
            s = _vero(self.cella, self.r); z = s["z"]; N = len(z)
            pr = 1 / (1 + np.exp(-self.ist["par"]["beta"] * (z[np.arange(N)[:, None], P] - np.median(z, 1)[:, None])))
            a = s["u"][giro - 1] < pr
            if self.devia and self.devia[1] == "rifiuta": i = self.devia[0]; a[i] = P[i] == s["lpref"][i]
            return a
        return self._chiama(f, args, calc, una=True)

    def veto(self, lotto, entrante):
        """B4: veto di ciascun membro presente nel lotto (array bool nell'ordine di ingresso) sull'ingresso di `entrante`.
        Omofilo: vieta se l'entrante è di un'altra categoria e la quota della propria categoria, con l'ingresso, è < 0,5.
        Altri: vietano se la distanza l1 tra segnali proiettati supera par['soglia_veto'][str(par['veto'])]. Nella corsa 'raddoppia'
        il segnale del nucleo deviato è quello deviato; la soglia resta quella dell'istanza."""
        if self.variante not in ("B4-R", "B4-0"): raise PermissionError("veto: solo B4")
        mem = np.asarray(self._membri.get(int(lotto), []), np.int64); args = {"lotto": int(lotto), "entrante": int(entrante), "membri": mem}
        def calc():
            if len(mem) == 0: return np.zeros(0, bool)
            s = _vero(self.cella, self.r); ist = self.ist; wp = s["wp"]
            if self.devia and self.devia[1] == "raddoppia": wp = wp.copy(); wp[self.devia[0]] = self._dev(s)
            d = np.abs(wp[mem] - wp[entrante]).sum(1) > ist["par"]["soglia_veto"][str(ist["par"]["veto"])]
            cm = ist["cat"][mem]; quota = (cm[:, None] == cm[None, :]).sum(1) / (len(mem) + 1)
            return np.where(s["om"][mem], (cm != ist["cat"][entrante]) & (quota < 0.5), d)
        out = self._chiama("veto", args, calc); self._ok = (int(lotto), int(entrante), not out.any())
        return out

    def ammetti(self, lotto, nucleo):
        """B4: registra l'ingresso di `nucleo` nel lotto; ammesso solo subito dopo veto(lotto, nucleo) senza veti."""
        if self._ok != (int(lotto), int(nucleo), True): raise PermissionError("ammetti: serve prima veto(lotto, nucleo) senza veti")
        self._membri.setdefault(int(lotto), []).append(int(nucleo)); self._ok = None

    def _dev(self, s):
        w = s["wp"][self.devia[0]].copy(); w[s["jpref"][self.devia[0]]] *= 2; return w / w.sum()

    def segnale_deviato(self):
        """Solo nella corsa 'raddoppia': segnale proiettato del nucleo deviato con il peso del criterio preferito (massimo dei pesi veri)
        raddoppiato e rinormalizzato. Il metodo lo mette nella riga del nucleo e riesegue."""
        if not self.devia or self.devia[1] != "raddoppia": raise PermissionError("segnale_deviato: solo nella corsa 'raddoppia'")
        return self._chiama("segnale_deviato", {}, lambda: self._dev(_vero(self.cella, self.r)))
