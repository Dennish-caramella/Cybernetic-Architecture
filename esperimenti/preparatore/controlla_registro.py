"""Controllo del registro di un agente, per il confronto (§5.2 p.6 b; revisioni 1-bis C1.3 e 1-ter R1-R2). Uso:
  python3 -I controlla_registro.py <PREP_REGISTRO>/<agente> [--celle G1_base,G2_base,...] [--R 500]
Stampa i problemi; codice d'uscita 1 se ce ne sono. Controlla: (1) completezza ed esclusività: esattamente i file attesi
<cella>/<variante>/r<rrr>.reg.gz per le celle principali (o --celle), r < R e le varianti dell'agente, più i blob citati in _blob/;
ogni altro file o cartella è un problema, e una cartella vuota non è conforme; (2) catena di hash e un solo blocco per file;
(3) chiamate e ordine del contratto (INTERFACCIA §2.2); (4) per ogni veto, numero e hash dei membri uguali a quelli ricostruiti
dalle `ammetti` precedenti; ogni `ammetti` dopo un veto libero; (5) blob citati presenti e con hash uguale al nome."""
import os, sys
sys.dont_write_bytecode = True; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np  # noqa: E402
import nuclei_sim as ns  # noqa: E402


def controlla(d, celle=sorted(ns.PRINCIPALI), R=500):
    ag = os.path.basename(os.path.normpath(d)); P, citati = [], set()
    var = [v for v, a in ns.AGENTE.items() if a == ag]
    if not var: return [f"{d}: agente sconosciuto"]
    if not ns.PRINCIPALI.issuperset(celle) and not all(c.startswith("PROVVISORIO_") for c in celle): P.append("celle non principali nell'elenco atteso")
    attesi = {os.path.join(c, v, f"r{r:03d}.reg.gz") for c in celle for v in var for r in range(R) if not (v == "B6-U" and c not in ns.PRINCIPALI and not c.startswith("PROVVISORIO_"))}
    presenti = set()
    for radice, cartelle, file in os.walk(d):
        for f in file:
            rel = os.path.relpath(os.path.join(radice, f), d)
            if not rel.startswith("_blob" + os.sep): presenti.add(rel)
    P += [f"file mancante: {x}" for x in sorted(attesi - presenti)]
    P += [f"file non atteso: {x}" for x in sorted(presenti - attesi)]
    for rel in sorted(attesi & presenti):
        f = os.path.join(d, rel); v = rel.split(os.sep)[1]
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
                    m = mem.get(x["l"], [])
                    if x["n"] != len(m) or (x["f"] == "v" and x["m"] != ns._h({"m": np.asarray(m, np.int64)})[:16]):
                        P.append(f"{f}: membri del lotto {x['l']} non ricostruibili dalle ammetti"); break
                    if x["f"] == "v":
                        if len(x.get("b", "")) != len(m): P.append(f"{f}: veto con {len(x.get('b', ''))} risposte e {len(m)} membri"); break
                        ult = (x["l"], x["e"], "1" not in x.get("b", ""))
                    else:
                        if ult != (x["l"], x["e"], True): P.append(f"{f}: ammetti senza veto libero"); break
                        mem.setdefault(x["l"], []).append(x["e"]); ult = None
    bd = os.path.join(d, "_blob"); blob = set(os.listdir(bd)) if os.path.isdir(bd) else set()
    for h in citati:
        try: ns._carica_blob(bd, h)
        except (OSError, PermissionError) as e: P.append(f"blob {h}: {e}")
    P += [f"_blob/{x}: file non citato o estraneo" for x in sorted(blob - {h + ".npz" for h in citati})]
    return P


if __name__ == "__main__":
    a = sys.argv[1:]; kw = {}
    if "--celle" in a: kw["celle"] = a[a.index("--celle") + 1].split(",")
    if "--R" in a: kw["R"] = int(a[a.index("--R") + 1])
    pr = controlla(a[0], **kw); print("\n".join(pr) or "registro conforme"); sys.exit(1 if pr else 0)
