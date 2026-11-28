set -eu
PY="$1"
export OPENBLAS_NUM_THREADS=2 OMP_NUM_THREADS=2 LAB_THREADS=3
"$PY" -m pip install --disable-pip-version-check 'pytorch-fid==0.3.0' > pip.log 2>&1
"$PY" -u run13.py prep 0
"$PY" -u lr13_variant2.py main
"$PY" -u lr13_variant2.py repeat
