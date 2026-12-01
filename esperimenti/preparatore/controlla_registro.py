"""Controllo del registro di un agente, per il confronto (§5.2 p.6 b; revisione 1-bis C1.3). Uso:
  python3 -I controlla_registro.py <PREP_REGISTRO>/<agente>      stampa i problemi; codice d'uscita 1 se ce ne sono
Controlla: catena di hash e completezza dei blocchi; una sola Corsa per (cella, replica, variante); solo varianti dell'agente;
chiamate e ordine conformi al contratto (INTERFACCIA §2.2); membri di ogni veto ricostruibili dalle `ammetti` precedenti;
ogni blob citato esiste e ha hash uguale al nome; nessun file non citato in _blob/."""
import glob, os, sys
sys.dont_write_bytecode = True; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import nuclei_sim as ns  # noqa: E402


def controlla(d):
    ag = os.path.basename(os.path.normpath(d)); P, citati = [], set()
    for f in sorted(glob.glob(os.path.join(d, "*", "*", "r*.reg.gz"))):
        v = os.path.basename(os.path.dirname(f))
        if ns.AGENTE.get(v) != ag: P.append(f"{f}: variante {v} non dell'agente {ag}"); continue
        try: blocchi = ns._leggi_blocchi(f)
        except PermissionError as e: P.append(str(e)); continue
        if len(blocchi) != 1: P.append(f"{f}: {len(blocchi)} Corse sulla stessa replica e variante")
        for b in blocchi:
            r = b[1:-1]; fs = [x["f"] for x in r]; citati |= {x[k] for x in r for k in ("o", "p") if k in x}
            if v in ("B0", "B2", "B3-R", "B3-0") and fs: P.append(f"{f}: chiamate non previste {fs[:3]}")
            if v in ("B1", "B5") and fs != ["lista"]: P.append(f"{f}: atteso ['lista'], trovato {fs[:5]}")
            if v in ns.B6F and fs != ["risposte1", "risposte2", "lista"]: P.append(f"{f}: atteso risposte1, risposte2, lista; trovato {fs[:5]}")
            if v in ("B4-R", "B4-0"):
                if not fs or fs[0] != "lista" or set(fs[1:]) - {"v", "a"}: P.append(f"{f}: ordine o chiamate fuori contratto"); continue
                mem, ult = {}, None
                for x in r[1:]:
                    n = len(mem.get(x["l"], []))
                    if x["n"] != n: P.append(f"{f}: membri del lotto {x['l']} non ricostruibili dalle ammetti"); break
                    if x["f"] == "v":
                        if len(x.get("b", "")) != n: P.append(f"{f}: veto con {len(x.get('b', ''))} risposte e {n} membri"); break
                        ult = (x["l"], x["e"], "1" not in x.get("b", ""))
                    else:
                        if ult != (x["l"], x["e"], True): P.append(f"{f}: ammetti senza veto libero"); break
                        mem.setdefault(x["l"], []).append(x["e"]); ult = None
    bd = os.path.join(d, "_blob"); presenti = {os.path.basename(x)[:-4] for x in glob.glob(os.path.join(bd, "*.npz"))}
    for h in citati:
        try: ns._carica_blob(bd, h)
        except (OSError, PermissionError) as e: P.append(f"blob {h}: {e}")
    P += [f"_blob/{h}.npz non citato da nessun blocco" for h in sorted(presenti - citati)]
    altri = set(os.listdir(bd)) - {h + ".npz" for h in presenti} if os.path.isdir(bd) else set()
    P += [f"_blob/{x}: file estraneo" for x in sorted(altri)]
    return P


if __name__ == "__main__":
    pr = controlla(sys.argv[1]); print("\n".join(pr) or "registro conforme"); sys.exit(1 if pr else 0)
