"""Rinomina cieca degli esiti sigillati (congiunta §5.2 p.6; la esegue il coordinatore, dopo la chiusura di tutti i sigilli).
Uso: python3 -I rinomina.py <cartella_uscita_anonima> <chiave.json fuori dal repo>
Per ogni metodo in esperimenti/_cache/sigilli/<cartella>/: un codice casuale per cartella e uno per ogni valore di `variante`;
riscrive ogni *.csv.gz con la variante sostituita dal codice (in spinta.csv.gz, che non ha `variante`, la aggiunge con il
codice di B6) e copia gli altri file. Le cartelle anonime hanno il nome del codice. La chiave {codice: variante, …} va fuori
dal repo; nel registro si scrive solo il suo SHA-256. Gli hash per replica (lotto, tipo_posto) non cambiano."""
import hashlib, json, os, secrets, shutil, sys
import pandas as pd

SIG = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "_cache", "sigilli")
out, chiave_f = sys.argv[1], sys.argv[2]
cod = lambda: "M" + secrets.token_hex(3)
chiave, cart = {}, {}
for d in sorted(x for x in os.listdir(SIG) if x[:1] == "B" and os.path.isdir(os.path.join(SIG, x))):
    cart[d] = cod(); chiave[cart[d]] = d
    for radice, _, file in os.walk(os.path.join(SIG, d)):
        dest = os.path.join(out, cart[d], os.path.relpath(radice, os.path.join(SIG, d)))
        os.makedirs(dest, exist_ok=True)
        for f in file:
            s, t = os.path.join(radice, f), os.path.join(dest, f)
            if not f.endswith(".csv.gz"):
                shutil.copy2(s, t); continue
            df = pd.read_csv(s, dtype={"variante": str})
            if "variante" not in df.columns:
                df["variante"] = d.split("_")[0]  # spinta.csv.gz: solo B6
            for v in df.variante.dropna().unique():
                if v not in chiave.values():
                    chiave[cod()] = v
            inv = {v: k for k, v in chiave.items()}
            df["variante"] = df.variante.map(lambda v: inv.get(v, v))
            df.to_csv(t, index=False, compression={"method": "gzip", "mtime": 0})
json.dump(chiave, open(chiave_f, "w"), indent=1)
print("cartelle anonime:", len(cart), "codici:", len(chiave), "SHA-256 chiave:", hashlib.sha256(open(chiave_f, "rb").read()).hexdigest())
