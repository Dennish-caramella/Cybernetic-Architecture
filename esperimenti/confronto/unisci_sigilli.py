"""Unisce i SIGILLO.txt dei blocchi di un metodo in un unico SIGILLO.txt (passo del coordinatore).
Uso: python3 -I unisci_sigilli.py <cartella_del_metodo_in__cache> <SIGILLO_unito.txt>
Cerca tutti i SIGILLO.txt sotto la cartella; per ogni file elencato ricalcola lo SHA-256 (si ferma se non torna);
le righe dei file prendono il percorso relativo alla cartella; le righe `replica` non devono ripetersi con hash diversi."""
import hashlib, pathlib, sys

radice, uscita = pathlib.Path(sys.argv[1]), pathlib.Path(sys.argv[2])
file_righe, repliche = [], {}
for sig in sorted(radice.rglob("SIGILLO.txt")):
    for riga in sig.read_text().splitlines():
        if not riga.strip():
            continue
        if riga.startswith("replica "):
            _, cella, var, r, h = riga.split()
            k = (cella, var, int(r))
            if repliche.get(k, h) != h:
                sys.exit(f"replica ripetuta con hash diverso: {k} in {sig}")
            repliche[k] = h
        else:
            h, nome = riga.split(maxsplit=1)
            f = sig.parent / nome
            if hashlib.sha256(f.read_bytes()).hexdigest() != h:
                sys.exit(f"hash non torna: {f}")
            file_righe.append(f"{h}  {f.relative_to(radice)}")
testo = "\n".join(file_righe + [f"replica {c} {v} {r} {h}" for (c, v, r), h in sorted(repliche.items())]) + "\n"
uscita.write_text(testo)
print(f"{len(file_righe)} file, {len(repliche)} repliche -> {uscita}")
