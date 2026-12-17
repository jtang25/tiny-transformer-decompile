#!/usr/bin/env bash
# Re-run the frozen protocol without changing Git or the reference results.
set -euo pipefail
cd "$(dirname "$0")"
export OMP_NUM_THREADS=2 OPENBLAS_NUM_THREADS=1 TOKENIZERS_PARALLELISM=false
if [[ ! -x .venv/bin/python ]]; then
    python3 -m venv .venv
fi
export PATH="$PWD/.venv/bin:$PATH"
python -m pip install -q -r requirements.txt
python -m unittest test_rules test_interventions
python inputs.py | diff - pythia_splits.json
if [[ "${1:-}" == --analysis ]]; then
    python audit.py
    echo "Analysis replay finished in ${SECONDS}s"
    exit 0
fi
sizes=("$@")
if [[ $# == 0 ]]; then sizes=(14 31 70 160 410); fi
mkdir -p work
out="${RUN_DIR:-$(mktemp -d work/replay.XXXXXXXX)}"
echo "Replay directory $out. Set RUN_DIR=$out to resume."
for m in "${sizes[@]}"; do
    python experiment.py "$m" all --root "$out"
    python supplement.py "$m" --root "$out"
    python composition.py "$m" order --root "$out"
    python composition.py "$m" prefix --root "$out"
    python transfer.py "$m" --root "$out"
    if [[ -f results/$m/summary.json ]]; then
        python verify.py "$m" --root "$out"
    else
        python report.py "$m" --root "$out"
    fi
done
python tables.py "${sizes[@]}" --root "$out"
if [[ "${sizes[*]}" == "14 31 70 160 410" ]]; then python claims.py --root "$out"; fi
echo "Replay finished in ${SECONDS}s"
