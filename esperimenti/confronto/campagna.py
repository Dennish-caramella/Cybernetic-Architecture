"""Campagne sigillate dei metodi B0–B6 (le lancia il coordinatore; congiunta §5.2, §5.4).
Uso: python3 -I campagna.py <agente>[,<agente>…] [--inverso]   (un processo per coda; con --inverso le celle in ordine inverso;
un file <blocco>.lock con il pid impedisce a due code di prendere lo stesso blocco)
Per ogni agente legge esperimenti/preparatore/conto_esecuzioni.csv: celle con almeno una riga cambia_input = 1,
R = massimo delle loro R. Esegue metodo.py a blocchi di BLOCCO repliche in _cache/sigilli/<cartella>/<cella>/b<r0>/.
Un blocco è fatto se ha il file .fatto (scritto dopo uscita 0). Un blocco non fatto (interrotto) si ripulisce prima di
rifarlo: cartella d'uscita e registro del simulatore per quelle repliche (spostati, non cancellati, in _cache/sigilli/_interrotti/).
Ambiente richiesto: PREP_VERI, PREP_ISTANZE, PREP_REGISTRO (radice; il simulatore usa <radice>/<agente>/...)."""
import os, shutil, subprocess, sys, time
import pandas as pd

R_ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))  # esperimenti/
CART = dict(B0="B0_lotteria", B1="B1_graduatoria", B2="B2_ottimizzazione", B3="B3_cluster",
            B4="B4_consenso", B5="B5_accettazione_differita", B6="B6_proposta")
BLOCCO = 50
conto = pd.read_csv(os.path.join(R_, "preparatore", "conto_esecuzioni.csv"))
SIG = os.path.join(R_, "_cache", "sigilli"); INT = os.path.join(SIG, "_interrotti")


def sposta(p):
    if os.path.exists(p):
        d = os.path.join(INT, time.strftime("%Y%m%dT%H%M%S") + "_" + p.replace("/", "_")[-150:])
        os.makedirs(INT, exist_ok=True); shutil.move(p, d)


def preso(lock):  # True se un altro processo vivo lavora al blocco; altrimenti prende il blocco
    try:
        fd = os.open(lock, os.O_CREAT | os.O_EXCL | os.O_WRONLY)
    except FileExistsError:
        try:
            os.kill(int(open(lock).read() or 0), 0); return True
        except (OSError, ValueError):
            os.remove(lock); return preso(lock)
    os.write(fd, str(os.getpid()).encode()); os.close(fd); return False


def coda(ag, inverso=False):
    c = conto[(conto.agente == ag) & (conto.cambia_input == 1)]
    gruppi = list(c.groupby("cella", sort=False))
    for cella, g in (reversed(gruppi) if inverso else gruppi):
        R = int(g.R.max()); var = sorted(set(g.variante))
        for r0 in range(0, R, BLOCCO):
            r1 = min(R, r0 + BLOCCO); out = os.path.join(SIG, CART[ag], cella, f"b{r0:03d}")
            lock = out + ".lock"; os.makedirs(os.path.dirname(out), exist_ok=True)
            if os.path.exists(os.path.join(out, ".fatto")) or preso(lock):
                continue
            sposta(out)
            reg = os.path.join(os.environ["PREP_REGISTRO"], ag, cella)
            for v in (os.listdir(reg) if os.path.isdir(reg) else []):
                for r in range(r0, r1):
                    sposta(os.path.join(reg, v, f"r{r:03d}.reg.gz"))
            os.makedirs(out)
            cmd = [sys.executable, "-I", os.path.join(R_, CART[ag], "metodo.py"), cella, str(r0),
                   str(r1 - 1 if ag == "B3" else r1), out]  # B3: r1 compreso
            if ag == "B4":
                cmd.append(",".join(v for v in var if v in ("B4-R", "B4-0")))
            t = time.time()
            p = subprocess.run(cmd, cwd=os.path.join(R_, CART[ag]), env=dict(os.environ, PREP_AGENTE=ag,
                               OMP_NUM_THREADS="1", OPENBLAS_NUM_THREADS="1", MKL_NUM_THREADS="1"),
                               stdout=open(os.path.join(out, "_log.txt"), "w"), stderr=subprocess.STDOUT)
            print(f"{time.strftime('%H:%M:%S')} {ag} {cella} {r0}-{r1} uscita={p.returncode} {time.time() - t:.0f}s", flush=True)
            if p.returncode != 0:
                sys.exit(f"{ag} {cella} {r0}-{r1}: uscita {p.returncode}, vedi {out}/_log.txt")
            open(os.path.join(out, ".fatto"), "w").write(f"{time.time() - t:.1f}\n"); os.remove(lock)


if __name__ == "__main__":
    for ag in sys.argv[1].split(","):
        coda(ag, "--inverso" in sys.argv)
    print("coda finita", sys.argv[1], flush=True)
