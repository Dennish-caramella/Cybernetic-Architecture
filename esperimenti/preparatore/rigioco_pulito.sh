#!/bin/bash
# Rigioco in ambiente pulito (revisione 1-ter R2.3), per il confronto. Uso:
#   rigioco_pulito.sh <commit> <istanze> <registro_agente_padre> <agente> <comando> <percorso_git> [percorso_git ...]
# Estrae dal commit i soli percorsi indicati (codice del metodo, esperimenti/preparatore/nuclei_sim.py, A4 se serve) in una cartella
# nuova, con HOME e TMPDIR nuovi e un ambiente vuoto (niente PREP_VERI), poi esegue <comando> lì dentro.
set -eu
commit=$1; ist=$2; reg=$3; ag=$4; cmd=$5; shift 5
d=$(mktemp -d); mkdir -p "$d/home" "$d/tmp" "$d/codice"
git -C "$(dirname "$0")/../.." archive "$commit" "$@" | tar -x -C "$d/codice"
cd "$d/codice"
env -i HOME="$d/home" TMPDIR="$d/tmp" PATH=/usr/local/bin:/usr/bin:/bin PREP_ISTANZE="$ist" PREP_REGISTRO="$reg" PREP_AGENTE="$ag" bash -c "$cmd"
echo "cartella del rigioco: $d"
