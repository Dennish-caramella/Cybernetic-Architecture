"""Simulatore dei nuclei abitativi per B0-B6 (congiunta §5.3, §5.1 B4/B6, §3.6, §5.5; INTERFACCIA.md). Non restituisce mai utilità.
Funzioni pubbliche: istanza, criteri; classe Corsa (una variante su una replica): lista, risposte, veto, ammetti, segnale_deviato.
Modalità: con $PREP_VERI nell'ambiente risponde dai veri e REGISTRA ogni chiamata in $PREP_REGISTRO; senza $PREP_VERI RIGIOCA dal
registro e si ferma su una chiamata non registrata (riesecuzione pulita, §5.2 p.6 a). Il contratto d'uso di ogni variante è controllato."""
import gzip, hashlib, json, os, weakref
import numpy as np

QUI = os.path.dirname(os.path.abspath(__file__))
SOLO_LISTA = {"B1", "B4-R", "B4-0", "B5"}
B6F = {"B6", "B6-placebo", "B6-U"}
PRINCIPALI = {"G1_base", "G2_base", "G1_S5_conviventi", "G2_S5_conviventi"}  # registro obbligatorio (riesecuzione pulita, §5.2 p.6 a)
AGENTE = {"B0": "B0", "B1": "B1", "B2": "B2", "B3-R": "B3", "B3-0": "B3", "B4-R": "B4", "B4-0": "B4", "B5": "B5", "B6": "B6", "B6-placebo": "B6", "B6-U": "B6"}
_AMB = {k: os.environ.get(k) for k in ("PREP_VERI", "PREP_REGISTRO", "PREP_REGISTRA", "PREP_AGENTE")}  # letti all'import: il metodo non li cambia dopo
_NBLOCCO = {}  # quante Corse sulla stessa chiave (file di registro) in questo processo: il rigioco legge il blocco corrispondente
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
            ist = istanza(cella, r); p = ist["par"]; N, L = ist["tbar"].shape
            mv = os.path.join(os.environ["PREP_VERI"], "MANIFEST.json")  # m5: stessi veri usati per costruire l'istanza
            if "manifest_veri" in p and (hashlib.sha256(open(mv, "rb").read()).hexdigest() != p["manifest_veri"] or json.load(open(mv))["seme_vero"] != p["seme_vero"]):
                raise RuntimeError("PREP_VERI non corrisponde ai veri con cui è stata costruita l'istanza")
            _, gb, gc = veri.flussi(r)
            z = _std(veri.utilita(ist)); uh = z + p["sigma"] * gb.standard_normal((N, L))  # §5.3; flusso [3](b)
            u = (gc.random((N, p["K"])), gc.random((N, p["K"]))); us = gc.random(N)  # flusso [3](c), ordine del §5.5
            V = veri.param(ist); g = ist["riga"]
            if not np.array_equal(V["id"][g], ist["nucleo_id"]): raise RuntimeError("i veri non corrispondono ai nuclei dell'istanza")
            st.clear(); st.update(k=(cella, r), z=z, uh=uh, u=u, us=us, wp=_proietta(ist["w"]), om=(V["tipo"][g] == 1) if "tipo" in V else np.zeros(N, bool),
                                  jpref=V["W"][g].argmax(1), lpref=uh.argmax(1))
        return st
    return vero


_vero = _motore()


def _considerati(p, uh, perm4, proposte):  # maschera (N,L) di C_i (§5.3, DD-7 (a)), |C_i| = m′ + m senza proposte, max(K, m′ + m) con proposte
    N, L = uh.shape; ii = np.arange(N)[:, None]; M = np.zeros((N, L), bool); m1, m = p["m1"], p["m"]
    if proposte is not None:
        K = proposte.shape[1]; M[ii, proposte] = True; tot = min(L, max(K, m1 + m)); m1 = min(m1, tot - K); m = tot - K - m1
    if m1: M[ii, np.argsort(-np.where(M, -np.inf, uh), 1, kind="stable")[:, :m1]] = True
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
    deviazioni del §3.6 (solo celle *G2_base, r < 100, i nell'elenco `dev`, variante ammessa). Ogni nuova Corsa riparte da zero.
    Registro (con PREP_VERI): un blocco gzip per Corsa, aggiunto in coda al file $PREP_REGISTRO/<agente>/<cella>/<variante>/r<rrr>.reg.gz
    alla chiusura (fine del processo o della Corsa), con catena di hash tra blocchi. Rigioco (senza PREP_VERI): la k-esima Corsa di
    questo processo sulla stessa chiave legge il k-esimo blocco, solo se la catena è integra; i blob letti sono solo quelli citati dal
    blocco e devono avere hash uguale al nome. Le corse deviate non si registrano e non si rigiocano (non servono al §5.2 p.6 a)."""

    def __init__(self, cella, r, variante, devia=None):
        if variante not in VARIANTI: raise ValueError(f"variante sconosciuta {variante}")
        self.cella, self.r, self.variante, self.devia = cella, r, variante, devia
        self.ist = istanza(cella, r); self.N, self.L = self.ist["tbar"].shape; self.K = self.ist["par"]["K"]
        if devia is not None:
            i, d = devia
            if not (d in DEVIAZIONI and variante in DEVIAZIONI[d] and cella.endswith("G2_base") and r < 100 and i in set(self.ist["dev"].tolist())):
                raise PermissionError("deviazione fuori dal contratto (§3.6): nucleo, cella, replica o variante non ammessi")
        ag = _AMB["PREP_AGENTE"]
        if ag and AGENTE[variante] != ag: raise PermissionError(f"variante {variante} non dell'agente {ag}")
        self.vivo = _AMB["PREP_VERI"] is not None
        if not _AMB["PREP_REGISTRO"]: raise RuntimeError("PREP_REGISTRO non impostata: il coordinatore indica la cartella del registro")  # m3
        reg = os.path.join(_AMB["PREP_REGISTRO"], AGENTE[variante])
        self._blob = os.path.join(reg, "_blob")
        self._file = os.path.join(reg, cella, variante, f"r{r:03d}.reg.gz")  # corsa base (le deviate leggono le sue proposte)
        registra = (_AMB["PREP_REGISTRA"] or "principali") == "tutte" or cella in PRINCIPALI or cella.startswith("PROVVISORIO_")
        self._righe = [] if (self.vivo and registra and devia is None) else None
        self._fatte = {}; self._membri = {}; self._ok = None; self._P = []; self._reg = {}
        if self._righe is not None:
            os.makedirs(os.path.dirname(self._file), exist_ok=True); os.makedirs(self._blob, exist_ok=True)
            weakref.finalize(self, _chiudi, self._file, self._righe, {"f": "corsa", "v": variante, "cella": cella, "r": r})
        if not self.vivo:
            if devia is not None: raise PermissionError("le corse deviate non si rigiocano")
            k = _NBLOCCO.get(self._file, 0); _NBLOCCO[self._file] = k + 1
            blocchi = _leggi_blocchi(self._file)
            if k >= len(blocchi): raise PermissionError(f"nessun blocco {k} registrato in {self._file}")
            for x in blocchi[k][1:-1]: self._reg[_chiave(x)] = x

    def _salva(self, a):  # blob compresso nominato con l'hash del contenuto (liste e risposte condivise tra corse)
        a = np.asarray(a); h = _h({"a": a}); f = os.path.join(self._blob, h + ".npz")
        if not os.path.exists(f):
            x = np.packbits(a) if a.dtype == bool else a.astype(np.int8) if a.dtype.kind == "i" and a.size and a.min() >= -128 and a.max() < 128 else a
            np.savez_compressed(f, x=x, dtype=np.array(a.dtype.str), shape=np.array(a.shape))
        return h

    def _carica(self, h): return _carica_blob(self._blob, h)

    def _scrivi(self, rec, out=None):
        if self._righe is None: return
        if out is not None:
            if out.dtype == bool and out.ndim == 1: rec["b"] = "".join("1" if x else "0" for x in out)  # veti: sempre in linea (m1)
            else: rec["o"] = self._salva(out)  # tutto il resto come blob, con forma e tipo
        self._righe.append(rec)

    def _chiama(self, f, args, calc, una=False):
        k = (f, _h(args)[:16])
        if k in self._fatte: return self._fatte[k]  # la stessa chiamata ripetuta dà la stessa risposta
        if una and any(x[0] == f for x in self._fatte): raise PermissionError(f"{self.variante}: una sola chiamata '{f}' per corsa")
        if self.vivo:
            out = calc(); rec = {"f": f, "in": k[1]}
            if "proposte" in args and self.cella.endswith("G2_base") and self.r < 100 and self.variante == "B6": rec["p"] = self._salva(args["proposte"])
            self._scrivi(rec, out)
        else:
            if k not in self._reg: raise PermissionError(f"chiamata non registrata in {self._file}: {f}")
            x = self._reg[k]; out = np.array([c == "1" for c in x["b"]], bool) if "b" in x else self._carica(x["o"])
        self._fatte[k] = out; return out

    def _proposte(self, f, P, giro):
        P = np.asarray(P, np.int64)
        if P.shape != (self.N, self.K) or P.min() < 0 or P.max() >= self.L: raise ValueError("proposte: forma (N, K) di posizioni di lotto")
        if (np.sort(P, 1)[:, 1:] == np.sort(P, 1)[:, :-1]).any(): raise ValueError("proposte: lotti ripetuti nella stessa riga")  # m2
        if self.variante == "B6-placebo" and not np.array_equal(P, self.ist["placebo"][giro - 1][:, :self.K]): raise PermissionError("placebo: le proposte sono quelle del flusso [5]")
        if self.variante == "B6-U" and self._P and not np.array_equal(P, self._P[0]): raise PermissionError("B6-U: stesse proposte in tutti i giri")
        if self.devia is not None and self.variante == "B6":  # deviazione: le proposte possono cambiare solo nella riga del nucleo deviato
            b = [x for x in _leggi_blocchi(self._file)[-1][1:-1] if x["f"] == f]
            if not b or "p" not in b[0]: raise PermissionError(f"la corsa base registrata non ha la chiamata {f}")
            diff = np.flatnonzero((self._carica(b[0]["p"]) != P).any(1))
            if not set(diff) <= {self.devia[0]}: raise PermissionError("deviazione: proposte diverse dalla corsa base fuori dal nucleo deviato")
        self._P.append(P); return P

    def lista(self, proposte=None):
        """Liste inviate (N, kmax) di posizioni di lotto, -1 = vuoto. B1, B4, B5: senza proposte. B6, B6-placebo, B6-U: proposte = K^(3) (N,K).
        Le spinte γ e δ della cella valgono solo per B6. Nelle deviazioni tronca3 e scambia12 cambia la sola riga del nucleo deviato."""
        v = self.variante; f = "lista"
        if v not in SOLO_LISTA | B6F or (proposte is None) != (v in SOLO_LISTA): raise PermissionError(f"{v}: lista non prevista con questi argomenti")
        if v in B6F and not any(x[0] == "risposte2" for x in self._fatte): raise PermissionError("B6: la lista viene dopo i giri 1 e 2")  # m2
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
        lotto, entrante = int(lotto), int(entrante); mem = np.asarray(self._membri.get(lotto, []), np.int64)
        def calc():
            if len(mem) == 0: return np.zeros(0, bool)
            s = _vero(self.cella, self.r); ist = self.ist; wp = s["wp"]
            if self.devia and self.devia[1] == "raddoppia": wp = wp.copy(); wp[self.devia[0]] = self._dev(s)
            d = np.abs(wp[mem] - wp[entrante]).sum(1) > ist["par"]["soglia_veto"][str(ist["par"]["veto"])]
            cm = ist["cat"][mem]; quota = (cm[:, None] == cm[None, :]).sum(1) / (len(mem) + 1)
            return np.where(s["om"][mem], (cm != ist["cat"][entrante]) & (quota < 0.5), d)
        mh = _h({"m": mem})[:16]; k = ("v", lotto, entrante, len(mem), mh)  # R1: numero e hash dei membri usati
        if k in self._fatte: out = self._fatte[k]
        elif self.vivo: out = calc(); self._scrivi({"f": "v", "l": lotto, "e": entrante, "n": len(mem), "m": mh}, out)
        elif k in self._reg: out = np.array([c == "1" for c in self._reg[k].get("b", "")], bool)
        else: raise PermissionError(f"veto non registrato in {self._file}")
        self._fatte[k] = out; self._ok = (lotto, entrante, not out.any())
        return out

    def ammetti(self, lotto, nucleo):
        """B4: registra l'ingresso di `nucleo` nel lotto; ammesso solo subito dopo veto(lotto, nucleo) senza veti."""
        if self._ok != (int(lotto), int(nucleo), True): raise PermissionError("ammetti: serve prima veto(lotto, nucleo) senza veti")
        n = len(self._membri.get(int(lotto), []))
        if not self.vivo and ("a", int(lotto), int(nucleo), n) not in self._reg: raise PermissionError("ammetti non registrata")
        self._scrivi({"f": "a", "l": int(lotto), "e": int(nucleo), "n": n})
        self._membri.setdefault(int(lotto), []).append(int(nucleo)); self._ok = None

    def _dev(self, s):
        w = s["wp"][self.devia[0]].copy(); w[s["jpref"][self.devia[0]]] *= 2; return w / w.sum()

    def segnale_deviato(self):
        """Solo nella corsa 'raddoppia': segnale proiettato del nucleo deviato con il peso del criterio preferito (massimo dei pesi veri)
        raddoppiato e rinormalizzato. Il metodo lo mette nella riga del nucleo e riesegue."""
        if not self.devia or self.devia[1] != "raddoppia": raise PermissionError("segnale_deviato: solo nella corsa 'raddoppia'")
        return self._chiama("segnale_deviato", {}, lambda: self._dev(_vero(self.cella, self.r)))


def _chiave(x):
    return ("v", x["l"], x["e"], x["n"], x["m"]) if x["f"] == "v" else ("a", x["l"], x["e"], x["n"]) if x["f"] == "a" else (x["f"], x["in"])


def _riga(d): return json.dumps(d, separators=(",", ":"), sort_keys=True)


def _chiudi(f, righe, testa):  # scrive il blocco della Corsa in coda al registro: intestazione, righe, fine con hash (catena tra blocchi)
    prec = _leggi_blocchi(f)[-1][-1]["h"] if os.path.exists(f) else ""
    corpo = [_riga(dict(testa, prec=prec))] + [_riga(x) for x in righe]
    h = hashlib.sha256("\n".join(corpo).encode()).hexdigest()
    with open(f, "ab") as fh: fh.write(gzip.compress(("\n".join(corpo + [_riga({"f": "fine", "h": h, "n": len(righe)})]) + "\n").encode(), mtime=0))


def _leggi_blocchi(f):
    """Blocchi del registro, con controllo della catena: ogni blocco ha intestazione, righe e 'fine' con lo SHA-256 del contenuto;
    l'intestazione cita l'hash del blocco precedente. Un blocco incompleto o alterato ferma la lettura."""
    if not os.path.exists(f): raise FileNotFoundError(f"registro mancante: {f}")
    righe = gzip.open(f, "rt").read().splitlines(); out, cur, prec = [], [], ""
    for t in righe:
        x = json.loads(t)
        if x["f"] == "fine":
            corpo = "\n".join(_riga(y) for y in cur)
            if not cur or cur[0]["f"] != "corsa" or cur[0]["prec"] != prec or hashlib.sha256(corpo.encode()).hexdigest() != x["h"] or len(cur) - 1 != x["n"]:
                raise PermissionError(f"registro alterato o incompleto: {f}")
            out.append(cur + [x]); prec = x["h"]; cur = []
        else: cur.append(x)
    if cur: raise PermissionError(f"blocco senza 'fine' in {f}")
    return out


def _carica_blob(d, h):  # solo blob citati da un blocco valido, con hash del contenuto uguale al nome
    z = np.load(os.path.join(d, h + ".npz")); dt, sh = np.dtype(str(z["dtype"])), tuple(int(x) for x in z["shape"])
    a = np.unpackbits(z["x"])[:int(np.prod(sh))].reshape(sh).astype(bool) if dt == bool else z["x"].astype(dt).reshape(sh)
    if _h({"a": a}) != h: raise PermissionError(f"blob {h} manomesso")
    return a
