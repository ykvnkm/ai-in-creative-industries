set -eu
PY="$1"
export LAB_THREADS=3
"$PY" -u lr14_variant2.py
